"""python3 check_rss.py [repository] [candidate.xml]  (beautifulsoup4)"""
from pathlib import Path
from datetime import datetime,timezone,timedelta,date
from email.utils import parsedate_to_datetime,format_datetime
import json,re,sys,xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
here=Path(__file__).resolve().parent
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
feed=Path(sys.argv[2]) if len(sys.argv)>2 else root/'rss.xml'
legacy=json.loads((here/'dates.json').read_text())
base='https://blog.ufastbox.com'
items=ET.parse(feed).findall('./channel/item')
expected={x.text for x in ET.parse(root/'sitemap.xml').findall('.//{*}loc')} - {base+p for p in ['/','/about','/privacy']}
if not items or not expected:sys.exit('빈 피드 또는 사이트맵')
seen=set();titles=set();errors=[];last='9999-12-31';clock={};count=0
for i,x in enumerate(items,1):
 u=x.findtext('link','')
 def check(ok,label):
  if not ok:errors.append(f'{i} {label} {u}')
 check(u not in seen and u in expected,'중복 또는 사이트맵에 없는 URL')
 seen.add(u)
 check(x.findtext('guid')==u,'GUID 불일치')
 if not re.fullmatch(re.escape(base)+r'/[A-Za-z0-9_/-]+',u):check(False,'주소 형식');continue
 file=root/(u[len(base)+1:]+'.html')
 if not file.is_file():check(False,'HTML 없음');continue
 raw=file.read_text(encoding='utf-8')
 doc=BeautifulSoup(raw,'html.parser')
 check([a.get('href') for a in doc.select('link[rel~=canonical]')]==[u],'대표 URL 불일치')
 for br in doc.select('h1 br'):br.replace_with(' ')
 title=x.findtext('title','')
 check(title and title not in titles and [' '.join(h.get_text().split()) for h in doc.select('h1')]==[title],'제목 중복 또는 H1 불일치')
 titles.add(title)
 tag='{http://purl.org/dc/elements/1.1/}date'
 check(len(x.findall('pubDate'))+len(x.findall(tag))==1,'날짜 누락 또는 중복')
 try:
  if x.find('pubDate') is not None:
   value=x.findtext('pubDate')
   stamp=parsedate_to_datetime(value)
   if not stamp.tzinfo or format_datetime(stamp)!=value:raise ValueError
   day=stamp.astimezone(timezone(timedelta(hours=9))).date().isoformat()
   check(day not in clock or clock[day]>=stamp,'시각 역순 오류')
   clock[day]=stamp
  else:
   day=date.fromisoformat(x.findtext(tag)).isoformat();count+=1
   check(legacy.get(u)==day,'근거 없는 날짜 전용 예외')
 except (ValueError,TypeError,OverflowError):check(False,'날짜 형식 오류');continue
 check(day<=last,'날짜 역순 오류');last=day
 for d in re.findall(r'"datePublished"\s*:\s*"(\d{4}-\d\d-\d\d)',raw):
  check(day==d,'HTML 발행일 불일치')
for u in sorted(expected-seen):errors.append('누락 '+u)
if errors:sys.exit('\n'.join(errors))
print(f'PASS {len(items)}건 · pubDate {len(items)-count} · 날짜만 확인 {count}')
