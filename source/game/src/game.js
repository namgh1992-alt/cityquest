// ===================== 게임 상태 · 시뮬레이션 =====================
const tiles = [];
const isZone = t => t === 'res' || t === 'com' || t === 'ind';
const DRIVE = ['road', 'hwy'];
const isDrive = t => t === 'road' || t === 'hwy';
function tileLocked(i, j) { const d = districtOf(i, j); return !(S && S.unlocked ? S.unlocked.includes(d) : d === 'core'); }
const CAP = { res: [0, 10, 24, 52, 110, 230], com: [0, 6, 14, 30, 64, 130], ind: [0, 8, 16, 30, 52, 70] };
const IND_POL = [0, 9, 13, 19, 26, 5];
const LV_NEED = [0, 0, 30, 42, 54, 66];
const COVS = ['park', 'cctv', 'school', 'library', 'hospital', 'police', 'fire', 'bus', 'parking', 'senior', 'play', 'gym', 'admin'];
const LOCKED = t => !(t.type === 'grass' || t.type === 'water' || (FAC[t.type] && FAC[t.type].slope));

let S = null, C = null;
function freshState(name, opt) {
  return { v: 2, name, opt: { ...opt }, day: 1, money: 3000, civic: 60, tax: 1, taxes: { ...TAX_DEF }, loan: 0, loanRate: 0, ledger: {}, debtDays: 0, bonus: { traffic: 0, env: 0, safety: 0, welfare: 0, garbage: 0, pollution: 0, demand: 0 },
    unlocked: ['core'], budget: { edu: 100, safety: 100, welfare: 100, transit: 100, env: 100 }, policies: {}, riverMode: null, journal: [], disasters: true, nextAdvice: 15, nextDisaster: 25, damage: 0, moods: [], problems: [], nextPid: 1, cooldown: {}, solved: 0, report: [], projects: {}, projectsDone: 0, quest: 0, nextQuiz: 28, nextProblem: 14, quizAsked: [],
    planted: 0, lastIncome: 0, history: [] };
}

// ---------------------------------------------------------------- tiles & visuals
function initTiles(saved) {
  tiles.forEach(t => clearVisual(t)); tiles.length = 0;
  const r = rng(2024 + (S && S.opt ? JSON.stringify(S.opt).length : 0));
  const dens = { low: 0.45, mid: 0.8, high: 1.15 }[MAPOPT.forest];
  const centers = [[11, 11], [28, 10], [10, 28], [29, 29], [16, 29], [20, 11], [10, 17], [3, 3], [36, 4], [4, 36], [36, 36], [20, 3], [3, 26], [37, 22], [22, 37]];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = idxOf(i, j);
    const t = { i, j, k, ref: null, type: 'grass', lvl: 0, age: 0, deco: 0, seed: (k * 2654435761) >>> 0, h: null, icon: null, extra: null, decoH: [] };
    if (WATER.has(k)) t.type = 'water';
    else {
      for (const [ci, cj] of centers) { const d = Math.hypot(i - ci, j - cj); if (d < 3.2 * dens && r() < (0.85 - d * 0.22) * dens) t.type = pick(r, ['tree', 'tree', 'tree3', 'tree2']); }
      if (!tileFlat(i, j) && r() < 0.35 * dens) t.type = pick(r, ['tree', 'tree3']);
      if (j === HWY_ROW && i <= 9) { t.type = 'hwy'; for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) HC[cI(i + a, j + b)] = 0; }
    }
    tiles.push(t);
  }
  if (saved) saved.forEach((s, k) => { const t = tiles[k]; t.type = s[0]; t.lvl = s[1]; t.age = s[2]; t.deco = s[3] || 0; if (s[5]) { t.var = s[5]; t.varLv = t.lvl; } if (s[6] != null && s[0] === 'part') t.ref = s[6]; });
  WATER.clear(); tiles.forEach(t => { if (t.type === 'water') WATER.add(t.k); });
  tiles.forEach(t => { t.bridge = false; });
  if (saved) saved.forEach((s, k) => { if (s[4]) { tiles[k].bridge = true; WATER.add(k); } });
  updateGround(); updateGridLines();
  tiles.forEach(t => rebuildTile(t.k, false));
  flatDirty = true;
}
function clearVisual(t) {
  removeModel(t.h); t.h = null;
  if (t.icon) { scene.remove(t.icon); t.icon = null; }
  if (t.extra) { scene.remove(t.extra); t.extra = null; }
  t.decoH.forEach(removeModel); t.decoH = [];
}
const ICON_MAT = {};
function iconSprite(key) {
  if (!ICON_MAT[key]) ICON_MAT[key] = new THREE.SpriteMaterial({ map: emojiTex(FAC[key].icon, 'rgba(255,255,255,0.92)'), depthWrite: false });
  const s = new THREE.Sprite(ICON_MAT[key]); s.scale.set(0.95, 0.95, 1); return s;
}
function tileAt(i, j) { return (i < 0 || j < 0 || i >= N || j >= N) ? null : tiles[idxOf(i, j)]; }
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
function nb(t, type) { const ty = Array.isArray(type) ? type : [type]; return DIRS.map(([dx, dz]) => { const n = tileAt(t.i + dx, t.j + dz); return !!(n && (ty.includes(n.type) || (n.xing && ty.includes('rail')))) || (ty.includes('hwy') && t.j === HWY_ROW && t.i === 0 && dx === -1); }); }
// ---- 건물 양식: 주변 환경에 어울리는 양식이 더 잘 들어선다
function styleScore(t, tag) {
  const k = t.k; if (!C) return 0;
  switch (tag) {
    case 'low': return (C.cov.park[k] > 0 ? 0.8 : 0) + (nearType(t, ['water'], 2) ? 0.8 : 0) + (C.lv[k] > 55 ? 0.6 : 0) - (C.cov.bus[k] > 0 ? 0.4 : 0) - (C.noise[k] > 15 ? 0.6 : 0);
    case 'green': return (nearType(t, ['tree', 'tree2', 'tree3', 'park', 'garden', 'flower', 'forestrest'], 2) ? 1 : 0) + (C.cov.park[k] > 0 ? 0.5 : 0);
    case 'art': return (C.cov.library[k] > 0 ? 1 : 0) + (nearType(t, ['museum', 'arts', 'lm_hanok', 'lm_tower'], 4) ? 1.2 : 0);
    case 'tower': return (C.cov.bus[k] > 0 ? 0.8 : 0) + (nearType(t, ['station', 'subway', 'busterm'], 4) ? 0.8 : 0) + (C.cbd >= 0 && Math.hypot(tiles[C.cbd].i - t.i, tiles[C.cbd].j - t.j) < 5 ? 0.8 : 0);
    case 'shop': return Math.min(1.5, (C.tmap[k] || 0) * 1.2) + (C.pop > 300 ? 0.3 : 0);
    case 'car': return (nearType(t, ['hwy'], 3) ? 0.5 : 0) + (C.cov.bus[k] > 0 ? -0.5 : 0) + Math.min(0.4, (C.tmap[k] || 0) * 0.4) - 0.2;
    case 'old': return nearType(t, ['lm_hanok', 'lm_gate', 'museum'], 4) ? 1.5 : 0.2;
    case 'tour': return (C.tourism > 20 ? 0.6 : 0) + (nearType(t, ['lm_tower', 'lm_hanok', 'lm_gate', 'stadium', 'museum'], 5) ? 1 : 0);
    case 'logi': return C.nearHwy[k] ? 1.5 : (nearType(t, ['station'], 4) ? 0.6 : 0);
    case 'heavy': return (nearType(t, ['res'], 3) ? -0.8 : 0.6) + (C.lv[k] < 40 ? 0.4 : 0);
    case 'water': return nearType(t, ['water'], 2) ? 1.2 : -0.5;
    case 'farm': return nearType(t, ['farm_rice', 'farm_field', 'orchard', 'ranch', 'fishery'], 4) ? 1.3 : 0;
    case 'clean': return (C.fac.univ ? 0.6 : 0) + (C.cov.park[k] > 0 ? 0.4 : 0) + (C.pol[k] < 12 ? 0.4 : 0);
  }
  return 0;
}
function pickVariant(t) {
  const L = STYLES[t.type + t.lvl]; if (!L) return 'a';
  const keys = Object.keys(L);
  if (!C) return keys[t.seed % keys.length];
  const w = keys.map(v => Math.exp(1.4 * (L[v][1].reduce((a, tag) => a + styleScore(t, tag), 0) / Math.max(1, L[v][1].length) * (L[v][1].length ? 1 : 0) + (L[v][1].length ? 0 : 0.35))));
  let r = Math.random() * w.reduce((a, b) => a + b, 0);
  for (let q = 0; q < keys.length; q++) { r -= w[q]; if (r <= 0) return keys[q]; }
  return keys[0];
}
const styleName = t => { const L = STYLES[t.type + t.lvl]; return L && t.var && L[t.var] ? L[t.var][0] : ''; };
// ---- 여러 칸을 차지하는 시설
const fsize = ty => (FAC[ty] && FAC[ty].size) || 1;
function footprint(i, j, n) { const i0 = i - Math.floor((n - 1) / 2), j0 = j - Math.floor((n - 1) / 2), out = []; for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) out.push(tileAt(i0 + a, j0 + b)); return out; }
const anchorOf = t => (t && t.type === 'part' && tiles[t.ref]) ? tiles[t.ref] : t;
function footGrad(t, n) {
  const c00 = cornerH(t.i, t.j), c10 = cornerH(t.i + n, t.j), c01 = cornerH(t.i, t.j + n), c11 = cornerH(t.i + n, t.j + n);
  return { gx: ((c10 + c11) - (c00 + c01)) / (2 * n * T), gz: ((c01 + c11) - (c00 + c10)) / (2 * n * T), yc: (c00 + c10 + c01 + c11) / 4 };
}
function planarize(t, n) { // 비탈 시설: 발자국 안을 고른 경사면으로 다듬는다
  const { gx, gz, yc } = footGrad(t, n);
  for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) HC[cI(t.i + a, t.j + b)] = Math.max(0, yc + gx * (a - n / 2) * T + gz * (b - n / 2) * T);
}
function modelFor(t) {
  if (REDEV.has(t.k)) return 'construct';
  if (isZone(t.type) && t.lvl > 0) {
    if (!t.var || t.varLv !== t.lvl || !MODEL[`${t.type}${t.lvl}${t.var}`]) { t.var = pickVariant(t); t.varLv = t.lvl; }
    return `${t.type}${t.lvl}${t.var}`;
  }
  if (FAC[t.type]) return t.type;
  return null;
}
function faceDir(t) {
  const opts = [[0, 1, 0], [1, 0, Math.PI / 2], [0, -1, Math.PI], [-1, 0, -Math.PI / 2]];
  for (const [dx, dz, o] of opts) { const n = tileAt(t.i + dx, t.j + dz); if (n && n.type === 'road') return o; }
  return [0, Math.PI / 2, Math.PI, -Math.PI / 2][t.seed % 4];
}
function stationDir(t) { // station platform model faces +x ; rotate toward rail
  const opts = [[1, 0, 0], [0, 1, -Math.PI / 2], [-1, 0, Math.PI], [0, -1, Math.PI / 2]];
  for (const [dx, dz, o] of opts) { const n = tileAt(t.i + dx, t.j + dz); if (n && n.type === 'rail') return o; }
  return null;
}
// ---- 움직이는 랜드마크: 대관람차(회전·수평 유지 곤돌라), 풍차 날개, 음악분수(물줄기·조명) ----
var FJET_MAT = null, DAYL = 1; const dayLight = () => DAYL; const _up = new THREE.Vector3(0, 1, 0);
function partMeshes(nm) { const M = MODEL[nm]; const g = new THREE.Group(); if (!M) return g; for (const p of M.parts) { const m = new THREE.Mesh(p.geo, GMAT[p.mat]); m.castShadow = true; g.add(m); } return g; }
function attachLmAnim(t, mtx) {
  if (typeof LM_ANIM === 'undefined' || !['lm_wheel', 'lm_windmill', 'lm_fountain', 'le_theme'].includes(t.type)) return;
  if (t.extra) { scene.remove(t.extra); t.extra = null; }
  const root = new THREE.Group(); root.matrixAutoUpdate = false; root.matrix.copy(mtx); root.userData.kind = t.type;
  if (t.type === 'lm_wheel') {
    const W = LM_ANIM.wheel, wheel = partMeshes('lm_wheel_rot'); wheel.position.set(...W.hub); root.add(wheel);
    const gons = []; for (let i = 0; i < W.n; i++) { const g = partMeshes('lm_wheel_gon'); root.add(g); gons.push(g); }
    root.userData = { kind: 'wheel', wheel, gons, W, a: Math.random() * 6 };
  } else if (t.type === 'le_theme' && LM_ANIM.theme) {
    const T = LM_ANIM.theme, w = partMeshes('le_theme_wheel'); w.position.set(...T.wheel); root.add(w);
    const cs = T.car.map(p => { const c = partMeshes('le_theme_carousel'); c.position.set(...p); root.add(c); return c; });
    root.userData = { kind: 'theme', w, cs };
  } else if (t.type === 'lm_windmill') {
    const r = partMeshes('lm_windmill_rot'); r.position.set(...LM_ANIM.windmill.hub); root.add(r); root.userData = { kind: 'windmill', rotor: r };
  } else {
    if (!FJET_MAT) FJET_MAT = new THREE.MeshStandardMaterial({ color: 0xbff2ff, emissive: 0x3fb7ff, emissiveIntensity: 0.6, transparent: true, opacity: 0.85, roughness: 0.1, depthWrite: false });
    const M = MODEL.lm_fjet, jets = [];
    LM_ANIM.jets.forEach((j, i) => { const g = new THREE.Group(); for (const p of M.parts) g.add(new THREE.Mesh(p.geo, FJET_MAT));
      const b = new THREE.Vector3(j[0], j[1], j[2]), d = new THREE.Vector3(j[3] - j[0], j[4] - j[1], j[5] - j[2]); const L = d.length(); d.normalize();
      g.position.copy(b); g.quaternion.setFromUnitVectors(_up, d); g.userData = { L, r: j[6], ph: i === 0 ? 0 : (i % 8) * 0.8 + (i > 16 ? 1.6 : 0), ring: i === 0 ? 0 : i <= 8 ? 1 : 2 }; root.add(g); jets.push(g); });
    root.userData = { kind: 'fountain', jets };
  }
  scene.add(root); t.extra = root;
}
var SHIPS = []; const _sm = new THREE.Matrix4(), _sb = new THREE.Matrix4();
function animShips(time) {   // 정박한 크루즈선이 물결 따라 살짝 흔들려요
  SHIPS = SHIPS.filter(s => s.t.decoH.includes(s.h));
  for (const s of SHIPS) { _sb.makeRotationX(Math.sin(time * 0.6 + s.ph) * 0.006); _sb.setPosition(0, Math.sin(time * 0.8 + s.ph) * 0.006, 0); _sm.copy(s.m).multiply(_sb); setModelMatrix(s.h, _sm); }
}
function animLandmarks(dt, time) {
  animShips(time);
  let hasF = false;
  for (const t of tiles) { const e = t.extra; if (!e || !e.userData.kind) continue; const u = e.userData;
    if (u.kind === 'wheel') { u.a += dt * 0.12; u.wheel.rotation.z = u.a; const n = u.gons.length;
      u.gons.forEach((g, i) => { const th = u.a + i / n * Math.PI * 2; g.position.set(u.W.hub[0] + Math.cos(th) * u.W.R, u.W.hub[1] + Math.sin(th) * u.W.R, u.W.hub[2]); }); }
    else if (u.kind === 'windmill') u.rotor.rotation.z -= dt * 0.9;
    else if (u.kind === 'theme') { u.w.rotation.z += dt * 0.25; u.cs.forEach((c, i) => c.rotation.y += dt * (i ? -0.8 : 0.8)); }
    else if (u.kind === 'fountain') { hasF = true; const beat = Math.floor(time / 4) % 3;
      u.jets.forEach(g => { const d = g.userData; let k;
        if (d.ring === 0) k = 0.55 + 0.45 * Math.abs(Math.sin(time * 1.3));
        else if (beat === 0) k = 0.3 + 0.7 * (0.5 + 0.5 * Math.sin(time * 3 + d.ph));            // 물결
        else if (beat === 1) k = (d.ring === 1 ? 0.25 : 0.4) + 0.6 * (0.5 + 0.5 * Math.sin(time * 4 + (d.ring === 1 ? 0 : Math.PI)));   // 안팎 교대
        else k = 0.2 + 0.8 * Math.pow(0.5 + 0.5 * Math.sin(time * 2.2), 2);                     // 모두 함께 솟기
        g.scale.set(d.r * 1.8, d.L * k, d.r * 1.8); }); } }
  if (hasF && FJET_MAT) { const h = (time * 0.07) % 1; FJET_MAT.emissive.setHSL(h, 0.85, 0.5); FJET_MAT.emissiveIntensity = 0.35 + (dayLight() < 0.5 ? 0.9 : 0.25);
    if (GMAT.Fountain_LED) { GMAT.Fountain_LED.emissive.setHSL((h + 0.5) % 1, 0.8, 0.45); GMAT.Fountain_LED.emissiveIntensity = 0.9; }
    if (GMAT.Fountain_Water) { GMAT.Fountain_Water.emissive.setHSL(h, 0.7, 0.3); GMAT.Fountain_Water.emissiveIntensity = dayLight() < 0.5 ? 0.6 : 0.15; } }
}
function rebuildTile(k, anim = true) {
  const t = tiles[k]; clearVisual(t);
  if (isDrive(t.type) || t.type === 'rail' || (isZone(t.type) && t.lvl === 0)) flatDirty = true;
  if (t.type === 'road' && t.deco) buildDeco(t);
  if (t.type === 'hwy') buildHwyMod(t);
  if (t.type === 'road' && (t.deco & TRAM_BIT)) buildTramMod(t);
  if (t.type === 'part') return;
  const name = modelFor(t); if (!name || !MODEL[name]) return;
  const n = fsize(t.type), Fz = FAC[t.type];
  let y = Fz && Fz.slope ? Math.min(...tileCorners(t.i, t.j)) : tileH(t.i, t.j);
  if (n > 1) {
    const cx = tileX(t.i) + (n - 1) * T / 2, cz = tileZ(t.j) + (n - 1) * T / 2, sc = Fz.msc || [1, 1];
    const g = footGrad(t, n); let ry = faceDir(t) , a = 0;
    if (Fz.needWater) { // 물 쪽을 바라보게
      const fp = footprint(t.i, t.j, n), isW = x => x && (x.bridge || x.type === 'water');
      const best = [[0, 1, 0], [1, 0, Math.PI / 2], [0, -1, Math.PI], [-1, 0, -Math.PI / 2]].map(([dx, dz, r]) => { let c = 0; for (let q = 0; q < n; q++) { const a = dx > 0 ? n - 1 : dx < 0 ? 0 : q, b = dz > 0 ? n - 1 : dz < 0 ? 0 : q; if (isW(fp[b * n + a])) c += 2; const ti = dx > 0 ? t.i + n : dx < 0 ? t.i - 1 : t.i + q, tj = dz > 0 ? t.j + n : dz < 0 ? t.j - 1 : t.j + q; if (isW(tileAt(ti, tj))) c++; } return [c, r]; }).sort((p, q) => q[0] - p[0])[0];
      if (best[0] > 0) ry = best[1];
      const land = fp.filter(x => x && !isW(x)); if (land.length) y = Math.max(...land.map(x => tileH(x.i, x.j)));   // 배는 물 위, 높이는 땅 기준
    }
    if (Fz.slope) { const gg = Math.hypot(g.gx, g.gz); y = g.yc; if (gg > 0.01) { ry = Math.atan2(-g.gx, -g.gz); a = Math.atan(gg); } }
    const m4 = new THREE.Matrix4().compose(new THREE.Vector3(cx, y, cz), new THREE.Quaternion().setFromEuler(new THREE.Euler(a, ry, 0, 'YXZ')), new THREE.Vector3(sc[0] * (anim ? 0.01 : 1), sc[1] * (anim ? 0.01 : 1), sc[0] * (anim ? 0.01 : 1)));
    t.ry = ry; t.y = y; t.h = addModel(name, m4); t.big = { cx, cz, a, sc }; applyTint(t);
    if (t.type === 'port_ferry' || t.type === 'port_cargo') { const o = t.type === 'port_cargo' ? 0.85 : 1.02; t.berth = { x: cx + Math.sin(ry) * o, z: cz + Math.cos(ry) * o, yaw: ry }; }   // 정박 자리(운항하는 배가 여기에 대요)
    attachLmAnim(t, new THREE.Matrix4().compose(new THREE.Vector3(cx, y, cz), new THREE.Quaternion().setFromEuler(new THREE.Euler(a, ry, 0, 'YXZ')), new THREE.Vector3(sc[0], sc[1], sc[0])));
    if (anim) anims.push({ t, d: 0.7, a: 0 });
    if (['pub', 'transit', 'landmark', 'leisure'].includes(Fz.cat)) { const sp = iconSprite(t.type); sp.position.set(cx, y + MODEL[name].top * sc[1] + 0.9, cz); scene.add(sp); t.icon = sp; }
    return;
  }
  let ry = isZone(t.type) ? faceDir(t) : 0;
  if (t.type === 'station') ry = stationDir(t) ?? 0;
  else if (FAC[t.type] && FAC[t.type].needWater) { const opts = [[0, 1, 0], [1, 0, Math.PI / 2], [0, -1, Math.PI], [-1, 0, -Math.PI / 2]]; ry = 0; for (const [dx, dz, o] of opts) { const n = tileAt(t.i + dx, t.j + dz); if (n && n.type === 'water') { ry = o; break; } } }
  else if (FAC[t.type] && !['tree', 'tree2', 'tree3', 'flower', 'wind', 'solar', 'farm_rice', 'orchard', 'forestrest'].includes(t.type)) ry = faceDir(t);
  t.ry = ry; t.y = y;
  { const pm = placeMatrix(tileX(t.i), y, tileZ(t.j), ry, anim ? 0.01 : 1); t.h = addModel(name, pm); applyTint(t); attachLmAnim(t, placeMatrix(tileX(t.i), y, tileZ(t.j), ry, 1)); }
  if (anim) anims.push({ t, d: 0.7, a: 0 });
  if (FAC[t.type] && ['pub', 'transit', 'landmark', 'leisure'].includes(FAC[t.type].cat)) { const sp = iconSprite(t.type); sp.position.set(tileX(t.i), y + MODEL[name].top + 0.9, tileZ(t.j)); scene.add(sp); t.icon = sp; }
  if (t.type === 'wind') {
    // 풍력단지 3기: 각 허브 위치에 회전 날개를 달아요 (x, 높이, z, 크기)
    const M = MODEL.wind_blades, root = new THREE.Group(); root.position.set(tileX(t.i), y, tileZ(t.j)); root.userData.spin = [];
    [[-0.565, 1.175, -0.13, 0.302, 0], [0.508, 1.401, -0.187, 0.364, 1.1], [0.0, 1.005, 0.436, 0.255, 2.3]].forEach(([hx, hy, hz, sc, ph]) => {
      const g = new THREE.Group(); for (const p of M.parts) { const m = new THREE.Mesh(p.geo, GMAT[p.mat]); m.castShadow = true; g.add(m); }
      g.position.set(hx, hy, hz); g.scale.setScalar(sc); g.rotation.z = ph; root.add(g); root.userData.spin.push(g);
    });
    scene.add(root); t.extra = root;
  }
}
const anims = [];
// street decoration on road tiles (both sides)
const DECO_BITS = { tree: 1, lamp: 2, cctv: 4, round: 16, bike: 32 };
function decoSpots(t) {
  const m = nb(t, DRIVE); const spots = [];
  const along = (m[1] || m[3]) && !(m[0] || m[2]) ? 'x' : (m[0] || m[2]) && !(m[1] || m[3]) ? 'z' : null;
  if (along === 'x') for (const s of [-1, 1]) spots.push({ side: [0, s], pts: [[-0.55, s * 0.86], [0.55, s * 0.86]], ry: s > 0 ? -Math.PI / 2 : Math.PI / 2 });
  else if (along === 'z') for (const s of [-1, 1]) spots.push({ side: [s, 0], pts: [[s * 0.86, -0.55], [s * 0.86, 0.55]], ry: s > 0 ? Math.PI : 0 });
  else { const pts = [[-0.86, -0.86], [0.86, -0.86], [0.86, 0.86], [-0.86, 0.86]]; spots.push({ pts, ry: 0, corner: true }); }
  return spots;
}
// 고속도로 모듈 (JSON 기반 직선 구간: 도로판·방호벽·차선·가로등)
function hwyStraight(t) { const m = nb(t, DRIVE); const d = [0, 1, 2, 3].filter(i => m[i]); return d.length === 2 && d[0] % 2 === d[1] % 2 ? DIRS[d[0]][0] !== 0 : null; }
function buildHwyMod(t) {
  const ax = hwyStraight(t); if (ax === null || t.bridge || !MODEL.hwy_mod) return;
  const y = Math.max(0, tileH(t.i, t.j)) + 0.055;
  t.decoH.push(addModel((t.i + t.j) % 2 ? 'hwy_mod_n' : 'hwy_mod', placeMatrix(tileX(t.i), y, tileZ(t.j), ax ? 0 : Math.PI / 2)));
}
// 트램 모듈 (JSON 기반 정류장·가선 기둥): 곧은 구간 5칸마다 양쪽 정류장, 3칸마다 가선 기둥
function buildTramMod(t) {
  if (!MODEL.tram_stop || t.bridge) return;
  const m = nb(t, 'road').map((v, d) => v && (tileAt(t.i + DIRS[d][0], t.j + DIRS[d][1]).deco & TRAM_BIT)); const d = [0, 1, 2, 3].filter(i => m[i]);
  const straight = d.length === 2 && d[0] % 2 === d[1] % 2; const ax = straight ? DIRS[d[0]][0] !== 0 : (d.length ? DIRS[d[0]][0] !== 0 : true);
  const y = Math.max(0, tileH(t.i, t.j)) + 0.055, x0 = tileX(t.i), z0 = tileZ(t.j);
  const off = (o) => ax ? [0, o] : [o, 0], rot = (sd) => (ax ? 0 : Math.PI / 2) + (sd > 0 ? Math.PI : 0);
  if (straight && t.k % 5 === 0) for (const sd of [-1, 1]) { const [ox, oz] = off(sd * 0.74); t.decoH.push(addModel('tram_stop', placeMatrix(x0 + ox, y, z0 + oz, rot(sd)))); }
  else if (t.k % 3 === 0) { const [ox, oz] = off(0.86); t.decoH.push(addModel('tram_pole', placeMatrix(x0 + ox, y, z0 + oz, ax ? 0 : Math.PI / 2))); }
}
function buildDeco(t) {
  const y = Math.max(0, tileH(t.i, t.j)) + (t.bridge ? 0.2 : 0.05);
  const treeModel = ['st_tree', 'st_tree2', 'st_tree3'][t.seed % 3];
  for (const sp of decoSpots(t)) {
    sp.pts.forEach(([dx, dz], q) => {
      const x = tileX(t.i) + dx, z = tileZ(t.j) + dz;
      const ry = sp.corner ? Math.atan2(dz, -dx) : sp.ry;
      if (t.deco & 1 && !t.bridge) t.decoH.push(addModel(treeModel, placeMatrix(x, y, z, q * 1.3)));
      if (t.deco & 2 && q === 0) t.decoH.push(addModel('st_lamp', placeMatrix(x + (sp.corner ? 0 : (sp.side[0] === 0 ? 0.55 : 0)), y, z + (sp.corner ? 0 : (sp.side[1] === 0 ? 0.55 : 0)), ry)));
      if (t.deco & 4 && q === 1) t.decoH.push(addModel('st_cctv', placeMatrix(x - (sp.corner ? 0 : (sp.side[0] === 0 ? 0.55 : 0)), y, z - (sp.corner ? 0 : (sp.side[1] === 0 ? 0.55 : 0)), ry)));
    });
    if (sp.corner) break;
  }
}

