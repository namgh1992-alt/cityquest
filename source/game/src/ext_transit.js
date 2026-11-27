// ===================== 대중교통: 버스 노선 · 지하철 노선 · 트램 =====================
const ROUTE_COLORS = [0x2f7bff, 0x1fbf6a, 0xff8a2a, 0xe5484d, 0x8a5cf6, 0x00a6c8, 0xf3c13a];
const TRAM_BIT = 8;
const isStop = t => t && (t.type === 'bus' || t.type === 'busterm');
function ensureRoutes() { if (!S.routes) S.routes = { bus: [], sub: [], nextId: 1 }; return S.routes; }
function roadNear(t) { if (!t) return null; if (t.type === 'road') return t.k; for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && n.type === 'road') return n.k; } return null; }
function roadPath(a, b) { // BFS over normal roads
  if (a == null || b == null) return null; if (a === b) return [a];
  const prev = new Map([[a, -1]]), q = [a];
  while (q.length) { const k = q.shift(); if (k === b) break; for (const n of roadNeighbors(k, 'road')) if (!prev.has(n)) { prev.set(n, k); q.push(n); } }
  if (!prev.has(b)) return null; const out = []; for (let k = b; k !== -1; k = prev.get(k)) out.push(k); return out.reverse();
}
function busRoutePath(stops) {
  let path = [];
  for (let q = 0; q < stops.length - 1; q++) { const p = roadPath(roadNear(tiles[stops[q]]), roadNear(tiles[stops[q + 1]])); if (!p) return null; path = path.length ? path.concat(p.slice(1)) : p; }
  return path;
}
function validateRoutes() {
  const R = ensureRoutes(); let changed = false;
  for (const r of R.bus) { const st = r.stops.filter(k => isStop(tiles[k])); if (st.length !== r.stops.length) { r.stops = st; changed = true; } const p = st.length >= 2 ? busRoutePath(st) : null; if (!p) { if (r.path.length) changed = true; r.path = []; } else if (p.join() !== r.path.join()) { r.path = p; changed = true; } }
  for (const l of R.sub) { const st = l.stops.filter(k => tiles[k].type === 'subway'); if (st.length !== l.stops.length) { l.stops = st; changed = true; } }
  R.bus = R.bus.filter(r => r.stops.length >= 2 || r === routeDraft); R.sub = R.sub.filter(l => l.stops.length >= 2 || l === routeDraft);
  if (changed) transitDirty = true;
}
function routeStats() {
  const R = ensureRoutes(), onBus = new Set(), onSub = new Set(); let busLen = 0, busFreq = 0, subLen = 0;
  for (const r of R.bus) if (r.path.length) { r.stops.forEach(k => onBus.add(k)); busLen += r.path.length * r.freq; busFreq += r.freq; }
  for (const l of R.sub) if (l.stops.length >= 2) { l.stops.forEach(k => onSub.add(k)); for (let q = 0; q < l.stops.length - 1; q++) { const a = tiles[l.stops[q]], b = tiles[l.stops[q + 1]]; subLen += Math.hypot(a.i - b.i, a.j - b.j); } }
  let tram = 0; for (const t of tiles) if (t.type === 'road' && (t.deco & TRAM_BIT)) tram++;
  return { onBus, onSub, busLen, busFreq, subLen, tram, busN: R.bus.filter(r => r.path.length).length, subN: R.sub.filter(l => l.stops.length >= 2).length };
}
// coverage multiplier for transit stops (called from computeAll)
function transitCovMul(t, RS) {
  if (!RS) return 1;
  if (t.type === 'bus' || t.type === 'busterm') return RS.onBus.has(t.k) ? 1 : 0.4;
  if (t.type === 'subway') return RS.onSub.has(t.k) ? 1 : 0.25;
  return 1;
}
function transitUpkeep(RS) { return RS.busLen * 0.08 + RS.subLen * 0.5 + RS.tram * 0.15; }

