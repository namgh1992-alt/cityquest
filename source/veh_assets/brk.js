(()=>{const g=__game; const name={}; for(const [n,M] of Object.entries(g.MODEL)) for(const p of M.parts) name[p.mat+'#'+p.gid]=n;
 const per={}; let tot=0;
 for(const [mn,B] of Object.entries(g.BATCH)){ const bm=B.bm; const II=bm._instanceInfo, GI=bm._geometryInfo;
  for(let i=0;i<II.length;i++){const ii=II[i]; if(!ii||!ii.active||!ii.visible) continue; const gi=GI[ii.geometryIndex]; const t=(gi.indexCount>0?gi.indexCount:gi.vertexCount)/3; const n=name[mn+'#'+ii.geometryIndex]||mn; per[n]=per[n]||[0,0]; per[n][1]+=t; tot+=t;}}
 const cnt={}; for(const [mn,B] of Object.entries(g.BATCH)){}
 return {tot:Math.round(tot), top:Object.entries(per).sort((a,b)=>b[1][1]-a[1][1]).slice(0,25).map(([n,v])=>n+':'+Math.round(v[1]))};})()
