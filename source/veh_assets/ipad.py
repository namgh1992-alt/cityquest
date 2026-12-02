# iPad 10세대(가로 1180×820, @2x, iPadOS 사파리 = Macintosh UA + 터치) 흉내
import sys, json
from playwright.sync_api import sync_playwright
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Safari/605.1.15'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-precise-memory-info'])
    ctx = b.new_context(viewport={'width':1180,'height':820}, device_scale_factor=2, has_touch=True, is_mobile=False, user_agent=UA)
    pg = ctx.new_page(); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('C:'+m.text[:200]) if m.type=='error' else None)
    pg.goto('http://localhost:8790/game.html?guest'); pg.wait_for_function('window.__game && Object.keys(window.__game.BATCH).length>100', timeout=180000)
    print(pg.evaluate("(()=>{const g=__game,R=g.renderer; return {dev:g.DEVICE, gfx:g.GFX, pr:R.getPixelRatio(), aa:R.getContext().getContextAttributes().antialias, tab:document.body.classList.contains('tab'), shadow:R.shadowMap.enabled}})()"))
    pg.evaluate("__game.startScenario('traffic')"); pg.wait_for_timeout(1500); pg.evaluate("document.querySelectorAll('.modal .btn, [data-close]').forEach(b=>b.click())")
    pg.evaluate("__game.setSpeed(2); window.__carMin=40"); pg.wait_for_timeout(20000)
    print(pg.evaluate(open('stat.js').read()))
    pg.screenshot(path='/home/claude/test/ipad.png'); print('errors', errs[:5]); b.close()