// ---- drawing routes (tool) ----
var routeDraft = null;
function routeToolClick(t) {
  const R = ensureRoutes(); const kind = tool.mode; // 'bus' | 'sub'
  if (!t) return;
  if (kind === 'bus' && !isStop(t)) { toast('🚏 버스 정류장이나 버스 터미널을 차례로 눌러요.', 'warn'); return; }
  if (kind === 'sub' && t.type !== 'subway') { toast('🚇 지하철역을 차례로 눌러요.', 'warn'); return; }
  if (!routeDraft) {
    routeDraft = kind === 'bus' ? { id: R.nextId++, kind, stops: [t.k], path: [], freq: 2, color: ROUTE_COLORS[(R.bus.length) % ROUTE_COLORS.length], name: `${R.bus.length + 1}번 버스` }
      : { id: R.nextId++, kind, stops: [t.k], color: [0x8a5cf6, 0x1fbf6a, 0xff8a2a, 0x2f7bff][R.sub.length % 4], name: `지하철 ${R.sub.length + 1}호선` };
    (kind === 'bus' ? R.bus : R.sub).push(routeDraft); sfx('click'); updateRouteHint(); transitDirty = true; return;
  }
  if (routeDraft.stops[routeDraft.stops.length - 1] === t.k) { finishRoute(); return; }
  if (routeDraft.stops.includes(t.k) && t.k !== routeDraft.stops[0]) { toast('이미 노선에 있는 역이에요.', 'warn'); return; }
  if (kind === 'bus') {
    const p = roadPath(roadNear(tiles[routeDraft.stops[routeDraft.stops.length - 1]]), roadNear(t));
    if (!p) { toast('🛣️ 두 정류장이 도로로 이어져 있지 않아요.', 'bad'); sfx('bad'); return; }
    const cost = 20 + p.length * 4; if (S.money < cost) { toast('💸 예산이 부족해요!', 'bad'); return; }
    S.money -= cost; routeDraft.stops.push(t.k); routeDraft.path = busRoutePath(routeDraft.stops) || [];
  } else {
    const a = tiles[routeDraft.stops[routeDraft.stops.length - 1]]; const d = Math.hypot(a.i - t.i, a.j - t.j); const cost = Math.round(d * 80);
    if (S.money < cost) { toast(`💸 터널 공사비 ${fmt(cost)}이 부족해요!`, 'bad'); return; }
    S.money -= cost; routeDraft.stops.push(t.k); toast(`🚇 ${fmt(Math.round(d))}칸 터널을 뚫었어요 (💰${fmt(cost)})`, '');
  }
  sfx('build'); transitDirty = true; updateRouteHint();
  if (t.k === routeDraft.stops[0]) finishRoute();
  C = computeAll(); updateUI();
}
function finishRoute() {
  if (!routeDraft) return; const R = ensureRoutes();
  if (routeDraft.stops.length < 2) { (routeDraft.kind === 'bus' ? R.bus : R.sub).splice((routeDraft.kind === 'bus' ? R.bus : R.sub).indexOf(routeDraft), 1); toast('노선을 취소했어요.', ''); }
  else { toast(`${routeDraft.kind === 'bus' ? '🚌' : '🚇'} '${routeDraft.name}' 개통! 정류장 ${routeDraft.stops.length}곳`, 'good'); sfx('win'); fireworks(tileX(tiles[routeDraft.stops[0]].i), tileZ(tiles[routeDraft.stops[0]].j), 2, 0.5); }
  routeDraft = null; transitDirty = true; C = computeAll(); updateUI(); updateRouteHint(); if (sideTab === 'route') renderSide();
}
function updateRouteHint() {
  if (tool.kind !== 'route') return;
  const n = routeDraft ? routeDraft.stops.length : 0;
  $('#hint').innerHTML = tool.mode === 'bus'
    ? `🚌 버스 노선: 정류장·터미널을 차례로 누르세요. 도로를 따라 길이 이어져요. (지금 ${n}곳) · 마지막 정류장을 한 번 더 누르거나 <b>Enter</b>로 완성 · Esc 취소`
    : `🚇 지하철 노선: 지하철역을 차례로 누르세요. 땅속 터널을 뚫어요 (1칸 💰80). (지금 ${n}역) · 마지막 역을 한 번 더 누르거나 <b>Enter</b>로 완성 · Esc 취소`;
}
window.addEventListener('keydown', e => { if (tool && tool.kind === 'route' && routeDraft) { if (e.key === 'Enter') finishRoute(); if (e.key === 'Escape') { const R = ensureRoutes(); const L = routeDraft.kind === 'bus' ? R.bus : R.sub; L.splice(L.indexOf(routeDraft), 1); routeDraft = null; transitDirty = true; } } });

