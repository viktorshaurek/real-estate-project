# full walk through the page on desktop and phone. usage: test_page.py PAGE_DIR  -> sc_d*.jpg, sc_m*.jpg in the current folder
import asyncio,sys,threading,http.server,functools,os
from playwright.async_api import async_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=sys.argv[1]); H.log_message=lambda *a:None
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=sys.argv[1],**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
        for nm,vp,mob in(('d',(1440,810),False),('m',(390,844),True)):
            c=await b.new_context(viewport=dict(width=vp[0],height=vp[1]),has_touch=mob,is_mobile=mob,device_scale_factor=1); pg=await c.new_page()
            pg.on('console',lambda m:print(nm,m.type,m.text[:200]) if m.type in('error','warning') and 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e:print(nm,'ERR',str(e)[:300]))
            await pg.route('**/*googleapis*',lambda r:r.abort())
            await pg.goto('http://127.0.0.1:8123/index.html'); n=0
            async def shot(t):
                nonlocal n; n+=1; await pg.screenshot(path=f'sc_{nm}{n}.jpg',type='jpeg',quality=80); print(nm,n,t,await pg.evaluate('JSON.stringify(__tour.s)'))
            async def idle(ms=20000):
                try: await pg.wait_for_function('!__tour.s.busy',timeout=ms)
                except Exception as e: print('TIMEOUT')
                await pg.wait_for_timeout(500)
            await pg.wait_for_timeout(2500); await shot('intro'); await idle(30000); await shot('front')
            await pg.evaluate("__tour.goView('right')"); await idle(); await shot('right')
            await pg.click('#flatpin'); await pg.wait_for_timeout(200); await shot('select')
            await pg.evaluate("__tour.goView('sky')"); await idle(30000); await shot('sky')
            await pg.evaluate("__tour.goView('back')"); await idle(30000); await shot('back')
            await pg.evaluate("void __tour.enter()"); await pg.wait_for_timeout(5000); await shot('entering'); await pg.click('#skip'); await idle(); await shot('flat')
            await pg.click('.dot[data-r=dnevna]'); await idle(); await pg.wait_for_timeout(900); await shot('living')
            await pg.click('#list button[data-k=spalna]'); await idle(); await pg.wait_for_timeout(1200); await shot('bedroom')
            await pg.mouse.move(vp[0]*.4,vp[1]*.5); await pg.mouse.down(); await pg.mouse.move(vp[0]*.4-200,vp[1]*.5,steps=6); await pg.mouse.up(); await pg.wait_for_timeout(700); await shot('dragged')
            await pg.click('#lang'); await pg.click('#back'); await idle(); await shot('back to flat en'); await pg.click('#back'); await idle(); await shot('outside')
            await c.close()
        await b.close()
asyncio.run(main())