// ---------------------------------------------------------------- flat layer (roads, rails, empty zones)
let flatDirty = true, flatGroup = null;
function roadKit(t, deckOnly = false) {
  const k = new Kit(), mask = nb(t, DRIVE), bridge = t.bridge;
  const y0 = bridge ? 0.2 : 0.05;
  if (bridge) { k.box(2, 0.14, 2, MAT.asphalt, 0, 0.06, 0); if (!deckOnly) k.cyl(0.18, 0.24, 0.8, MAT.concrete, 0, -0.75, 0, 10); }
  else k.box(2, 0.05, 2, MAT.asphalt, 0, 0, 0);
  const cnt = mask.filter(Boolean).length;
  for (let d = 0; d < 4; d++) {
    if (mask[d]) continue; const [dx, dz] = DIRS[d]; const horiz = dz !== 0;
    if (bridge) k.box(horiz ? 2 : 0.08, 0.25, horiz ? 0.08 : 2, MAT.white, dx * 0.96, y0, dz * 0.96);
    else k.box(horiz ? 2 : 0.32, 0.07, horiz ? 0.32 : 2, MAT.sidewalk, dx * 0.84, y0 - 0.04, dz * 0.84);
  }
  if (!bridge) for (const [cx, cz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) k.box(0.32, 0.07, 0.32, MAT.sidewalk, cx * 0.84, y0 - 0.04, cz * 0.84);
  if (t.deco & TRAM_BIT) tramKitBits(k, t, y0 + 0.006);
  if (t.deco & 16) roundaboutKit(k, t, y0);
  const straight = (mask[0] && mask[2] && !mask[1] && !mask[3]) || (mask[1] && mask[3] && !mask[0] && !mask[2]);
  if (!bridge) roadDetail(k, t, mask, cnt, straight, y0);
  if (cnt === 0) { k.box(0.32, 0.01, 0.06, MAT.line, -0.4, y0, 0); k.box(0.32, 0.01, 0.06, MAT.line, 0.4, y0, 0); }
  for (let d = 0; d < 4; d++) {
    if (!mask[d]) continue; const [dx, dz] = DIRS[d]; const horiz = dx !== 0;
    if (cnt < 3) for (const p of (straight ? [0.25, 0.75] : [0.3, 0.75])) k.box(horiz ? 0.3 : 0.06, 0.01, horiz ? 0.06 : 0.3, MAT.yline, dx * p, y0, dz * p);
    if (cnt >= 3 && !bridge) for (let s = -2; s <= 2; s++) k.box(horiz ? 0.22 : 0.12, 0.01, horiz ? 0.12 : 0.22, MAT.white, dx * 0.76 + (horiz ? 0 : s * 0.26), y0, dz * 0.76 + (horiz ? s * 0.26 : 0));
  }
  return k;
}
var HWY_SIGN, HWY_LAMP;
function hwyKit(t) {
  if (!HWY_SIGN) { HWY_SIGN = mat(0x1f7a4d, { r: 0.6 }); HWY_LAMP = mat(0xfff3c4, { r: 0.4 }); }
  const k = new Kit(), mask = nb(t, DRIVE), bridge = t.bridge; const y0 = bridge ? 0.2 : 0.05;
  if (bridge) { k.box(2, 0.14, 2, MAT.asphalt, 0, 0.06, 0); }
  else k.box(2, 0.05, 2, MAT.asphalt, 0, 0, 0);
  let dirs = [0, 1, 2, 3].filter(d => mask[d]); if (!dirs.length) dirs = [1, 3];
  const cnt = dirs.length;
  for (let d = 0; d < 4; d++) {
    const [dx, dz] = DIRS[d]; const horiz = dz !== 0;
    if (!mask[d]) { k.box(horiz ? 2 : 0.05, 0.1, horiz ? 0.05 : 2, MAT.rail, dx * 0.95, y0 + 0.08, dz * 0.95); for (const p of [-0.7, 0, 0.7]) k.box(0.05, 0.16, 0.05, MAT.rail, dx * 0.95 + (horiz ? p : 0), y0, dz * 0.95 + (horiz ? 0 : p)); }
  }
  const modOK = !bridge && cnt === 2 && dirs[0] % 2 === dirs[1] % 2 && MODEL.hwy_mod;
  for (const d of (modOK ? [] : dirs)) {
    const [dx, dz] = DIRS[d]; const along = dx !== 0;
    // median barrier
    if (cnt <= 2) k.box(along ? 1.0 : 0.1, 0.16, along ? 0.1 : 1.0, MAT.concrete, dx * 0.5, y0, dz * 0.5);
    // lane lines
    for (const o of [-0.5, 0.5]) for (const p of [0.3, 0.75]) k.box(along ? 0.28 : 0.05, 0.01, along ? 0.05 : 0.28, MAT.line, dx * p + (along ? 0 : o), y0, dz * p + (along ? o : 0));
    for (const o of [-0.86, 0.86]) k.box(along ? 1.0 : 0.04, 0.01, along ? 0.04 : 1.0, MAT.yline, dx * 0.5 + (along ? 0 : o), y0, dz * 0.5 + (along ? o : 0));
  }
  const straight = cnt === 2 && dirs[0] % 2 === dirs[1] % 2, alongX = straight && DIRS[dirs[0]][0] !== 0;
  if (straight) {
    const px = (o) => alongX ? [0, o] : [o, 0];   // offset across the road
    // 가로등: 양쪽 가장자리에 번갈아, 팔이 도로 안쪽으로 (JSON 모듈이 있으면 모듈 가로등 사용)
    if (!modOK && (t.i + t.j) % 2 === 0) for (const sd of [-1, 1]) { const [ox, oz] = px(sd * 0.93); k.cyl(0.022, 0.03, 1.15, MAT.rail, ox, y0 + 0.1, oz, 6);
      const [ax, az] = px(sd * 0.78); k.box(alongX ? 0.04 : 0.32, 0.03, alongX ? 0.32 : 0.04, MAT.rail, ax, y0 + 1.22, az); const [lx, lz] = px(sd * 0.64); k.box(alongX ? 0.08 : 0.12, 0.03, alongX ? 0.12 : 0.08, HWY_LAMP, lx, y0 + 1.19, lz); }
    // 표지판 갠트리
    if ((t.i * 7 + t.j * 3) % 9 === 0) { for (const sd of [-1, 1]) { const [ox, oz] = px(sd * 0.95); k.box(0.07, 1.45, 0.07, MAT.rail, ox, y0 + 0.1, oz); }
      k.box(alongX ? 0.07 : 1.96, 0.08, alongX ? 1.96 : 0.07, MAT.rail, 0, y0 + 1.5, 0);
      for (const sd of [-0.45, 0.45]) { const [ox, oz] = px(sd); k.box(alongX ? 0.03 : 0.7, 0.3, alongX ? 0.7 : 0.03, HWY_SIGN, ox, y0 + 1.2, oz); k.box(alongX ? 0.035 : 0.5, 0.05, alongX ? 0.5 : 0.035, MAT.white, ox, y0 + 1.33, oz); k.box(alongX ? 0.035 : 0.3, 0.03, alongX ? 0.3 : 0.035, MAT.white, ox, y0 + 1.25, oz); } }
    // 중앙 분리대 위 녹지·반사판
    if (!bridge && !modOK) for (let q = -1; q <= 1; q++) k.box(0.03, 0.03, 0.03, MAT.yline, alongX ? q * 0.6 : 0, y0 + 0.16, alongX ? 0 : q * 0.6);
  } else if (cnt <= 2 && (t.i + t.j) % 3 === 0) { k.cyl(0.03, 0.04, 1.5, MAT.rail, 0, y0 + 0.16, 0, 6); k.box(0.7, 0.03, 0.06, MAT.rail, 0, y0 + 1.62, 0); }
  // 고가 교각: T자형 기둥 + 받침보
  if (bridge && (t.i + t.j) % 2 === 0) { k.box(0.3, 0.8, 0.3, MAT.concrete, 0, -0.75, 0); k.box(alongX ? 0.36 : 1.7, 0.14, alongX ? 1.7 : 0.36, MAT.concrete, 0, 0.0, 0); }
  if (cnt >= 3) for (const d of dirs) { const [dx, dz] = DIRS[d]; k.box(dz ? 1.4 : 0.15, 0.01, dz ? 0.15 : 1.4, MAT.white, dx * 0.8, y0, dz * 0.8); }
  return k;
}
function xingKit(t) {   // 건널목: 도로 위 레일 + 노란·검정 경계
  const k = new Kit(), m = nb(t, 'rail'); const horiz = m[1] || m[3] || !(m[0] || m[2]);
  for (const o of [-0.22, 0.22]) k.box(horiz ? 2 : 0.05, 0.03, horiz ? 0.05 : 2, MAT.rail, horiz ? 0 : o, 0.075, horiz ? o : 0);
  for (const o of [-0.5, 0.5]) for (let q = 0; q < 8; q++) k.box(horiz ? 0.22 : 0.1, 0.012, horiz ? 0.1 : 0.22, q % 2 ? MAT.white : MAT.rail, horiz ? -0.88 + q * 0.25 : o, 0.07, horiz ? o : -0.88 + q * 0.25);
  t.xingHoriz = horiz; return k;
}
function railKit(t, deckOnly) {
  const k = new Kit(), mask = nb(t, 'rail'), bridge = t.bridge; const y0 = bridge ? 0.2 : 0.04;
  if (bridge) { const hz = mask[1] || mask[3] || !(mask[0] || mask[2]); k.box(hz ? 2 : 1.0, 0.12, hz ? 1.0 : 2, MAT.concrete, 0, 0.1, 0); if (!deckOnly) k.cyl(0.16, 0.22, 0.8, MAT.concrete, 0, -0.75, 0, 10); }
  let dirs = [0, 1, 2, 3].filter(d => mask[d]); if (!dirs.length) dirs = [1, 3];
  if (dirs.length === 1) dirs.push((dirs[0] + 2) % 4);
  for (const d of dirs) {
    const [dx, dz] = DIRS[d]; const horiz = dx !== 0;
    const cx = dx * 0.5, cz = dz * 0.5;
    if (!bridge) k.box(horiz ? 1.04 : 0.95, 0.06, horiz ? 0.95 : 1.04, MAT.gravel, cx, 0, cz);
    for (let s = 0; s < 4; s++) { const p = 0.12 + s * 0.25; k.box(horiz ? 0.1 : 0.72, 0.03, horiz ? 0.72 : 0.1, MAT.sleeper, dx * p, y0 + 0.02, dz * p); }
    for (const o of [-0.22, 0.22]) k.box(horiz ? 1.04 : 0.045, 0.05, horiz ? 0.045 : 1.04, MAT.rail, cx + (horiz ? 0 : o), y0 + 0.05, cz + (horiz ? o : 0));
  }
  return k;
}
function zoneKit(t) {
  const k = new Kit(); const zm = ZMAT[t.type];
  k.box(1.86, 0.04, 1.86, ZFILL[t.type], 0, 0.01, 0);
  k.box(1.94, 0.06, 0.08, zm, 0, 0, 0.93); k.box(1.94, 0.06, 0.08, zm, 0, 0, -0.93); k.box(0.08, 0.06, 1.94, zm, 0.93, 0, 0); k.box(0.08, 0.06, 1.94, zm, -0.93, 0, 0);
  k.cyl(0.02, 0.02, 0.5, MAT.white, 0.6, 0, 0.6, 5); k.box(0.3, 0.2, 0.03, zm, 0.6, 0.45, 0.6);
  return k;
}
function rebuildFlat() {
  flatDirty = false;
  if (flatGroup) { scene.remove(flatGroup); flatGroup.traverse(o => o.geometry && o.geometry.dispose()); }
  const all = new Kit();
  // 비탈에서는 도로가 지형 곡면을 그대로 따라가도록 잘게 나눈 정점마다 높이를 맞추고, 지면이 뚫고 올라오지 않게 살짝 띄운다
  const roadY = (x, z) => { const h = landH(x, z); if (h <= 0) return 0; const sl = Math.abs(landH(x + 0.25, z) - landH(x - 0.25, z)) + Math.abs(landH(x, z + 0.25) - landH(x, z - 0.25)); return h + Math.min(0.08, sl * 0.12); };
  for (const t of tiles) {
    const ox = tileX(t.i), oz = tileZ(t.j);
    if (t.type === 'road' && t.bridge) { const pk = new Kit(); for (const sd of [-1, 1]) pk.cyl(0.16, 0.22, 0.95, MAT.concrete, sd * 0.95, -0.8, sd * 0.95, 10); all.take(pk, ox, oz, null); continue; }   // 도개교: 상판은 따로(ext_ships)
    if (t.type === 'road') { all.take(roadKit(t), ox, oz, t.bridge ? null : roadY); if (t.xing) all.take(xingKit(t), ox, oz, roadY); }
    else if (t.type === 'hwy') all.take(hwyKit(t), ox, oz, t.bridge ? null : roadY);
    else if (t.type === 'rail' && t.bridge) { const pk = new Kit(); pk.cyl(0.16, 0.22, 0.8, MAT.concrete, 0, -0.75, 0, 10); all.take(pk, ox, oz, null); }   // 철도 도개교: 상판은 따로(ext_ships)
    else if (t.type === 'rail') all.take(railKit(t), ox, oz, t.bridge ? null : roadY);
    else if (isZone(t.type) && t.lvl === 0) all.take(zoneKit(t), ox, oz, () => tileH(t.i, t.j));
  }
  if (S && S.riverMode === 'levee') { const lk = new Kit();
    for (const k of NATURAL) { const t = tiles[k]; if (!t || t.type !== 'water') continue; DIRS.forEach(([dx, dz]) => { const n = tileAt(t.i + dx, t.j + dz); if (!n || n.type === 'water' || n.bridge) return; const horiz = dz !== 0;
      lk.box(horiz ? 2.02 : 0.16, 0.45, horiz ? 0.16 : 2.02, MAT.concrete, tileX(t.i) + dx * 0.92, -0.25, tileZ(t.j) + dz * 0.92); lk.box(horiz ? 2.02 : 0.2, 0.04, horiz ? 0.2 : 2.02, MAT.white, tileX(t.i) + dx * 0.92, 0.2, tileZ(t.j) + dz * 0.92); }); }
    all.take(lk, 0, 0, null); }
  flatGroup = all.build(true); scene.add(flatGroup); if (typeof buildDrawbridges === 'function') buildDrawbridges();
  try { rebuildParked(); } catch (e) { console.warn(e); }
}

// ---------------------------------------------------------------- compute maps & stats
function budgetMul(cov) { for (const [d, D] of Object.entries(DEPTS)) if (D.covs.includes(cov)) return clamp(0.5 + 0.5 * (S.budget[d] ?? 100) / 100, 0.5, 1.25); return 1; }
function envMul() { return clamp(0.5 + 0.5 * (S.budget.env ?? 100) / 100, 0.5, 1.25); }
function facDept(f) { for (const [d, D] of Object.entries(DEPTS)) if (D.fac.includes(f)) return d; return null; }
const has = p => !!(S.policies && S.policies[p]);
function districtBonus(t, kind) { const D = DISTRICTS[districtOf(t.i, t.j)]; return D && D.bonus === kind ? 1.5 : 1; }
// 도로와 떨어져 있어도 작동하는 시설
const ROAD_FREE = new Set(['solar', 'wind', 'power', 'recycle', 'pump', 'waterworks', 'sewage', 'levee']);
function computeAll() {
  const NN = N * N;
  const pol = new Float32Array(NN), noise = new Float32Array(NN), soil = new Float32Array(NN), lv = new Float32Array(NN).fill(30), traffic = new Float32Array(NN), cov = {};
  COVS.forEach(c => cov[c] = new Float32Array(NN));
  if (S.routes) validateRoutes(); const RS = routeStats();
  const fac = {}; Object.keys(FAC).forEach(f => fac[f] = 0);
  tiles.forEach(t => { if (FAC[t.type]) fac[t.type]++; });
  const indF = has('filter') ? 0.6 : 1;
  const polF = (1 - Math.min(0.6, S.bonus.pollution)) * Math.pow(0.86, fac.solar + fac.wind * 1.1) * indF;
  const spread = (arr, i0, j0, v, r, mode = 'add') => {
    const R = Math.ceil(r);
    for (let dj = -R; dj <= R; dj++) for (let di = -R; di <= R; di++) {
      const i = i0 + di, j = j0 + dj; if (i < 0 || j < 0 || i >= N || j >= N) continue;
      const d = Math.hypot(di, dj); if (d > r) continue; const k = idxOf(i, j);
      if (mode === 'add') arr[k] += v * (1 - d / (r + 1)); else arr[k] = Math.max(arr[k], Math.min(1, v * (1 - 0.4 * d / Math.max(1, r))));
    }
  };
  // ---- 도로 연결: 이어진 도로끼리 같은 번호(덩어리)를 매겨요
  const rcomp = new Int32Array(NN).fill(-1); let ncomp = 0;
  for (const t of tiles) if (isDrive(t.type) && rcomp[t.k] < 0) { const q = [t.k]; rcomp[t.k] = ncomp;
    while (q.length) { const k = q.pop(), a = tiles[k]; for (const [dx, dz] of DIRS) { const n = tileAt(a.i + dx, a.j + dz); if (n && isDrive(n.type) && rcomp[n.k] < 0) { rcomp[n.k] = ncomp; q.push(n.k); } } }
    ncomp++; }
  const adjComps = (i, j, out) => { for (const [dx, dz] of [[0, 0], ...DIRS]) { const n = tileAt(i + dx, j + dz); if (n && rcomp[n.k] >= 0) out.add(rcomp[n.k]); } return out; };
  const facComps = (t, fz) => { const s = new Set(); for (let a = 0; a < fz; a++) for (let b = 0; b < fz; b++) adjComps(t.i + a, t.j + b, s); return s; };
  const spreadVia = (arr, i0, j0, v, r, comps, fz, si, sj) => {   // 같은 도로망으로 닿는 칸에만 효과
    const R = Math.ceil(r), tmp = new Set();
    for (let dj = -R; dj <= R; dj++) for (let di = -R; di <= R; di++) {
      const i = i0 + di, j = j0 + dj; if (i < 0 || j < 0 || i >= N || j >= N) continue;
      const d = Math.hypot(di, dj); if (d > r) continue;
      const own = i >= si && i < si + fz && j >= sj && j < sj + fz;
      if (!own) { tmp.clear(); adjComps(i, j, tmp); let ok = false; for (const c of tmp) if (comps.has(c)) { ok = true; break; } if (!ok) continue; }
      const k = idxOf(i, j); arr[k] = Math.max(arr[k], Math.min(1, v * (1 - 0.4 * d / Math.max(1, r))));
    }
  };
  const noRoad = [];
  const nearWater = (t, r = 3) => { for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) { const n = tileAt(t.i + di, t.j + dj); if (n && (n.type === 'water' || n.bridge)) return true; } return false; };
  // 고속도로
  const hwyOK = new Uint8Array(NN), nearHwy = new Uint8Array(NN); let hwyN = 0;
  { const st = tileAt(0, HWY_ROW); const q = st && st.type === 'hwy' ? [st.k] : []; if (q.length) hwyOK[st.k] = 1;
    while (q.length) { const k = q.pop(); const t = tiles[k]; for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && n.type === 'hwy' && !hwyOK[n.k]) { hwyOK[n.k] = 1; q.push(n.k); } } }
    for (const t of tiles) if (t.type === 'hwy') { if (hwyOK[t.k]) { hwyN++; for (let dj = -3; dj <= 3; dj++) for (let di = -3; di <= 3; di++) { const n = tileAt(t.i + di, t.j + dj); if (n) nearHwy[n.k] = 1; } } spread(pol, t.i, t.j, 2, 2); spread(noise, t.i, t.j, has('highspeed') ? 13 : 8, 3); } }
  let leisureJobs = 0, leisureN = 0, extraWater = 0, skiN = 0, leisureTour = 0;
  let res = 0, com = 0, ind = 0, roads = 0, rails = 0, treesN = 0, flowers = 0, parks = 0, decoN = 0, lv5com = 0, ruralN = 0, jobs1 = 0, food = 0, tour = 0, waterLoad = 0, slopeDev = 0, natural = 0, ownTiles = 0;
  const zoned = { res: 0, com: 0, ind: 0 };
  for (const t of tiles) {
    const owned = !tileLocked(t.i, t.j);
    if (owned) { ownTiles++; if (t.type === 'grass' || t.type === 'water' || t.type.startsWith('tree') || t.type === 'wetland' || t.type === 'forestrest') natural++;
      if (!tileFlat(t.i, t.j) && t.type !== 'grass' && t.type !== 'water' && !(FAC[t.type] && FAC[t.type].slope)) slopeDev++;
      if (!tileFlat(t.i, t.j) && (isDrive(t.type) || t.type === 'rail')) slopeDev += 0.5; }
    if (isZone(t.type)) { zoned[t.type]++; if (t.lvl > 0) { if (t.type === 'res') res++; else if (t.type === 'com') { com++; if (t.lvl === 5) lv5com++; } else ind++; } }
    if (t.type === 'road') { roads++; if (t.deco) { decoN++; if (t.deco & 1) { spread(lv, t.i, t.j, DECO.tree.lv, DECO.tree.r); spread(pol, t.i, t.j, -DECO.tree.pol, DECO.tree.r); spread(noise, t.i, t.j, -1.5, 1); } if (t.deco & 2) spread(cov.cctv, t.i, t.j, 0.7 * budgetMul('cctv'), DECO.lamp.r, 'max'); if (t.deco & 4) spread(cov.cctv, t.i, t.j, budgetMul('cctv'), DECO.cctv.r, 'max'); } }
    if (t.type === 'rail' || t.xing) { rails++; spread(noise, t.i, t.j, 3, 2); }
    if (t.type === 'ind' && t.lvl > 0) {
      const truck = has('truckban') && !nearHwy[t.k] ? 0.6 : 1;
      spread(pol, t.i, t.j, IND_POL[t.lvl] * polF * truck, 5); spread(noise, t.i, t.j, (t.lvl < 5 ? t.lvl * 3 : 2) * truck, 3);
      if (t.lvl >= 2 && t.lvl <= 4) spread(soil, t.i, t.j, 4 * indF * (has('recycle') ? 0.8 : 1), 2);
      if (t.lvl < 5 && nearWater(t)) waterLoad += 2.5 * indF;
    }
    if (t.type === 'com' && t.lvl > 0) { spread(pol, t.i, t.j, 1.2 * t.lvl * polF * (has('carfree') ? 0.7 : 1), 2); spread(noise, t.i, t.j, 1.5 * t.lvl * (has('carfree') ? 0.7 : 1), 2); }
    if (t.type === 'water') spread(lv, t.i, t.j, S.riverMode === 'eco' && NATURAL.has(t.k) ? 7 : (S.riverMode === 'levee' && NATURAL.has(t.k) ? 1 : 3), 2);
    const F = FAC[t.type];
    if (F) {
      let on = true; const fz = F.size || 1, ci = t.i + (fz > 1 ? Math.floor(fz / 2) : 0), cj = t.j + (fz > 1 ? Math.floor(fz / 2) : 0), rr = F.r + (fz - 1) * 0.5;
      if (F.needRail && stationDir(t) === null) on = false;
      if (F.needWater && !nearWater(t, 1)) on = false;
      // 공공시설은 도로와 닿아 있어야 일해요(멀리 있어도 되는 발전·상하수·재활용·제방 시설은 빼고)
      let comps = null; t.noRoad = false;
      if ((F.cat === 'pub' || F.cat === 'transit') && !ROAD_FREE.has(t.type)) {
        comps = facComps(t, fz); if (!comps.size) { on = false; t.noRoad = true; noRoad.push(t.k); fac[t.type]--; }
      }
      const mult = F.cat === 'rural' || t.type === 'wind' ? districtBonus(t, t.type === 'fishery' ? 'fishery' : (['farm_rice', 'farm_field', 'ranch'].includes(t.type) ? 'farm' : 'hill')) : 1;
      if (F.pol) spread(pol, ci, cj, -F.pol * mult, rr);
      if (F.pol && t.type.startsWith('tree')) spread(noise, ci, cj, -2, 2);
      if (F.lv) spread(lv, ci, cj, F.lv * (has('greenbelt') && t.type.startsWith('tree') ? 1.4 : 1), rr);
      if (F.cov && on) F.cov.forEach(c => { const v = budgetMul(c) * (c === 'bus' ? transitCovMul(t, RS) : 1); if (comps) spreadVia(cov[c], ci, cj, v, rr, comps, fz, t.i, t.j); else spread(cov[c], ci, cj, v, rr, 'max'); });
      if (t.type.startsWith('tree')) treesN++; if (t.type === 'flower' || t.type === 'garden') flowers++; if (F.cov && F.cov.includes('park')) parks++;
      if (F.cat === 'rural') { ruralN++; jobs1 += F.jobs || 0; let f = (F.food || 0) * mult * (has('organic') ? 0.8 : 1); if (t.type === 'fishery') f *= on ? 1 : 0; food += f;
        if (['farm_rice', 'farm_field', 'orchard', 'ranch'].includes(t.type) && !has('organic')) { spread(soil, ci, cj, 3, 2); if (nearWater(t, 2)) waterLoad += 1.2; } }
      const smul = F.season ? (F.season[MAPOPT.season] ?? 1) : 1;
      const tk = F.cat === 'leisure' ? TICKETS[S.ticket ?? 1].tour : 1;
      if (F.tour) { tour += F.tour * mult * smul * tk; if (F.cat === 'leisure') leisureTour += F.tour * mult * smul * tk; }
      if (F.cat === 'leisure') { leisureJobs += Math.round((F.jobs || 0) * Math.min(1.3, smul)); leisureN++; }
      if (F.golf) { spread(soil, ci, cj, has('organic') ? 2 : 5, 3); waterLoad += nearWater(t, 3) ? 2.5 : 1; extraWater += 40; }
      if (F.water) extraWater += F.water;
      if (F.noise) spread(noise, ci, cj, F.noise, 4);
      if (F.smoke) spread(pol, ci, cj, F.smoke, 4);
      if (F.ski) skiN++;
      if (t.type === 'power') { spread(pol, ci, cj, 30 * (has('filter') ? 0.7 : 1), 6); spread(noise, ci, cj, 8, 3); }
      if (t.type === 'recycle') spread(soil, ci, cj, 6, 3);
      if (t.type === 'stadium') spread(noise, ci, cj, 8, 4);
    }
  }
  if (RS.tram >= 4) for (const t of tiles) if (t.type === 'road' && (t.deco & TRAM_BIT)) spread(cov.bus, t.i, t.j, 0.7 * budgetMul('bus'), 2, 'max');
  const histN = Object.keys(S.hist || {}).filter(k => tiles[k] && isZone(tiles[k].type) && tiles[k].lvl > 0).length; tour += Math.min(45, histN * 4) / 0.35;
  tour += effectSum('tour') / 0.35; const PE = pactEffects(); tour += PE.tour / 0.35; food += PE.food;
  tour += fac.tower * 25 + fac.museum * 30 + fac.stadium * 40 + fac.wetland * 8 + fac.pond * 4;
  for (const t of tiles) { const h = tileH(t.i, t.j); if (h > 0.4) lv[t.k] += Math.min(10, h * 3); }
  // 교통수단 분담률
  const avgBusAll = (() => { let s = 0, n = 0; for (const t of tiles) if (t.type === 'res' && t.lvl > 0) { s += cov.bus[t.k]; n++; } return n ? s / n : 0; })();
  let shBus = avgBusAll * 0.28 + Math.min(0.06, fac.busterm * 0.03), shSub = RS.onSub.size >= 2 ? Math.min(0.24, RS.onSub.size * 0.06) * Math.max(0.4, avgBusAll) : 0, shTrain = fac.station && rails > 4 ? Math.min(0.08, fac.station * 0.03) : 0;
  const bikeLanes = tiles.filter(t => t.type === 'road' && (t.deco & 32)).length;
  let shBike = Math.min(0.1, fac.bike * 0.025) + Math.min(0.12, bikeLanes * 0.004) * (fac.bikepark ? 1.4 : 1) + Math.min(0.04, fac.bikepark * 0.015), shWalk = 0.06 + (has('carfree') ? 0.04 : 0);
  shBus += Math.min(0.08, RS.busFreq * 0.012) + Math.min(0.06, RS.tram * 0.004);
  if (has('transit')) { shBus += 0.05; shSub += RS.onSub.size >= 2 ? 0.05 : 0; }
  let shCar = Math.max(0.2, 1 - shBus - shSub - shTrain - shBike - shWalk); const shT = shCar + shBus + shSub + shTrain + shBike + shWalk;
  const modes = { car: shCar / shT, bus: shBus / shT, subway: shSub / shT, train: shTrain / shT, bike: shBike / shT, walk: shWalk / shT };
  const carF = modes.car / 0.8;
  // traffic
  const tripsW = { res: [0, 1, 1.8, 2.8, 4.5, 7], com: [0, 1.4, 2.4, 3.6, 5.5, 8], ind: [0, 1.4, 2.2, 3.2, 4.6, 4] };
  for (const t of tiles) {
    if (!isZone(t.type) || t.lvl === 0) continue;
    const trips = tripsW[t.type][t.lvl] * (1 - 0.45 * cov.bus[t.k]) * (t.type === 'ind' && nearHwy[t.k] ? 0.55 : 1) * carF * (t.type === 'ind' && has('truckban') && !nearHwy[t.k] ? 0.7 : 1);
    const near = [];
    for (let dj = -3; dj <= 3; dj++) for (let di = -3; di <= 3; di++) { if (Math.abs(di) + Math.abs(dj) > 3) continue; const n = tileAt(t.i + di, t.j + dj); if (n && n.type === 'road') near.push(n.k); }
    if (near.length) near.forEach(k => traffic[k] += trips / near.length);
  }
  let congSum = 0, congN = 0, congMax = 0, congK = -1;
  for (const t of tiles) if (t.type === 'road') { const c = traffic[t.k] / (7 + cov.bus[t.k] * 3); traffic[t.k] = c; congSum += c * c; congN++; if (c > congMax) { congMax = c; congK = t.k; } spread(noise, t.i, t.j, Math.min(6, c * 4), 2); spread(pol, t.i, t.j, Math.min(4, c * 2.5), 2); }
  const B_ = S.bonus;
  for (let k = 0; k < NN; k++) {
    pol[k] = Math.max(0, pol[k]); noise[k] = Math.max(0, noise[k]); soil[k] = Math.max(0, soil[k]);
    lv[k] += 4 * (cov.school[k] + cov.hospital[k] + cov.police[k] + cov.library[k]) + 3 * (cov.bus[k] + cov.park[k] + cov.admin[k] * 0.5) - pol[k] * 0.6 - noise[k] * 0.45 - soil[k] * 0.3 + (has('greenbelt') ? 1.5 : 0);
    lv[k] = clamp(lv[k], 0, 100);
  }
  const avg = {}; COVS.forEach(c => avg[c] = 0);
  let polRes = 0, noiseRes = 0, lvRes = 0, satBase = 0;
  for (const t of tiles) if (t.type === 'res' && t.lvl > 0) {
    COVS.forEach(c => avg[c] += cov[c][t.k]); polRes += pol[t.k]; noiseRes += noise[t.k]; lvRes += lv[t.k];
    satBase += 50 + 8 * cov.park[t.k] + 6 * cov.school[t.k] + 5 * cov.hospital[t.k] + 5 * cov.police[t.k] + 4 * cov.fire[t.k] + 4 * cov.library[t.k]
      + 3 * cov.play[t.k] + 3 * cov.senior[t.k] + 3 * cov.gym[t.k] + 3 * cov.bus[t.k] + 3 * cov.cctv[t.k] + 2 * cov.admin[t.k] + (lv[t.k] - 40) * 0.3 - pol[t.k] * 0.5 - noise[t.k] * 0.45;
  }
  if (res) { COVS.forEach(c => avg[c] /= res); polRes /= res; noiseRes /= res; lvRes /= res; satBase /= res; } else satBase = 62;
  if (leisureN) satBase += TICKETS[S.ticket ?? 1].sat;
  let pop = 0, jobsC = 0, jobsI = 0, popByLv = [0, 0, 0, 0, 0, 0];
  const occ = 0.55 + 0.45 * ((C ? C.sat : 60) / 100);
  let resLvSum = 0; for (const t of tiles) if (t.lvl > 0) { if (t.type === 'res') { resLvSum += CAP.res[t.lvl] * lv[t.k]; pop += CAP.res[t.lvl]; popByLv[t.lvl] += CAP.res[t.lvl]; } if (t.type === 'com') jobsC += CAP.com[t.lvl]; if (t.type === 'ind') jobsI += CAP.ind[t.lvl]; }
  let jobsP = leisureJobs; for (const f of ['station', 'stadium', 'univ', 'hospital', 'cityhall', 'market', 'museum', 'arts', 'busterm', 'power']) jobsP += fac[f] * 12;
  pop = Math.round(pop * occ); const jobs = jobsC + jobsI + jobsP + jobs1; const small = pop < 50;
  // 인구 구성
  const childR = [0, 0.22, 0.2, 0.16, 0.18, 0.14], totLv = popByLv.reduce((a, b) => a + b, 0) || 1;
  const child = popByLv.reduce((a, v, l) => a + v * childR[l], 0) / totLv + (avg.school + avg.play) * 0.02;
  const senior = Math.min(0.34, (S.agingBoost || 0) + 0.1 + Math.min(0.12, S.day * 0.0004) + avg.senior * 0.03 + avg.hospital * 0.02);
  const youth = 0.13; const ages = { child: Math.max(0.04, child + (S.childBoost || 0)), youth, adult: Math.max(0.2, 1 - child - youth - senior), senior };
  // 전기·수도
  const pMult = has('energy') ? 0.85 : 1;
  let windSup = 0; tiles.forEach(t => { if (t.type === 'wind') windSup += 120 * districtBonus(t, 'hill') * (1 + Math.min(1, tileH(t.i, t.j) * 0.2)); });
  const powerSup = Math.round(150 + fac.solar * 80 + windSup + fac.power * 600);
  let pubN = 0; tiles.forEach(t => { if (FAC[t.type] && FAC[t.type].cat !== 'land' && FAC[t.type].cat !== 'rural') pubN++; });
  const powerDem = Math.round((pop * 0.3 + jobsC * 0.35 + jobsI * 0.7 + pubN * 4) * pMult * (1 - (B_.power || 0)) * (1 + effectSum('power')));
  const waterSup = Math.round(200 + fac.waterworks * 400 + fac.pump * 300);
  const waterDem = Math.round((pop * 0.45 + jobsI * 0.3 + jobsC * 0.15 + extraWater) * (1 - (B_.water || 0)));
  const powerR = powerDem ? powerSup / powerDem : 2, waterR = waterDem ? waterSup / waterDem : 2;
  // 수질
  waterLoad += Math.max(0, pop - 300) / 150 - fac.sewage * 8 * envMul() - fac.wetland * 4 - (S.riverMode === 'eco' ? 3 : 0);
  const waterQ = clamp(100 - Math.max(0, waterLoad) * 6, 0, 100); const waterBad = waterQ < 60 ? Math.ceil((60 - waterQ) / 10) : 0;
  // 교류·관광
  const connected = hwyN > 0 || (fac.station > 0 && rails >= 4);
  const goods = Math.round(jobsI * 0.4), foodNeed = Math.round(pop * 0.12), foodOut = Math.round(food), foodSurplus = foodOut - foodNeed;
  const exportInc = Math.round(effectSum('export')) + (connected ? Math.round(goods * 0.12 + Math.min(120, Math.max(0, foodSurplus) * 0.08) * (has('organic') ? 1.25 : 1)) : 0);
  const importCost = connected ? Math.round(Math.max(0, -foodSurplus) * 0.08) : 0;
  let promoMul = 1; for (const k of Object.keys(PROMO)) if (S.projects['promo_' + k] && S.projects['promo_' + k].status === 'done') promoMul += 0.25;
  const tourism = Math.round(tour * promoMul * (0.6 + 0.4 * ((C ? C.rating : 60) / 100)) * (connected ? 1 : 0.4) * 0.35);
  // 산업 구성
  const ind3 = { p1: jobs1, p2: jobsI, p3: jobsC + jobsP };
  // 도심
  let cbd = -1, cbdLv = 0; for (const t of tiles) if (t.type === 'com' && t.lvl >= 2 && lv[t.k] > cbdLv) { cbdLv = lv[t.k]; cbd = t.k; }
  let logiN = 0, logiJobs = 0; for (const t of tiles) if (t.type === 'ind' && t.lvl > 0 && nearHwy[t.k]) { logiN++; logiJobs += CAP.ind[t.lvl]; }
  const trafficScore = clamp(effectSum('traffic') + Math.min(8, tiles.filter(t => t.type === 'road' && (t.deco & 16)).length * 1.5) + 100 - (congN ? Math.sqrt(congSum / congN) : 0) * 55 + B_.traffic + Math.min(10, hwyN * 0.25) + Math.min(10, rails * 0.3 * Math.min(1, fac.station)) + (has('transit') ? 5 : 0) + (has('highspeed') ? 4 : 0), 0, 100);
  let avgPolAll = 0, avgNoise = 0, avgSoil = 0, nb_ = 0; for (const t of tiles) if (isZone(t.type) && t.lvl > 0) { avgPolAll += pol[t.k]; avgNoise += noise[t.k]; avgSoil += soil[t.k]; nb_++; }
  if (nb_) { avgPolAll /= nb_; avgNoise /= nb_; avgSoil /= nb_; }
  const forestR = ownTiles ? natural / ownTiles : 1;
  const garbageCap = 180 + fac.recycle * 300 * envMul() + B_.garbage + (has('recycle') ? 150 : 0);
  const env = clamp(92 - avgPolAll * 1.2 - avgNoise * 0.4 - avgSoil * 0.5 + Math.min(12, (treesN + parks * 3 + flowers + decoN * 0.5) * 0.25) - (100 - waterQ) * 0.15 - Math.max(0, pop - garbageCap) * 0.025 + B_.env + (has('greenbelt') ? 4 : 0) + (S.riverMode === 'eco' ? 4 : S.riverMode === 'levee' ? -4 : 0) - Math.max(0, 0.35 - forestR) * 20 - skiN * 3, 0, 100);
  let safety = (avg.police * 0.5 + avg.cctv * 0.25 + avg.fire * 0.35) * 100 + B_.safety; if (small) safety = Math.max(safety, 72); safety = clamp(safety, 0, 100);
  let welfare = (avg.school * 0.2 + avg.hospital * 0.18 + avg.library * 0.14 + avg.park * 0.14 + avg.play * 0.1 + avg.senior * 0.1 + avg.gym * 0.08 + avg.admin * 0.06) * 100 + B_.welfare + fac.waterworks * 3; if (small) welfare = Math.max(welfare, 65); welfare = clamp(welfare, 0, 100);
  const unemp = pop > 40 ? Math.max(0, pop - jobs * 1.15) / pop : 0;
  const TX_ = S.taxes || TAX_DEF; let sat = satBase - unemp * 22 - (TX_.res - 9) * 1.6 - (TX_.com - 9) * 0.4 + (trafficScore - 70) * 0.12 - (S.debtDays > 0 ? Math.min(10, S.debtDays * 0.5) : 0);
  if (powerR < 1) sat -= (1 - powerR) * 25; if (waterR < 1) sat -= (1 - waterR) * 25;
  if (has('recycle')) sat -= 2; if (has('energy')) sat -= 1;
  if (!connected && foodSurplus < 0 && pop > 100) sat -= 3;
  for (const p of S.problems) sat -= 1.5 + p.sev * 1.5;
  for (const m of S.moods) sat += m.v;
  for (const [k, p] of Object.entries(S.projects)) if (p.status === 'done' && PROJECTS[k] && PROJECTS[k].sat) sat += PROJECTS[k].sat;
  sat = clamp(sat, 0, 100);
  const civic = clamp(S.civic + (fac.cityhall ? 5 : 0), 0, 100);
  const rating = 0.27 * sat + 0.15 * env + 0.14 * safety + 0.12 * trafficScore + 0.12 * welfare + 0.2 * civic;
  const dm = B_.demand + fac.market * 0.06 + (connected ? 0.03 : 0);
  const demand = {
    res: clamp(0.35 + (jobs + 25 - pop) / (pop + 40) + dm, -1, 1),
    com: clamp(0.3 + (pop * 0.38 + tourism * 0.5 - jobsC + 8) / (jobsC + 20) + dm - (has('carfree') ? 0.05 : 0), -1, 1),
    ind: clamp(0.3 + (pop * 0.45 - jobsI + 8) / (jobsI + 20) + dm * 0.5 + (hwyN >= 4 ? 0.15 : 0), -1, 1),
  };
  const TX = S.taxes || TAX_DEF; demand.res = clamp(demand.res - (TX.res - 9) * 0.03, -1, 1); demand.com = clamp(demand.com - (TX.com - 9) * 0.035, -1, 1); demand.ind = clamp(demand.ind - (TX.ind - 9) * 0.04, -1, 1);
  const avgLvRes = pop ? resLvSum / Math.max(1, popByLv.reduce((a, b) => a + b, 0)) : 30;
  return { noRoad, histN, leisureTour: Math.round(leisureTour * 0.35), RS, leisureN, leisureJobs, avgLvRes, hwyOK, nearHwy, hwyN, logiN, logiJobs, logiIncome: Math.round(logiJobs * 0.2), districts: S.unlocked.length, pol, noise, soil, lv, tmap: traffic, cov, avg, fac, res, com, ind, zoned, roads, rails, trees: treesN + parks * 3, flowers, parks, pop, jobs, jobsC, jobsI, jobsP, jobs1, env, safety, welfare,
    traffic: trafficScore, sat, civic, satBase, rating, demand, polRes, noiseRes, lvRes, congK, waterBad, waterQ, unemp, solved: S.solved, projectsDone: S.projectsDone, planted: S.planted, decoN, lv5com, small,
    modes, ages, powerSup, powerDem, powerR, waterSup, waterDem, waterR, connected, goods, foodOut, foodNeed, foodSurplus, exportInc, importCost, tourism, ind3, cbd, ruralN, forestR, slopeDev, avgPolAll, avgNoise, avgSoil, garbageCap,
    promoDone: Object.keys(PROMO).filter(k => S.projects['promo_' + k] && S.projects['promo_' + k].status === 'done').length };
}
function hasRoad(t) { for (let dj = -2; dj <= 2; dj++) for (let di = -2; di <= 2; di++) { if (Math.abs(di) + Math.abs(dj) > 2) continue; const n = tileAt(t.i + di, t.j + dj); if (n && n.type === 'road') return true; } return false; }
function growBlock(t) { // reason this tile can't grow to next level (null = ok)
  const nx = t.lvl + 1, k = t.k;
  if (C.powerR < 1) return '전기 부족 (발전소 필요)'; if (C.waterR < 1) return '수돗물 부족 (정수장·취수장 필요)';
  if (t.type === 'ind') { const bad = indChecks(t, nx).find(c => !c.ok); return bad ? bad.need : null; }
  const need = LV_NEED[nx];
  if (C.lv[k] < need) return `땅값 ${need} 필요`;
  if (t.type === 'res') { if (nx >= 4 && C.cov.school[k] === 0) return '근처에 학교 필요'; if (nx >= 5 && C.cov.bus[k] === 0) return '근처에 대중교통 필요'; if (C.pol[k] > 30) return '대기 오염이 심함'; if (C.noise[k] > 30) return '소음이 심함'; }
  if (t.type === 'com') { if (nx >= 4 && C.cov.bus[k] === 0) return '근처에 대중교통 필요'; if (nx >= 5 && C.cov.admin[k] === 0 && C.fac.cityhall === 0) return '시청이나 행정 시설 필요'; }
  return null;
}
// 공장이 자리 잡는 조건(입지 조건): 교통 · 일할 사람 · 전기와 물 · 너무 비싸지 않은 땅 · 교육
function indChecks(t, nx) {
  const k = t.k, out = [];
  const freight = C.nearHwy[k] || nearType(t, ['station'], 4) || nearType(t, ['rail'], 2);
  out.push({ n: '🚚 교통', ok: nx <= 2 ? hasRoad(t) : !!freight, need: nx <= 2 ? '도로 연결 필요' : '고속도로(3칸)나 철도·기차역 가까이 있어야 해요', info: C.nearHwy[k] ? '고속도로 가까이' : freight ? '철도로 화물 운송' : '일반 도로만' });
  const workers = Math.round(C.pop * 0.6), used = C.jobsI;
  out.push({ n: '👷 일할 사람', ok: C.pop >= IND_POP[nx] && used <= workers + 10, need: C.pop < IND_POP[nx] ? `도시 인구 ${IND_POP[nx]}명 필요 (일할 사람이 부족)` : '공장 일자리가 너무 많아 일할 사람이 부족 (주거지구 늘리기)', info: `인구 ${C.pop}명 / 공장 일자리 ${used}개` });
  out.push({ n: '⚡ 전기·💧물', ok: C.powerR >= 1 && C.waterR >= 1, need: '전기·물 공급 부족', info: `전기 ${Math.round(Math.min(2, C.powerR) * 100)}% · 물 ${Math.round(Math.min(2, C.waterR) * 100)}%` });
  out.push({ n: '💎 땅값', ok: C.lv[k] <= IND_LVCAP[nx], need: `땅값이 너무 비싸요 (${IND_LVCAP[nx]} 이하여야 넓은 공장을 지어요)`, info: `${Math.round(C.lv[k])} (최대 ${IND_LVCAP[nx]})` });
  if (nx >= 4) out.push({ n: '🎓 교육', ok: nx >= 5 ? C.fac.univ > 0 : C.fac.school + C.fac.middle > 0, need: nx >= 5 ? '첨단 산업에는 대학교가 필요해요' : '기술자를 키울 학교가 필요해요', info: nx >= 5 ? (C.fac.univ ? '대학교 있음' : '대학교 없음') : (C.fac.school + C.fac.middle ? '학교 있음' : '학교 없음') });
  return out;
}

