# does the side panel fit? usage: test_sizes.py PAGE_DIR  -> q_*.png; prints [content height, room] per size
import asyncio,threading,http.server,sys
from playwright.async_api import async_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=sys.argv[1],**k)
    def log_message(s,*a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',8124),Q).serve_forever,daemon=True).start()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        for n,v,m in(('a',(1440,810),0),('b',(1280,680),0),('c',(390,844),1),('d',(375,667),1)):
            c=await b.new_context(viewport=dict(width=v[0],height=v[1]),is_mobile=bool(m),has_touch=bool(m)); g=await c.new_page(); g.on('pageerror',lambda e:print('ERR',e)); await g.route('**/*googleapis*',lambda r:r.abort()); await g.goto('http://127.0.0.1:8124/'); await g.wait_for_timeout(1500); await g.click('#skip'); await g.wait_for_function('!__tour.s.busy'); await g.wait_for_timeout(900); await g.screenshot(path=f'q_{n}.png')
            print(n,await g.evaluate("(()=>{const p=document.querySelector('#panel');return [p.scrollHeight,p.clientHeight]})()"))
        await b.close()
asyncio.run(main())
