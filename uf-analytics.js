(() => {
  'use strict';
  const id = 'G-7PK17M1275';
  const host = location.hostname;
  if (!['ufastbox.com', 'blog.ufastbox.com'].includes(host) ||
      !/^G-[A-Z0-9]{6,20}$/.test(id) || window.ufAnalytics ||
      document.querySelector('meta[name="robots" i][content*="noindex" i]') ||
      /^\/(en\/)?(korea-|daily-admin|api\/|askone|moadap)/i.test(location.pathname)) return;
  window.ufAnalytics = true;
  const en = /^\/en(\/|$)/.test(location.pathname);
  const key = 'uf_analytics_v1';
  const privacy = en && host === 'ufastbox.com' ? '/en/privacy' : '/privacy';
  const settings = /^\/(en\/)?privacy(\.html)?\/?$/.test(location.pathname);
  let choice;
  try { choice = localStorage.getItem(key); } catch {}
  function start() {
    if (window.ufAnalyticsLoaded) return;
    window.ufAnalyticsLoaded = true;
    window.dataLayer = window.dataLayer || [];
    function gtag(){ window.dataLayer.push(arguments); }

    let ref = '';
    try { ref = new URL(document.referrer).origin; } catch {}
    gtag('set', {page_location: location.origin + location.pathname, page_referrer:ref,
      allow_google_signals:false, allow_ad_personalization_signals:false, cookie_prefix:host==='ufastbox.com'?'ufmain':'ufblog', cookie_domain:'none', cookie_expires:15552000});
    gtag('js', new Date());
    gtag('config', id);
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(s);
  }
  function stop() {
    window['ga-disable-'+id]=true;
    const prefix=host==='ufastbox.com'?'ufmain':'ufblog';
    for (const item of document.cookie.split(';')) {
      const name=item.trim().split('=')[0];
      if(name.startsWith(prefix+'_ga') || name.startsWith(prefix+'__ga'))
        document.cookie=name+'=; Max-Age=0; Path=/; Secure';
    }
  }
  window.addEventListener('storage', e=>{
    if(e.key===key || e.key===null) {
      if(e.newValue!=='yes') stop();
      location.reload();
    }
  });
  if (choice === 'yes') start();
  if (!settings && choice) return;
  const box = document.createElement('div');
  const root = box.attachShadow({mode:'open'});
  root.innerHTML = '<style>:host{display:block}section{background:white;color:#153334;font:15px/1.55 system-ui,sans-serif;max-width:640px;margin:12px auto;padding:16px;border:1px solid #92afa9;border-radius:14px;box-shadow:0 3px 20px #1333}button{padding:10px 20px;margin:10px 8px 0 0;background:#104943;color:white;border:0;border-radius:8px;font:inherit;cursor:pointer}a{color:#14534e}strong{display:block}</style><section><strong></strong><span></span> <a></a><br><button type="button"></button><button type="button"></button></section>';
  const q = s=>root.querySelector(s);
  if (!settings) box.style.cssText='position:fixed;bottom:0;left:10px;right:10px;z-index:9999;max-height:50vh;overflow:auto;pointer-events:none';
  q('section').style.pointerEvents='auto';
  q('strong').textContent = (en?'Analytics cookies':'방문 분석 쿠키') + (choice ? (choice==='yes'?(en?' · Allowed':' · 허용 중'):(en?' · Declined':' · 거부 중')):'');
  q('span').textContent = en?'With your permission, Google Analytics measures visits to this site. You can change your choice in Privacy.':'동의하면 Google 애널리틱스로 이 사이트의 방문 통계를 수집합니다. 개인정보처리방침에서 선택을 변경할 수 있습니다.';
  q('a').textContent=en?'Privacy':'개인정보처리방침';
  q('a').href=privacy;
  root.querySelectorAll('button').forEach((button,i)=>{
    button.textContent=i?(en?'Allow':'허용'):(en?'Decline':'거부');
    button.onclick=()=>{
      const next=i?'yes':'no';
      let saved=false;
      try {localStorage.setItem(key,next); saved=true;} catch {}
      if(!i) stop();
      if(settings && saved && choice!==next) { location.reload(); return; }
      if(i) start();
      if(!settings) box.remove();
    };
  });
  if(settings) (document.querySelector('main')||document.body).prepend(box);
  else document.body.append(box);
})();
