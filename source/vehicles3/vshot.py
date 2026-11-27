import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT=Path('/home/claude/game/node_modules/three')
async def main():
    car=sys.argv[1]; views=sys.argv[2].split('|'); out=sys.argv[3]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=await b.new_page(viewport={'width':1300,'height':760}); logs=[]
        pg.on('pageerror',lambda e: logs.append(str(e)))
        async def route(r):
            u=r.request.url
            if 'cdn.jsdelivr.net/npm/three@0.186.0/' in u: await r.fulfill(path=str(ROOT/u.split('three@0.186.0/')[1]),content_type='application/javascript')
            else: await r.continue_()
        await pg.route('**/*',route)
        await pg.goto(f'http://localhost:8770/index.html?car={car}')
        await pg.wait_for_function('window.__ready===true',timeout=240000)
        for v in views:
            extra=''
            if ':' in v: v,extra=v.split(':',1)
            cmd = f"window.__viewer.setView('{v}');" if not v.startswith('cam') else "window.__cam(" + extra.replace(';', '],[').join(['[', ']']) + ");"
            await pg.evaluate(cmd + f"  document.getElementById('side').style.display='none'; document.getElementById('app').style.gridTemplateColumns='1fr'; document.getElementById('stat').style.display='none'; dispatchEvent(new Event('resize'))")
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{out}_{v}.png')
        print('\n'.join(logs[:5])); await b.close()
asyncio.run(main())
