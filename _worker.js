export default {async fetch(req,env){
 if(new URL(req.url).pathname!=='/visibility-check')return env.ASSETS.fetch(req)
 const info={}
 for(const domain of ['ufastbox-main.pages.dev','ufastbox.com']){
  try{const r=await fetch('https://'+domain+'/manage/state',{redirect:'manual'})
   info[domain]=[r.status,r.headers.get('content-type'),r.ok&&Array.isArray((await r.json()).hidden)]
  }catch{info[domain]='unavailable'}
 }
 return Response.json(info,{headers:{'Cache-Control':'no-store','X-Robots-Tag':'noindex'}})
}}