// ---- rendering: route lines + vehicles ----
var transitDirty = true, transitGroup = null;
const buses = [], trams = [], subTrains = [];
function routePoints(r) {
  const pts = []; const p = r.path;
  for (let q = 0; q < p.length; q++) { const t = tiles[p[q]]; const x = tileX(t.i), z = tileZ(t.j); pts.push(new V3(x, Math.max(0, landH(x, z)) + (t.bridge ? 0.22 : 0.06), z)); }
  return pts;
}
function rebuildTransit() {
  transitDirty = false;
  if (transitGroup) { scene.remove(transitGroup); transitGroup.traverse(o => { if (o.geometry) o.geometry.dispose(); }); }
  transitGroup = new THREE.Group(); const R = ensureRoutes();
  R.bus.forEach((r, ri) => {
    const pts = routePoints(r); if (pts.length < 2) return;
    const off = (ri % 3 - 1) * 0.12; const m = new THREE.MeshBasicMaterial({ color: r.color, transparent: true, opacity: 0.85 });
    for (let q = 0; q < pts.length - 1; q++) { const a = pts[q], b = pts[q + 1]; const L = a.distanceTo(b); const g = new THREE.BoxGeometry(0.1, 0.03, L + 0.1); const mesh = new THREE.Mesh(g, m); mesh.position.set((a.x + b.x) / 2 + off, (a.y + b.y) / 2 + 0.08, (a.z + b.z) / 2 + off); mesh.lookAt(b.x + off, (a.y + b.y) / 2 + 0.08 + (b.y - a.y) / 2, b.z + off); transitGroup.add(mesh); }
    r.stops.forEach(k => { const t = tiles[k]; const s = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.05, 16), m); s.position.set(tileX(t.i), Math.max(0, tileH(t.i, t.j)) + 0.6 + ri * 0.06, tileZ(t.j)); transitGroup.add(s); });
  });
  R.sub.forEach(l => {
    if (l.stops.length < 2) return; const m = new THREE.MeshBasicMaterial({ color: l.color, transparent: true, opacity: 0.55, depthWrite: false });
    for (let q = 0; q < l.stops.length - 1; q++) {
      const a = tiles[l.stops[q]], b = tiles[l.stops[q + 1]]; const A = new V3(tileX(a.i), 0.16, tileZ(a.j)), Bv = new V3(tileX(b.i), 0.16, tileZ(b.j)); const L = A.distanceTo(Bv);
      for (let d = 0.3; d < L - 0.3; d += 0.7) { const p = A.clone().lerp(Bv, d / L); const g = new THREE.BoxGeometry(0.16, 0.02, 0.4); const mesh = new THREE.Mesh(g, m); mesh.position.set(p.x, Math.max(0, landH(p.x, p.z)) + 0.14, p.z); mesh.rotation.y = Math.atan2(Bv.x - A.x, Bv.z - A.z); mesh.renderOrder = 3; transitGroup.add(mesh); }
    }
  });
  scene.add(transitGroup);
  syncTransitVehicles();
}
function syncTransitVehicles() {
  const R = ensureRoutes();
  // buses: one per freq per route
  const want = []; R.bus.forEach(r => { if (r.path.length >= 2) for (let q = 0; q < r.freq; q++) want.push([r, q]); });
  while (buses.length) { const b = buses.pop(); removeModel(b.h); }
  want.forEach(([r, q]) => { const pts = routePoints(r); const loop = pts.concat(pts.slice(0, -1).reverse()); buses.push({ r, pts: loop, s: (q / r.freq) * loop.length, h: addModel('veh_bus', placeMatrix(loop[0].x, loop[0].y, loop[0].z, 0)), wait: 0 }); });
  while (subTrains.length) { const s = subTrains.pop(); scene.remove(s.m); }
  R.sub.forEach(l => { if (l.stops.length < 2) return; const pts = l.stops.map(k => new V3(tileX(tiles[k].i), 0, tileZ(tiles[k].j))); const loop = pts.concat(pts.slice(0, -1).reverse());
    for (let q = 0; q < 2; q++) { const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.14, 0.7, 4, 8), new THREE.MeshBasicMaterial({ color: l.color })); m.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(m); scene.add(g); subTrains.push({ l, pts: loop, s: q * loop.length / 2, m: g }); } });
}
function samplePath(pts, s) { // s in segment units (loops)
  const n = pts.length - 1; if (n < 1) return { p: pts[0], yaw: 0 }; s = ((s % n) + n) % n; const q = Math.floor(s), f = s - q; const a = pts[q], b = pts[q + 1];
  return { p: a.clone().lerp(b, f), yaw: Math.atan2(b.x - a.x, b.z - a.z), q, f };
}
function updateTransit(dt) {
  if (!S || !C) return; if (transitDirty) rebuildTransit();
  const v = dt * (speed ? Math.min(speed, 2) : 0);
  for (const b of buses) {
    if (b.wait > 0) { b.wait -= v; continue; }
    if (b.pos && typeof gapAhead === 'function') { const sp0 = samplePath(b.pts, b.s); b.len = 1.3; if (gapAhead(b, Math.sin(sp0.yaw), Math.cos(sp0.yaw)) <= 0) { b.jam = (b.jam || 0) + v; if (b.jam < 1.6) continue; } else b.jam = 0; }
    const before = Math.floor(b.s); b.s += v * 1.1 / (1 + (C.tmap[b.r.path[Math.min(b.r.path.length - 1, Math.floor(b.s % b.r.path.length))]] || 0) * 0.5);
    const sp = samplePath(b.pts, b.s);
    if (Math.floor(b.s) !== before) { const L = b.r.path.length, idx = Math.floor(b.s) % (b.pts.length - 1); const k = b.r.path[idx < L ? idx : 2 * L - 2 - idx]; if (k != null && b.r.stops.some(st => roadNear(tiles[st]) === k)) b.wait = 0.8; }
    const side = -0.3; const yaw = sp.yaw; const bx = sp.p.x + Math.cos(yaw) * side, bz = sp.p.z - Math.sin(yaw) * side; setModelMatrix(b.h, placeMatrix(bx, sp.p.y, bz, yaw - Math.PI / 2));   // 새 버스 모델은 +x 가 앞 (b.pos || (b.pos = new V3())).set(bx, sp.p.y, bz); b.len = 1.3;
  }
  for (const s of subTrains) { s.s += v * 0.9; const sp = samplePath(s.pts, s.s); s.m.position.set(sp.p.x, Math.max(0, landH(sp.p.x, sp.p.z)) + 0.2, sp.p.z); s.m.rotation.y = sp.yaw; s.m.visible = true; }
  updateTrams(v);
}
// ---- trams: wander along tram-tracked roads ----
function tramNeighbors(k) { return roadNeighbors(k, 'road').filter(n => tiles[n].deco & TRAM_BIT); }
function updateTrams(v) {
  const tt = tiles.filter(t => t.type === 'road' && (t.deco & TRAM_BIT));
  const want = tt.length >= 4 ? Math.min(5, Math.ceil(tt.length / 7)) : 0;
  while (trams.length > want) removeModel(trams.pop().h);
  if (trams.length < want) { const s = tt[(Math.random() * tt.length) | 0]; const nb = tramNeighbors(s.k); if (nb.length) trams.push({ from: s.k, to: nb[0], t: 0, h: addModel('veh_tram', placeMatrix(tileX(s.i), 0.1, tileZ(s.j), 0)) }); }
  for (let q = trams.length - 1; q >= 0; q--) {
    const c = trams[q]; if (!(tiles[c.from].deco & TRAM_BIT) || !(tiles[c.to].deco & TRAM_BIT) || tiles[c.to].type !== 'road') { removeModel(c.h); trams.splice(q, 1); continue; }
    c.t += v * 0.8;
    if (c.t >= 1) { const nb = tramNeighbors(c.to).filter(k => k !== c.from); const opts = nb.length ? nb : tramNeighbors(c.to); c.from = c.to; c.to = opts.length ? opts[(Math.random() * opts.length) | 0] : c.from; c.t = 0; }
    const a = tiles[c.from], b = tiles[c.to]; const x = tileX(a.i) + (tileX(b.i) - tileX(a.i)) * c.t, z = tileZ(a.j) + (tileZ(b.j) - tileZ(a.j)) * c.t;
    setModelMatrix(c.h, placeMatrix(x, Math.max(0, landH(x, z)) + 0.07, z, Math.atan2(b.i - a.i, b.j - a.j)));
  }
}
var TRAM_GLASS, TRAM_WOOD;
function tramKitBits(k, t, y0) {
  if (!TRAM_GLASS) { TRAM_GLASS = mat(0x7fb7d6, { r: 0.15, m: 0.3 }); TRAM_WOOD = mat(0xb2865a, { r: 0.7 }); } // rails embedded in road
  const m = nb(t, 'road').map((v, d) => v && (tileAt(t.i + DIRS[d][0], t.j + DIRS[d][1]).deco & TRAM_BIT));
  let dirs = [0, 1, 2, 3].filter(d => m[d]); if (!dirs.length) dirs = [1, 3];
  for (const d of dirs) { const [dx, dz] = DIRS[d]; const horiz = dx !== 0;
    for (const o of [-0.1, 0.1]) k.box(horiz ? 1.0 : 0.035, 0.012, horiz ? 0.035 : 1.0, MAT.rail, dx * 0.5 + (horiz ? 0 : o), y0, dz * 0.5 + (horiz ? o : 0));
    k.box(horiz ? 1.0 : 0.34, 0.006, horiz ? 0.34 : 1.0, MAT.concrete, dx * 0.5, y0 - 0.003, dz * 0.5); }
  // 정류장·가선 기둥은 JSON 기반 모델(tram_stop/tram_pole)로 game.js buildTramMod 에서 배치
}

