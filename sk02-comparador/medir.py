"""Mede as duas versões do comparador: mesma conta, tela estreita, toque, teclado e contraste."""
import sys,json
from playwright.sync_api import sync_playwright
casos=[('35,50','500','g','32,95','500','g'),('18,90','1','kg','10,50','500','g'),('7,99','900','ml','8,49','1','L'),('5','200','g','12,50','500','g'),('24,90','2','kg','6,49','400','g')]
JS='''()=>{const L=c=>{const m=c.match(/[\\d.]+/g).map(Number).slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*m[0]+.7152*m[1]+.0722*m[2]};const bg=e=>{while(e){const b=getComputedStyle(e).backgroundColor;if(!/, 0\\)|transparent/.test(b))return b;e=e.parentElement}return 'rgb(255,255,255)'};
let min=99;document.querySelectorAll('label,button,.unit,#title,#saving,h1,h2').forEach(e=>{if(!e.offsetParent||!e.textContent.trim())return;const a=L(getComputedStyle(e).color),b=L(bg(e));min=Math.min(min,(Math.max(a,b)+.05)/(Math.min(a,b)+.05))});
const alt=[...document.querySelectorAll('form input,form select,form button')].map(e=>Math.round(e.getBoundingClientRect().height));return{rolagem:document.documentElement.scrollWidth>innerWidth,toque:Math.min(...alt),contraste:+min.toFixed(1)}}'''
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); R={}
    for v in ('before','after'):
        for w in (360,1280):
            pg=b.new_page(viewport=dict(width=w,height=800)); pg.goto(__import__('pathlib').Path(sys.argv[1]).resolve().as_uri()); pg.click('#'+v); res=[]
            for a in casos:
                for i,x in zip(('pA','qA','uA','pB','qB','uB'),a): (pg.select_option if i[0]=='u' else pg.fill)('#'+i,x)
                pg.click('.go'); res.append(pg.inner_text('#title')+' | '+pg.inner_text('#saving'))
            pg.focus('#pA'); ordem=[]
            for _ in range(7): ordem.append(pg.evaluate('document.activeElement.id||document.activeElement.textContent')); pg.keyboard.press('Tab')
            R[v,w]=dict(pg.evaluate(JS),res=res,ordem=ordem)
            if w==360: pg.evaluate('scrollTo(0,0)'); pg.screenshot(path=f'{v}-360.png')
    print('mesmos resultados nas duas:',all(R['before',w]['res']==R['after',w]['res'] for w in (360,1280)))
    for k,x in R.items(): print(k,'| rolagem lateral',x['rolagem'],'| menor alvo de toque',x['toque'],'px | menor contraste',x['contraste'],'| teclado',x['ordem'])
    for r in R['after',360]['res']: print('  ',r)
