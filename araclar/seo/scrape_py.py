# scrape.js'nin Python karşılığı (node playwright olmayan ortam için)
import re,json,sys
from playwright.sync_api import sync_playwright
src=open('/home/claude/erdalkarahan-veri/site/index.html',encoding='utf-8').read()
rx=re.compile(r"\{g:'([^']+)',key:'([a-z0-9]+)',title:'((?:[^'\\]|\\.)*)',abbr:'[^']*',(lead|fields|body)(?::'((?:[^'\\]|\\.)*)')?")
T=[]
for m in rx.finditer(src):
    T.append({'g':m.group(1),'key':m.group(2),'title':m.group(3).replace("\\'","'"),'type':'h' if m.group(4)=='lead' else 'd','lead':(m.group(5) or '').replace("\\'","'")})
JS_T="""()=>{const vis=x=>x&&x.offsetParent;const labs=[...new Set([...document.querySelectorAll('section[data-view] label')].filter(vis).map(x=>x.innerText.replace(/\\s+/g,' ').trim()).filter(x=>x.length>2&&x.length<140))];
  const res=[...document.querySelectorAll('.result')].filter(vis).map(x=>x.innerText).join('\\n').split('\\n').map(x=>x.trim()).filter(Boolean);
  const notes=[...document.querySelectorAll('.result ~ *, .res-note, .tnote, .note, .dtip, .tip')].filter(vis).map(x=>x.innerText.trim()).filter(x=>x.length>60&&x.length<6000);
  const h3=[...document.querySelectorAll('section[data-view] h3')].filter(vis).map(x=>x.innerText.trim())[0]||'';return {labs,res,notes:[...new Set(notes)],h3};}"""
JS_V="""v=>{const s=[...document.querySelectorAll('section[data-view]')].filter(x=>x.offsetParent&&(x.dataset.view||'').split(' ').includes(v))[0];if(!s)return null;const h=(s.querySelector('h1,h2')||{}).innerText||'';const ps=[...s.querySelectorAll('p')].filter(x=>x.offsetParent).map(x=>x.innerText.replace(/\\s+/g,' ').trim()).filter(x=>x.length>70).slice(0,6);const hs=[...s.querySelectorAll('h3,h4')].filter(x=>x.offsetParent).map(x=>x.innerText.replace(/\\s+/g,' ').trim()).filter(x=>x.length>3&&x.length<110).slice(0,40);return {h,ps,hs:[...new Set(hs)],title:document.title};}"""
V=re.search(r"const V=(\[[^\]]*\])",open('scrape.js').read()).group(1).replace("'",'"'); V=json.loads(V)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport={'width':1280,'height':900})
    pg.goto('http://localhost:8766/index.html');pg.wait_for_timeout(2500)
    for t in T:
        pg.evaluate("h=>{location.hash=h}",'#'+t['type']+'-'+t['key']);pg.wait_for_timeout(450);t.update(pg.evaluate(JS_T))
    views=[]
    for v in V:
        pg.evaluate("h=>{location.hash=h}",'#'+v);pg.wait_for_timeout(500);r=pg.evaluate(JS_V,v)
        if r:r['view']=v;views.append(r)
    b.close()
json.dump({'T':T,'views':views},open('data.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(T),len(views),[t['key'] for t in T if t['type']=='h' and not t['res']])