// ---- side tab ----
function renderRouteTab() {
  const R = ensureRoutes(), RS = routeStats();
  const busCards = R.bus.filter(r => r !== routeDraft).map(r => `<div class="card"><h5><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#${r.color.toString(16).padStart(6, '0')}"></span> 🚌 ${r.name}</h5>
    <p>정류장 ${r.stops.length}곳 · 길이 ${r.path.length}칸 ${r.path.length ? '' : '<b style="color:#e5484d">· 도로가 끊겨 운행 중지!</b>'}</p>
    <div class="srow" style="align-items:center"><span>배차 (버스 대수)</span><span style="display:flex;gap:6px;align-items:center"><button class="btn ghost" style="padding:2px 9px" data-rf="${r.id}" data-d="-1">−</button><b>${r.freq}대</b><button class="btn ghost" style="padding:2px 9px" data-rf="${r.id}" data-d="1">+</button></span></div>
    <p style="font-size:12px;color:var(--sub);margin:4px 0">하루 운영비 💰${(r.path.length * r.freq * 0.08).toFixed(1)} · 버스가 많을수록 기다리는 시간이 줄어 이용객이 늘어요</p><button class="btn ghost" data-rdel="${r.id}">노선 없애기</button></div>`).join('');
  const subCards = R.sub.filter(l => l !== routeDraft).map(l => `<div class="card"><h5><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:#${l.color.toString(16).padStart(6, '0')}"></span> 🚇 ${l.name}</h5><p>역 ${l.stops.length}곳</p><button class="btn ghost" data-sdel="${l.id}">노선 없애기</button></div>`).join('');
  const M = C.modes;
  return `<div class="card"><h5>🚦 우리 도시 사람들은 무엇을 타고 다닐까?</h5><div class="kv"><b>🚗 자동차</b><span>${Math.round(M.car * 100)}%</span><b>🚌 버스·트램</b><span>${Math.round(M.bus * 100)}%</span><b>🚇 지하철</b><span>${Math.round(M.subway * 100)}%</span><b>🚆 기차</b><span>${Math.round(M.train * 100)}%</span><b>🚲🚶 자전거·걷기</b><span>${Math.round((M.bike + M.walk) * 100)}%</span></div>
    <p style="font-size:12.5px;color:var(--sub);margin:6px 0 0">정류장과 역은 <b>노선으로 이어야</b> 제대로 쓰여요. 노선이 없는 정류장은 효과가 40%, 노선 없는 지하철역은 25%뿐이에요.</p></div>
    <div class="mrow" style="justify-content:flex-start;flex-wrap:wrap"><button class="btn" data-rtool="bus">🚌 버스 노선 만들기</button><button class="btn" data-rtool="sub">🚇 지하철 노선 잇기</button><button class="btn ghost" data-rtool="tram">🚋 트램 선로 깔기</button></div>
    <h4 style="margin:12px 2px 4px">🚌 버스 노선 ${RS.busN}개</h4>${busCards || '<p style="color:var(--sub);margin:0 2px">아직 없어요. 정류장을 2곳 이상 지은 뒤 노선을 만들어요.</p>'}
    <h4 style="margin:12px 2px 4px">🚇 지하철 노선 ${RS.subN}개</h4>${subCards || '<p style="color:var(--sub);margin:0 2px">지하철역을 2곳 이상 지은 뒤 이어요.</p>'}
    <h4 style="margin:12px 2px 4px">🚋 트램 선로 ${RS.tram}칸</h4><p style="color:var(--sub);margin:0 2px;font-size:13px">도로 위에 선로를 깔면 트램이 다녀요. 4칸 이상 이어지면 운행하고, 선로 주변 2칸이 대중교통 범위가 돼요. (칸당 💰30, 운영비 0.15)</p>`;
}
document.addEventListener('click', e => {
  const rt = e.target.closest('[data-rtool]'); if (rt) { const m = rt.dataset.rtool; if (m === 'tram') setTool({ id: 'tram', kind: 'tram' }); else { routeDraft = null; setTool({ id: 'route_' + m, kind: 'route', mode: m }); updateRouteHint(); } return; }
  const rf = e.target.closest('[data-rf]'); if (rf) { const r = ensureRoutes().bus.find(x => x.id === +rf.dataset.rf); if (r) { r.freq = clamp(r.freq + (+rf.dataset.d), 1, 5); transitDirty = true; C = computeAll(); updateUI(); renderSide(); } return; }
  const rd = e.target.closest('[data-rdel]'); if (rd) { const R = ensureRoutes(); R.bus = R.bus.filter(x => x.id !== +rd.dataset.rdel); transitDirty = true; C = computeAll(); updateUI(); renderSide(); return; }
  const sd = e.target.closest('[data-sdel]'); if (sd) { const R = ensureRoutes(); R.sub = R.sub.filter(x => x.id !== +sd.dataset.sdel); transitDirty = true; C = computeAll(); updateUI(); renderSide(); return; }
});

