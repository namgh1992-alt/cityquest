
// =====================================================================================
//  배 운항: 화물 항구·여객선 터미널을 지으면 배가 물길을 따라 맵 밖과 항구 사이를 오가요.
//  물길 위 도로 다리는 도개교가 되어 배가 오면 들어 올려지고, 차들은 다리 앞에서 기다려요.
// =====================================================================================
const isWaterT = t => !!t && (t.type === 'water' || !!t.bridge);
const isDrawB = t => !!t && t.bridge && (t.type === 'road' || t.type === 'rail');   // 물길 위 도로·철도 다리 = 도개교
const SHIP = { C: null, ports: [], list: [], net: null };
function portDock(t) {
  const fp = footprint(t.i, t.j, 2).filter(Boolean), wet = fp.filter(x => x.bridge), keys = new Set(fp.map(x => x.k));
  for (const w of wet) for (const [dx, dz] of DIRS) { const n = tileAt(w.i + dx, w.j + dz); if (n && n.type === 'water' && !keys.has(n.k)) return n.k; }
  return wet.length ? wet[0].k : null;
}
function waterBFS(src) {   // 출발점에서 모든 물 칸까지 이전 칸 기록
  const prev = new Int32Array(N * N).fill(-2); prev[src] = -1; const q = [src]; let h = 0;
  while (h < q.length) { const k = q[h++], t = tiles[k];
    for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && prev[n.k] === -2 && isWaterT(n)) { prev[n.k] = k; q.push(n.k); } } }
  return { prev, order: q };
}
function pathTo(B, dst) { const out = []; let k = dst; if (B.prev[k] === -2) return null; while (k >= 0) { out.push(k); k = B.prev[k]; } return out.reverse(); }
const onEdge = t => t.i === 0 || t.j === 0 || t.i === N - 1 || t.j === N - 1;
function refreshShipNet() {
  if (SHIP.C === C) return; SHIP.C = C;
  const ports = tiles.filter(t => (t.type === 'port_cargo' || t.type === 'port_ferry') && FAC[t.type]).map(t => ({ t, k: t.k, kind: t.type, dock: portDock(t) })).filter(p => p.dock != null);
  for (const p of ports) {
    const B = waterBFS(p.dock); p.B = B;
    p.edges = B.order.filter(k => onEdge(tiles[k])); p.far = B.order[B.order.length - 1];
    p.links = ports.filter(o => o !== p && B.prev[o.dock] !== -2);
  }
  // 없어진 항구의 배는 정리
  for (const s of SHIP.list) if (!ports.some(p => p.k === s.home.k)) s.dead = true;
  SHIP.list = SHIP.list.filter(s => { if (s.dead) { removeModel(s.h); return false; } return true; });
  for (const p of ports) {
    const old = SHIP.list.filter(s => s.home.k === p.k); old.forEach(s => { s.home = p; if (s.port.k === p.k) s.port = p; });
    SHIP.list.forEach(s => { const q = ports.find(o => o.k === s.port.k); s.port = q || s.home; if (s.dest && s.dest.port) s.dest.port = ports.find(o => o.k === s.dest.port.k) || s.home; });
    const want = 1;   // 항구 1곳당 배 1척
    for (let q = old.length; q < want; q++) SHIP.list.push(newShip(p, q));
  }
  SHIP.ports = ports;
}
function newShip(p, q) {
  // 여객선 터미널 = 항구에 만들어 둔 3D 유람선(ship_cruise), 화물 항구 = 화물선/유조선
  const model = p.kind === 'port_ferry' ? (MODEL.ship_cruise ? 'ship_cruise' : 'ship_ferry_mv') : (MODEL.ship_cargo_port ? 'ship_cargo_port' : 'ship_cargo_mv');   // 항구에 정박해 있던 바로 그 배
  const s = { port: p, home: p, model, h: addModel(model, placeMatrix(0, -50, 0)), pos: new V3(), yaw: 0, path: null, seg: 0, u: 0, state: 'dock', wait: 2 + Math.random() * 2, sp: model === 'ship_cruise' ? 0.85 : 0.75, sc: /_mv$/.test(model) ? 0.8 : 1.0, v: 0 };
  const b = berthOf(p); s.pos.set(b.x, 0, b.z); if (b.yaw != null) s.yaw = b.yaw;
  return s;
}
function berthOf(p) { const d = tiles[p.dock]; return p.t.berth || { x: tileX(d.i), z: tileZ(d.j), yaw: null }; }
// 정박 자리가 차 있거나(정박 중) 다른 배가 그 항구로 들어오는 중이면 '사용 중'
function berthBusy(p, self) {
  return SHIP.list.some(o => o !== self && !o.dead && ((o.state === 'dock' && o.port.k === p.k) ||
    (o.state === 'sail' && o.dest && (((o.dest.kind === 'dock' || o.dest.kind === 'turn') && o.port.k === p.k) || (o.dest.kind === 'port' && o.dest.port.k === p.k)))));
}
// 칸 목록 → 오른쪽 차로로 비켜 가는 점 목록(바깥 끝은 맵 밖으로 4칸 더)
function shipPoints(keys, outStart, outEnd) {
  const P = keys.map(k => new V3(tileX(tiles[k].i), 0, tileZ(tiles[k].j)));
  const ext = (a, b) => { const d = a.clone().sub(b).normalize(); return [1, 2, 3, 4].map(m => a.clone().addScaledVector(d, m * 2)); };
  if (outStart && P.length > 1) P.unshift(...ext(P[0], P[1]).reverse());
  if (outEnd && P.length > 1) P.push(...ext(P[P.length - 1], P[P.length - 2]));
  const Q = P.map((p, i) => { const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)]; const d = b.clone().sub(a); const L = d.length() || 1; return p.clone().add(new V3(-d.z / L * 0.32, 0, d.x / L * 0.32)); });
  return { P: Q, keys: (outStart ? [-1, -1, -1, -1] : []).concat(keys, outEnd ? [-1, -1, -1, -1] : []) };
}
function planTrip(s) {
  const p = s.port; let route = null;
  if (s.state === 'out') {   // 맵 밖 → 항구
    if (!p.edges.length) { s.state = 'dock'; s.wait = 3; return; }
    if (berthBusy(p, s)) { s.wait = 3 + Math.random() * 3; return; }   // 정박한 배가 있으면 바다에서 기다려요
    const e = p.edges[(Math.random() * p.edges.length) | 0]; route = shipPoints(pathTo(p.B, e).reverse(), true, false); s.dest = { kind: 'dock', k: p.dock };
  } else {                   // 항구 → (여객선은 이어진 다른 항구로 자주) / 맵 밖 / 가장 먼 물
    const free = p.links.filter(o => !berthBusy(o, s));
    const toPort = free.length && (!/cargo|tanker/.test(s.model) ? Math.random() < 0.6 : Math.random() < 0.2);
    if (toPort) { const o = free[(Math.random() * free.length) | 0]; route = shipPoints(pathTo(p.B, o.dock), false, false); s.dest = { kind: 'port', port: o }; }
    else if (p.edges.length) { const e = p.edges[(Math.random() * p.edges.length) | 0]; route = shipPoints(pathTo(p.B, e), false, true); s.dest = { kind: 'out' }; }
    else { route = shipPoints(pathTo(p.B, p.far), false, false); s.dest = { kind: 'turn' }; }
  }
  if (!route || route.P.length < 2) { s.state = 'dock'; s.wait = 4; return; }
  s.path = route.P; s.pkeys = route.keys; s.seg = 0; s.u = 0; s.state = 'sail'; s.v = 0;
}
// ---- 도개교
const DB = new Map();   // k -> { g, leaves, open, want }
function buildDrawbridges() {
  for (const [k, b] of DB) { scene.remove(b.g); DB.delete(k); }
  for (const t of tiles) if (isDrawB(t)) {
    const rail = t.type === 'rail', m = nb(t, rail ? 'rail' : DRIVE), alongX = m[1] || m[3] || !(m[0] || m[2]);
    const g = new THREE.Group(); g.position.set(tileX(t.i), 0, tileZ(t.j)); const leaves = [];
    for (const sd of [-1, 1]) {
      const pv = new THREE.Group(); if (alongX) pv.position.x = sd; else pv.position.z = sd;
      const deck = (rail ? railKit(t, true) : roadKit(t, true)).build(false);
      if (alongX) { deck.scale.x = 0.5; deck.position.x = -sd * 0.5; } else { deck.scale.z = 0.5; deck.position.z = -sd * 0.5; }
      pv.add(deck); g.add(pv); leaves.push({ pv, sd, alongX });
      // 다리 끝 신호등(빨강)
      const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshStandardMaterial({ color: 0x551111, emissive: 0xff2020, emissiveIntensity: 0 }));
      lamp.position.set(alongX ? sd * 1.05 : 0.85, 0.75, alongX ? 0.85 : sd * 1.05); g.add(lamp); leaves[leaves.length - 1].lamp = lamp;
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.55, 6), new THREE.MeshStandardMaterial({ color: 0x2b2f36 })); post.position.set(lamp.position.x, 0.45, lamp.position.z); g.add(post);
    }
    scene.add(g); DB.set(t.k, { g, leaves, open: 0, want: false });
  }
  // 이어진 다리 칸들은 한 덩어리(span)로 함께 열고 닫아요
  const seen = new Set();
  for (const k of DB.keys()) { if (seen.has(k)) continue; const span = []; const q = [k]; seen.add(k);
    while (q.length) { const a = q.pop(); span.push(a); const t = tiles[a]; for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && DB.has(n.k) && !seen.has(n.k)) { seen.add(n.k); q.push(n.k); } } }
    const S = { keys: span, want: false, open: 0 }; for (const a of span) DB.get(a).span = S; }
}
function drawBusy(k, fromK) { const b = DB.get(k); if (!b) return false; if (fromK != null && b.span.keys.includes(fromK)) return false; return b.span.want || b.span.open > 0.02; }
function drawOpen(k) { const b = DB.get(k); return !!b && b.span.open > 0.005; }
function carOnTile(k) { const t = tiles[k], x = tileX(t.i), z = tileZ(t.j); return cars.some(c => Math.abs(c.pos.x - x) < 1.05 && Math.abs(c.pos.z - z) < 1.05) || trainOnSpan(k); }
// 기차가 다리 위에 있거나(객차 포함) 이미 다리로 들어오는 중이면 열지 않아요
function trainOnSpan(k) { return trains.some(tr => tr.pts && (trainTiles(tr, 0).has(k) || (tr.to === k && tr.t >= 0.4))); }
function updateShips(dt, time) {
  if (!C || !tiles.length) return;
  refreshShipNet();
  for (const b of DB.values()) { b.want = false; b.span.want = false; }
  for (const s of SHIP.list) {
    if (s.state === 'dock' || s.state === 'out') {
      s.wait -= dt; if (s.state === 'out') setModelMatrix(s.h, placeMatrix(0, -50, 0));
      if (s.wait <= 0) planTrip(s);
      if (s.state === 'dock') {   // 정박 자리로 천천히 붙어요
        const b = berthOf(s.port), k = 1 - Math.exp(-1.2 * dt); s.pos.x += (b.x - s.pos.x) * k; s.pos.z += (b.z - s.pos.z) * k;
        if (b.yaw != null) { const d = Math.atan2(Math.sin(b.yaw - s.yaw), Math.cos(b.yaw - s.yaw)); s.yaw += d * k; }
        const bob = Math.sin(time * 0.8 + s.home.k) * 0.01; setModelMatrix(s.h, placeMatrix(s.pos.x, bob, s.pos.z, s.yaw, 1, s.sc)); }
      continue;
    }
    // 항해: 앞 2칸 안에 도개교가 있으면 열어 달라고 하고, 다 열릴 때까지 기다려요
    let block = false;
    for (let a = s.seg; a <= Math.min(s.pkeys.length - 1, s.seg + 2); a++) { const k = s.pkeys[a]; if (k >= 0 && isDrawB(tiles[k])) { const b = DB.get(k); if (b) { b.span.want = true; if (a === s.seg + 1 && b.span.open < 0.95 && s.u > 0.3) block = true; } } }
    const wantV = block ? 0 : 1; s.v += (wantV - s.v) * Math.min(1, dt * (wantV ? 0.8 : 3));
    s.u += dt * s.sp * s.v / Math.max(0.2, s.path[s.seg].distanceTo(s.path[s.seg + 1]));
    while (s.u >= 1 && s.seg < s.path.length - 2) { s.u -= 1; s.seg++; }
    const a = s.path[s.seg], b = s.path[s.seg + 1], p = a.clone().lerp(b, Math.min(1, s.u));
    s.pos.lerp(p, 1 - Math.exp(-6 * dt)); let d = Math.atan2(-(b.z - a.z), b.x - a.x) - s.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); s.yaw += d * (1 - Math.exp(-2.5 * dt));
    setModelMatrix(s.h, placeMatrix(s.pos.x, 0, s.pos.z, s.yaw, 1, s.sc));
    if (s.seg >= s.path.length - 2 && s.u >= 1) {   // 도착
      const D = s.dest;
      if (D.kind === 'out') { s.state = 'out'; s.port = s.home; s.wait = 5 + Math.random() * 8; }
      else if (D.kind === 'turn') { const r = shipPoints(pathTo(s.port.B, s.port.far).reverse(), false, false); s.path = r.P; s.pkeys = r.keys; s.seg = 0; s.u = 0; s.dest = { kind: 'dock' }; }
      else { if (D.kind === 'port') s.port = D.port; s.state = 'dock'; s.wait = 6 + Math.random() * 5; }
    }
  }
  // 도개교 열고 닫기(다리 위에 차가 있으면 다 지나갈 때까지 기다렸다 열어요)
  const spans = new Set([...DB.values()].map(b => b.span));
  for (const S of spans) { const target = S.want && (S.open > 0.02 || !S.keys.some(carOnTile)) ? 1 : 0; S.open += Math.sign(target - S.open) * Math.min(Math.abs(target - S.open), dt * 0.45); }
  for (const [k, B] of DB) {
    const S = B.span, th = S.open * 1.15;
    for (const L of B.leaves) { if (L.alongX) L.pv.rotation.z = -L.sd * th; else L.pv.rotation.x = L.sd * th; L.lamp.material.emissiveIntensity = (S.want || S.open > 0.02) ? ((Math.floor(time * 3) + (L.sd > 0 ? 1 : 0)) % 2 ? 2 : 0.2) : 0; }
  }
}