function dayTick() {
  S.day++;
  const zs = tiles.filter(t => isZone(t.type)); zs.sort(() => Math.random() - 0.5);
  let changes = 0;
  for (const t of zs) {
    if (changes > 10) break;
    const d = C.demand[t.type];
    if (!hasRoad(t) || REDEV.has(t.k) || isHist(t)) continue;
    const boost = (t.type === 'ind' && C.nearHwy[t.k] ? 1.7 : 1) * (t.type === 'ind' && has('truckban') && !C.nearHwy[t.k] ? 0.7 : 1) * (has('greenbelt') ? 0.9 : 1) * (C.powerR < 1 || C.waterR < 1 ? 0.3 : 1);
    if (t.lvl === 0) { if (d > -0.15 && Math.random() < (0.22 + 0.4 * Math.max(0, d)) * boost) { t.lvl = 1; t.age = 0; rebuildTile(t.k); dust(tileX(t.i), tileZ(t.j), tileH(t.i, t.j)); changes++; } continue; }
    t.age++;
    if (t.lvl < MAXLV && t.age > 4 + t.lvl * 2 && d > 0.02 && !growBlock(t) && Math.random() < 0.12 * boost) {
      t.lvl++; t.age = 0; rebuildTile(t.k); dust(tileX(t.i), tileZ(t.j), tileH(t.i, t.j)); changes++;
    } else if (d < -0.55 && Math.random() < 0.03) { t.lvl--; rebuildTile(t.k); changes++; }
  }
  S.moods.forEach(m => m.d--); S.moods = S.moods.filter(m => m.d > 0);
  S.bonus.demand *= 0.95;
  C = computeAll();
  // ---- 수입: 세금은 세율·땅값·손님·판로에 따라 달라진다
  const TX = S.taxes || TAX_DEF, L = {};
  L.resTax = C.pop * 0.0215 * TX.res * (0.55 + C.avgLvRes / 110);
  L.comTax = C.jobsC * 0.03 * TX.com * clamp((C.pop + C.tourism * 3) / (C.jobsC * 2.2 + 1), 0.25, 1.15);
  L.indTax = C.jobsI * 0.026 * TX.ind * (C.connected || C.fac.port_cargo ? 1 : 0.55) * (C.fac.port_cargo ? 1.25 : 1);
  L.tour = C.tourism; L.logi = C.logiIncome; L.export = C.exportInc; L.import = -C.importCost;
  L.ticket = (C.leisureTour || 0) * TICKETS[S.ticket ?? 1].fee;
  L.proj = 0; for (const [k, p] of Object.entries(S.projects)) if (p.status === 'done' && PROJECTS[k].daily) L.proj += PROJECTS[k].daily;
  // ---- 지출: 도로·시설 운영비, 주민 서비스(쓰레기·행정), 정책, 대출 이자
  L.roads = -(C.roads * 0.3 + C.rails * 0.4 + C.hwyN * 0.6);
  let facUp = 0; for (const t of tiles) if (FAC[t.type]) { const d = facDept(t.type); facUp += FAC[t.type].upkeep * 1.4 * (d ? (S.budget[d] ?? 100) / 100 : 1); }
  L.fac = -facUp;
  L.service = -(C.pop * 0.05 + (C.jobsC + C.jobsI) * 0.02);
  let polUp = 0; for (const [k, on] of Object.entries(S.policies)) if (on) polUp += POLICIES[k].cost; if (has('filter')) polUp += C.ind * 0.6;
  L.policy = -polUp;
  L.interest = -(S.loan || 0) * (S.loanRate || 0);
  L.transit = -transitUpkeep(C.RS) - pactEffects().up;
  const income = L.resTax + L.comTax + L.indTax + L.tour + L.logi + L.export + L.proj + L.import + L.ticket, upkeep = -(L.roads + L.fac + L.service + L.policy + L.interest);
  for (const k in L) L[k] = Math.round(L[k] * 10) / 10; S.ledger = L;
  const net = Math.round(income - upkeep); S.money += net; S.lastIncome = net;
  if (S.money < 0) { S.debtDays = (S.debtDays || 0) + 1; if (S.debtDays === 1 || S.debtDays % 10 === 0) toast(`🚨 시 금고가 바닥났어요! (빚 ${fmt(-S.money)}) 세금·운영비를 조정하거나 돈을 버는 사업을 시작해요. 빚이 오래가면 주민 만족도가 떨어져요.`, 'bad'); }
  else S.debtDays = 0;
  if (net < 0 && S.money > 0 && S.money < -net * 15 && S.day % 7 === 0) toast(`⚠️ 매일 ${fmt(-net)}씩 적자예요. 이대로면 약 ${Math.floor(S.money / -net)}일 뒤 돈이 떨어져요.`, 'warn');
  for (const [k, p] of Object.entries(S.projects)) if (p.status === 'run') { p.left--; if (p.left <= 0) finishProject(k); }
  problemTick();
  worldEvents();
  checkQuest();
  extDayTick();
  if (S.day >= S.nextQuiz && !modalOpen()) { askQuiz(); S.nextQuiz = S.day + 26 + Math.floor(Math.random() * 12); }
  S.history.push([S.day, C.pop, Math.round(C.rating)]); if (S.history.length > 200) S.history.shift();
  if (S.day % 5 === 0) save(true);
  updateUI();
}

