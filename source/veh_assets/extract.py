import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg = b.new_page(); pg.goto("http://localhost:8790/game.html?guest")
    pg.wait_for_function('window.__game && Object.keys(window.__game.BATCH).length>100', timeout=180000)
    r = pg.evaluate("""(()=>{const out={}; for(const [n,M] of Object.entries(__game.MODEL)){ if(!/^(v_|veh_)|^tree[23]?$/.test(n) || /@|^v_ktx/.test(n)) continue;
      out[n]=M.parts.map(p=>({mat:p.mat, V:Array.from(p.geo.attributes.position.array, v=>Math.round(v*1e5)/1e5), T:Array.from(p.geo.index.array)})); } return out;})()""")
    json.dump(r, open('/home/claude/gameveh/game_veh.json','w'))
    print({k: sum(len(p['T'])//3 for p in v) for k,v in r.items()})
    b.close()
