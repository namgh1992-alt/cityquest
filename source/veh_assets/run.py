import sys, json
from playwright.sync_api import sync_playwright
url, scn, wait, js = sys.argv[1], sys.argv[2], int(sys.argv[3]), open(sys.argv[4]).read()
shot = sys.argv[5] if len(sys.argv) > 5 else None
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-precise-memory-info'])
    pg = b.new_page(viewport={'width':1180,'height':820}, device_scale_factor=2)
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('C:'+m.text[:300]) if m.type=='error' else None)
    pg.goto(url); pg.wait_for_function('window.__game && Object.keys(window.__game.BATCH).length>100', timeout=180000)
    if scn != '-':
        pg.evaluate(f"__game.startScenario('{scn}'); window.__carMin=70; __game.setSpeed && __game.setSpeed(2)")
        pg.wait_for_timeout(1500); pg.evaluate("document.querySelectorAll('.modal .btn, [data-close]').forEach(b=>b.click())")
    pg.wait_for_timeout(wait)
    print(json.dumps(pg.evaluate(js), ensure_ascii=False)[:5000])
    if shot: pg.screenshot(path=shot)
    print('errors:', errs[:6]); b.close()
