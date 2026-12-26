import sys,pathlib
from playwright.sync_api import sync_playwright
from conferir import conferir,br
d=pathlib.Path(__file__).parent.resolve(); ped=[]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(offline=True,viewport=dict(width=1100,height=800)); g=c.new_page()
    er=[]; g.on('pageerror',lambda e:er.append(str(e))); g.on('request',lambda r:ped.append(r.url) if r.url.startswith('http') else None)
    g.goto(f'file://{d}/painel.html'); g.wait_for_timeout(400); n=lambda s:g.inner_text(s).replace('\xa0',' ')
    r=conferir(d/'pix-es-202611.csv'); print('novembro pago     ',n('#tot'),n('#tot')=='R$ '+br(r['pago'])); g.click('#rec'); print('novembro recebido ',n('#tot'),n('#tot')=='R$ '+br(r['recebido'])); g.click('#pago')
    g.fill('#q','sao mateus'); print('filtro            ',g.locator('#tb tr').count(),n('#tb tr')); print('total não mudou   ',n('#tot')=='R$ '+br(r['pago'])); g.fill('#q','')
    g.set_input_files('#arq',str(d/'pix-es-202610.csv')); g.wait_for_timeout(200); r=conferir(d/'pix-es-202610.csv'); print('outubro pago      ',n('#tot'),n('#tot')=='R$ '+br(r['pago']))
    g.set_input_files('#arq',str(d/'pix-es-misturado.csv')); g.wait_for_timeout(200); print('misturado         ',n('#tot'),'|',n('#conf'))
    pix=g.evaluate("()=>{carregar(EMBUTIDO.csv,EMBUTIDO.nome);const c=document.getElementById('g'),x=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<x.length;i+=4)if(x[i])n++;return n}"); print('gráfico desenhado ',pix>5000)
    print('pedidos à internet',len(ped)); print('erros de página   ',len(er),er[:1]); g.screenshot(path='painel.png'); g.set_viewport_size(dict(width=360,height=740)); g.wait_for_timeout(650); print('rolagem lateral em 360 px',g.evaluate('document.documentElement.scrollWidth>innerWidth')); b.close()
