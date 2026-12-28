set -eu
python3 - <<'PY'
import json,subprocess,re,html,urllib.parse as u
def fetch(url):
 b=subprocess.check_output(['curl','-sS','--max-time','30','-w','%{http_code}',url])
 print(u.urlsplit(url).hostname,b[-3:],len(b))
 return b[:-3]
with open('qa.txt','w') as f:
 import contextlib
 with contextlib.redirect_stdout(f):
  try:
   s=fetch('https://m.blog.naver.com/ufastbox/224519515275').decode()
   d=json.loads(html.unescape(re.search(r"data-module='([^']*v2_video[^']*)'",s)[1]))['data']
   link='https://apis.naver.com/rmcnmv/rmcnmv/vod/play/v2.0/'+d['vid']+'?'+u.urlencode({'key':d['inkey']})
   streams=json.loads(fetch(link))['videos']['list']
   for v in streams: print(u.urlsplit(v['source']).hostname,v['size'])
   fetch(min(streams,key=lambda v:int(v['size']))['source'])
  except Exception as e: print(type(e).__name__)
PY