// ---- 노선 만들기 중: 이을 수 있는 정류장·역이 반짝여요(빛 기둥 + 퍼지는 고리)
const routeGlow = { g: null, sig: '' };
function updateRouteGlow(time) {
  const on = typeof tool !== 'undefined' && tool && tool.kind === 'route';
  if (!on) { if (routeGlow.g) { scene.remove(routeGlow.g); routeGlow.g = null; routeGlow.sig = ''; } return; }
  const kind = tool.mode;
  const list = tiles.filter(t => kind === 'bus' ? isStop(t) : t.type === 'subway');
  const used = routeDraft ? routeDraft.stops : []; const last = used.length ? used[used.length - 1] : -1;
  const sig = kind + ':' + list.map(t => t.k).join(',') + '|' + used.join(',');
  if (sig !== routeGlow.sig) {
    if (routeGlow.g) scene.remove(routeGlow.g);
    const g = new THREE.Group(); g.renderOrder = 9;
    for (const t of list) {
      const st = t.k === last ? 'last' : used.includes(t.k) ? (t.k === used[0] && used.length >= 2 ? 'loop' : 'used') : 'free';
      const col = st === 'free' ? (kind === 'bus' ? 0xffd23f : 0x6fd3ff) : st === 'last' ? 0xffffff : st === 'loop' ? 0x7cff9a : 0x8a94a6;
      const big = FAC[t.type] && (FAC[t.type].size || 1) > 1 ? 1.9 : 1;
      const x = tileX(t.i) + (big > 1 ? 0.5 : 0), z = tileZ(t.j) + (big > 1 ? 0.5 : 0), y = Math.max(0, tileH(t.i, t.j));
      const ring = new THREE.Mesh(new THREE.RingGeometry(0.4 * big, 0.6 * big, 40), new THREE.MeshBasicMaterial({ color: col, transparent: true, depthTest: false, side: THREE.DoubleSide }));
      ring.rotation.x = -Math.PI / 2; ring.position.set(x, y + 0.08, z);
      const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.16 * big, 0.3 * big, 3.2, 16, 1, true), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
      beam.position.set(x, y + 1.6, z);
      const o = new THREE.Group(); o.add(ring, beam); o.userData = { st, ring, beam }; g.add(o);
    }
    scene.add(g); routeGlow.g = g; routeGlow.sig = sig;
  }
  for (const o of routeGlow.g.children) {
    const { st, ring, beam } = o.userData, free = st === 'free' || st === 'loop' || st === 'last';
    const p = (time * 1.6 + o.id * 0.13) % 1;
    const s = free ? 1 + p * 0.9 : 1; ring.scale.set(s, s, 1); ring.material.opacity = free ? 1 - p : 0.4;
    beam.material.opacity = free ? 0.4 + 0.4 * (0.5 + 0.5 * Math.sin(time * 6)) : 0.1; beam.visible = st !== 'used';
  }
}

