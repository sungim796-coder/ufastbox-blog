"""Compare public articles and media. Never publish a partial scan."""
import media_guard
import concurrent.futures as futures
import re
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import unquote_plus
from bs4 import BeautifulSoup


def fetch(url):
    return subprocess.check_output([
        'curl', '-fsSL', '--retry', '2', '--max-time', '25', url
    ], timeout=95).decode('utf-8')


def listing():
    entries = {}
    for page in range(1, 1001):
        data = fetch('https://blog.naver.com/PostTitleListAsync.naver?blogId=ufastbox'
                     f'&currentPage={page}&countPerPage=30')
        total = int(re.search(r'"totalCount"\s*:\s*"?(\d+)', data)[1])
        before = len(entries)
        for key, title in re.findall(r'"logNo":"(\d+)","title":"([^"]+)"', data):
            entries[key] = unquote_plus(title)
        if len(entries) == total and total:
            return entries
        if len(entries) <= before or len(entries) > total:
            break
    raise ValueError('네이버 공개 목록 불완전')


def parse(html):
    return BeautifulSoup(html, 'html.parser')


def naver(entry):
    key, title = entry
    html = fetch('https://m.blog.naver.com/ufastbox/' + key)
    doc = parse(html)
    body = doc.select_one('.se-main-container')
    if not body:
        raise ValueError('네이버 본문 확인 불가 ' + key)
    heading = doc.select_one('.se-title-text')
    refs = list(media_guard.remote(body))
    return ('naver/' + key, [title, heading.get_text() if heading else title], body_text(body), refs)


def body_text(root):
    for node in root.select('h1,nav,footer,script,style,aside,figcaption,.meta,.tag,.tags,.eyebrow,.byline,.linksuf,'
                            '.se-image,.se-video,.se-sticker,.se-oglink,.se-module-image'):
        node.decompose()
    return root.get_text()


def local():
    index = parse(Path('index.html').read_text())
    paths = {Path(a['href'].strip('/').removesuffix('.html') + '.html')
             for a in index.select('.post-card-link[href],.post-card-link a[href]')}
    paths.update(p for p in Path("posts").rglob("*.html") if p.name != "moadap-intro.html")
    if not paths:
        raise ValueError('홈페이지 목록 없음')
    for path in sorted(paths):
        doc = parse(path.read_text())
        titles = [doc.h1.get_text(), re.split(r'\s*[|–-]\s*UFASTBOX', doc.title.get_text())[0]]
        yield (str(path), titles, body_text(doc.article if doc.article and doc.article.h1 else doc.main))


def norm(text):
    return re.sub(r'[\s\u200b\ufeff]+', '', unicodedata.normalize('NFC', text))


def compare(home, external):
    seen = {}
    conflicts = set()
    for internal, records in [(False, external), (True, home)]:
        for path, titles, body in records:
            for kind, value in [('본문', body)] + [('제목', t) for t in titles]:
                key = kind, norm(value)
                if not key[1]:
                    raise ValueError('빈 ' + kind + ' ' + path)
                other = seen.setdefault(key, path)
                if internal and other != path:
                    conflicts.add(f'{kind} 동일 {path} / {other}')
    if conflicts:
        raise SystemExit('\n'.join(sorted(conflicts)))


def check():
    home = list(local())
    compare(home, [])
    entries = listing()
    with futures.ThreadPoolExecutor(4) as pool:
        external = list(pool.map(naver, entries.items()))
    compare(home, [r[:3] for r in external])
    media_guard.check_media(home, external, parse)
    print(f'검수 통과 홈페이지 {len(home)} / 네이버 {len(external)}')


if __name__ == '__main__':
    check()