// ---------------------------------------------------------------- 지역 문제
function randTile(f) { const l = tiles.filter(f); return l.length ? l[(Math.random() * l.length) | 0].k : -1; }
const builtRes = t => t.type === 'res' && t.lvl > 0;
const COND = {
  traffic: () => C.pop >= 120 && C.traffic < 60 ? C.congK : -1,
  parking: () => C.com >= 7 && C.fac.parking * 8 < C.com ? randTile(t => t.type === 'com' && t.lvl > 0 && C.cov.parking[t.k] === 0) : -1,
  garbage: () => C.pop > 180 + C.fac.recycle * 300 + S.bonus.garbage ? randTile(builtRes) : -1,
  air: () => C.ind >= 4 && C.polRes > 16 ? (() => { let b = -1, m = 0; tiles.forEach(t => { if (builtRes(t) && C.pol[t.k] > m) { m = C.pol[t.k]; b = t.k; } }); return b; })() : -1,
  noise: () => randTile(t => builtRes(t) && (C.noise[t.k] > 22 || [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => { const n = tileAt(t.i + a, t.j + b); return n && n.type === 'ind' && n.lvl > 0 && n.lvl < 5; }))),
  water: () => C.waterBad > 0 ? randTile(t => t.type === 'water') : -1,
  park: () => C.pop >= 100 && C.parks * 180 < C.pop ? randTile(t => builtRes(t) && C.cov.park[t.k] === 0) : -1,
  school: () => C.pop >= 70 ? randTile(t => builtRes(t) && C.cov.school[t.k] === 0) : -1,
  library: () => C.pop >= 180 && C.avg.library < 0.4 ? randTile(t => builtRes(t) && C.cov.library[t.k] === 0) : -1,
  play: () => C.res >= 12 && C.avg.play < 0.3 ? randTile(t => builtRes(t) && C.cov.play[t.k] === 0) : -1,
  senior: () => C.pop >= 260 && C.fac.senior + C.fac.pavilion === 0 ? randTile(builtRes) : -1,
  hospital: () => C.pop >= 200 && C.avg.hospital < 0.5 ? randTile(t => builtRes(t) && C.cov.hospital[t.k] === 0) : -1,
  crime: () => C.pop >= 120 && (C.avg.police + C.avg.cctv) < 0.45 ? randTile(t => builtRes(t) && C.cov.police[t.k] === 0 && C.cov.cctv[t.k] === 0) : -1,
  fire: () => C.pop >= 100 && C.avg.fire < 0.4 ? randTile(t => builtRes(t) && C.cov.fire[t.k] === 0) : -1,
  jobs: () => C.pop >= 70 && C.pop > C.jobs * 1.35 ? randTile(builtRes) : -1,
  power: () => C.powerR < 0.95 && C.pop >= 60 ? randTile(builtRes) : -1,
  watersup: () => C.waterR < 0.95 && C.pop >= 60 ? randTile(builtRes) : -1,
  market: () => C.com >= 8 && C.demand.com < -0.3 ? randTile(t => t.type === 'com' && t.lvl > 0) : -1,
};
function problemTick() {
  for (const p of [...S.problems]) {
    p.age++;
    if (p.age % 15 === 0 && p.sev < 3) { p.sev++; S.civic -= 2; toast(`${PROBLEMS[p.type].icon} '${PROBLEMS[p.type].name}' 문제가 더 심해졌어요!`, 'bad'); }
    if (p.step < 4 && COND[p.type]() < 0 && p.age > 2) resolveProblem(p, true);
  }
  if (S.day < S.nextProblem || S.problems.length >= 3) return;
  const cand = Object.keys(COND).filter(k => !S.problems.some(p => p.type === k) && (S.cooldown[k] || 0) <= S.day);
  cand.sort(() => Math.random() - 0.5);
  for (const k of cand) { const loc = COND[k](); if (loc >= 0) { addProblem(k, loc); S.nextProblem = S.day + 12 + Math.floor(Math.random() * 8); return; } }
  S.nextProblem = S.day + 3;
}
function addProblem(type, loc) {
  const p = { id: S.nextPid++, type, loc, sev: 1, age: 0, step: 0, causeOK: null, causeAns: null, sol: null, medQ: null, medPick: null, day: S.day };
  S.problems.push(p); makeMarker(p);
  toast(`📮 새 민원: ${PROBLEMS[type].icon} ${PROBLEMS[type].name}`, 'warn'); sfx('alert'); updateUI();
}
function resolveProblem(p, auto = false) {
  S.problems = S.problems.filter(q => q !== p); removeMarker(p);
  S.cooldown[p.type] = S.day + 35;
  if (S.activeBuild === p.id) { S.activeBuild = null; hideBanner(); }
  const D = PROBLEMS[p.type];
  if (auto) { S.civic += 1; toast(`🙂 '${D.name}' 문제가 다른 방법으로 해결됐어요.`, 'good'); updateUI(); return; }
  const stars = 1 + (p.causeOK ? 1 : 0) + (p.medQ === 2 ? 1 : 0);
  const gain = 3 + (p.causeOK ? 2 : 0) + (p.medQ || 0) * 2;
  S.civic = Math.min(100, S.civic + gain); S.moods.push({ v: 4 + stars, d: 12 }); S.solved++;
  const sol = D.sols[p.sol];
  S.report.push({ day: S.day, icon: D.icon, name: D.name, cat: D.cat, cause: p.causeOK, sol: sol.label, med: p.medPick, q: p.medQ, stars });
  const t = tiles[p.loc]; fireworks(tileX(t.i), tileZ(t.j), 4, tileH(t.i, t.j)); sfx('win');
  C = computeAll(); updateUI();
  openModal(`<h2>🎉 문제 해결 성공!</h2><div class="q">${D.icon} ${D.name}</div>
    <div style="font-size:34px;letter-spacing:4px;margin:4px 0 10px">${'⭐'.repeat(stars)}${'☆'.repeat(3 - stars)}</div>
    <div class="kv"><b>원인 찾기</b><span>${p.causeOK ? '✅ 정확하게 찾았어요' : '🔁 다시 공부해 보아요'}</span>
    <b>해결 방법</b><span>${sol.label}</span><b>의견 모으기</b><span>${['😟 주민 의견을 듣지 않았어요', '🙂 다수결로 정했어요', '😄 대화와 타협으로 정했어요'][p.medQ ?? 0]}</span>
    <b>주민 참여 점수</b><span class="up">+${gain}</span></div>
    <div class="fb good">주민들이 "${['시장님 덕분에', '우리가 함께 의논해서', '모두의 의견을 들어서'][p.medQ ?? 0]} 동네가 좋아졌어요!" 라고 말해요.</div>
    <div class="mrow"><button class="btn" data-close>계속하기</button></div>`);
}
const markers = new Map(); const markerMats = {};
function makeMarker(p) {
  const D = PROBLEMS[p.type];
  if (!markerMats[p.type]) markerMats[p.type] = new THREE.SpriteMaterial({ map: emojiTex(D.icon, '#e5484d'), depthTest: false, depthWrite: false });
  const s = new THREE.Sprite(markerMats[p.type]); s.scale.set(2.1, 2.1, 1); s.renderOrder = 10; s.userData.pid = p.id;
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.15, 40), new THREE.MeshBasicMaterial({ color: 0xff4d4d, transparent: true, opacity: 0.8, depthWrite: false }));
  ring.rotation.x = -Math.PI / 2;
  const t = tiles[p.loc]; const g = new THREE.Group(); const y = Math.max(0, tileH(t.i, t.j)); g.position.set(tileX(t.i), y, tileZ(t.j));
  const top = (modelFor(t) && MODEL[modelFor(t)]) ? MODEL[modelFor(t)].top : 1;
  s.position.y = Math.max(3.2, top + 1.8); ring.position.y = 0.18;
  g.add(s, ring); g.userData = { sprite: s, ring, base: s.position.y }; scene.add(g); markers.set(p.id, g);
}
function removeMarker(p) { const g = markers.get(p.id); if (g) { scene.remove(g); g.children[1].geometry.dispose(); markers.delete(p.id); } }