// ---- 도로와 안 닿은 공공시설 위에 '🚧 도로 필요' 표지
const NR = { C: null, signs: new Map(), told: new Set(), tex: null };
function noRoadTex() {
  if (NR.tex) return NR.tex;
  const c = document.createElement('canvas'); c.width = 256; c.height = 96; const g = c.getContext('2d');
  g.fillStyle = 'rgba(255,196,0,.95)'; g.beginPath(); g.roundRect(4, 8, 248, 80, 26); g.fill(); g.lineWidth = 6; g.strokeStyle = '#1b1b1b'; g.stroke();
  g.fillStyle = '#1b1b1b'; g.font = 'bold 40px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('🚧 도로 필요', 128, 50);
  NR.tex = new THREE.CanvasTexture(c); NR.tex.colorSpace = THREE.SRGBColorSpace; return NR.tex;
}
function updateNoRoadSigns(time) {
  if (!C) return;
  if (NR.C !== C) {
    NR.C = C; const now = new Set(C.noRoad || []);
    for (const [k, s] of NR.signs) if (!now.has(k) || !tiles[k] || !FAC[tiles[k].type]) { scene.remove(s); NR.signs.delete(k); }
    for (const k of now) if (!NR.signs.has(k)) {
      const t = tiles[k], fz = FAC[t.type].size || 1;
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: noRoadTex(), depthTest: false, transparent: true })); s.renderOrder = 12; s.scale.set(2.6, 0.98, 1);
      s.position.set(tileX(t.i) + (fz - 1), Math.max(0, tileH(t.i, t.j)) + 3.2 + fz * 0.6, tileZ(t.j) + (fz - 1)); scene.add(s); NR.signs.set(k, s);
      if (!NR.told.has(k)) { NR.told.add(k); toast(`🚧 ${FAC[t.type].name}${(c => (c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28) ? '이' : '가')(FAC[t.type].name.charCodeAt(FAC[t.type].name.length - 1))} 도로와 닿지 않아 아직 일하지 못해요. 바로 옆까지 도로를 이어 주세요.`, 'warn'); }
    }
    for (const k of [...NR.told]) if (!now.has(k)) NR.told.delete(k);
  }
  for (const s of NR.signs.values()) s.material.opacity = 0.75 + 0.25 * Math.sin(time * 4);
}

