# 철도 + 역을 깔고 KTX 편성이 달리는지 확인, 근접 촬영
import sys, json
from playwright.sync_api import sync_playwright
q = sys.argv[1] if len(sys.argv) > 1 else ''
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width':1180,'height':820})
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('C:'+m.text[:200]) if m.type=='error' else None)
    pg.goto('http://localhost:8790/game.html?guest&hq'+q); pg.wait_for_function('window.__game && Object.keys(window.__game.BATCH).length>100', timeout=180000)
    pg.evaluate("__game.startScenario('traffic')"); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelectorAll('.modal .btn, [data-close]').forEach(b=>b.click())")
    r = pg.evaluate("""(()=>{const g=__game; g.S.money=1e7; g.unlockAll(); g.setFixedDay(true);
      // 빈 땅 찾기: j 줄에서 i 0..? 연속 풀밭
      let row=null; for(let j=4;j<36&&!row;j++){ let run=[]; for(let i=2;i<38;i++){const t=g.tileAt(i,j); if(t&&t.type==='grass'&&!t.bridge) run.push(t); else run=[]; if(run.length>=16){row=run;break;}} }
      if(!row) return 'no row';
      g.setTool({id:'rail',kind:'rail'}); g.applySel(row.slice());
      const st=g.tileAt(row[8].i,row[8].j+1)||g.tileAt(row[8].i,row[8].j-1);
      g.setTool({id:'fac_station',kind:'fac',fac:'station'}); g.applySel([st]);
      g.setSpeed(2); return {row:[row[0].i,row[0].j,row.length], st:[st.i,st.j,st.type], rails:row.filter(t=>t.type==='rail').length};})()""")
    print(r)
    pg.wait_for_timeout(20000)
    info = pg.evaluate("(()=>{const g=__game; return g.trains.map(tr=>({n:tr.cars.length,names:tr.names,pts:(tr.pts||[]).length,pos:tr.pts&&tr.pts[0]&&[+tr.pts[0].x.toFixed(2),+tr.pts[0].z.toFixed(2)]}))})()")
    print(info)
    if info and info[0]['pos']:
        x,z = info[0]['pos']
        for i,(dx,dy,dz) in enumerate([(3,2.2,4),(-5,4,6),(0,26,30)]):
            pg.evaluate(f"(()=>{{const g=__game; const tr=g.trains[0]; const p=tr.pts[3]||tr.pts[0]; g.controls.minDistance=0.5; g.controls.target.set(p.x,0,p.z); g.camera.position.set(p.x+{dx},{dy},p.z+{dz}); g.controls.update(); g.setSpeed(0);}})()")
            pg.wait_for_timeout(1500); pg.screenshot(path=f'/home/claude/test/tr_{i}.png')
            print(pg.evaluate("__game.trains[0].names"))
    print('errors', errs[:5]); b.close()