// ---------------------------------------------------------------- 사업 / 목표
function startProject(k) {
  const P = PROJECTS[k]; if (S.money < P.cost) return toast('예산이 부족해요!', 'bad');
  S.money -= P.cost; S.projects[k] = { status: 'run', left: P.days };
  toast(`${P.icon} '${P.name}' 사업을 시작했어요! (${P.days}일)`, 'good'); sfx('build'); updateUI();
}
function finishProject(k) {
  const P = PROJECTS[k], p = S.projects[k]; S.projectsDone++;
  if (P.once) { S.money += P.once; S.moods.push({ v: 6, d: 10 }); p.status = 'cool'; p.until = S.day + P.repeat; } else p.status = 'done';
  if (P.traffic) S.bonus.traffic += P.traffic; if (P.pollution) S.bonus.pollution += P.pollution;
  S.civic += 2; fireworks(0, 0, 6); sfx('win'); toast(`${P.icon} '${P.name}' 사업 완료! ${P.reward}`, 'good');
}
function checkQuest() {
  while (S.quest < QUESTS.length && QUESTS[S.quest].c(C)) { const q = QUESTS[S.quest]; S.money += q.r; S.quest++; toast(`🎯 목표 달성: ${q.t} (+${q.r})`, 'good'); sfx('coin'); }
}

