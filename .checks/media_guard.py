"""Compare published media without uploading drafts or persisting remote files."""
import hashlib
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode, urljoin, urlsplit, unquote

import imageio_ffmpeg
from PIL import Image, ImageChops, ImageOps, ImageStat

PAIR = {'posts/5000won-plant-5years.html', 'en/plant-5years.html'}
SHARED = {'images/plant-5years-main.jpg','images/plant-5000won.jpg','images/plant-roots-50cm.jpg'}  # existing translations


def photos(root):
    for tag in root.select('img, video[poster], meta[property="og:image"]'):
        src = tag.get('data-lazy-src') or tag.get('poster') or tag.get('content') or tag['src']
        yield 'photo', src
    for tag in root.select('video[src],video source[src]'):
        yield 'video', tag['src']
    if root.select_one('iframe,video:not([src]):not(:has(source[src]))'):
        raise ValueError('지원되지 않는 임베드 확인 필요')


def remote(root):
    for tag in root.select('img.se-image-resource'):
        yield 'photo', tag.get('data-lazy-src') or tag['src']
    for video in root.select('.se-video'):
        d = json.loads(video.select_one('script[data-module]')['data-module'])['data']
        yield 'naver', (d['vid'], d['inkey'])


def download(url, target):
    host = urlsplit(url).hostname or ''
    if not (url.startswith('https://') and (host.endswith('.pstatic.net') or host.endswith('-naver-vod.akamaized.net') or host == 'apis.naver.com')):
        raise ValueError('확인할 수 없는 외부 미디어')
    cmd = ['curl','-fsS','--retry','2','--max-time','50','--max-filesize','200000000',
           '-o',str(target),url]
    if subprocess.run(cmd, stderr=subprocess.DEVNULL).returncode:
        raise ValueError('미디어 조회 실패 ' + host)


def frames(path):
    # Compare the visual track independently of bitrate, container and audio.
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v','error','-nostdin',
        '-protocol_whitelist','file,pipe','-xerror','-i',str(path),'-an','-threads','1',
        '-vf','fps=3,scale=48:48:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],
        check=True, stdout=subprocess.PIPE, timeout=120).stdout
    size = 48*48*3
    if not raw or len(raw)%size:
        raise ValueError('영상 프레임 확인 불가')
    return Image.frombytes('RGB',(48,48*(len(raw)//size)),raw)


def signature(path, video):
    digest = hashlib.sha256(path.read_bytes()).digest()
    if not video:
        with Image.open(path) as im:
            if not getattr(im,'is_animated',False):
                pic = ImageOps.exif_transpose(im).convert('RGBA').resize((128,128),Image.Resampling.LANCZOS)
                return digest, pic, im.width/im.height
    return digest, frames(path), None


def same(a,b):
    if a[0] == b[0]:
        return True
    x,y = a[1],b[1]
    if x.size != y.size:
        return False
    if a[2] is None:
        diff = ImageChops.difference(x,y)
        return max(ImageStat.Stat(diff).mean)<7 and max(ImageStat.Stat(diff).rms)<10
    if abs(a[2]/b[2]-1)>.015:
        return False
    diff = ImageChops.difference(x,y)
    return max(ImageStat.Stat(diff).mean)<2.5 and max(ImageStat.Stat(diff).rms)<5


def read(item):
    kind,src = item
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)/'asset'
        if kind=='naver':
            vid,key = src
            if not vid.isalnum():
                raise ValueError('네이버 영상 ID 확인 필요')
            download('https://apis.naver.com/rmcnmv/rmcnmv/vod/play/v2.0/'+vid+'?'+urlencode({'key':key}),path)
            streams = json.loads(path.read_bytes())['videos']['list']
            src = min(streams,key=lambda v: int(v['size']))['source']
        if src.startswith('https://'):
            download(src,path)
        else:
            path=Path(src)
        return signature(path,kind!='photo')


def check_media(home, external, parse):
    index = parse(Path('index.html').read_text())
    local = {}
    for post,*_ in home:
        page = parse(Path(post).read_text())
        refs = set(photos(page))
        for card in index.select('.post-card-link'):
            link = card if card.has_attr('href') else card.find('a')
            if link['href'].strip('/').removesuffix('.html') == post[:-5]:
                refs.update(photos(card))
        for kind,src in refs:
            url = urljoin('https://blog.ufastbox.com/'+post,src)
            if urlsplit(url).hostname == 'blog.ufastbox.com':
                url = unquote(urlsplit(url).path).lstrip('/')
                Path(url).resolve().relative_to(Path.cwd().resolve())
            local.setdefault((kind,url),set()).add(post)
    seen=[]
    for item,posts in local.items():
        if len(posts)>1 and not (posts==PAIR and item[1] in SHARED):
            raise SystemExit('미디어 경로 중복 '+str(sorted(posts)))
        sig = read(item)
        for other, old in seen:
            if posts!=other and same(sig,old):
                raise SystemExit('홈페이지 미디어 중복 '+str(sorted(posts|other)))
        seen.append((posts,sig))
    links = {ref:post for post,_,_,refs in external for ref in refs}
    def scan(item):
        try:
            sig=read(item)
        except Exception as exc:
            raise ValueError('미디어 검사 보류 '+links[item]+' '+type(exc).__name__) from None
        for posts,old in seen:
            if same(sig,old):
                raise SystemExit('네이버 미디어 중복 '+links[item]+' '+str(sorted(posts)))
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(scan,links))
    print('미디어 확인',len(local),len(links),flush=True)