// ---- 건널목 차단기(빨강·흰 줄무늬 막대 + 경고등): 기차가 오면 내려가고 지나가면 올라가요
const XG = new Map(); let _xgMat = null;
function xingGate(t) {
  if (!_xgMat) _xgMat = { post: new THREE.MeshStandardMaterial({ color: 0x2b2f36 }), red: new THREE.MeshStandardMaterial({ color: 0xd8282c }), white: new THREE.MeshStandardMaterial({ color: 0xf4f4f4 }),
    lamp: new THREE.MeshStandardMaterial({ color: 0x551111, emissive: 0xff2020, emissiveIntensity: 0 }) };
  const g = new THREE.Group(); const horiz = t.xingHoriz !== false; const arms = [], lamps = [];
  for (const sd of [-1, 1]) {
    const p = new THREE.Group(); const ox = horiz ? sd * 0.8 : sd * 0.62, oz = horiz ? sd * 0.62 : sd * 0.8;
    p.position.set(ox, 0, oz);
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.04, 0.55, 8), _xgMat.post); post.position.y = 0.28; p.add(post);
    const sign = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.06, 0.3), _xgMat.white); sign.position.y = 0.55; sign.rotation.x = 0.7; if (horiz) sign.rotation.y = Math.PI / 2; p.add(sign);
    for (const q of [-0.07, 0.07]) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), _xgMat.lamp.clone()); l.position.set(horiz ? 0 : q, 0.44, horiz ? q : 0); p.add(l); lamps.push(l); }
    const pivot = new THREE.Group(); pivot.position.y = 0.32; p.add(pivot);
    const arm = new THREE.Group(); for (let s = 0; s < 6; s++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.12, 0.03), s % 2 ? _xgMat.white : _xgMat.red); b.position.y = 0.06 + s * 0.12; arm.add(b); }
    pivot.add(arm); arms.push({ pivot, dir: sd, horiz });
    g.add(p);
  }
  g.position.set(tileX(t.i), Math.max(0, tileH(t.i, t.j)), tileZ(t.j)); g.userData = { arms, lamps, a: 0 }; scene.add(g); return g;
}
function updateXings(time, dt) {
  for (const [k, g] of XG) if (!tiles[k] || !tiles[k].xing) { scene.remove(g); XG.delete(k); }
  for (const t of tiles) if (t.xing && !XG.has(t.k) && t.xingHoriz !== undefined) XG.set(t.k, xingGate(t));
  for (const [k, g] of XG) {
    const busy = xingBusy(k), U = g.userData; U.a += ((busy ? 1 : 0) - U.a) * Math.min(1, dt * 2.5);
    for (const a of U.arms) { const ang = U.a * Math.PI / 2 * a.dir; if (a.horiz) a.pivot.rotation.z = ang; else a.pivot.rotation.x = -ang; }
    U.lamps.forEach((l, i) => l.material.emissiveIntensity = busy ? ((Math.floor(time * 3) + i) % 2 ? 2 : 0) : 0);
  }
}