// ---------------------------------------------------------------- vehicles (batched)
// 기본 구성: 일반 세단·SUV 가 가장 많아요(전체의 약 70%)
const VEH = [['v_sedan', 16], ['v_sedan2', 12], ['v_suv', 17], ['v_hatch', 10], ['v_van', 7], ['v_taxi', 6], ['v_pickup', 5], ['v_lux', 5], ['v_coupe', 4], ['v_bike', 3], ['v_truck', 2], ['v_sport', 1.8], ['v_sport2', 1.8], ['v_sport_o', 1.4], ['v_xc90', 5], ['v_charger', 2.5], ['v_911c', 2]];
const cars = [];
const CAR_LEN = { v_bike: 0.32, v_hatch: 0.56, v_sedan: 0.66, v_sedan2: 0.66, v_lux: 0.74, v_sport: 0.66, v_sport_o: 0.66, v_sport2: 0.66, v_coupe: 0.64, v_charger: 0.74, v_xc90: 0.72, v_911c: 0.64, v_taxi: 0.66, v_police: 0.66, v_suv: 0.7, v_pickup: 0.72, v_van: 0.74, v_truck: 1.1, v_mixer: 1.1, v_fire: 1.1, v_tanker: 1.2, v_bus: 1.3, v_container: 1.4, veh_bus: 1.3 };
const carLen = m => CAR_LEN[m] || 0.7;
// 차량 간 거리 유지: 격자(2×2) 공간 해시로 앞차를 찾아 멈추거나 감속해요
const carGrid = new Map();
function buildCarGrid() {
  carGrid.clear(); const put = o => { const k = Math.floor(o.pos.x / 2) + ',' + Math.floor(o.pos.z / 2); let a = carGrid.get(k); if (!a) carGrid.set(k, a = []); a.push(o); };
  for (const c of cars) put(c);
  if (typeof buses !== 'undefined') for (const b of buses) if (b.pos) put(b);
}
const SAFE_GAP = 0.24;   // 멈춰 설 때 앞차와 띄우는 안전거리(차 길이의 약 1/3)
let gapBlocker = null;
// ---- 건널목: 기차가 가까이 오면 '닫힘'
let _xbT = -1, XBUSY = new Set();
const tileOfXZ = (x, z) => tileAt(Math.floor(x / T + N / 2), Math.floor(z / T + N / 2));
// 기차가 덮고 있는 칸들(모든 객차 위치) + 기관차 앞 2칸
function trainTiles(tr, ahead = 2) {
  const out = new Set(); (tr.pts || []).forEach(p => { const t = tileOfXZ(p.x, p.z); if (t) out.add(t.k); });
  out.add(tr.from); if (ahead > 0 || tr.t >= 0.4) out.add(tr.to);   // 정지선(0.38)에 멈춰 선 기차는 다음 칸을 차지하지 않아요
  let a = tr.from, b = tr.to;
  for (let s = 0; s < ahead; s++) { const n = roadNeighbors(b, 'rail').filter(k => k !== a); if (n.length !== 1) break; a = b; b = n[0]; out.add(b); }
  return out;
}
function xingBusy(k) {
  const now = performance.now(); if (now - _xbT > 120) { _xbT = now; XBUSY = new Set();
    for (const tr of trains) for (const k of trainTiles(tr, 2)) if (tiles[k] && tiles[k].xing) XBUSY.add(k); }   // 기차 맨 앞 2칸 전부터 마지막 객차가 빠져나갈 때까지
  return XBUSY.has(k);
}
// ---- 교차로 차례 지키기
const jLock = new Map(); let _jC = null, _jMap = new Map();
function isJunc(k) {
  if (_jC !== C) { _jC = C; _jMap = new Map(); for (const [kk, o] of jLock) if (o.dead) jLock.delete(kk); }
  let v = _jMap.get(k); if (v === undefined) { const t = tiles[k]; v = !!t && t.type === 'road' && roadNeighbors(k).length >= 3; _jMap.set(k, v); }
  return v;
}
const jHolds = (o, k) => !o.dead && (o.to === k || (o.from === k && o.t < 0.55));
function gapAhead(c, fx, fz) { gapBlocker = null; // 같은 차로에서 앞에 있는 차까지 남은 여유 거리 (없으면 Infinity)
  let best = Infinity; const cx = Math.floor(c.pos.x / 2), cz = Math.floor(c.pos.z / 2);
  for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const L = carGrid.get((cx + a) + ',' + (cz + b)); if (!L) continue;
    for (const o of L) { if (o === c) continue; const dx = o.pos.x - c.pos.x, dz = o.pos.z - c.pos.z; const along = dx * fx + dz * fz; if (along <= 0.02 || along > 2.2) continue;
      if (Math.abs(dz * fx - dx * fz) > 0.24) continue; const g = along - ((c.len || 0.7) + (o.len || 0.7)) / 2 - SAFE_GAP; if (g < best) { best = g; gapBlocker = o; } } }
  return best;
}
// 차가 나타나는 곳 둘레(반경 4칸)를 살펴 동네에 맞는 차를 골라요
function areaMix(k) {
  const t0 = tiles[k]; let zone = 0, ind = 0, rich = 0;
  for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) {
    const t = tileAt(t0.i + a, t0.j + b); if (!t) continue; let z = t;
    if (z.type === 'part' && z.ref != null) z = tiles[z.ref];
    if (isZone(z.type) && z.lvl > 0) { zone++; if (z.type === 'ind') ind++; else if (z.lvl >= 5) rich++; else if (z.lvl === 4) rich += 0.35; }
  }
  return { ind: zone ? ind / zone : 0, rich: zone ? rich / zone : 0 };
}
function pickVehicle(k) {
  const A = k != null ? areaMix(k) : { ind: 0, rich: 0 };
  const L = VEH.map(([n, w]) => {
    if (A.rich > 0) {   // 5단계 주거·상업 근처: 고급차·스포츠카 비중 ↑
      if (n === 'v_lux') w *= 1 + A.rich * 16; else if (/^v_(sport|coupe|911c)/.test(n)) w *= 1 + A.rich * 8; else if (n === 'v_xc90') w *= 1 + A.rich * 4; else if (n === 'v_sedan2' || n === 'v_suv') w *= 1 + A.rich * 0.6;
      else if (n === 'v_hatch' || n === 'v_pickup' || n === 'v_bike') w *= 1 - A.rich * 0.6;
    }
    return [n, w];
  });
  if (A.ind > 0) {      // 공업지역: 트럭·탱크로리·컨테이너·레미콘 비중 ↑ (공업지역 한가운데면 절반 가까이)
    const h = A.ind * A.ind * 40 + A.ind * 12; L.forEach(e => { e[1] *= 1 - 0.45 * A.ind; });
    L.push(['v_truck', h * 0.45], ['v_container', h * 0.25], ['v_tanker', h * 0.15], ['v_mixer', h * 0.15], ['v_pickup', A.ind * 6]);
  }
  if (C.fac.police) L.push(['v_police', 1.2]); if (C.fac.fire) L.push(['v_fire', 0.5]);
  // 지금 도로에 이미 많은 차종은 덜, 적은 차종은 더 → 여러 차가 고르게 보여요
  if (cars.length > 8) { const tot = L.reduce((a, b) => a + b[1], 0), cnt = {}; for (const c of cars) cnt[c.model] = (cnt[c.model] || 0) + 1;
    for (const e of L) { const want = e[1] / tot * cars.length, have = cnt[e[0]] || 0; e[1] *= Math.max(0.25, Math.min(2.5, (want + 1) / (have + 1))); } }
  let s = L.reduce((a, b) => a + b[1], 0) * Math.random(); for (const [n, w] of L) { s -= w; if (s <= 0) return n; } return 'v_sedan';
}
function roadNeighbors(k, type = DRIVE) { const ty = Array.isArray(type) ? type : [type]; const t = tiles[k]; const out = []; for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && (ty.includes(n.type) || (n.xing && ty.includes('rail')))) out.push(n.k); } return out; }
const isRailT = t => !!t && (t.type === 'rail' || (t.xing && t.type === 'road'));
// 버스는 노선 버스로만 다녀요(고속도로 고속버스 제외)
function spawnCar() {
  const hw = Math.random() < 0.35 ? tiles.filter(t => t.type === 'hwy') : []; const roadsL = hw.length ? hw : tiles.filter(t => isDrive(t.type)); if (!roadsL.length) return;
  const from = roadsL[(Math.random() * roadsL.length) | 0].k; const nbs = roadNeighbors(from); if (!nbs.length) return;
  if (typeof drawBusy === 'function' && (isDrawB(tiles[from]) && drawBusy(from) || nbs.some(k => isDrawB(tiles[k]) && drawBusy(k)))) return;
  if (tiles[from].xing && xingBusy(from) || nbs.some(k => tiles[k].xing && xingBusy(k))) return;   // 도개교가 열리는 중엔 다리 위·앞에 차를 만들지 않아요
  const model = tiles[from].type === 'hwy' && Math.random() < 0.18 ? pick(Math.random, ['v_truck', 'v_container', 'v_tanker', 'v_bus']) : pickVehicle(from); const big = ['v_truck', 'v_tanker', 'v_container', 'v_mixer', 'v_fire', 'v_bus'].includes(model);
  const c = { fast: Math.random() < 0.5, model, from, to: nbs[(Math.random() * nbs.length) | 0], t: Math.random(), yaw: 0, sp: (big ? 0.7 : 0.95) + Math.random() * 0.45, pos: new V3() };
  c.pos.copy(carTarget(c)); c.yaw = carYaw(c); c.len = carLen(model); c.v = 1; c.wait = 0; c.ghost = 0;
  for (const o of cars) { const dx = o.pos.x - c.pos.x, dz = o.pos.z - c.pos.z; if (dx * dx + dz * dz < Math.pow((c.len + o.len) / 2 + 0.2, 2)) return; } // 빈자리에만 나타나기
  c.col = PAINT_COLORS[(Math.random() * PAINT_COLORS.length) | 0]; c.mname = lodName(model, c.pos, null); c.lt = Math.random() * 0.3;
  c.h = addModel(c.mname, placeMatrix(c.pos.x, c.pos.y, c.pos.z, c.yaw), c.col);
  cars.push(c);
}
function carTarget(c) {
  const a = tiles[c.from], b = tiles[c.to]; const fx = b.i - a.i, fz = b.j - a.j; const lane = a.type === 'hwy' && b.type === 'hwy' ? (c.fast ? 0.32 : 0.68) : 0.3;
  const x = tileX(a.i) + (tileX(b.i) - tileX(a.i)) * c.t - fz * lane, z = tileZ(a.j) + (tileZ(b.j) - tileZ(a.j)) * c.t + fx * lane;
  const onBridge = c.t < 0.5 ? a.bridge : b.bridge;
  return new V3(x, onBridge ? 0.2 : Math.max(0, landH(x, z)) + 0.05, z);
}
function carYaw(c) { const a = tiles[c.from], b = tiles[c.to]; return Math.atan2(-(b.j - a.j), b.i - a.i); }
function updateCars(dt, dt0 = dt) {
  if (!C) return;
  const rush = rushFactor(); const target = Math.min(DEVICE.carCap[GFX.level] || 80, Math.floor((C.pop / 6 + C.jobs / 14) * rush * (C.modes.car / 0.8) + C.hwyN * 0.6), Math.floor((C.roads * 1.3 + C.hwyN * 0.8) * Math.max(1, rush)));
  const tgt = Math.max(target, window.__carMin || 0);   // (테스트용 최소 차량 수)
  if (cars.length < tgt && Math.random() < 0.2) spawnCar();
  if (cars.length > tgt + 2) { const c = cars.pop(); c.dead = true; removeModel(c.h); }
  buildCarGrid();
  for (let q = cars.length - 1; q >= 0; q--) {
    const c = cars[q];
    if (!isDrive(tiles[c.from].type) || !isDrive(tiles[c.to].type)) { c.dead = true; removeModel(c.h); cars.splice(q, 1); continue; }
    // 사거리·삼거리는 한 대씩: 먼저 온 차가 다 빠져나갈 때까지 정지선(칸 경계 앞)에서 기다려요
    let hold = false;
    if (c.ghost <= 0 && isJunc(c.to) && c.t > 0.25) {
      let o = jLock.get(c.to); if (o && o !== c && !jHolds(o, c.to)) { jLock.delete(c.to); o = null; }
      if (!o) jLock.set(c.to, c);
      else if (o !== c && c.t >= 0.36) { hold = true; c.jw = (c.jw || 0) + dt; if (c.jw > 7) { c.jw = 0; c.ghost = 0.9; } }
    }
    let stopT = 0.38;
    if (!hold && isDrawB(tiles[c.to]) && drawBusy(c.to, c.from)) {   // 도개교가 올라가거나(열림 요청) 올라가 있으면 다리 앞에서 멈춰요
      if (c.t < 0.38) hold = true;                                    // 정지선 앞이면 정지선에서
      else if (drawOpen(c.to) && c.t < 0.5) { hold = true; stopT = c.t; }   // 이미 움직이기 시작했으면 다리 칸에 들어가기 전 그 자리에서 즉시 정지
    }
    if (!hold && tiles[c.to].xing && !tiles[c.from].xing && xingBusy(c.to)) {   // 기차가 오면 차단기가 내려가고 차는 건널목 앞에서 멈춰요
      if (c.t < 0.38) hold = true; else if (c.t < 0.5) { hold = true; stopT = c.t; } }
    if (!hold) c.jw = 0;
    const tc = C.tmap[c.to] || 0;
    const A = tiles[c.from], Bt = tiles[c.to]; let fx = Bt.i - A.i, fz = Bt.j - A.j; const fl = Math.hypot(fx, fz) || 1; fx /= fl; fz /= fl;
    if (c.ghost > 0) { c.ghost -= dt; c.v = Math.min(1, c.v + dt); }
    else { const g = gapAhead(c, fx, fz);
      if (g <= 0) { c.v = 0; c.wait += dt;
        // 같은 방향 줄서기에서는 절대 겹치지 않고 기다려요. 엇갈린 교차로 교착일 때만 잠깐 양보받아 지나가요
        const o = gapBlocker, same = o && (() => { const a = tiles[o.from], b = tiles[o.to]; return (b.i - a.i) * fx + (b.j - a.j) * fz > 0.5; })();
        if (c.wait > (same ? 9 : 1.6)) { c.ghost = same ? 0 : 0.9; c.wait = same ? 6 : 0; } }
      else { c.wait = 0; const want = Math.min(1, g / 0.8); c.v = want < c.v ? want : c.v + (want - c.v) * (1 - Math.exp(-3 * dt)); } }
    if (hold) { c.v = 0; c.ghost = 0; c.t = Math.min(c.t, stopT); }
    else c.t += c.v * dt * c.sp * 1.15 / (1 + tc * 0.9 * rushFactor()) * (tiles[c.to].type === 'hwy' ? (has('highspeed') ? 2.5 : 1.9) : 1);
    if (c.t >= 1) {
      const n1 = roadNeighbors(c.to).filter(k => k !== c.from); const opts = n1.length ? n1 : roadNeighbors(c.to);
      if (!opts.length) { c.t = 1; continue; }
      c.from = c.to; c.to = opts[(Math.random() * opts.length) | 0]; c.t = 0;
    }
    c.pos.lerp(carTarget(c), 1 - Math.exp(-10 * dt));
    let yt = carYaw(c), d = yt - c.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); c.yaw += d * (1 - Math.exp(-9 * dt));
    const mtx = placeMatrix(c.pos.x, c.pos.y, c.pos.z, c.yaw);
    if ((c.lt -= dt0) <= 0) { c.lt = 0.3; const want = lodName(c.model, c.pos, c.mname); if (want !== c.mname) { removeModel(c.h); c.h = addModel(want, mtx, c.col); c.mname = want; } }   // 멀면 가벼운 모델
    setModelMatrix(c.h, mtx);
  }
}
// ---------------------------------------------------------------- trains
const trains = [];
function railNetworkOK() { return C && C.rails >= 4 && tiles.some(t => t.type === 'station' && stationDir(t) !== null); }
function spawnTrain() {
  const st = tiles.filter(t => t.type === 'station' && stationDir(t) !== null); if (!st.length) return;
  const s = st[(Math.random() * st.length) | 0]; const r0 = tiles.find(t => t.type === 'rail' && Math.abs(t.i - s.i) + Math.abs(t.j - s.j) === 1); if (!r0) return;
  const nbs = roadNeighbors(r0.k, 'rail'); const to = nbs.length ? nbs[0] : r0.k;
  const tr = { from: r0.k, to, t: 0, trail: [], dist: 0, cars: [], sp: 1.3, lt: 0 };
  // KTX-I 편성: 동력차 + 객차 2량 + 뒤쪽 동력차(반대 방향). 차량 GLB 가 없으면 예전 3량 기차
  const ktx = !!MODEL.v_ktx_pc && !!MODEL.v_ktx_coach;
  tr.spec = ktx ? TRAIN_KTX : TRAIN_OLD;
  tr.names = tr.spec.map(c => lodName(c.m, trainPos(tr), null));
  tr.names.forEach(n => tr.cars.push(addModel(n, placeMatrix(0, -50, 0))));
  trains.push(tr);
}
// 차량 길이(게임 단위)에 맞춘 편성: off = 맨 앞 차 중심에서 뒤로 떨어진 거리, flip = 반대 방향
const TRAIN_OLD = [{ m: 'v_train', off: 0 }, { m: 'v_car', off: 1.85 }, { m: 'v_car', off: 3.7 }];
const TRAIN_KTX = (() => { const PC = 2.08, CO = 1.72, G = 0.07; const o1 = PC / 2 + G + CO / 2, o2 = o1 + CO + G, o3 = o2 + CO / 2 + G + PC / 2;
  return [{ m: 'v_ktx_pc', off: 0 }, { m: 'v_ktx_coach', off: o1 }, { m: 'v_ktx_coach', off: o2 }, { m: 'v_ktx_pc', off: o3, flip: true }]; })();
function trainSign(tr, st) {
  if (!tr.sign) { const c = document.createElement('canvas'); c.width = 256; c.height = 80; const g = c.getContext('2d');
    g.fillStyle = 'rgba(30,110,220,.95)'; g.beginPath(); g.roundRect(4, 6, 248, 68, 22); g.fill(); g.fillStyle = '#fff'; g.font = 'bold 36px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('🚉 정차 중', 128, 42);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tr.sign = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, depthTest: false, transparent: true })); tr.sign.scale.set(2, 0.62, 1); tr.sign.renderOrder = 12; scene.add(tr.sign); }
  tr.sign.visible = true; tr.sign.position.set(tileX(st.i), (st.y || 0) + 2.6, tileZ(st.j));
  // 손님 오르내리기: 역과 기차 사이에 작은 점들이 오가요
  if (typeof spawnP === 'function') for (let q = 0; q < 10; q++) { const a = tiles[tr.to]; const f = Math.random(); spawnP(tileX(st.i) + (tileX(a.i) - tileX(st.i)) * f, 0.25, tileZ(st.j) + (tileZ(a.j) - tileZ(st.j)) * f, 0.08, 0.3, 0, 1.4, 0.2, { r: 1, g: 0.85, b: 0.5, a: 0.9 }, 0.3); }
}
function trainPos(tr) { const a = tiles[tr.from], b = tiles[tr.to]; const x = tileX(a.i) + (tileX(b.i) - tileX(a.i)) * tr.t, z = tileZ(a.j) + (tileZ(b.j) - tileZ(a.j)) * tr.t; const br = tr.t < 0.5 ? a.bridge : b.bridge; return new V3(x, br ? 0.2 : Math.max(0, landH(x, z)) + 0.07, z); }
// 역 정차: 역 바로 옆 철로 칸 → 역
let _stC = null, STOPS = new Map();
function refreshStations() {
  if (_stC === C) return; _stC = C; STOPS = new Map(); window.__STOPS = STOPS;
  for (const t of tiles) if (t.type === 'station') {
    const d = stationDir(t); if (d === null) continue;
    for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && n.type === 'rail') STOPS.set(n.k, t.k); }
    // 철로를 나중에 놓아도 승강장이 철로 쪽을 보도록 다시 돌려요
    if (t.h && Math.abs((t.ry || 0) - d) > 1e-3) { t.ry = d; setModelMatrix(t.h, placeMatrix(tileX(t.i), t.y || 0, tileZ(t.j), d)); }
  }
}
function updateTrains(dt, dt0 = dt) {
  refreshStations();
  const want = railNetworkOK() ? Math.min(2, Math.max(1, (C.fac.station / 2) | 0)) : 0;
  if (trains.length < want && (trains.length === 0 || Math.random() < 0.01)) spawnTrain();
  while (trains.length > want) { const tr = trains.pop(); tr.cars.forEach(removeModel); if (tr.sign) scene.remove(tr.sign); }
  for (let q = trains.length - 1; q >= 0; q--) {
    const tr = trains[q];
    if (!isRailT(tiles[tr.from]) || !isRailT(tiles[tr.to])) { tr.cars.forEach(removeModel); if (tr.sign) scene.remove(tr.sign); trains.splice(q, 1); continue; }
    // 역에 다가가면 천천히 → 멈춰 손님을 태우고(잠시 쉼) → 다시 천천히 출발
    if (tr.v == null) tr.v = 1;
    if (tr.dwell > 0) { tr.dwell -= dt; tr.v = 0; if (tr.dwell <= 0) { tr.v = 0.05; if (tr.sign) tr.sign.visible = false; } }
    else {
      const stopAhead = STOPS.has(tr.to) && (tr.lastStop !== tr.to || tr.dist - (tr.stopD || 0) > 3);
      const want = stopAhead ? Math.max(0.12, Math.min(1, (1 - tr.t) * 1.8)) : 1;
      tr.v = want < tr.v ? want : Math.min(want, tr.v + dt * 0.6);
    }
    // 도개교가 올라가려 하거나 올라가 있으면 다리 앞에서 멈춰요(이미 다리 위면 그대로 건너가요)
    tr.bridgeHold = false;
    if (typeof drawBusy === 'function' && isDrawB(tiles[tr.to]) && drawBusy(tr.to, tr.from)) {
      if (tr.t < 0.4) { tr.bridgeHold = true; tr.v = Math.min(tr.v, Math.max(0, (0.38 - tr.t) * 2.2)); if (tr.t >= 0.37) tr.v = 0; }
      else if (drawOpen(tr.to) && tr.t < 0.5) { tr.bridgeHold = true; tr.v = 0; }
    }
    tr.t += dt * tr.sp * tr.v;
    if (tr.t >= 1 && STOPS.has(tr.to) && (tr.lastStop !== tr.to || tr.dist - (tr.stopD || 0) > 3)) {
      tr.t = 1; tr.lastStop = tr.to; tr.stopD = tr.dist; tr.dwell = 3.2; tr.v = 0; trainSign(tr, tiles[STOPS.get(tr.to)]);
    }
    if (tr.t >= 1 && !(tr.dwell > 0)) {
      const n1 = roadNeighbors(tr.to, 'rail').filter(k => k !== tr.from); const opts = n1.length ? n1 : roadNeighbors(tr.to, 'rail');
      if (!opts.length) { tr.t = 1; } else { tr.from = tr.to; tr.to = opts[(Math.random() * opts.length) | 0]; tr.t = 0; }
    }
    const p = trainPos(tr); const last = tr.trail[tr.trail.length - 1];
    if (!last || last.p.distanceTo(p) > 0.04) { tr.dist += last ? last.p.distanceTo(p) : 0; tr.trail.push({ p, d: tr.dist }); if (tr.trail.length > 400) tr.trail.shift(); }
    const spec = tr.spec || TRAIN_OLD, lodNow = (tr.lt -= dt0) <= 0; if (lodNow) tr.lt = 0.3; const pts = [];
    tr.cars.forEach((h, ci) => {
      const sp = spec[ci] || spec[spec.length - 1], want = tr.dist - sp.off; let a = null, b = null, ai = -1;
      for (let k = tr.trail.length - 1; k > 0; k--) if (tr.trail[k - 1].d <= want) { a = tr.trail[k - 1]; b = tr.trail[k]; ai = k - 1; break; }
      if (!a) { setModelMatrix(h, placeMatrix(0, -50, 0)); return; }
      const f = (want - a.d) / Math.max(0.0001, b.d - a.d); const pos = a.p.clone().lerp(b.p, f);
      // 차체 방향: 차 길이의 앞뒤(대차 위치) 두 점을 이어서 — 긴 KTX 차체가 굽은 길에서 자연스럽게 돌아요
      const half = sp.m === 'v_ktx_pc' ? 0.7 : sp.m === 'v_ktx_coach' ? 0.62 : 0.32;
      const at = (d) => { for (let k = ai + 1; k < tr.trail.length; k++) if (tr.trail[k].d >= d) return tr.trail[k].p; return tr.trail[tr.trail.length - 1].p; };
      const pf = at(want + half), pb = (() => { for (let k = ai; k >= 0; k--) if (tr.trail[k].d <= want - half) return tr.trail[k].p; return tr.trail[0].p; })();
      const dir = pf.clone().sub(pb); if (dir.lengthSq() < 1e-8) dir.copy(b.p).sub(a.p);
      const mtx = placeMatrix(pos.x, pos.y, pos.z, Math.atan2(-dir.z, dir.x) + (sp.flip ? Math.PI : 0));
      if (lodNow) { const nm = lodName(sp.m, pos, tr.names[ci]); if (nm !== tr.names[ci]) { removeModel(h); h = tr.cars[ci] = addModel(nm, mtx); tr.names[ci] = nm; } }
      setModelMatrix(h, mtx);
      // 건널목·도개교 판정용: 차 중심과 앞뒤 끝(긴 KTX 꼬리가 건널목을 다 지나야 차단기가 올라가요)
      const L2 = sp.m === 'v_ktx_pc' ? 1.04 : sp.m === 'v_ktx_coach' ? 0.86 : 0.88;
      pts.push(pos, at(want + L2), (() => { for (let k = ai; k >= 0; k--) if (tr.trail[k].d <= want - L2) return tr.trail[k].p; return tr.trail[0].p; })());
    });
    tr.pts = pts;
  }
}

// ---------------------------------------------------------------- 시간(시계)·러시아워
function hourNow() { const phase = (gameTime / (DAY_SEC * 5) + 0.15) % 1; return (phase * 24 + 6) % 24; }
function rushFactor() { const h = hourNow(); if ((h >= 7 && h < 9.5) || (h >= 17 && h < 19.5)) return 1.6; if (h >= 23 || h < 5) return 0.4; return 1; }

// ---------------------------------------------------------------- 세계 이벤트: 재난·하천 정비·자문·일지
const fires = [];
let floodT = 0;
function builtTile(t) { return (isZone(t.type) && t.lvl > 0) || (FAC[t.type] && !['land', 'rural'].includes(FAC[t.type].cat) && !t.type.startsWith('tree')); }
function damageTile(t) {
  if (isZone(t.type) && t.lvl > 0) { t.lvl = Math.max(0, t.lvl - 1); t.age = 0; }
  else if (FAC[t.type]) { t.type = 'grass'; t.lvl = 0; }
  rebuildTile(t.k, false); S.damage++;
  for (let q = 0; q < 20; q++) spawnP(tileX(t.i) + (Math.random() - 0.5) * 1.6, tileH(t.i, t.j) + 0.3, tileZ(t.j) + (Math.random() - 0.5) * 1.6, (Math.random() - 0.5), 0.8 + Math.random(), (Math.random() - 0.5), 1.5, 0.7, { r: .45, g: .42, b: .4, a: 0.7 }, 0.8);
}
function nearType(t, types, r) { for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) { const n = tileAt(t.i + di, t.j + dj); if (n && types.includes(n.type)) return true; } return false; }
function floodEvent() {
  const prot = S.riverMode === 'levee' ? 0.3 : S.riverMode === 'eco' ? 0.6 : 1;
  const deforest = 1 + C.slopeDev * 0.03 + Math.max(0, 0.5 - C.forestR) * 1.2 - (has('greenbelt') ? 0.2 : 0);
  const wet = Math.max(0.5, 1 - C.fac.wetland * 0.1);
  const risk = tiles.filter(t => builtTile(t) && !tileLocked(t.i, t.j) && tileH(t.i, t.j) < 0.6 && nearType(t, ['water'], 1));
  let hit = [], saved = 0;
  for (const t of risk) { if (nearType(t, ['levee'], 3)) { saved++; continue; } if (Math.random() < 0.4 * prot * deforest * wet) hit.push(t); else saved++; }
  const slide = [];
  if (C.slopeDev > 0) for (const t of tiles) if (builtTile(t) && !tileLocked(t.i, t.j) && !tileFlat(t.i, t.j) && Math.random() < 0.25 * (has('greenbelt') ? 0.5 : 1)) slide.push(t);
  hit.slice(0, 8).forEach(damageTile); slide.slice(0, 3).forEach(damageTile);
  floodT = 9; sfx('alert');
  S.civic -= Math.min(4, hit.length * 0.5); S.money -= (hit.length + slide.length) * 60;
  C = computeAll(); updateUI();
  showEvent(`<h2>🌧️ 집중호우가 내렸어요!</h2>
    <div class="kv"><b>홍수 피해</b><span>${hit.length}곳 (수리비 💰${hit.length * 60})</span><b>산사태 피해</b><span>${slide.length}곳</span><b>지켜 낸 곳</b><span>${saved}곳</span></div>
    <div class="fb mid">🔎 <b>왜 피해가 생겼을까요?</b><br>
    ${risk.length ? '• 강가의 낮은 땅에 건물을 지었어요. 물이 넘치면 먼저 잠겨요.<br>' : ''}
    ${C.slopeDev > 0 ? `• 비탈의 숲을 없애고 개발한 곳(${Math.round(C.slopeDev)}곳)은 흙이 쉽게 무너져요.<br>` : ''}
    ${C.forestR < 0.5 ? '• 숲과 녹지가 줄어들어 빗물을 머금지 못했어요.<br>' : ''}
    ${S.riverMode === 'levee' || S.riverMode === 'eco' ? `• 하천 정비 방식(${S.riverMode === 'levee' ? '콘크리트 제방' : '생태 하천'})이 피해를 줄였어요.<br>` : ''}
    ${C.fac.levee ? '• 🧱제방이 주변을 지켰어요.<br>' : ''}${C.fac.wetland ? '• 🐸생태 습지가 빗물을 저장해 줬어요.<br>' : ''}</div>
    <div class="fb good">💡 환경을 개발할 때는 편리함과 함께 <b>환경에 미치는 영향</b>도 생각해야 해요. 강가에는 제방이나 습지를, 비탈에는 숲을 남겨 두세요.</div>
    <div class="mrow"><button class="btn" data-close>알겠어요</button></div>`);
}
function fireEvent() {
  const cand = tiles.filter(t => builtTile(t) && !tileLocked(t.i, t.j) && !fires.some(f => f.k === t.k));
  if (!cand.length) return; const t = cand[(Math.random() * cand.length) | 0];
  const covered = C.cov.fire[t.k] > 0;
  fires.push({ k: t.k, t: covered ? 3 : 7, covered });
  toast(covered ? `🔥 불이 났어요! 🚒 소방서가 출동했어요.` : `🔥 불이 났어요! 근처에 소방서가 없어서 위험해요!`, covered ? 'warn' : 'bad'); sfx('alert');
}
function updateFires(dt) {
  for (let q = fires.length - 1; q >= 0; q--) {
    const f = fires[q], t = tiles[f.k]; f.t -= dt;
    const y = tileH(t.i, t.j) + (modelFor(t) && MODEL[modelFor(t)] ? MODEL[modelFor(t)].top * 0.6 : 0.6);
    for (let s = 0; s < 3; s++) spawnP(tileX(t.i) + (Math.random() - 0.5) * 1.2, y, tileZ(t.j) + (Math.random() - 0.5) * 1.2, (Math.random() - 0.5) * 0.3, 1.2 + Math.random(), (Math.random() - 0.5) * 0.3, 0.8, 0.45, Math.random() < 0.5 ? { r: 1, g: .45, b: .1, a: 0.9 } : { r: .35, g: .33, b: .32, a: 0.6 }, 0.6);
    if (f.t <= 0) { fires.splice(q, 1); if (f.covered) toast('🚒 소방관이 불을 껐어요. 피해가 없어요!', 'good'); else { damageTile(t); toast('🔥 건물이 불에 탔어요. 🚒소방서를 지어 안전을 지켜요.', 'bad'); C = computeAll(); updateUI(); } }
  }
}
function riverEvent() {
  S.riverMode = 'asked'; const prevSpeed = speed; setSpeed(0);
  showEvent(`<h2>🏞️ 우리 시의 하천을 어떻게 정비할까요?</h2>
    <p style="line-height:1.6">도시가 커지면서 강가에 사는 사람이 많아졌어요. 홍수를 막고 강을 이용하는 방법을 정해야 해요. (자연환경을 <b>이용하고 개발</b>하는 선택이에요.)</p>
    <div class="bubble"><div class="face">👷</div><div class="txt"><b>건설 회사 대표</b>튼튼한 콘크리트 제방을 쌓으면 홍수를 확실히 막고 강가에 땅도 더 생겨요!</div></div>
    <div class="bubble r"><div class="face">🧑‍🔬</div><div class="txt"><b>생태 연구원</b>물길을 자연스럽게 살리고 습지와 산책로를 만들면 물고기와 새가 살고, 주민들도 쉴 수 있어요.</div></div>
    <button class="opt" data-river="levee"><b>🧱 콘크리트 제방 정비</b> (💰600)<br><span style="font-size:13px;color:var(--sub)">👍 홍수 위험 크게↓ · 👎 환경 -4, 강가 땅값↓, 생물 서식지 감소</span></button>
    <button class="opt" data-river="eco"><b>🌿 생태 하천 복원</b> (💰1,000)<br><span style="font-size:13px;color:var(--sub)">👍 환경 +4, 강가 땅값↑, 수질↑, 홍수 위험↓ · 👎 돈이 더 들고 홍수를 완전히 막지는 못해요</span></button>
    <button class="opt" data-river="none"><b>⏸ 지금은 그대로 두기</b><br><span style="font-size:13px;color:var(--sub)">홍수가 나면 피해가 클 수 있어요</span></button>`, () => { setSpeed(prevSpeed || 1); if (S.riverMode === 'asked') { S.riverMode = null; S.riverAskAt = S.day + 30; } });
  $('#modal').onclick = e => { const b = e.target.closest('[data-river]'); if (!b) return; const m = b.dataset.river;
    if (m === 'none') { S.riverMode = null; S.riverAskAt = S.day + 40; closeModal(); return; }
    const cost = m === 'levee' ? 600 : 1000; if (S.money < cost) { toast('예산이 부족해요!', 'bad'); return; }
    S.money -= cost; S.riverMode = m; S.report.push({ day: S.day, icon: '🏞️', name: '하천 정비 방식 결정', cat: '환경', cause: true, sol: m === 'levee' ? '콘크리트 제방' : '생태 하천 복원', med: '건설 회사와 생태 연구원의 의견을 비교했어요', q: 1, stars: 2 });
    flatDirty = true; buildBanks(); C = computeAll(); updateUI(); closeModal(); fireworks(0, 0, 3); toast(m === 'levee' ? '🧱 콘크리트 제방을 쌓았어요.' : '🌿 생태 하천으로 복원했어요!', 'good'); };
}
function journalPush() {
  S.journal.push({ day: S.day, pop: C.pop, natural: Math.round(C.forestR * 100), water: Math.round(C.waterQ), air: Math.round(C.avgPolAll), built: tiles.filter(t => !tileLocked(t.i, t.j) && builtTile(t)).length, food: C.foodOut, env: Math.round(C.env) });
  if (S.journal.length > 80) S.journal.shift();
}
function worldEvents() {
  if (S.day % 10 === 0 || !S.journal.length) journalPush();
  if (!S.riverMode && NATURAL.size && C.pop >= 220 && S.day >= (S.riverAskAt || 0) && !modalOpen()) riverEvent();
  if (S.disasters && S.day >= S.nextDisaster && C.pop >= 80 && !modalOpen()) {
    const wet = ['spring', 'summer'].includes(MAPOPT.season) ? 0.5 : 0.35;
    if (Math.random() < wet) floodEvent(); else fireEvent();
    S.nextDisaster = S.day + 22 + Math.floor(Math.random() * 18);
  }
  if (S.day >= S.nextAdvice) { const a = advise(); if (a.length) { const m = a[(Math.random() * Math.min(3, a.length)) | 0]; toast(`${ADVISORS[m.who].face} <b>${ADVISORS[m.who].name}</b>: ${m.msg}`, ''); } S.nextAdvice = S.day + 11 + Math.floor(Math.random() * 6); }
}
function advise() {
  const out = [], c = C;
  if (c.avgPolAll > 14) out.push({ who: 'env', w: 3, msg: '공장 연기 때문에 공기가 나빠요. 공장 오염 저감 장치 정책이나 숲을 늘려 주세요.' });
  if (c.avgNoise > 18) out.push({ who: 'env', w: 3, msg: '도로와 공장 소음이 커요. 가로수를 심거나 대형 트럭 통행 금지를 생각해 보세요.' });
  if (c.waterQ < 70) out.push({ who: 'env', w: 4, msg: `강물이 더러워지고 있어요(수질 ${Math.round(c.waterQ)}). 하수 처리장이나 생태 습지가 필요해요.` });
  if (c.forestR < 0.4) out.push({ who: 'env', w: 3, msg: '숲과 녹지가 많이 줄었어요. 녹지 보전 조례를 만들면 어떨까요?' });
  if (c.slopeDev > 3) out.push({ who: 'env', w: 2, msg: '비탈을 많이 개발했어요. 비가 많이 오면 산사태가 날 수 있어요.' });
  if (S.lastIncome < 0) out.push({ who: 'econ', w: 5, msg: '하루 수입보다 지출이 많아요! 부서 예산을 줄이거나 사업을 유치해요.' });
  if (c.unemp > 0.15) out.push({ who: 'econ', w: 4, msg: '일자리가 부족해요. 공업지구를 늘리면 일자리와 세금이 늘어요.' + (c.avgPolAll > 10 ? ' (환경 자문관은 반대하겠지만요!)' : '') });
  if (!c.connected && c.pop > 150) out.push({ who: 'econ', w: 3, msg: '이웃 도시와 이어지는 고속도로나 철도가 없어서 물건을 팔 수 없어요.' });
  if (c.foodSurplus < 0 && c.pop > 150) out.push({ who: 'econ', w: 2, msg: `먹을거리가 ${-c.foodSurplus}만큼 부족해서 이웃 지역에서 사 와요. 논·밭·어촌을 만들어 볼까요?` });
  if (c.powerR < 1.1 && c.pop > 50) out.push({ who: 'econ', w: 4, msg: `전기가 ${c.powerR < 1 ? '부족해요' : '거의 다 찼어요'}! (${c.powerDem}/${c.powerSup}) 발전소가 필요해요.` });
  if (c.waterR < 1.1 && c.pop > 50) out.push({ who: 'econ', w: 4, msg: `수돗물이 ${c.waterR < 1 ? '부족해요' : '거의 다 찼어요'}! (${c.waterDem}/${c.waterSup}) 정수장·취수장을 지어요.` });
  if (c.avg.fire < 0.5 && c.pop > 100) out.push({ who: 'safety', w: 4, msg: '소방서가 닿지 않는 집이 많아요. 불이 나면 크게 번질 수 있어요.' });
  if (c.avg.police + c.avg.cctv < 0.6 && c.pop > 100) out.push({ who: 'safety', w: 3, msg: '밤길이 어두운 곳이 많아요. 경찰서나 가로등·CCTV가 필요해요.' });
  if (!(S.riverMode === 'levee' || S.riverMode === 'eco') && NATURAL.size && c.pop > 150) out.push({ who: 'safety', w: 3, msg: '강가에 홍수 대비가 없어요. 제방을 쌓거나 하천 정비를 해야 해요.' });
  if (out.length === 0) out.push({ who: 'econ', w: 1, msg: '도시가 잘 운영되고 있어요! 지역 홍보로 관광객을 불러 볼까요?' });
  return out.sort((a, b) => b.w - a.w);
}
