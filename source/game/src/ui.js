// ===================== UI · 입력 · 루프 =====================
const $ = s => document.querySelector(s);
const fmt = n => Math.round(n).toLocaleString('ko-KR');
let tool = TOOLS[0], speed = 1, viewMode = 'none', acc = 0, gameTime = 0, running = false, sideTab = 'prob';

// ---------- sound ----------
let AC = null;
function sfx(kind) {
  try {
    if (!AC) AC = new (window.AudioContext || window.webkitAudioContext)();
    const seq = { build: [[520, .05], [780, .07]], coin: [[880, .06], [1320, .1]], alert: [[440, .1], [330, .14]], win: [[523, .1], [659, .1], [784, .1], [1046, .2]], bad: [[220, .2]], click: [[660, .03]] }[kind] || [[600, .05]];
    let t = AC.currentTime;
    for (const [f, d] of seq) { const o = AC.createOscillator(), g = AC.createGain(); o.type = 'triangle'; o.frequency.value = f; g.gain.setValueAtTime(0.06, t); g.gain.exponentialRampToValueAtTime(0.001, t + d + 0.05); o.connect(g).connect(AC.destination); o.start(t); o.stop(t + d + 0.06); t += d; }
  } catch (e) { }
}

// ---------- toast / modal ----------
function toast(msg, kind = '') {
  const d = document.createElement('div'); d.className = 'toast ' + kind; d.innerHTML = msg; $('#toasts').appendChild(d);
  setTimeout(() => { d.style.transition = 'opacity .4s'; d.style.opacity = 0; setTimeout(() => d.remove(), 400); }, 3200);
  while ($('#toasts').children.length > 4) $('#toasts').firstChild.remove();
}
let modalOnClose = null;
function openModal(html, onClose = null) {
  $('#modal').innerHTML = `<button class="x" data-close>✕</button>` + html;
  $('#modalBg').style.display = 'flex'; modalOnClose = onClose;
  $('#modal').scrollTop = 0;
}
function closeModal() { $('#modalBg').style.display = 'none'; const f = modalOnClose; modalOnClose = null; if (f) f(); }
const modalOpen = () => $('#modalBg').style.display === 'flex';
$('#modalBg').addEventListener('click', e => { if (e.target.id === 'modalBg' || e.target.closest('[data-close]')) closeModal(); });

// ---------- toolbar ----------
// 그림 아이콘(아틀라스): key 가 있으면 그림, 없으면 원래 이모지. 정사각형이 아닌 그림은 비율을 지켜 칸 안에 맞춰 넣었어요
function ico(key, emo) {
  const p = ICON_ATLAS.pos[key]; if (!p) return emo;
  const { C, R } = ICON_ATLAS;
  return `<i class="ic" style="background-position:${(p[0] / (C - 1) * 100).toFixed(3)}% ${(p[1] / (R - 1) * 100).toFixed(3)}%;background-size:${C * 100}% ${R * 100}%"></i>`;
}
function renderTools() {
  $('#tools').innerHTML = TOOLS.map(t => `<button class="tool ${toolGroupOn(t) ? 'on' : ''}" data-id="${t.id}" ${t.zone ? `data-z="${t.zone}"` : ''} title="${t.name}">${ico('t_' + t.id, t.icon)}<span>${t.name}</span></button>`).join('');
}
function toolGroupOn(t) {
  if (t.kind !== 'group') return tool.id === t.id;
  if ((t.group === 'rural' || t.group === 'landmark') && tool.kind === 'fac') return FAC[tool.fac].cat === t.group;
  if (t.group === 'deco') return tool.kind === 'deco'; if (t.group === 'terra') return tool.kind === 'terra'; if (t.group === 'transit' && (tool.kind === 'hwy' || tool.kind === 'route' || tool.kind === 'tram')) return true;
  return tool.kind === 'fac' && FAC[tool.fac].cat === t.group;
}
$('#tools').addEventListener('click', e => {
  const b = e.target.closest('.tool'); if (!b) return; sfx('click');
  const t = TOOLS.find(x => x.id === b.dataset.id);
  if (t.kind === 'group') { showFlyout(t.group); return; }
  hideFlyout(); setTool(t);
});
const GROUP_TITLE = { leisure: '🎢 레저 시설 (관광객을 불러요 · 계절을 타요)', rural: '🌾 촌락 (자연환경을 이용해요)', landmark: '🗼 지역 명소 (한 곳씩만)', land: '🌳 조경 꾸미기', pub: '🏛️ 공공시설', transit: '🚇 대중교통', deco: '💡 거리 꾸미기 (도로 위에 설치)', terra: '⛰️ 지형 만들기' };
function showFlyout(group) {
  const f = $('#flyout');
  if (f.style.display === 'block' && f.dataset.g === group) return hideFlyout();
  let items;
  if (group === 'deco') items = Object.entries(DECO).map(([k, v]) => ({ k: 'deco:' + k, v, on: tool.deco === k }));
  else if (group === 'terra') items = Object.entries(TERRA).map(([k, v]) => ({ k: 'terra:' + k, v, on: tool.op === k }));
  else items = Object.entries(FAC).filter(([, v]) => v.cat === group).map(([k, v]) => ({ k: 'fac:' + k, v, on: tool.fac === k }));
  if (group === 'transit') { items.unshift({ k: 'hwy:hwy', v: HWY, on: tool.kind === 'hwy' });
    items.push({ k: 'rt:bus', v: { icon: '🗺️', name: '버스 노선 만들기', cost: 0, desc: '정류장을 차례로 눌러 버스 노선을 만들어요.' }, on: tool.kind === 'route' && tool.mode === 'bus' });
    items.push({ k: 'rt:sub', v: { icon: '〰️', name: '지하철 노선 잇기', cost: 80, desc: '지하철역을 차례로 눌러 땅속 터널로 이어요. (1칸 💰80)' }, on: tool.kind === 'route' && tool.mode === 'sub' });
    items.push({ k: 'tram:tram', v: { icon: '🚋', name: '트램 선로', cost: 30, desc: '도로 위에 트램 선로를 깔아요.' }, on: tool.kind === 'tram' }); }
  f.dataset.g = group;
  f.innerHTML = `<h4>${GROUP_TITLE[group]}</h4><div class="grid">${items.map(({ k, v, on }) => `<button class="fitem ${on ? 'on' : ''}" data-f="${k}" title="${v.desc}">${ico(k.startsWith('fac:') ? 'f_' + k.slice(4) : k.startsWith('deco:') ? 'd_' + k.slice(5) : k === 'hwy:hwy' ? 'f_hwy' : k === 'tram:tram' ? 'f_tram' : k.startsWith('rt:') ? 'r_' + k.slice(3) : '', v.icon)}<b>${v.name}</b><i>💰${fmt(v.cost)}</i></button>`).join('')}</div>`
    + (group === 'deco' ? '<p class="fnote">도로 칸을 끌어서 고르면 길 양쪽에 설치돼요.</p>' : group === 'terra' ? '<p class="fnote">건물은 평평한 땅에만 지을 수 있어요. 숲·풍력 발전기는 비탈에도 OK!</p>' : '');
  f.style.display = 'block';
  const top = $('#tools').querySelector(`[data-id="${group}"]`).getBoundingClientRect().top; 
}
function hideFlyout() { $('#flyout').style.display = 'none'; }
$('#flyout').addEventListener('click', e => {
  const b = e.target.closest('.fitem'); if (!b) return; sfx('click');
  const [kind, key] = b.dataset.f.split(':');
  if (kind === 'fac') setTool({ id: 'fac_' + key, kind: 'fac', fac: key });
  if (kind === 'deco') setTool({ id: 'deco_' + key, kind: 'deco', deco: key });
  if (kind === 'terra') setTool({ id: 'terra_' + key, kind: 'terra', op: key });
  if (kind === 'hwy') setTool({ id: 'hwy', kind: 'hwy' });
  if (kind === 'rt') { routeDraft = null; setTool({ id: 'route_' + key, kind: 'route', mode: key }); }
  if (kind === 'tram') setTool({ id: 'tram', kind: 'tram' });
  hideFlyout();
});
function setTool(t) {
  if (typeof PEND !== 'undefined' && PEND.length) { PEND = []; touchHideConfirm(); setTimeout(updatePreview, 0); }
  if (typeof routeDraft !== 'undefined' && routeDraft && t.kind !== 'route') { tool = t; finishRoute(); }
  tool = t; renderTools();
  const placing = t.kind !== 'inspect';
  controls.mouseButtons.LEFT = placing ? null : THREE.MOUSE.PAN;
  controls.touches.ONE = placing ? null : THREE.TOUCH.PAN;
  gridLines.material.opacity = placing ? 0.32 : 0.12;
  let h = '';
  if (t.kind === 'inspect') h = '🔍 땅이나 건물을 눌러 정보를 보세요. 끌어서 지도를 움직여요. 빨간 표시(📮)는 주민 민원이에요!';
  else if (t.kind === 'road') h = '🛣️ 도로: 끌어서 길게 놓아요 (칸당 💰10, 물 위 다리 💰60). 비탈길도 놓을 수 있어요.';
  else if (t.kind === 'hwy') h = '🛣️ 고속도로: 끌어서 놓아요 (칸당 💰40, 고가·다리 💰120). 서쪽 입구 고속도로와 이어져야 차가 다녀요. 🏭공업지구를 고속도로 3칸 안에 두면 물류 가점(성장↑·땅값 조건↓·추가 수입)!';
  else if (t.kind === 'rail') h = '🛤️ 철도: 끌어서 놓아요 (칸당 💰25, 철교 💰90). 철도 옆에 🚉기차역을 지으면 기차가 다녀요.';
  else if (t.kind === 'zone') h = `${ZONES[t.zone].icon} ${ZONES[t.zone].name}: 끌어서 네모로 지정 (칸당 💰${ZONES[t.zone].cost}). 5단계까지 자라요!`;
  else if (t.kind === 'fac') { const F = FAC[t.fac]; h = `${F.icon} ${F.name} (💰${fmt(F.cost)}${F.upkeep ? `, 하루 운영비 ${F.upkeep}` : ''}, 영향 ${F.r}칸): ${F.desc}${(F.cat === 'pub' || F.cat === 'transit') && !ROAD_FREE.has(t.fac) ? ' 🛣️ 도로와 닿게 지어야 일해요.' : ''}`; }
  else if (t.kind === 'deco') { const D = DECO[t.deco]; h = `${D.icon} ${D.name} (칸당 💰${D.cost}): ${D.desc} 도로를 끌어서 골라요.`; }
  else if (t.kind === 'terra') { const D = TERRA[t.op]; h = `${D.icon} ${D.name} (칸당 💰${D.cost}): ${D.desc}`; }
  else if (t.kind === 'tram') h = '🚋 트램 선로: 일반 도로를 끌어서 선로를 깔아요 (칸당 💰30). 4칸 이상 이어지면 트램이 다녀요.';
  else if (t.kind === 'route') h = '';
  else if (t.kind === 'redev') h = '🏗️ 재개발: 낡은 1~3단계 주거·상업 건물을 끌어서 골라요. 주민 의견을 듣고 방법을 정해요.';
  else if (t.kind === 'bulldoze') h = '🚧 철거: 끌어서 없앨 곳을 골라요 (칸당 💰5). 도로의 가로수·가로등도 함께 없어져요.';
  if (t.kind === 'route') { updateRouteHint(); updateRangeRing(); return; }
  $('#hint').innerHTML = h + (placing ? (TOUCHUI.on ? ' <span style="opacity:.75">· 눌러서 고르고 ✅로 지어요 · 두 손가락: 이동·확대·회전</span>' : ' <span style="opacity:.7">· 오른쪽 끌기 회전 · Esc 취소</span>') : '');
  updateRangeRing();
}

// ---------- 3D helpers: cursor, preview, overlay, ring ----------
const cursor = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(2, 0.3, 2)), new THREE.LineBasicMaterial({ color: 0xffffff }));
cursor.position.y = 0.15; scene.add(cursor);
const prevMat = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.55, depthWrite: false });
const preview = new THREE.InstancedMesh(new THREE.BoxGeometry(1.9, 0.14, 1.9), prevMat, N * N); preview.count = 0; preview.renderOrder = 5; scene.add(preview);
preview.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * N * 3), 3);
const overlay = new THREE.InstancedMesh(new THREE.BoxGeometry(1.98, 0.02, 1.98), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.6, depthWrite: false }), N * N);
overlay.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(N * N * 3), 3); overlay.visible = false; overlay.renderOrder = 4;
(() => { const o = new THREE.Object3D(); for (let k = 0; k < N * N; k++) { o.position.set(tileX(k % N), 0.11, tileZ((k / N) | 0)); o.updateMatrix(); overlay.setMatrixAt(k, o.matrix); } })();
function placeOverlay() { const o = new THREE.Object3D(); for (let k = 0; k < N * N; k++) { const i = k % N, j = (k / N) | 0; o.position.set(tileX(i), Math.max(0, tileH(i, j)) + 0.13, tileZ(j)); o.updateMatrix(); overlay.setMatrixAt(k, o.matrix); } overlay.instanceMatrix.needsUpdate = true; }
scene.add(overlay);
const rangeRing = new THREE.Mesh(new THREE.RingGeometry(0.94, 1, 72), new THREE.MeshBasicMaterial({ color: 0x40c4ff, transparent: true, opacity: 0.85, depthWrite: false, side: THREE.DoubleSide }));
rangeRing.rotation.x = -Math.PI / 2; rangeRing.position.y = 0.2; rangeRing.visible = false; scene.add(rangeRing);
const rangeFill = new THREE.Mesh(new THREE.CircleGeometry(1, 72), new THREE.MeshBasicMaterial({ color: 0x40c4ff, transparent: true, opacity: 0.12, depthWrite: false }));
rangeFill.rotation.x = -Math.PI / 2; rangeFill.position.y = 0.19; rangeFill.visible = false; scene.add(rangeFill);
const targetRing = new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 72), new THREE.MeshBasicMaterial({ color: 0x2fe07a, transparent: true, opacity: 0.95, depthWrite: false }));
targetRing.rotation.x = -Math.PI / 2; targetRing.position.y = 0.22; targetRing.visible = false; scene.add(targetRing);
let hover = null;
function updateRangeRing() {
  const F = tool.kind === 'fac' ? FAC[tool.fac] : null;
  const D = tool.kind === 'deco' ? DECO[tool.deco] : null; const RF = F || D;
  const show = !!(RF && RF.r >= 2 && hover);
  rangeRing.visible = rangeFill.visible = show;
  if (show) { const rr = (RF.r + 0.5) * T; rangeRing.scale.set(rr, rr, 1); rangeFill.scale.set(rr, rr, 1); rangeRing.position.x = rangeFill.position.x = tileX(hover.i); rangeRing.position.z = rangeFill.position.z = tileZ(hover.j); rangeRing.position.y = rangeFill.position.y = Math.max(0, tileH(hover.i, hover.j)) + 0.25; }
}
const VIEW_LEG = { nature: '🌲 초록: 자연환경(산·숲·강·들) · 연두: 자연을 이용(촌락) · 주황: 인문환경(건물·도로·시설)', popn: '🌙 밤 인구: 사람들이 사는 곳(주거지구)에 많아요', popd: '☀️ 낮 인구: 사람들이 일하는 곳(상업·공업·공공시설)에 많아요', noise: '🔊 소음: 초록 조용함 → 보라 시끄러움 (도로·고속도로·공장·경기장)', soil: '🟫 토양 오염: 초록 깨끗 → 갈색 오염 (공장·농약·재활용장)', water: '💧 수질: 강·호수 물이 파랑일수록 깨끗, 빨강일수록 더러워요', lv: '💎 땅값: 빨강 낮음 → 초록 높음 (조경·시설을 지으면 올라가요)', pol: '🌫️ 오염: 초록 깨끗 → 보라 오염 심함', traffic: '🚗 교통: 초록 원활 → 빨강 혼잡 (도로만 표시)', safety: '🛡️ 안전: 경찰서·CCTV·소방서 서비스 범위', welfare: '🏥 복지: 학교·병원·도서관·공원·놀이터 서비스 범위' };
function updateOverlay() {
  overlay.visible = viewMode !== 'none';
  $('#legend').style.display = viewMode !== 'none' ? 'block' : 'none'; $('#legend').textContent = VIEW_LEG[viewMode] || '';
  if (!overlay.visible || !C) return;
  const col = new THREE.Color(), g = new THREE.Color(0x2fb36b), y = new THREE.Color(0xf5d142), r = new THREE.Color(0xe5484d), p = new THREE.Color(0x7b3fd1), b = new THREE.Color(0x3a78f2), n = new THREE.Color(0xdddddd);
  const ramp = (v, lo, mid, hi) => v < 0.5 ? col.copy(lo).lerp(mid, v * 2) : col.copy(mid).lerp(hi, (v - 0.5) * 2);
  for (let k = 0; k < N * N; k++) {
    const t = tiles[k];
    if (viewMode === 'lv') ramp(C.lv[k] / 80, r, y, g);
    else if (viewMode === 'nature') { const F = FAC[anchorOf(t).type]; if (t.type === 'grass' || t.type === 'water' || t.type.startsWith('tree') || t.type === 'wetland') col.set(0x2f9e4f); else if (F && F.cat === 'rural') col.set(0xa8d65a); else if (F && F.cat === 'land') col.set(0x7fc97f); else col.set(0xf08a3c); if (tileLocked(t.i, t.j)) col.multiplyScalar(0.6); }
    else if (viewMode === 'popn') { if (t.type === 'res' && t.lvl > 0) ramp(Math.min(1, CAP.res[t.lvl] / 120), new THREE.Color(0xe8f0ff), b, p); else col.copy(n); }
    else if (viewMode === 'popd') { const j = t.lvl > 0 && t.type === 'com' ? CAP.com[t.lvl] : t.lvl > 0 && t.type === 'ind' ? CAP.ind[t.lvl] : (FAC[t.type] && FAC[t.type].jobs) ? FAC[t.type].jobs : (FAC[t.type] && ['pub', 'transit', 'landmark'].includes(FAC[t.type].cat)) ? 12 : 0; if (j) ramp(Math.min(1, j / 70), new THREE.Color(0xfff3d6), new THREE.Color(0xf5b623), r); else col.copy(n); }
    else if (viewMode === 'noise') ramp(Math.min(1, C.noise[k] / 30), g, y, p);
    else if (viewMode === 'soil') ramp(Math.min(1, C.soil[k] / 16), g, new THREE.Color(0xc9a25a), new THREE.Color(0x6b4423));
    else if (viewMode === 'water') { if (t.type === 'water') ramp(C.waterQ / 100, r, y, b); else col.copy(n).multiplyScalar(0.9); }
    else if (viewMode === 'pol') ramp(Math.min(1, C.pol[k] / 35), g, y, p);
    else if (viewMode === 'traffic') { if (t.type === 'hwy') col.set(0x3a78f2); else if (t.type === 'road') ramp(Math.min(1, C.tmap[k] / 1.6), g, y, r); else col.copy(n); }
    else if (viewMode === 'safety') { const v = Math.min(1, C.cov.police[k] * 0.6 + C.cov.cctv[k] * 0.3 + C.cov.fire[k] * 0.4); ramp(v, r, y, b); }
    else if (viewMode === 'welfare') { const c = C.cov; const v = Math.min(1, (c.school[k] + c.hospital[k] + c.library[k] + c.park[k] + c.play[k] + c.senior[k] + c.gym[k]) / 3.5); ramp(v, r, y, g); }
    overlay.setColorAt(k, col);
  }
  overlay.instanceColor.needsUpdate = true;
}
$('#views').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'vToggle') { $('#views').classList.toggle('open'); return; } viewMode = b.dataset.v; document.querySelectorAll('#vList button').forEach(x => x.classList.toggle('on', x === b)); $('#vToggle').textContent = (viewMode === 'none' ? '🗺️ 데이터 지도' : '🗺️ ' + b.textContent) + ' ▾'; updateOverlay(); });

// ---------- placement ----------
function flatOK(t) { return tileFlat(t.i, t.j); }
function placeIssue(t, tl) { // null = ok, otherwise reason
  if (tl.kind !== 'inspect' && tileLocked(t.i, t.j)) return '아직 우리 시 땅이 아니에요 (🗺️ 지역 확장)';
  const free = t.type === 'grass' || t.type.startsWith('tree');
  switch (tl.kind) {
    case 'road': case 'rail': case 'hwy':
      if (t.type === 'water') return null;
      if (t.xing && t.type !== 'road') t.xing = false;   // 예전 저장 파일의 남은 표시 정리
      if (t.type === tl.kind || (t.xing && (tl.kind === 'rail' || tl.kind === 'road'))) return '이미 있어요';
      // 건널목: 도로 위에 철도, 철도 위에 도로를 놓으면 차단기가 있는 건널목이 돼요(다리 위·고속도로 제외)
      if (!t.bridge && ((tl.kind === 'rail' && t.type === 'road') || (tl.kind === 'road' && t.type === 'rail'))) return null;
      if (!free) return '빈 땅이 아니에요';
      return null;
    case 'zone': if (!(free || (isZone(t.type) && t.type !== tl.zone && t.lvl === 0))) return '빈 땅이 아니에요'; if (!flatOK(t)) return '평평하지 않아요'; return null;
    case 'fac': {
      const F = FAC[tl.fac], n = F.size || 1;
      const fp = n > 1 ? footprint(t.i, t.j, n) : [t];
      if (fp.some(x => !x)) return '지도 밖으로 나가요';
      if (F.needWater && n > 1) return portIssue(fp, n, tl.fac);
      for (const x of fp) {
        if (tileLocked(x.i, x.j)) return '아직 우리 시 땅이 아니에요 (🗺️ 지역 확장)';
        if (x.type === tl.fac) return '이미 있어요';
        if (!(x.type === 'grass' || x.type.startsWith('tree') || (isZone(x.type) && x.lvl === 0))) return n > 1 ? `${n}×${n}칸이 모두 빈 땅이어야 해요` : '빈 땅이 아니에요';
        if (!F.slope && !flatOK(x)) return n > 1 ? `${n}×${n}칸이 모두 평평해야 해요` : '평평하지 않아요';
      }
      if (n > 1 && !F.slope) { const h0 = tileH(fp[0].i, fp[0].j); if (fp.some(x => Math.abs(tileH(x.i, x.j) - h0) > 0.02)) return '같은 높이의 평평한 땅이어야 해요'; }
      if (F.unique && tiles.some(x => x.type === tl.fac)) return '한 곳만 지을 수 있어요';
      if (F.needWater && !fp.some(nearWaterTile)) return '물가(강·호수 옆)에 지어야 해요';
      if (F.needHigh) { const h = fp.reduce((a, x) => a + tileH(x.i, x.j), 0) / fp.length; if (h < F.needHigh) return `높이 ${F.needHigh} 이상인 산·언덕에 지어야 해요 (지금 ${h.toFixed(1)}) ⛰️지형 도구로 땅을 올려 보세요`; }
      return null;
    }
    case 'tram': if (t.type !== 'road') return '일반 도로 위에만 깔아요'; if (t.deco & TRAM_BIT) return '이미 있어요'; return null;
    case 'route': return null;
    case 'redev': return redevTargets([t]).length ? null : '1~3단계 주거·상업 건물만 재개발할 수 있어요';
    case 'deco': if (t.type !== 'road') return '도로 위에만 놓아요'; if (t.deco & DECO_BITS[tl.deco]) return '이미 있어요'; if (tl.deco === 'round' && roadNeighbors(t.k).length < 4) return '네거리(사방으로 길이 난 곳)에만 만들 수 있어요'; return null;
    case 'bulldoze': if (t.type === 'grass' || t.type === 'water') return '없앨 게 없어요'; if (t.type === 'hwy' && t.j === HWY_ROW && t.i <= 9) return '고속도로 입구예요'; return null;
    case 'terra': {
      const op = tl.op;
      if (op === 'water') return t.type === 'grass' || t.type.startsWith('tree') ? (flatOK(t) && tileH(t.i, t.j) < 0.01 ? null : '높이 0인 평지에만') : '빈 땅이 아니에요';
      if (op === 'fill') return t.type === 'water' ? null : '물이 아니에요';
      if (t.type === 'water') return '물 위는 바꿀 수 없어요';
      return null;
    }
  }
  return '?';
}
const canPlace = (t, tl) => !placeIssue(t, tl);
// 항구·여객선 터미널(2×2): 배가 닿는 한쪽 2칸은 물, 반대쪽 2칸은 평평한 빈 땅
function portSide(fp, n) { // 물 쪽 방향 [dx,dz] 또는 null
  const at = (a, b) => fp[b * n + a];
  const sides = [[0, 1, (q) => at(q, n - 1)], [1, 0, (q) => at(n - 1, q)], [0, -1, (q) => at(q, 0)], [-1, 0, (q) => at(0, q)]];
  for (const [dx, dz, f] of sides) { const W = []; for (let q = 0; q < n; q++) W.push(f(q)); if (W.every(x => x.type === 'water' || (x.type === 'part' && x.bridge))) return [dx, dz, W]; }
  return null;
}
function portIssue(fp, n, fac) {
  for (const x of fp) { if (tileLocked(x.i, x.j)) return '아직 우리 시 땅이 아니에요 (🗺️ 지역 확장)'; if (x.type === fac) return '이미 있어요'; }
  const s = portSide(fp, n);
  if (!s) return '⚓ 배가 닿는 한쪽 2칸은 물(강·호수) 위, 나머지 2칸은 땅이어야 해요';
  const land = fp.filter(x => !s[2].includes(x));
  if (land.some(x => !(x.type === 'grass' || x.type.startsWith('tree') || (isZone(x.type) && x.lvl === 0)))) return '땅 쪽 2칸이 빈 땅이어야 해요';
  if (land.some(x => !flatOK(x))) return '땅 쪽 2칸이 평평해야 해요';
  const h0 = tileH(land[0].i, land[0].j); if (land.some(x => Math.abs(tileH(x.i, x.j) - h0) > 0.02)) return '땅 쪽 2칸이 같은 높이여야 해요';
  if (s[2].some(x => x.type === 'part')) return '이미 다른 배가 쓰는 물이에요';
  return null;
}
function nearWaterTile(t) { return DIRS.some(([dx, dz]) => { const n = tileAt(t.i + dx, t.j + dz); return n && n.type === 'water'; }); }
function costOf(t, tl) {
  if (tl.kind === 'road') return t.type === 'water' ? 60 : 10; if (tl.kind === 'hwy') return t.type === 'water' ? 120 : 40; if (tl.kind === 'rail') return t.type === 'water' ? 90 : 25;
  if (tl.kind === 'zone') return ZONES[tl.zone].cost; if (tl.kind === 'fac') return FAC[tl.fac].cost; if (tl.kind === 'deco') return DECO[tl.deco].cost;
  if (tl.kind === 'terra') return TERRA[tl.op].cost; if (tl.kind === 'tram') return 30; if (tl.kind === 'route' || tl.kind === 'redev') return 0; if (tl.kind === 'bulldoze') return t.type.startsWith('tree') && has('greenbelt') ? 25 : 5; return 0;
}
function selection(a, b) {
  const out = [];
  if (!a || !b) return out;
  if (tool.kind === 'road' || tool.kind === 'rail' || tool.kind === 'hwy' || tool.kind === 'tram') {
    const horizFirst = Math.abs(b.i - a.i) >= Math.abs(b.j - a.j);
    if (horizFirst) { for (let i = Math.min(a.i, b.i); i <= Math.max(a.i, b.i); i++) out.push(tileAt(i, a.j)); for (let j = Math.min(a.j, b.j); j <= Math.max(a.j, b.j); j++) if (j !== a.j) out.push(tileAt(b.i, j)); }
    else { for (let j = Math.min(a.j, b.j); j <= Math.max(a.j, b.j); j++) out.push(tileAt(a.i, j)); for (let i = Math.min(a.i, b.i); i <= Math.max(a.i, b.i); i++) if (i !== a.i) out.push(tileAt(i, b.j)); }
  } else if (['zone', 'bulldoze', 'deco', 'terra', 'redev'].includes(tool.kind) || (tool.kind === 'fac' && ['tree', 'tree2', 'tree3', 'flower', 'garden', 'walk', 'wetland', 'solar'].includes(tool.fac))) {
    for (let j = Math.min(a.j, b.j); j <= Math.max(a.j, b.j); j++) for (let i = Math.min(a.i, b.i); i <= Math.max(a.i, b.i); i++) out.push(tileAt(i, j));
  } else out.push(b);
  return out.filter(Boolean);
}
// ---------- terrain editing ----------
function cornerLocked(ci, cj) { for (const [a, b] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) { const t = tileAt(ci + a, cj + b); if (t && LOCKED(t)) return true; } return false; }
function terraform(sel, op, start) {
  const i0 = Math.min(...sel.map(t => t.i)), i1 = Math.max(...sel.map(t => t.i)) + 1, j0 = Math.min(...sel.map(t => t.j)), j1 = Math.max(...sel.map(t => t.j)) + 1;
  const inRect = (i, j) => i >= i0 && i <= i1 && j >= j0 && j <= j1;
  const dRect = (i, j) => Math.hypot(Math.max(i0 - i, 0, i - i1), Math.max(j0 - j, 0, j - j1));
  let rectMax = -1e9, rectMin = 1e9; for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { rectMax = Math.max(rectMax, cornerH(i, j)); rectMin = Math.min(rectMin, cornerH(i, j)); }
  const STEP = 0.5, SL = 0.42, R = 7; let target;
  if (op === 'up') target = Math.min(7, rectMax + STEP);
  else if (op === 'down') target = Math.max(0, rectMin - STEP);
  else target = Math.round(tileH(start.i, start.j) * 2) / 2;
  const changed = []; let blocked = 0;
  for (let j = Math.max(0, j0 - R); j <= Math.min(N, j1 + R); j++) for (let i = Math.max(0, i0 - R); i <= Math.min(N, i1 + R); i++) {
    const old = HC[cI(i, j)]; let nh = old; const d = dRect(i, j);
    if (op === 'up') nh = inRect(i, j) ? target : Math.max(old, target - SL * d * (1 + 0.15 * d));
    else if (op === 'down') nh = inRect(i, j) ? target : Math.min(old, target + SL * d * (1 + 0.15 * d));
    else nh = inRect(i, j) ? target : old + (target - old) * Math.max(0, 1 - d / 2.5);
    if (Math.abs(nh - old) < 0.005) continue;
    if (cornerLocked(i, j)) { blocked++; continue; }
    changed.push([cI(i, j), nh]);
  }
  for (const [k, h] of changed) HC[k] = Math.max(0, h);
  return { n: changed.length, blocked };
}
function afterTerrain() {
  updateGround(); updateGridLines(); placeOverlay(); buildOuter(); buildForest(); buildBanks();
  tiles.forEach(t => { if (t.type.startsWith('tree') || t.type === 'wind' || t.type === 'flower') rebuildTile(t.k, false); });
  flatDirty = true;
}
let dragA = null, dragSel = [], PEND = [];
// 2×2 같은 큰 시설: 차지하는 칸 전체를 감싸는 테두리(굵게 보이도록 두 겹)
const fpOut = [];
function fpOutline(k) {
  while (fpOut.length <= k) {
    const g = new THREE.Group();
    for (const s of [1, 1.025, 1.05]) { const l = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(2, 0.34, 2)), new THREE.LineBasicMaterial({ color: 0xffffff, depthTest: false, transparent: true })); l.scale.set(s, 1, s); l.renderOrder = 7; g.add(l); }
    g.visible = false; scene.add(g); fpOut.push(g);
  }
  return fpOut[k];
}
function updatePreview() {
  const sel = dragA ? dragSel : PEND.length ? PEND : (hover && tool.kind !== 'inspect' && !TOUCHUI.on ? [hover] : []);
  const o = new THREE.Object3D(), c = new THREE.Color(); let n = 0, cost = 0, ok = 0;
  const fs = tool.kind === 'fac' ? fsize(tool.fac) : 1;
  fpOut.forEach(g => g.visible = false);
  if (fs > 1 && sel.length) {
    // 큰 시설: 고른 칸(들)마다 차지할 칸 전체를 칠하고 테두리로 묶어요
    const seen = new Set(); let gi = 0;
    for (const a of sel.slice(0, 40)) {
      const fp = footprint(a.i, a.j, fs).filter(Boolean); if (!fp.length) continue;
      const v = canPlace(a, tool); if (v) { cost += costOf(a, tool); ok++; }
      let cx = 0, cz = 0, h = 0;
      for (const t of fp) {
        cx += tileX(t.i); cz += tileZ(t.j); h = Math.max(h, Math.max(0, tileH(t.i, t.j)));
        if (seen.has(t.k)) continue; seen.add(t.k);
        o.position.set(tileX(t.i), Math.max(0, tileH(t.i, t.j)) + 0.14, tileZ(t.j)); o.updateMatrix(); preview.setMatrixAt(n, o.matrix);
        preview.setColorAt(n, c.set(v ? 0x4cd964 : 0xff3b30)); n++;
      }
      const g = fpOutline(gi++); g.visible = true; g.position.set(cx / fp.length, h + 0.17, cz / fp.length); g.scale.set(fs, 1, fs);
      g.children.forEach(l => l.material.color.set(v ? 0xffffff : 0xff6b5b));
    }
    cursor.visible = false;
  } else {
    for (const t of sel) {
      const v = canPlace(t, tool); if (v) { cost += costOf(t, tool); ok++; }
      o.position.set(tileX(t.i), Math.max(0, tileH(t.i, t.j)) + 0.14, tileZ(t.j)); o.updateMatrix(); preview.setMatrixAt(n, o.matrix);
      preview.setColorAt(n, c.set(v ? (tool.kind === 'bulldoze' ? 0xff9f43 : tool.kind === 'terra' ? 0x8e6cff : 0x4cd964) : 0xff3b30)); n++;
    }
  }
  prevMat.opacity = fs > 1 ? 0.7 : 0.55;
  preview.count = n; preview.instanceMatrix.needsUpdate = true; if (preview.instanceColor) preview.instanceColor.needsUpdate = true;
  const tip = $('#tip');
  if (n && tool.kind !== 'inspect') {
    tip.style.display = 'block';
    const head = fs > 1 ? `${fs}×${fs} 건물 ${ok}곳 · ${ok * fs * fs}칸 차지` : `${ok}칸`;
    tip.innerHTML = ok ? `${head} · 💰${fmt(cost)}${cost > S.money ? ' <span style="color:#ff8a80">예산 부족!</span>' : ''}` : `<span style="color:#ff8a80">${fs > 1 ? `${fs}×${fs}칸이 모두 비어 있어야 해요 · ` : ''}${placeIssue(sel[0], tool) || '놓을 수 없어요'}</span>`;
  }
  else tip.style.display = 'none';
}
function applySel(sel) {
  if (tool.kind === 'route') { if (sel.length) routeToolClick(sel[sel.length - 1]); return; }
  if (tool.kind === 'redev') { openRedev(sel); return; }
  if (tool.kind === 'fac' && FAC[tool.fac].debate && !debateAgreed) { const t0 = sel.find(x => canPlace(x, tool)); if (t0) { if (S.money < costOf(t0, tool)) { if (RESV_QUIET || !reserveBuild([t0], tool)) { if (!RESV_QUIET) { toast('💸 예산이 부족해요!', 'bad'); sfx('bad'); } } return; } openDebate(t0, tool); return; } }
  let spent = 0, done = 0, lack = false;
  const changed = new Set();
  if (tool.kind === 'terra' && sel.length) {
    const ok = sel.filter(t => canPlace(t, tool)); const cost = ok.length * TERRA[tool.op].cost;
    if (!ok.length) return; if (S.money < cost) { toast('💸 예산이 부족해요!', 'bad'); sfx('bad'); return; }
    if (tool.op === 'water' || tool.op === 'fill') {
      let lost = 0; for (const t of ok) { if (tool.op === 'water') { t.type = 'water'; WATER.add(t.k); } else { if (NATURAL.has(t.k)) { lost++; NATURAL.delete(t.k); } t.type = 'grass'; WATER.delete(t.k); } changed.add(t.k); }
      if (lost) { S.bonus.env -= lost * 1.5; toast(`🐟 자연 하천 ${lost}칸을 메웠어요. 물고기·새가 살 곳이 줄고, 비가 많이 오면 홍수 위험이 커져요. (환경 -${lost * 1.5})`, 'warn'); }
      S.money -= cost; afterTerrain();
    } else {
      const r = terraform(ok, tool.op, dragStartTile || ok[0]);
      if (!r.n) { toast(r.blocked ? '🏗️ 건물·도로가 있는 곳은 땅 높이를 바꿀 수 없어요.' : '더 바꿀 수 없어요.', 'warn'); return; }
      S.money -= cost; afterTerrain();
      if (r.blocked) toast('🏗️ 건물·도로 주변은 높이를 그대로 두었어요.', '');
    }
    sfx('build'); ok.forEach(t => dust(tileX(t.i), tileZ(t.j), tileH(t.i, t.j)));
    for (const k of changed) rebuildTile(k, false);
    for (const k of changed) { const t = tiles[k]; for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && isDrive(n.type)) flatDirty = true; } }
    C = computeAll(); checkBuildProgress(); updateUI(); return;
  }
  let terraDirty = false;
  let lackAt = -1;
  for (let si = 0; si < sel.length; si++) { let t = sel[si];
    if (tool.kind === 'bulldoze') t = anchorOf(t);
    if (!canPlace(t, tool)) continue;
    const c = costOf(t, tool);
    if (S.money < c) { lack = true; lackAt = si; break; }
    S.money -= c; spent += c; done++;
    if ((tool.kind === 'rail' && t.type === 'road') || (tool.kind === 'road' && t.type === 'rail')) { t.type = 'road'; t.xing = true; t.deco = 0; toast('🚧 건널목을 만들었어요. 기차가 오면 차단기가 내려가요.', ''); }
    else if (tool.kind === 'road' || tool.kind === 'rail' || tool.kind === 'hwy') { t.xing = false; t.bridge = t.type === 'water'; t.type = tool.kind; t.deco = 0; if (!t.bridge) for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { /* keep terrain */ } }
    else if (tool.kind === 'zone') { t.type = tool.zone; t.lvl = 0; t.age = 0; }
    else if (tool.kind === 'fac') {
      const n = fsize(tool.fac);
      if (n > 1) { const fp = footprint(t.i, t.j, n), A = fp[0]; fp.forEach(x => { clearVisual(x); if (FAC[tool.fac].needWater && x.type === 'water') x.bridge = true; x.type = 'part'; x.ref = A.k; x.lvl = 0; x.deco = 0; changed.add(x.k); }); A.type = tool.fac; A.ref = null; if (FAC[tool.fac].slope) { planarize(A, n); terraDirty = true; } t = A; }
      else { t.type = tool.fac; t.lvl = 0; }
      if (FAC[tool.fac].cat === 'land') S.planted++;
      if (FAC[tool.fac].ski) { S.bonus.env -= 2; toast('🌲 스키장을 만들며 산의 나무를 베어 냈어요. (환경 -2)', 'warn'); }
    }
    else if (tool.kind === 'deco') { t.deco |= DECO_BITS[tool.deco]; }
    else if (tool.kind === 'tram') { t.deco |= TRAM_BIT; flatDirty = true; }
    else if (tool.kind === 'bulldoze') { if (t.type === 'wetland' || t.type === 'forestrest') { S.bonus.env -= 1; toast('🐸 자연을 보존하던 곳이 사라졌어요. (환경 -1)', 'warn'); } if (fsize(t.type) > 1) tiles.forEach(x => { if (x.type === 'part' && x.ref === t.k) { x.type = x.bridge ? 'water' : 'grass'; x.bridge = false; x.ref = null; changed.add(x.k); } }); const wasBridge = t.bridge; t.type = wasBridge ? 'water' : 'grass'; t.bridge = false; t.xing = false; t.lvl = 0; t.deco = 0; dust(tileX(t.i), tileZ(t.j), tileH(t.i, t.j)); }
    changed.add(t.k);
  }
  for (const k of [...changed]) { const t = tiles[k]; for (const [dx, dz] of DIRS) { const n = tileAt(t.i + dx, t.j + dz); if (n && (isDrive(n.type) || n.type === 'rail' || n.type === 'station' || (isZone(n.type) && n.lvl > 0) || FAC[n.type])) changed.add(n.k); } }
  if (terraDirty) afterTerrain();
  for (const k of changed) rebuildTile(k, (sel.some(t => t.k === k) || (tool.kind === 'fac' && fsize(tiles[k].type) > 1)) && tool.kind !== 'deco' && tool.kind !== 'tram');
  if (lack) { if (!RESV_QUIET && !reserveBuild(sel.slice(lackAt), tool)) { toast('💸 예산이 부족해요! 세금이 모일 때까지 기다리거나 사업을 유치해 보세요.', 'bad'); sfx('bad'); } }
  else if (!done && sel.length === 1) { const why = placeIssue(sel[0], tool); if (why && why !== '이미 있어요') toast(`🚫 ${why}`, 'warn'); }
  if (done) { sfx('build'); C = computeAll(); checkBuildProgress(); checkQuest(); updateUI(); }
}

// pointer
const raycaster = new THREE.Raycaster(), pointer = new THREE.Vector2(), groundPlane = new THREE.Plane(new V3(0, 1, 0), 0); let dragStartTile = null;
function pickTile(e) {
  const rect = renderer.domElement.getBoundingClientRect();
  pointer.set(((e.clientX - rect.left) / rect.width) * 2 - 1, -((e.clientY - rect.top) / rect.height) * 2 + 1);
  raycaster.setFromCamera(pointer, camera);
  let p = null; const hit = raycaster.intersectObject(ground, false); if (hit.length) p = hit[0].point; else { p = new V3(); if (!raycaster.ray.intersectPlane(groundPlane, p)) return null; }
  const i = Math.floor(p.x / T + N / 2), j = Math.floor(p.z / T + N / 2);
  return tileAt(i, j);
}
function pickMarker() {
  const sprites = [...markers.values()].map(g => g.userData.sprite);
  const h = raycaster.intersectObjects(sprites, false); return h.length ? h[0].object.userData.pid : null;
}
let downXY = null;
const cvs = renderer.domElement;
cvs.addEventListener('pointerdown', e => {
  if (!running) return;
  downXY = [e.clientX, e.clientY]; hideFlyout();
  if (e.button !== 0) return;
  const t = pickTile(e);
  if (TOUCHUI.on && e.pointerType !== 'mouse' && TOUCHUI.multi) return;
  if (tool.kind !== 'inspect' && t) { dragA = t; dragStartTile = t; dragSel = selection(t, t); updatePreview(); try { cvs.setPointerCapture(e.pointerId); } catch (err) { } }
});
cvs.addEventListener('pointermove', e => {
  const tip = $('#tip'); tip.style.left = e.clientX + 16 + 'px'; tip.style.top = e.clientY + 14 + 'px';
  const t = pickTile(e);
  hover = t;
  if (t) { cursor.visible = true; cursor.position.set(tileX(t.i), Math.max(0, tileH(t.i, t.j)) + 0.15, tileZ(t.j)); } else cursor.visible = false;
  if (dragA && t) dragSel = selection(dragA, t);
  updatePreview(); updateRangeRing();
});
cvs.addEventListener('pointerup', e => {
  if (!running) return;
  const moved = downXY ? Math.hypot(e.clientX - downXY[0], e.clientY - downXY[1]) : 0;
  if (TOUCHUI.cancelDrag) { TOUCHUI.cancelDrag = false; dragA = null; dragSel = []; updatePreview(); return; }
  if (dragA) { if (TOUCHUI.on && e.pointerType !== 'mouse') { const same = PEND.length === 1 && dragSel.length === 1 && PEND[0] === dragSel[0]; PEND = dragSel; dragA = null; dragSel = []; if (same) { touchConfirm(); return; } updatePreview(); touchShowConfirm(); return; }
    applySel(dragSel); dragA = null; dragSel = []; updatePreview(); return; }
  if (e.button === 0 && moved < 6) {
    pickTile(e); const pid = pickMarker();
    if (pid) { openProblem(pid); return; }
    const t = pickTile(e); if (t && tool.kind === 'inspect') inspect(t);
  }
});
cvs.addEventListener('pointerleave', () => { if (!dragA) { hover = null; cursor.visible = false; updatePreview(); updateRangeRing(); } });
cvs.addEventListener('contextmenu', e => e.preventDefault());
window.addEventListener('keydown', e => {
  if (!running || e.target.tagName === 'INPUT') return;
  if (e.key === 'Escape') { if (modalOpen()) closeModal(); else { setTool(TOOLS[0]); hideFlyout(); } }
  if (e.key === ' ') { e.preventDefault(); setSpeed(speed ? 0 : 1); }
  const pan = { w: [0, -1], ArrowUp: [0, -1], s: [0, 1], ArrowDown: [0, 1], a: [-1, 0], ArrowLeft: [-1, 0], d: [1, 0], ArrowRight: [1, 0] }[e.key];
  if (pan && !modalOpen()) {
    const fwd = new V3(); camera.getWorldDirection(fwd); fwd.y = 0; fwd.normalize(); const right = new V3().crossVectors(fwd, new V3(0, 1, 0));
    const mv = fwd.multiplyScalar(-pan[1] * 2).add(right.multiplyScalar(pan[0] * 2)); controls.target.add(mv); camera.position.add(mv);
  }
});

// inspect
function inspect(t) {
  t = anchorOf(t);
  const lvl = t.lvl, cv = C.cov, k = t.k;
  let title = '', body = '';
  if (isZone(t.type)) {
    const Z = ZONES[t.type];
    title = `${Z.icon} ${Z.name} · ${Z.lv[lvl]}${lvl > 0 && styleName(t) ? ` <span style="font-size:15px;color:var(--sub)">(${styleName(t)})</span>` : ''}`;
    const block = lvl > 0 && lvl < MAXLV ? growBlock(t) : null;
    body = `<div class="kv"><b>단계</b><span>${'■'.repeat(lvl)}${'□'.repeat(MAXLV - lvl)} (${lvl}/${MAXLV})${lvl < MAXLV ? ` → 다음: ${Z.lv[lvl + 1]}` : ' 최고 단계!'}</span>
      <b>${t.type === 'res' ? '사는 사람' : '일자리'}</b><span>${CAP[t.type][lvl]}명</span>
      <b>💎 땅값</b><span>${Math.round(C.lv[k])}${lvl < MAXLV && t.type !== 'ind' ? ` (다음 단계 ${LV_NEED[Math.max(2, lvl + 1)]} 필요)` : ''}</span>
      <b>🌫️ 오염</b><span>${Math.round(C.pol[k])}</span><b>⛰️ 높이</b><span>${tileH(t.i, t.j).toFixed(1)}</span>
      <b>🛣️ 도로</b><span>${hasRoad(t) ? '✅ 연결됨' : '❌ 2칸 안에 일반 도로가 필요해요!'}</span>${t.type === 'ind' ? `<b>🚚 물류 가점</b><span>${C.nearHwy[k] ? '✅ 고속도로 가까이! 성장 1.7배, 추가 물류 수입' : '고속도로 3칸 안에 있으면 가점을 받아요'}</span>` : ''}</div>`;
    if (t.type === 'ind' && lvl < MAXLV) body += `<div class="card" style="margin-top:8px"><h5>🏭 공장 입지 조건 (다음 단계 ${Z.lv[Math.max(1, lvl + 1)]})</h5><div class="kv">${indChecks(t, Math.max(2, lvl + 1)).map(c => `<b>${c.n}</b><span>${c.ok ? '✅' : '❌'} ${c.info}</span>`).join('')}</div><p style="font-size:12.5px;color:var(--sub);margin:6px 0 0">공장은 땅값이 비싼 곳보다 <b>물건을 실어 나르기 좋고</b>, <b>일할 사람이 많고</b>, 전기·물을 쓸 수 있으며 <b>넓은 땅을 싸게</b> 구할 수 있는 곳에 자리 잡아요.</p></div>`;
    const tipL = [];
    if (!hasRoad(t)) tipL.push('도로를 가까이 놓아 주세요.');
    if (block) tipL.push(`다음 단계로 자라려면: <b>${block}</b>`);
    if (block && block.startsWith('땅값') && t.type !== 'ind') tipL.push('주변에 숲·꽃밭·공원을 꾸미거나 도로에 가로수를 심으면 땅값이 올라요. 언덕 위는 전망이 좋아 땅값이 높아요.');
    if (C.demand[t.type] < 0) tipL.push(`지금은 ${Z.name} 수요가 부족해요. 다른 지구를 늘려 보세요.`);
    if (tipL.length) body += `<div class="fb mid">💡 ${tipL.join('<br>💡 ')}</div>`;
  } else if (FAC[t.type]) {
    const F = FAC[t.type]; title = `${F.icon} ${F.name}`;
    body = `<p style="line-height:1.6">${F.desc}${F.needRail && stationDir(t) === null ? ' <b style="color:#e5484d">철도와 붙어 있지 않아 아직 효과가 없어요!</b>' : ''}${t.noRoad ? ' <b style="color:#e5484d">🚧 도로와 닿지 않아 아직 일하지 못해요! 바로 옆까지 도로를 이어 주세요.</b>' : ''}</p>${(F.cat === 'pub' || F.cat === 'transit') ? `<p style="font-size:12px;opacity:.8">${ROAD_FREE.has(t.type) ? '🏭 이 시설은 도로와 떨어져 있어도 일해요.' : '🛣️ 도로로 이어진 동네에만 효과가 닿아요.'}</p>` : ''}<div class="kv"><b>영향 범위</b><span>${F.r}칸</span><b>하루 운영비</b><span>💰${F.upkeep}</span><b>💎 땅값</b><span>${Math.round(C.lv[k])}</span></div>`;
  } else if (t.type === 'road') { title = t.bridge ? '🌉 다리' : '🛣️ 도로'; body = `<div class="kv"><b>교통량</b><span>${C.tmap[k] < 0.6 ? '🟢 원활' : C.tmap[k] < 1.1 ? '🟡 조금 막힘' : '🔴 혼잡'}</span><b>거리 꾸미기</b><span>${['가로수', '가로등', 'CCTV'].filter((n, q) => t.deco & (1 << q)).join(', ') || '없음 (💡거리 도구로 꾸며 보세요)'}</span></div>`; }
  else if (t.type === 'hwy') { title = t.bridge ? '🌉 고속도로 다리' : '🛣️ 고속도로'; body = `<p>${C.hwyOK[k] ? '✅ 서쪽 입구와 이어져 다른 도시로 갈 수 있어요.' : '⚠️ 아직 서쪽 입구 고속도로와 이어지지 않았어요.'} 고속도로 3칸 안의 공업지구는 <b>물류 가점</b>을 받아요.</p>`; }
  else if (t.type === 'rail') { title = t.bridge ? '🌉 철교' : '🛤️ 철도'; body = '<p>철도 옆에 🚉기차역이 있으면 기차가 달려요.</p>'; }
  else if (t.type === 'water') { title = '🏞️ 하천'; body = `<p>강 주변은 경치가 좋아 땅값이 조금 높아요. ${C.waterBad ? '<b style="color:#e5484d">지금 하천이 오염되고 있어요!</b>' : ''}</p>`; }
  else if (tileLocked(t.i, t.j)) { const D = DISTRICTS[districtOf(t.i, t.j)]; title = `🔒 ${D.icon} ${D.name}`; body = `<p>${D.desc}</p><div class="kv"><b>확장 비용</b><span>💰${fmt(D.cost)}</span><b>필요 인구</b><span>${fmt(D.pop)}명</span></div><div class="mrow"><button class="btn coral" id="goExp">🗺️ 지역 확장 보기</button></div>`; setTimeout(() => { const b = $('#goExp'); if (b) b.onclick = openExpand; }, 0); }
  else { title = tileFlat(t.i, t.j) ? '🟩 빈 땅' : '⛰️ 비탈'; body = `<p>${tileFlat(t.i, t.j) ? '도로, 지구, 시설을 지을 수 있어요.' : '비탈이에요. 도로·철도·숲·풍력 발전기만 놓을 수 있어요. 📏평평하게 도구로 다듬을 수 있어요.'} (높이 ${tileH(t.i, t.j).toFixed(1)})</p>`; }
  const F_ = FAC[t.type]; const envTag = (t.type === 'grass' || t.type === 'water' || t.type.startsWith('tree') || t.type === 'wetland') ? '<span class="pill green">🌲 자연환경</span>' : (F_ && F_.cat === 'rural') ? '<span class="pill yellow">🌾 자연환경을 이용(촌락)</span>' : '<span class="pill">🏙️ 인문환경</span>';
  body = `<div style="margin:-2px 0 8px">${envTag} <span class="pill">${DISTRICTS[districtOf(t.i, t.j)].name}</span></div>` + body + `<div class="kv" style="margin-top:6px"><b>🌫️ 대기</b><span>${Math.round(C.pol[k])}</span><b>🔊 소음</b><span>${Math.round(C.noise[k])}</span><b>🟫 토양</b><span>${Math.round(C.soil[k])}</span></div>`;
  const cov = COVS.filter(c => cv[c][k] > 0).map(c => ({ park: '🌲공원', cctv: '💡CCTV', school: '🏫학교', library: '📚도서관', hospital: '🏥병원', police: '🚓경찰', fire: '🚒소방', bus: '🚌대중교통', parking: '🅿️주차', senior: '👵복지관', play: '🛝놀이터', gym: '🏟️체육', admin: '🏛️행정' })[c]);
  body += `<div style="margin-top:8px"><b style="font-size:13px;color:var(--sub)">이곳에 닿는 서비스</b><br>${cov.length ? cov.map(c => `<span class="pill blue">${c}</span>`).join('') : '<span class="pill">아직 없어요</span>'}</div>`;
  INSPECTED = t; body += histHtml(t);
  if (isHist(t)) title += ' <span class="pill green">🏛️ 역사 보존</span>';
  openModal(`<h2>${title}</h2>${body}<div class="mrow"><button class="btn ghost" data-close>닫기</button></div>`);
}

// ---------- 문제 해결 모달 ----------
const STEP_NAMES = ['① 문제 확인', '② 원인 찾기', '③ 해결 방안', '④ 의견 모으기', '⑤ 실천하기'];
const shuffle = a => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = (Math.random() * (i + 1)) | 0;[b[i], b[j]] = [b[j], b[i]]; } return b; };
function focusTile(k) { const t = tiles[k]; const to = new V3(tileX(t.i), Math.max(0, tileH(t.i, t.j)), tileZ(t.j)); const d = to.clone().sub(controls.target); controls.target.add(d); camera.position.add(d); }
function solCost(s) { if (s.kind === 'policy') return s.cost; if (s.fac) return FAC[s.fac[0]].cost * s.need; if (s.deco) return DECO[s.deco[0]].cost * s.need; return ZONES[s.zone[0]].cost * s.need; }
function solWhat(s) { if (s.fac) return s.fac.map(f => FAC[f].icon + ' ' + FAC[f].name).join(' 또는 '); if (s.deco) return s.deco.map(f => DECO[f].icon + ' ' + DECO[f].name).join(' 또는 ') + '(도로 위)'; return s.zone.map(z => ZONES[z].icon + ZONES[z].name).join(' 또는 '); }
function openProblem(pid) {
  const p = S.problems.find(q => q.id === pid); if (!p) return;
  const D = PROBLEMS[p.type];
  const head = `<h2>${D.icon} ${D.name} <span class="pill ${p.sev >= 3 ? 'red' : p.sev === 2 ? 'yellow' : ''}">심각도 ${'🔥'.repeat(p.sev)}</span></h2>
    <div class="steps">${STEP_NAMES.map((n, i) => `<div class="${i < p.step ? 'done' : i === p.step ? 'now' : ''}">${n}</div>`).join('')}</div>`;
  let body = '';
  if (p.step === 0) {
    body = `<div class="bubble"><div class="face">${D.who.split(' ')[0]}</div><div class="txt"><b>${D.who.split(' ').slice(1).join(' ')} 님의 민원</b>${D.say}</div></div>
      <div class="kv"><b>문제 종류</b><span><span class="pill blue">${D.cat} 문제</span></span><b>생긴 날</b><span>${p.day}일째 (${p.age}일 지남)</span></div>
      <div class="fb mid">🧭 시장님, 먼저 문제가 일어난 곳을 살펴보고 정확히 어떤 문제인지 확인해요. 문제를 그냥 두면 점점 심해지고 주민 만족도가 떨어져요.</div>
      <div class="mrow"><button class="btn ghost" data-act="look">📍 위치 보기</button><button class="btn" data-act="next">원인 찾으러 가기 →</button></div>`;
  } else if (p.step === 1) {
    if (!p._opts) p._opts = shuffle(D.cause.opts.map((t, i) => ({ t, ok: i === 0 })));
    const answered = p.causeAns !== null;
    body = `<div class="q">🔎 ${D.cause.q}</div>` + p._opts.map((o, i) => `<button class="opt ${answered ? (o.ok ? 'right' : (p.causeAns === i ? 'wrong' : '')) : ''}" data-act="cause" data-i="${i}" ${answered ? 'disabled' : ''}>${o.t}</button>`).join('')
      + (answered ? `<div class="fb ${p.causeOK ? 'good' : 'bad'}">${p.causeOK ? '정답이에요! 👏' : '아쉬워요. 초록색이 정답이에요.'} ${D.cause.explain}</div><div class="mrow"><button class="btn" data-act="next">해결 방안 찾기 →</button></div>`
        : `<div class="fb mid">💡 원인을 찾을 때는 주민 면담, 설문 조사, 자료 조사를 해요. 도시 지도를 '데이터 지도' 보기로 바꿔 살펴봐도 좋아요.</div>`);
  } else if (p.step === 2) {
    body = `<div class="q">💡 어떤 방법으로 해결할까요? <span style="font-size:13px;color:var(--sub);font-weight:500">비용, 효과, 실천 가능성을 따져 보아요.</span></div>` + D.sols.map((s, i) => {
      const cost = solCost(s);
      return `<button class="opt sol ${p.sol === i ? 'sel' : ''}" data-act="sol" data-i="${i}"><b>${s.kind === 'build' ? '🏗️' : '📜'} ${s.label}</b><span class="cost">💰${fmt(cost)}</span>
        <span class="pc">👍 ${s.pros} &nbsp; 👎 ${s.cons}${s.kind === 'build' ? ` &nbsp;·&nbsp; <i>${solWhat(s)} ${s.need}개 설치</i>` : ' &nbsp;·&nbsp; <i>정책 · 바로 실천</i>'}</span></button>`;
    }).join('') + `<div class="mrow"><button class="btn" data-act="next" ${p.sol === null ? 'disabled' : ''}>주민 의견 들어 보기 →</button></div>`;
  } else if (p.step === 3) {
    const s = D.sols[p.sol];
    if (!p._med) p._med = shuffle([{ t: D.med.deal, q: 2, fb: '훌륭해요! 서로의 입장을 듣고 양보와 타협으로 모두가 받아들일 수 있는 방법을 찾았어요. 이것이 민주적인 문제 해결이에요.' }, ...MED_GENERIC.map(m => ({ ...m, t: m.t.replace('__A__', D.med.b.who.split(' ').slice(1).join(' ')) }))]);
    body = `<div class="fb mid">📢 '<b>${s.label}</b>' 방법을 두고 주민들의 생각이 서로 달라요. 시장님이 의견을 모아 주세요!</div>
      <div class="bubble"><div class="face">${D.med.a.who.split(' ')[0]}</div><div class="txt"><b>${D.med.a.who.split(' ').slice(1).join(' ')}</b>${D.med.a.say}</div></div>
      <div class="bubble r"><div class="face">${D.med.b.who.split(' ')[0]}</div><div class="txt"><b>${D.med.b.who.split(' ').slice(1).join(' ')}</b>${D.med.b.say}</div></div>
      <div class="q">🧑‍💼 시장님은 어떻게 할까요?</div>` + p._med.map((m, i) => `<button class="opt ${p._last === i ? (m.q === 2 ? 'right' : m.q === 1 ? 'sel' : 'wrong') : ''}" data-act="med" data-i="${i}" ${p.medDone ? 'disabled' : ''}>${m.t}</button>`).join('')
      + (p._last != null ? `<div class="fb ${['bad', 'mid', 'good'][p._med[p._last].q]}">${p._med[p._last].fb}</div>` : '')
      + (p.medDone ? `<div class="mrow"><button class="btn" data-act="next">실천하러 가기 →</button></div>` : (p._last != null ? `<div class="fb mid">🔁 다른 방법을 다시 골라 보세요.</div>` : ''));
  } else if (p.step === 4) {
    const s = D.sols[p.sol], cost = solCost(s);
    body = `<div class="kv"><b>원인</b><span>${D.cause.opts[0]}</span><b>해결 방법</b><span>${s.label}</span><b>의견 모으기</b><span>${p.medPick}</span></div>`;
    if (s.kind === 'policy') body += `<div class="fb mid">📜 정책을 실천하려면 예산 💰${fmt(cost)}이 필요해요. (지금 예산 💰${fmt(S.money)})</div><div class="mrow"><button class="btn green" data-act="do" ${S.money < cost ? 'disabled' : ''}>💰${fmt(cost)} 내고 실천하기</button></div>`;
    else {
      const what = solWhat(s);
      const cnt = buildCount(p);
      const sim = solSimilar(s);
      body += `<div class="fb mid">🏗️ ${s.r < 90 ? '지도에 표시된 <b style="color:#17a34a">초록 원</b> 안에' : '도시 어디든'} <b>${what}</b>을(를) <b>${s.need}개</b> 설치하세요. (현재 ${cnt}/${s.need})</div>`
        + (sim.length ? `<div class="fb" style="font-size:13px">🤝 같은 역할을 하는 시설도 인정돼요: ${sim.map(f => FAC[f].icon + ' ' + FAC[f].name).join(', ')}${s.r < 90 ? '<br>💰 더 비싼 시설일수록 초록 원보다 더 먼 곳(최대 2배)에 지어도 인정돼요.' : ''}</div>` : '') + `
        <div class="mrow"><button class="btn green" data-act="go">🏗️ 설치하러 가기</button></div>`;
    }
  }
  openModal(head + body);
  $('#modal').onclick = e => {
    const b = e.target.closest('[data-act]'); if (!b || b.disabled) return;
    const a = b.dataset.act, i = +b.dataset.i; sfx('click');
    if (a === 'look') { focusTile(p.loc); closeModal(); return; }
    if (a === 'next') { p.step++; if (p.step === 4) prepBuild(p); }
    if (a === 'cause') { p.causeAns = i; p.causeOK = p._opts[i].ok; sfx(p.causeOK ? 'coin' : 'bad'); }
    if (a === 'sol') p.sol = i;
    if (a === 'med') { const m = p._med[i]; p._last = i; if (p.medQ === null) p.medQ = m.q; if (m.q >= 1) { p.medDone = true; p.medPick = m.t; } sfx(m.q === 2 ? 'coin' : m.q === 1 ? 'click' : 'bad'); }
    if (a === 'do') { const s = D.sols[p.sol]; S.money -= s.cost; applyEff(s.eff); closeModal(); resolveProblem(p); return; }
    if (a === 'go') { startBuildMission(p); closeModal(); return; }
    openProblem(pid); updateUI();
  };
}
function applyEff(eff = {}) { for (const [k, v] of Object.entries(eff)) { if (k === 'money') S.money += v; else S.bonus[k] = (S.bonus[k] || 0) + v; } }
// 민원 해결 인정: 지정 시설 + 같은 역할(cov가 겹치는) 비슷한 시설도 인정. 비쌀수록 더 먼 곳까지 인정(최대 2배)
function solCovs(s) { const c = new Set(); (s.fac || []).forEach(f => { const v = FAC[f] && FAC[f].cov; if (v && v.length) c.add(v[0]); }); return c; }   // 지정 시설들의 주 역할
function solBaseCost(s) { return Math.min(...(s.fac || []).map(f => (FAC[f] && FAC[f].cost) || 1)); }
function solAccepts(s, type) {
  if (!s.fac || !FAC[type]) return false;
  if (s.fac.includes(type)) return true;
  const cv = solCovs(s), mine = FAC[type].cov || []; return mine.length > 0 && cv.has(mine[0]);   // 주 역할이 같은 시설만 인정
}
function solReach(s, type) {   // 이 시설로 인정되는 거리(칸)
  if (s.r >= 90) return 999;
  const k = Math.sqrt(Math.max(1, (FAC[type].cost || 1) / solBaseCost(s)));
  return s.r * Math.min(2, k);
}
function solSimilar(s) { if (!s.fac) return []; return Object.keys(FAC).filter(f => !s.fac.includes(f) && solAccepts(s, f) && !FAC[f].unique); }
function buildCount(p) {
  const s = PROBLEMS[p.type].sols[p.sol], t0 = tiles[p.loc]; let n = 0;
  for (const t of tiles) {
    const dist = Math.hypot(t.i - t0.i, t.j - t0.j);
    if (s.fac) { if (solAccepts(s, t.type) && dist <= solReach(s, t.type)) n++; continue; }
    if (dist > s.r) continue;
    if (false) n++;
    else if (s.zone && s.zone.includes(t.type)) n++;
    else if (s.deco && t.type === 'road') s.deco.forEach(d => { if (t.deco & DECO_BITS[d]) n++; });
  }
  return Math.max(0, n - p.base);
}
function prepBuild(p) { const s = PROBLEMS[p.type].sols[p.sol]; if (s.kind === 'build') { p.base = 0; p.base = buildCount(p); } }
function startBuildMission(p) {
  const s = PROBLEMS[p.type].sols[p.sol]; S.activeBuild = p.id;
  if (s.fac) setTool({ id: 'fac_' + s.fac[0], kind: 'fac', fac: s.fac[0] });
  else if (s.deco) setTool({ id: 'deco_' + s.deco[0], kind: 'deco', deco: s.deco[0] });
  else setTool(TOOLS.find(t => t.zone === s.zone[0]));
  if (s.r < 90) focusTile(p.loc);
  showBanner(p);
}
function showBanner(p) {
  const s = PROBLEMS[p.type].sols[p.sol], t = tiles[p.loc];
  $('#bannerTxt').innerHTML = `🎯 ${PROBLEMS[p.type].icon} ${PROBLEMS[p.type].name}: ${s.r < 90 ? '초록 원 안에 ' : ''}${solWhat(s)} ${buildCount(p)}/${s.need}개 설치`;
  $('#banner').style.display = 'flex'; $('#hint').style.display = 'none';
  targetRing.visible = s.r < 90;
  if (s.r < 90) { const rr = (s.r + 0.5) * T; targetRing.scale.set(rr, rr, 1); targetRing.position.set(tileX(t.i), Math.max(0, tileH(t.i, t.j)) + 0.3, tileZ(t.j)); }
}
function hideBanner() { $('#banner').style.display = 'none'; $('#hint').style.display = ''; targetRing.visible = false; }
$('#bannerX').onclick = () => { S.activeBuild = null; hideBanner(); setTool(TOOLS[0]); };
function checkBuildProgress() {
  for (const p of [...S.problems]) {
    if (p.step !== 4) continue; const s = PROBLEMS[p.type].sols[p.sol]; if (s.kind !== 'build') continue;
    if (buildCount(p) >= s.need) { setTool(TOOLS[0]); resolveProblem(p); }
    else if (S.activeBuild === p.id) showBanner(p);
  }
}

// ---------- quiz ----------
function askQuiz() {
  const pool = QUIZ.map((q, i) => i).filter(i => !S.quizAsked.includes(i));
  if (!pool.length) S.quizAsked = [];
  const qi = (pool.length ? pool : QUIZ.map((q, i) => i))[(Math.random() * (pool.length || QUIZ.length)) | 0];
  S.quizAsked.push(qi);
  const Q = QUIZ[qi]; const opts = shuffle(Q.opts.map((t, i) => ({ t, ok: i === 0 })));
  const prev = speed; setSpeed(0); sfx('alert');
  const render = (ans) => openModal(`<h2>🎤 시장님께 질문이 있어요!</h2>
    <div class="bubble"><div class="face">${Q.who.split(' ')[0]}</div><div class="txt"><b>${Q.who.split(' ').slice(1).join(' ')}</b>${Q.q}</div></div>
    ${opts.map((o, i) => `<button class="opt ${ans != null ? (o.ok ? 'right' : ans === i ? 'wrong' : '') : ''}" data-q="${i}" ${ans != null ? 'disabled' : ''}>${o.t}</button>`).join('')}
    ${ans != null ? `<div class="fb ${opts[ans].ok ? 'good' : 'bad'}">${opts[ans].ok ? '정답이에요! 주민 참여 점수 +3, 💰+150' : '아쉬워요!'} ${Q.explain}</div><div class="mrow"><button class="btn" data-close>계속하기</button></div>` : ''}`, () => setSpeed(prev || 1));
  render(null);
  $('#modal').onclick = e => {
    const b = e.target.closest('[data-q]'); if (!b || b.disabled) return; const i = +b.dataset.q;
    if (opts[i].ok) { S.civic = Math.min(100, S.civic + 3); S.money += 150; sfx('coin'); } else { S.civic -= 1; sfx('bad'); }
    render(i); updateUI();
  };
}

// ---------- side panel ----------
$('#tabs').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; sideTab = b.dataset.t; document.querySelectorAll('#tabs button').forEach(x => x.classList.toggle('on', x === b)); renderSide(); });
$('#sideToggle').onclick = () => { $('#side').classList.toggle('hide'); $('#sideToggle').classList.toggle('hide'); $('#sideToggle').textContent = $('#side').classList.contains('hide') ? '‹' : '›'; document.body.classList.toggle('sideHidden', $('#side').classList.contains('hide')); setTimeout(() => window.__toolbarUpd && window.__toolbarUpd(), 300); };
const barC = v => v >= 70 ? 'var(--green)' : v >= 45 ? 'var(--yellow)' : 'var(--red)';
function renderSide() {
  if (!C) return;
  const el = $('#sideBody'); let h = '';
  if (sideTab === 'prob') {
    if (!S.problems.length) h = `<div class="empty">📭 지금은 민원이 없어요.<br>도시가 커지면 여러 가지 지역 문제가 생겨요.<br><br>해결한 문제: <b>${S.solved}개</b></div>`;
    else h = `<p style="font-size:12.5px;color:var(--sub);margin:2px 2px 8px">주민들의 목소리를 듣고 문제를 해결해 주세요. 지도 위 빨간 표시를 눌러도 돼요.</p>` + S.problems.map(p => { const D = PROBLEMS[p.type]; return `<div class="card click" data-pid="${p.id}"><h5>${D.icon} ${D.name} <span class="pill ${p.sev >= 3 ? 'red' : p.sev === 2 ? 'yellow' : ''}">${'🔥'.repeat(p.sev)}</span></h5><p>${D.say}</p><div style="margin-top:6px"><span class="pill blue">${D.cat}</span><span class="pill">${STEP_NAMES[p.step]}</span><span class="pill">${p.age}일째</span></div></div>`; }).join('') + `<p style="font-size:12px;color:var(--sub);text-align:center">해결한 문제: <b>${S.solved}개</b></p>`;
  } else if (sideTab === 'proj') {
    const projCard = ([k, P]) => {
      const st = S.projects[k]; const ok = P.req(C);
      let foot = '';
      if (st && st.status === 'run') foot = `<div class="bar"><div style="width:${100 * (1 - st.left / P.days)}%;background:var(--blue)"></div></div><span class="pill blue">진행 중 · ${st.left}일 남음</span>`;
      else if (st && st.status === 'done') foot = `<span class="pill green">✅ 운영 중</span>`;
      else if (st && st.status === 'cool' && S.day < st.until) foot = `<span class="pill">다음 축제까지 ${st.until - S.day}일</span>`;
      else foot = `<button class="btn ${ok ? 'coral' : 'ghost'}" data-proj="${k}" ${ok && S.money >= P.cost ? '' : 'disabled'} style="padding:6px 12px;font-size:13px">💰${fmt(P.cost)} 유치하기</button>`;
      return `<div class="card"><h5>${P.icon} ${P.name}</h5><p>🎁 ${P.reward} · ⏱ ${P.days}일</p><p style="margin:3px 0 7px">${ok ? '✅' : '🔒'} 조건: ${P.reqText}</p>${foot}</div>`;
    };
    h = `<p style="font-size:12.5px;color:var(--sub);margin:2px 2px 8px">도시를 꾸미고 시설을 갖추면 새로운 사업을 유치할 수 있어요.</p>` + Object.entries(PROJECTS).filter(([, P]) => !P.promo).map(projCard).join('')
      + `<h4 style="margin:14px 2px 4px">📣 우리 지역 알리기</h4><p style="font-size:12.5px;color:var(--sub);margin:0 2px 8px">지역의 자연환경·역사·문화·생산물을 알리면 관광객이 찾아와요. (관광 수입 하루 +${C.tourism})</p>` + Object.entries(PROJECTS).filter(([, P]) => P.promo).map(projCard).join('');
  } else if (sideTab === 'stat') {
    const rows = [['😊 주민 만족도', C.sat], ['🌿 환경', C.env], ['🛡️ 안전', C.safety], ['🚗 교통', C.traffic], ['🏥 복지·교육', C.welfare], ['🙋 주민 참여·문제 해결', C.civic]];
    h = `<div class="card"><h5>⭐ 도시 평가 ${gradeOf(C.rating)} (${Math.round(C.rating)}점)</h5>${rows.map(([n, v]) => `<div class="srow"><span>${n}</span><span>${Math.round(v)}</span></div><div class="bar"><div style="width:${v}%;background:${barC(v)}"></div></div>`).join('')}</div>
      <div class="card"><h5>👥 인구와 일자리</h5><div class="kv"><b>인구</b><span>${fmt(C.pop)}명</span><b>일자리</b><span>${fmt(C.jobs)}개 (상업 ${C.jobsC} · 공업 ${C.jobsI})</span><b>건물</b><span>🏠${C.res} 🏬${C.com} 🏭${C.ind}</span><b>🚚 물류 가점</b><span>고속도로 옆 공장 ${C.logiN}곳 · 하루 +${C.logiIncome}</span><b>🗺️ 땅</b><span>${C.districts}/9 지역</span><b>나무</b><span>🌳 ${C.trees}</span></div></div>
      ${renderBudgetCard()}
      <div class="card"><h5>📈 도시 평가 변화</h5>${sparkline()}</div>`;
  } else if (sideTab === 'policy') h = renderPolicyTab();
  else if (sideTab === 'route') h = renderRouteTab();
  else if (sideTab === 'study') h = renderStudyTab();
  else if (sideTab === 'advice') h = renderAdviceTab();
  else if (sideTab === 'goal') {
    h = missionCard() + QUESTS.map((q, i) => `<div class="card" style="${i === S.quest ? 'border-color:var(--blue);background:#f3f7ff' : i < S.quest ? 'opacity:.55' : ''}"><h5>${i < S.quest ? '✅' : i === S.quest ? '🎯' : '⬜'} ${q.t}</h5><p>보상 💰${fmt(q.r)}</p></div>`).join('') + renderBadges();
  }
  el.innerHTML = h;
}
function renderBudgetCard() {
  const L = S.ledger || {}, TX = S.taxes || TAX_DEF;
  const row = (n, v) => v ? `<b>${n}</b><span class="${v >= 0 ? 'up' : 'down'}">${v >= 0 ? '+' : ''}${fmt(Math.round(v))}</span>` : '';
  const inc = [['🏠 주민세', L.resTax], ['🏬 상업세', L.comTax], ['🏭 공업세', L.indTax], ['📸 관광', L.tour], ['🚚 물류', L.logi], ['🚢 특산물 수출', L.export], ['💼 사업 수익', L.proj], ['🧺 식량 수입(사 오기)', L.import], ['🎟️ 레저 입장료', L.ticket]];
  const exp = [['🛣️ 도로·철도 관리', L.roads], ['🏛️ 시설 운영', L.fac], ['🗑️ 주민 서비스(쓰레기·행정)', L.service], ['📜 정책', L.policy], ['🏦 대출 이자', L.interest], ['🚌 대중교통 운행', L.transit]];
  const taxRow = (z, n, hint) => `<div class="srow" style="align-items:center"><span>${n} <small style="color:var(--sub)">${hint}</small></span><span style="display:flex;gap:6px;align-items:center"><button class="btn ghost" style="padding:2px 9px" data-taxz="${z}" data-d="-1">−</button><b style="min-width:34px;text-align:center">${TX[z]}%</b><button class="btn ghost" style="padding:2px 9px" data-taxz="${z}" data-d="1">+</button></span></div>`;
  const loan = (S.loan || 0) > 0 ? `<p style="margin:6px 0">🏦 빌린 돈 <b>${fmt(S.loan)}</b> · 하루 이자 ${fmt(Math.round(S.loan * S.loanRate))}</p><button class="btn" data-repay>모두 갚기</button>`
    : `<div class="mrow" style="justify-content:flex-start">${LOANS.map((l, i) => `<button class="btn ghost" data-loan="${i}">${l.name} ${fmt(l.amt)} (하루 이자 ${(l.rate * 100).toFixed(1)}%)</button>`).join('')}</div>`;
  return `<div class="card"><h5>💰 시 살림 (하루)</h5><div class="kv">${row('합계', S.lastIncome)}</div>
    <p style="margin:8px 0 2px;font-weight:700">들어오는 돈</p><div class="kv">${inc.map(r => row(...r)).join('') || '<b>-</b><span>아직 없어요</span>'}</div>
    <p style="margin:8px 0 2px;font-weight:700">나가는 돈</p><div class="kv">${exp.map(r => row(...r)).join('')}</div></div>
    <div class="card"><h5>🧾 세율 정하기</h5><p style="font-size:12.5px;color:var(--sub);margin:0 0 6px">세금을 올리면 수입은 늘지만 그 지구로 오려는 사람·가게·공장이 줄어요. 주민세가 높으면 만족도도 떨어져요.</p>
    ${taxRow('res', '🏠 주민세', '땅값 높은 동네일수록 많이 걷혀요')}${taxRow('com', '🏬 상업세', '손님(인구·관광객)이 많아야 걷혀요')}${taxRow('ind', '🏭 공업세', '고속도로·철도로 팔 곳이 있어야 많이 걷혀요')}</div>
    ${ticketCard()}
    <div class="card"><h5>🏦 대출</h5><p style="font-size:12.5px;color:var(--sub);margin:0 0 6px">급할 때 돈을 빌릴 수 있지만, 갚을 때까지 매일 이자가 나가요.</p>${loan}</div>`;
}
function sparkline() {
  const hs = S.history.slice(-60); if (hs.length < 2) return '<p>며칠 더 지나면 그래프가 보여요.</p>';
  const w = 280, hgt = 70, xs = (i) => i / (hs.length - 1) * w, ys = v => hgt - v / 100 * hgt;
  const d = hs.map((p, i) => `${i ? 'L' : 'M'}${xs(i).toFixed(1)},${ys(p[2]).toFixed(1)}`).join('');
  return `<svg width="100%" viewBox="0 0 ${w} ${hgt + 4}"><path d="${d}" fill="none" stroke="#3a78f2" stroke-width="2.5" stroke-linejoin="round"/><line x1="0" x2="${w}" y1="${ys(80)}" y2="${ys(80)}" stroke="#2fb36b" stroke-dasharray="4 4"/><text x="${w - 2}" y="${ys(80) - 3}" font-size="10" text-anchor="end" fill="#2fb36b">A등급</text></svg>`;
}
$('#sideBody').addEventListener('click', e => {
  const c = e.target.closest('[data-pid]'); if (c) { openProblem(+c.dataset.pid); return; }
  const pj = e.target.closest('[data-proj]'); if (pj && !pj.disabled) { startProject(pj.dataset.proj); return; }
  const sw = e.target.closest('[data-pol]'); if (sw) { const k = sw.dataset.pol; S.policies[k] = !S.policies[k]; toast(`${POLICIES[k].icon} '${POLICIES[k].name}' ${S.policies[k] ? '시행' : '중단'}!`, S.policies[k] ? 'good' : ''); C = computeAll(); updateUI(); return; }
  const dz = e.target.closest('[data-dis]'); if (dz) { S.disasters = !S.disasters; renderSide(); return; }
  const sb = e.target.closest('[data-study]'); if (sb) { ({ journal: openJournal, life: openLife, trade: openTrade, fp: () => { setTool(TOOLS[0]); startFirstPerson(); }, v_mountain: () => openVillages('mountain'), v_sea: () => openVillages('sea'), v_plain: () => openVillages('plain'), cbd: () => { if (C.cbd >= 0) focusTile(C.cbd); } })[sb.dataset.study](); return; }
  const vb = e.target.closest('[data-view]'); if (vb) { const b2 = document.querySelector(`#vList [data-v="${vb.dataset.view}"]`); $('#views').classList.add('open'); b2 && b2.click(); return; }
  const tx = e.target.closest('[data-taxz]'); if (tx) { const z = tx.dataset.taxz; S.taxes = S.taxes || { ...TAX_DEF }; S.taxes[z] = clamp(S.taxes[z] + (+tx.dataset.d), 0, 20); C = computeAll(); updateUI(); renderSide(); return; }
  const ln = e.target.closest('[data-loan]'); if (ln) { const L = LOANS[+ln.dataset.loan]; if ((S.loan || 0) > 0) { toast('먼저 빌린 돈을 갚아야 또 빌릴 수 있어요.', 'warn'); return; } S.loan = L.amt; S.loanRate = L.rate; S.money += L.amt; sfx('coin'); toast(`🏦 ${fmt(L.amt)}을 빌렸어요. 매일 이자 ${fmt(Math.round(L.amt * L.rate))}을 내야 해요.`, 'warn'); updateUI(); renderSide(); return; }
  const rp = e.target.closest('[data-repay]'); if (rp) { if (S.money < S.loan) { toast('갚을 돈이 부족해요.', 'bad'); return; } S.money -= S.loan; toast(`✅ 빚 ${fmt(S.loan)}을 모두 갚았어요!`, 'good'); S.loan = 0; S.loanRate = 0; sfx('win'); updateUI(); renderSide(); return; }
});

// ---------- top bar ----------
const gradeOf = r => r >= 90 ? 'S' : r >= 80 ? 'A' : r >= 65 ? 'B' : r >= 50 ? 'C' : 'D';
const GCOL = { S: '#8a5cf6', A: '#2fb36b', B: '#3a78f2', C: '#f5b623', D: '#e5484d' };
function updateUI() {
  if (!C) return;
  $('#cityName').textContent = S.name;
  $('#cityTitle').textContent = C.pop < 100 ? '작은 마을' : C.pop < 300 ? '마을' : C.pop < 700 ? '소도시' : C.pop < 1500 ? '도시' : '대도시';
  $('#sDay').textContent = `${S.day}일`;
  $('#sMoney').textContent = fmt(S.money);
  $('#sMoneyD').textContent = (S.lastIncome >= 0 ? '+' : '') + fmt(S.lastIncome) + '/일'; $('#sMoneyD').className = 'delta ' + (S.lastIncome >= 0 ? 'up' : 'down');
  $('#sPop').textContent = fmt(C.pop);
  $('#sSat').textContent = Math.round(C.sat);
  { const v = C.sat, idx = v < 20 ? 0 : v < 40 ? 1 : v < 60 ? 2 : v < 80 ? 3 : 4; $('#sFaces').innerHTML = ['😡', '😟', '😐', '🙂', '😄'].map((f, i) => `<i class="${i === idx ? 'on' + (idx < 2 ? ' low' : idx === 2 ? ' mid' : '') : ''}">${f}</i>`).join(''); }
  $('#sPow').innerHTML = `⚡<b style="color:${C.powerR < 1 ? 'var(--red)' : C.powerR < 1.15 ? '#c98a00' : 'inherit'}">${Math.min(999, Math.round(C.powerDem / Math.max(1, C.powerSup) * 100))}%</b>`;
  $('#sWat').innerHTML = `💧<b style="color:${C.waterR < 1 ? 'var(--red)' : C.waterR < 1.15 ? '#c98a00' : 'inherit'}">${Math.min(999, Math.round(C.waterDem / Math.max(1, C.waterSup) * 100))}%</b>`;
  const g = gradeOf(C.rating); $('#grade').textContent = g; $('#grade').style.background = GCOL[g];
  $('#grade').title = `도시 평가 ${Math.round(C.rating)}점\n만족도 ${Math.round(C.sat)} · 환경 ${Math.round(C.env)} · 안전 ${Math.round(C.safety)} · 교통 ${Math.round(C.traffic)} · 복지 ${Math.round(C.welfare)} · 주민참여 ${Math.round(C.civic)}`;
  const pb = $('#probBadge'); pb.style.display = S.problems.length ? 'block' : 'none'; pb.textContent = S.problems.length;
  for (const [id, z] of [['#dR', 'res'], ['#dC', 'com'], ['#dI', 'ind']]) {
    const v = C.demand[z], el = $(id); const hh = Math.abs(v) * 50;
    el.style.height = hh + '%'; el.style.background = v >= 0 ? { res: 'var(--res)', com: 'var(--com)', ind: 'var(--ind)' }[z] : 'var(--red)';
    el.style.bottom = v >= 0 ? '50%' : (50 - hh) + '%';
  }
  renderSide(); updateOverlay();
}
function setSpeed(s) { speed = s; document.querySelectorAll('#speed button').forEach(b => b.classList.toggle('on', +b.dataset.s === s)); }
$('#speed').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setSpeed(+b.dataset.s); });

// ---------- report / help / save ----------
$('#bReport').onclick = () => {
  const rows = S.report.map((r, i) => `<div class="card"><h5>${r.icon} ${r.name} <span class="pill blue">${r.cat}</span> <span style="margin-left:auto">${'⭐'.repeat(r.stars)}</span></h5>
    <p>📅 ${r.day}일 · 원인 찾기 ${r.cause ? '✅' : '❌'}<br>💡 해결 방법: ${r.sol}<br>🗣️ 의견 모으기: ${r.med}</p></div>`).join('');
  const text = `[${S.name} 지역 문제 해결 기록]\n` + S.report.map((r, i) => `${i + 1}. ${r.name}(${r.cat}) - 해결 방법: ${r.sol} / 의견 모으기: ${r.med} / 별 ${r.stars}개`).join('\n') + `\n도시 평가: ${gradeOf(C.rating)} (${Math.round(C.rating)}점), 인구 ${C.pop}명`;
  openModal(`<h2>📘 문제 해결 활동 기록</h2><p style="color:var(--sub);font-size:14px">내가 해결한 지역 문제와 선택한 방법을 정리했어요. 수업 활동지에 옮겨 적어 보세요.</p>
    ${rows || '<div class="empty">아직 해결한 문제가 없어요.</div>'}
    <div class="mrow">${S.report.length ? '<button class="btn ghost" id="copyRep">📋 글로 복사하기</button>' : ''}<button class="btn" data-close>닫기</button></div>`);
  const cb = $('#copyRep'); if (cb) cb.onclick = () => { navigator.clipboard.writeText(text).then(() => toast('📋 복사했어요!', 'good'), () => toast('복사할 수 없어요. 화면을 보고 적어 주세요.', 'bad')); };
};
function helpHtml() {
  return `<h2>❓ 시장님 안내서</h2>
  <div class="card"><h5>🏙️ 도시 만들기</h5><p>① 🛣️ 도로를 놓고 ② 도로 옆에 🏠주거 · 🏬상업 · 🏭공업지구를 지정해요. ③ 왼쪽 아래 '필요한 지구' 막대가 높은 지구를 늘려요.<br>공업지구는 오염과 소음이 생기니 주거지구와 떨어뜨리고, 사이에 나무를 심어요.</p></div>
  <div class="card"><h5>🌳 조경·거리·지형</h5><p>숲, 꽃밭, 공원, 연못, 정자로 꾸미고 💡거리 도구로 도로 양쪽에 가로수·가로등·CCTV를 설치해요. 💎땅값이 오르면 건물이 5단계까지 자라요.<br>⛰️지형 도구로 땅을 올리면 주변이 자연스러운 비탈이 돼요. 건물은 평평한 땅에만 지을 수 있어요. 🌍버튼으로 계절·숲·산을 바꿔요.</p></div>
  <div class="card"><h5>🌲 환경과 도시 탐구</h5><p>🧭<b>탐구</b> 탭에서 자연환경·인문환경 비율, 인구(낮·밤, 나이), 교통수단 이용 비율, 1·2·3차 산업, 다른 지역과의 교류를 살펴봐요. 📔개발 일지로 처음과 지금을 비교하고, 👣주민의 하루를 따라가요. 🌾<b>촌락</b> 도구로 논·밭·과수원·목장·어촌·휴양림을 만들어 자연환경을 이용해요.</p></div>
  <div class="card"><h5>📜 정책·예산·재난</h5><p>📜<b>정책</b> 탭에서 조례(차 없는 거리, 트럭 통행 금지, 녹지 보전 등)를 켜고 끄고, 부서별 예산을 정해요. 전기(⚡)·수돗물(💧) 사용량이 100%를 넘으면 건물이 자라지 않아요. 비가 많이 오면 강가 낮은 땅과 숲을 없앤 비탈에 피해가 생겨요. 🗣️<b>자문</b> 탭에서 환경·경제·안전 자문관의 의견을 들어요.</p></div>
  <div class="card"><h5>🛣️ 고속도로 · 🗺️ 지역 확장</h5><p>🚇교통 도구의 맨 앞에 고속도로가 있어요. 서쪽 입구 고속도로와 이어 주면 트럭이 다니고, 고속도로 3칸 안의 공업지구는 <b>물류 가점</b>(성장 1.7배, 땅값 조건 완화, 추가 수입, 시내 교통량 감소)을 받아요. 🗺️ 버튼으로 이웃 땅을 사서 도시를 넓혀요.</p></div>
  <div class="card"><h5>🚇 대중교통</h5><p>버스 정류장, 터미널, 지하철역, 공영 자전거로 교통 혼잡을 줄여요. 🛤️철도를 놓고 그 옆에 🚉기차역을 지으면 기차가 달려요. 아파트 5단계·고층 오피스는 대중교통이 가까이 있어야 해요.</p></div>
  <div class="card"><h5>📮 지역 문제 해결 5단계</h5><p>① 문제 확인 → ② 원인 찾기 → ③ 해결 방안 찾기(비용·효과 비교) → ④ 의견 모으기(대화와 타협) → ⑤ 실천하기<br>주민의 의견을 존중할수록 🙋주민 참여 점수와 ⭐도시 평가가 올라요.</p></div>
  <div class="card"><h5>💼 사업 유치</h5><p>도시가 조건을 갖추면 축제, 관광, 산업 단지 같은 사업을 유치해 매일 수입을 얻을 수 있어요.</p></div>
  <div class="card"><h5>🎮 조작</h5><p>왼쪽 끌기: 지도 이동(살펴보기) 또는 설치 · 오른쪽 끌기: 회전 · 휠: 확대/축소 · WASD/화살표: 이동 · Space: 멈춤 · Esc: 취소</p></div>
  <div class="mrow"><button class="btn" data-close>알겠어요!</button></div>`;
}
$('#bHelp').onclick = () => openModal(helpHtml());
const SAVE_KEY = 'mayorCity6_save';
function save(silent) {
  try { localStorage.setItem(SAVE_KEY, JSON.stringify({ S, opt: MAPOPT, hc: Array.from(HC, v => Math.round(v * 100) / 100), nat: [...NATURAL], tiles: tiles.map(t => [t.type, t.lvl, t.age, t.deco, t.bridge ? 1 : 0, isZone(t.type) && t.lvl > 0 ? t.var || 0 : 0, t.type === 'part' ? t.ref : 0]), cam: [camera.position.toArray(), controls.target.toArray()] })); if (!silent) toast('💾 이 브라우저에 저장했어요.', 'good'); }
  catch (e) { if (!silent) toast('저장할 수 없는 환경이에요.', 'bad'); }
}
$('#bSave').onclick = () => save(false);
// 아이패드 사파리는 메모리가 모자라면 3D 화면(WebGL)을 강제로 끊어요 → 바로 저장하고 '이어서 하기'로 다시 열 수 있게 안내
renderer.domElement.addEventListener('webglcontextlost', (e) => {
  e.preventDefault(); try { if (running) save(true); } catch (er) { }
  const d = document.createElement('div'); d.id = 'glLost';
  d.style.cssText = 'position:fixed;inset:0;z-index:9999;display:grid;place-items:center;background:rgba(15,20,30,.88);color:#fff;font:600 18px/1.6 sans-serif;text-align:center';
  d.innerHTML = '<div>⚠️ 기기 메모리가 부족해 3D 화면이 멈췄어요.<br><small style="font-weight:400">도시는 방금 저장했어요. 다른 앱·탭을 닫고 다시 열어 주세요.</small><br><button style="margin-top:14px;font:700 18px sans-serif;padding:10px 22px;border-radius:12px;border:0;background:#3fa7ff;color:#fff">🔄 이어서 하기</button></div>';
  d.querySelector('button').onclick = () => { const u = new URL(location.href); u.searchParams.set('continue', '1'); location.href = u.toString(); };
  document.body.appendChild(d);
}, false);
$('#bSun').onclick = () => { fixedDay = !fixedDay; $('#bSun').textContent = fixedDay ? '☀️' : '🌗'; toast(fixedDay ? '☀️ 항상 낮으로 고정했어요.' : '🌗 낮과 밤이 바뀌어요.', ''); };
function loadSaved() { try { const d = localStorage.getItem(SAVE_KEY); return d ? JSON.parse(d) : null; } catch (e) { return null; } }

// ---------- 지형·환경 설정 ----------
function optRow(label, key, dict, live) {
  return `<div class="optrow"><b>${label}</b><div class="seg">${Object.entries(dict).map(([k, v]) => `<button data-opt="${key}" data-v="${k}" class="${MAPOPT[key] === k ? 'on' : ''}">${typeof v === 'string' ? v : v.icon + ' ' + v.name}</button>`).join('')}</div>${live ? '' : ''}</div>`;
}
function openEnv() {
  openModal(`<h2>🌍 지형·환경 설정</h2>
    <p style="color:var(--sub);font-size:14px;margin:0 0 10px">바로 바뀌어요. 강 모양과 도시 안의 지형은 새 도시를 만들 때 고를 수 있어요.</p>
    ${optRow('계절', 'season', SEASONS)}
    ${optRow('주변 숲', 'forest', FOREST)}
    <div class="optrow"><b>주변 산 높이</b><input type="range" id="mtn" min="0.3" max="1.8" step="0.1" value="${MAPOPT.mountain}" style="width:220px"></div>
    <div class="optrow"><b>산의 모양</b><div class="seg">${Object.entries(RELIEF).map(([k, v]) => `<button data-opt="relief" data-v="${k}" class="${MAPOPT.relief === k ? 'on' : ''}">${v}</button>`).join('')}</div></div>
    <div class="fb mid">⛰️ 도시 안의 땅은 왼쪽 <b>지형</b> 도구로 올리고 내리고 평평하게 만들 수 있어요. 물길·연못도 팔 수 있어요!</div>
    <div class="mrow"><button class="btn" data-close>닫기</button></div>`);
  $('#modal').onclick = e => {
    const b = e.target.closest('[data-opt]'); if (!b) return;
    MAPOPT[b.dataset.opt] = b.dataset.v; S.opt = { ...MAPOPT };
    b.parentElement.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
    if (b.dataset.opt === 'season') applySeason(); else { buildOuter(); buildForest(); }
  };
  $('#mtn').onchange = e => { MAPOPT.mountain = +e.target.value; S.opt = { ...MAPOPT }; buildOuter(); buildForest(); };
}
$('#bEnv').onclick = openEnv;
// ---------- 지역 확장 ----------
function canBuy(k) { const D = DISTRICTS[k]; if (S.unlocked.includes(k)) return '이미 우리 땅'; if (!D.adj.some(a => S.unlocked.includes(a))) return '이웃 지역을 먼저 넓혀요'; if (C.pop < D.pop) return `인구 ${fmt(D.pop)}명 필요`; if (S.money < D.cost) return '예산 부족'; return null; }
function openExpand() {
  const L = [['nw', 'n', 'ne'], ['w', 'core', 'e'], ['sw', 's', 'se']];
  const cell = k => { const D = DISTRICTS[k]; const own = S.unlocked.includes(k); const why = own ? null : canBuy(k);
    if (k === 'core') return `<div class="xcell own"><b>🏙️ 시내</b><span>처음 땅</span></div>`;
    return `<div class="xcell ${own ? 'own' : ''}"><b>${D.icon} ${D.name}</b><span>${own ? '✅ 우리 땅' : `💰${fmt(D.cost)} · 👥${fmt(D.pop)}`}</span>${own ? '' : `<button class="btn ${why ? 'ghost' : 'coral'}" data-buy="${k}" ${why ? 'disabled' : ''}>${why || '넓히기'}</button>`}</div>`; };
  openModal(`<h2>🗺️ 주변 지역 확장</h2><p style="color:var(--sub);font-size:14px;margin:0 0 10px">도시가 커지면 이웃 땅을 사서 넓힐 수 있어요. 노란 선이 우리 시의 경계예요. 서쪽 들판에는 고속도로가 지나가요.</p>
    <div class="xgrid">${L.flat().map(cell).join('')}</div>
    <div class="fb mid">💡 지역을 넓히려면 그 지역과 붙어 있는 땅이 우리 시여야 하고, 인구와 예산이 필요해요.</div>
    <div class="mrow"><button class="btn" data-close>닫기</button></div>`);
  $('#modal').onclick = e => { const b = e.target.closest('[data-buy]'); if (!b || b.disabled) return; buyDistrict(b.dataset.buy); };
}
function buyDistrict(k) {
  if (canBuy(k)) return; const D = DISTRICTS[k];
  S.money -= D.cost; S.unlocked.push(k); S.civic += 1;
  updateGround(); updateBounds(); C = computeAll(); checkQuest(); updateUI();
  const cx = tileX((D.i[0] + D.i[1]) / 2 - 0.5), cz = tileZ((D.j[0] + D.j[1]) / 2 - 0.5);
  fireworks(cx, cz, 5); sfx('win'); toast(`🗺️ '${D.name}'이(가) 우리 시 땅이 됐어요!`, 'good');
  closeModal(); const d = new V3(cx, 0, cz).sub(controls.target); controls.target.add(d); camera.position.add(d);
}
$('#bExpand').onclick = () => openExpand();
function startOpts() {
  const box = $('#startOpts');
  box.innerHTML = optRow('강', 'river', RIVERS) + optRow('땅 모양', 'relief', RELIEF) + optRow('숲', 'forest', FOREST) + optRow('계절', 'season', SEASONS);
  box.onclick = e => { const b = e.target.closest('[data-opt]'); if (!b) return; MAPOPT[b.dataset.opt] = b.dataset.v; b.parentElement.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); previewMap(); };
}
function previewMap() { if (!ASSET_STATE.ok) return; S = freshState('미리보기', MAPOPT); genTerrain(); initTiles(null); applySeason(); C = computeAll(); }

// ---------- start ----------
function startGame(saved) {
  hideFlyout();
  if (saved) {
    MAPOPT = Object.assign(MAPOPT, saved.opt || {});
    S = Object.assign(freshState(saved.S.name, MAPOPT), saved.S);
    HC.set(saved.hc); WATER.clear(); NATURAL.clear(); (saved.nat || []).forEach(k => NATURAL.add(k));
    initTiles(saved.tiles);
    if (saved.cam) { camera.position.fromArray(saved.cam[0]); controls.target.fromArray(saved.cam[1]); }
  } else { S = freshState(($('#inName').value || '새싹시').trim(), MAPOPT); genTerrain(); initTiles(null); }
  const scn = saved ? null : afterNewGameSetup(); REDEV = redevMap(); if (S.redev && S.redev.length) tiles.forEach(t => { if (REDEV.has(t.k)) rebuildTile(t.k, false); }); transitDirty = true; routeDraft = null;
  applySeason(); placeOverlay(); updateBounds();
  cars.forEach(c => removeModel(c.h)); cars.length = 0; trains.forEach(tr => tr.cars.forEach(removeModel)); trains.length = 0;
  S.activeBuild = null;
  C = computeAll();
  markers.forEach((g, id) => removeMarker({ id })); S.problems.forEach(makeMarker);
  $('#start').style.display = 'none'; running = true;
  setTimeout(() => { SNAP.first = captureSnap(); SNAP.firstDay = S.day; }, 1800);
  setTool(TOOLS[0]); updateUI();
  if (scn) setTimeout(() => scenarioWelcome(scn), 300);
  else if (!saved) setTimeout(() => openModal(`<h2>👋 ${S.name}의 시장님, 환영해요!</h2>
    <div class="bubble"><div class="face">🧑‍💼</div><div class="txt"><b>비서 한결</b>시장님, 우리 도시는 이제 막 시작했어요. 서쪽 고속도로에서 이어지는 길을 따라 도시를 만들어 봐요.<br><br>
    <b style="display:inline;color:var(--blue)">첫 목표</b>: 🛣️ 도로를 놓고 그 옆에 🏠주거지구를 지정해 보세요. 건물은 <b>5단계</b>까지 자라요. 오른쪽 🎯목표 탭에서 할 일을 확인할 수 있어요!</div></div>
    <div class="mrow"><button class="btn ghost" id="hlp">❓ 안내서 보기</button><button class="btn coral" data-close>시작하기!</button></div>`), 300);
  setTimeout(() => { const h = $('#hlp'); if (h) h.onclick = () => openModal(helpHtml()); }, 320);
}
$('#bNew').onclick = () => { if (!ASSET_STATE.ok) return; sfx('click'); startGame(null); };
(() => { let u = null; try { u = JSON.parse(localStorage.getItem('mayor_user') || 'null'); } catch (e) { }
  const el = $('#userChip'); if (el) el.innerHTML = `${u && u.nick ? `👤 <b>${u.nick.replace(/</g, '&lt;')}</b> 시장님 · ` : ''}<a href="index.html" style="color:var(--blue)">처음 화면</a> · <span style="opacity:.8">copyright by 온투</span>`; })();
// ---- 아래 도구 막대: 화면이 좁으면 끌기·휠·화살표로 옆으로 넘기기 ----
(() => {
  const bar = $('#tools'), prev = $('#tPrev'), next = $('#tNext');
  const upd = () => {
    const r = bar.getBoundingClientRect(), over = bar.scrollWidth > bar.clientWidth + 2;
    prev.style.left = (r.left - 30) + 'px'; next.style.left = (r.right + 4) + 'px';
    prev.classList.toggle('show', over && bar.scrollLeft > 2); next.classList.toggle('show', over && bar.scrollLeft < bar.scrollWidth - bar.clientWidth - 2);
  };
  let down = null, moved = false;
  bar.addEventListener('pointerdown', e => { if (e.button !== 0) return; down = { x: e.clientX, s: bar.scrollLeft, id: e.pointerId }; moved = false; });
  window.addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - down.x; if (!moved && Math.abs(dx) > 6) { moved = true; bar.classList.add('dragging'); try { bar.setPointerCapture(down.id); } catch (_) { } } if (moved) { bar.scrollLeft = down.s - dx; upd(); } });
  window.addEventListener('pointerup', () => { if (!down) return; down = null; if (moved) setTimeout(() => bar.classList.remove('dragging'), 0); });
  bar.addEventListener('click', e => { if (moved) { e.stopPropagation(); e.preventDefault(); moved = false; } }, true);
  bar.addEventListener('wheel', e => { if (bar.scrollWidth <= bar.clientWidth) return; bar.scrollLeft += (Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX); e.preventDefault(); upd(); }, { passive: false });
  prev.onclick = () => { bar.scrollBy({ left: -240, behavior: 'smooth' }); setTimeout(upd, 350); };
  next.onclick = () => { bar.scrollBy({ left: 240, behavior: 'smooth' }); setTimeout(upd, 350); };
  bar.addEventListener('scroll', upd); window.addEventListener('resize', upd); new ResizeObserver(upd).observe(bar); setTimeout(upd, 500);
  window.__toolbarUpd = upd;
})();
(() => { // 아래 정보 막대도 좁은 화면에서 끌기·휠로 넘기기
  const bar = $('#top'); let d = null, mv = false;
  bar.addEventListener('pointerdown', e => { if (e.button === 0 && bar.scrollWidth > bar.clientWidth) { d = { x: e.clientX, s: bar.scrollLeft }; mv = false; } });
  window.addEventListener('pointermove', e => { if (!d) return; const dx = e.clientX - d.x; if (Math.abs(dx) > 6) mv = true; if (mv) bar.scrollLeft = d.s - dx; });
  window.addEventListener('pointerup', () => { d = null; });
  bar.addEventListener('click', e => { if (mv) { e.stopPropagation(); e.preventDefault(); mv = false; } }, true);
  bar.addEventListener('wheel', e => { if (bar.scrollWidth <= bar.clientWidth) return; bar.scrollLeft += (Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX); e.preventDefault(); }, { passive: false });
})();
$('#bGfx').onclick = () => applyGfx({ high: 'mid', mid: 'low', low: 'high' }[GFX.level]);
$('#bEncy').onclick = () => openEncyclopedia(); $('#bSet').onclick = openSettings; applyUISettings();
$('#bScn').onclick = () => { if (!ASSET_STATE.ok) return; sfx('click'); openScenarioPicker(); };
const sv = loadSaved(); if (sv) { $('#bLoad').style.display = 'inline-block'; $('#bLoad').onclick = () => { if (ASSET_STATE.ok) startGame(sv); }; }
startOpts();

// ---------- loop ----------
const timer = new THREE.Timer(); timer.connect(document);
let fixedDay = false; const _sunDir = new V3();
function updateSky(dt) {
  const phase = (gameTime / (DAY_SEC * 5) + 0.15) % 1, a = phase * Math.PI * 2;
  const el = Math.sin(a) * 0.9 + 0.5;
  const day = fixedDay ? 1 : clamp(el * 1.6, 0, 1), night = 1 - day; DAYL = day;
  sun.position.set(Math.cos(a) * 50, 14 + Math.max(0, el) * 60, 32); sun.intensity = 0.25 + 2.6 * day;
  sun.color.setHSL(0.1, 0.6, 0.6 + 0.35 * day);
  hemi.intensity = 0.25 + 0.6 * day; scene.environmentIntensity = 0.1 + 0.3 * day;
  const sky = scene.background;
  if (day > 0.5) sky.copy(SKY_DUSK).lerp(SKY_DAY, (day - 0.5) * 2); else sky.copy(SKY_NIGHT).lerp(SKY_DUSK, day * 2);
  updateRealSky(day, _sunDir.copy(sun.position).normalize());
  for (const n of nightMats) n.mat.emissiveIntensity = n.k * Math.max(0, night * 1.2 - 0.1);
}
let smokeAcc = 0, perfT = 0, perfN = 0, perfChecks = 0;
const HQ = /[?&]hq/.test(location.search);
function perfGuard(dt) {
  if (HQ || perfChecks > 4 || !running) return;
  perfT += dt; perfN++;
  if (perfT > 4) { const avg = perfT / perfN; perfT = 0; perfN = 0; perfChecks++;
    if (avg > 0.04 && GFX.level === 'high') { applyGfx('mid', true); toast('⚙️ 컴퓨터에 맞게 그래픽을 "보통"으로 바꿨어요. 위쪽 🎨 버튼으로 바꿀 수 있어요.', ''); return; }
    if (avg > 0.045 && sun.shadow.mapSize.x > 2048) { sun.shadow.mapSize.set(2048, 2048); sun.shadow.map && sun.shadow.map.dispose(); sun.shadow.map = null; renderer.setPixelRatio(Math.min(1.25, window.devicePixelRatio)); }
    else if (avg > 0.045 && renderer.shadowMap.enabled) { renderer.shadowMap.enabled = false; sun.castShadow = false; renderer.setPixelRatio(1); scene.traverse(o => { if (o.material) o.material.needsUpdate = true; }); toast('⚙️ 컴퓨터에 맞게 그래픽을 가볍게 바꿨어요.', ''); }
    else if (avg > 0.05) renderer.setPixelRatio(0.75);
  }
}
const _ev = new V3();
function frame() {
  timer.update(); const rawDt = timer.getDelta(); const dt = Math.min(0.05, rawDt); const tNow = timer.getElapsed(); perfGuard(Math.min(rawDt, 0.2));
  if (flatDirty && tiles.length) rebuildFlat();
  if (running) {
    gameTime += dt * (speed ? speed : 0);
    acc += dt * speed;
    if (acc >= DAY_SEC) { acc -= DAY_SEC; dayTick(); }
    const vdt = dt * (speed ? Math.min(speed, 2) : 0);
    updateCars(vdt, dt); updateTrains(vdt, dt); updateShips(vdt, tNow);
    smokeAcc += dt * (speed ? 1 : 0.3);
    if (smokeAcc > (GFX.level === 'low' ? 0.35 : 0.12)) { smokeAcc = 0;
      const dirty = 1 - Math.min(0.6, S.bonus.pollution);
      for (const t of tiles) if (t.type === 'ind' && t.h && t.lvl > 1 && t.lvl < 5) { const M = MODEL[modelFor(t)]; if (!M) continue;
        for (const e of M.emit) { _ev.set(e[0], e[1], e[2]).applyAxisAngle(new V3(0, 1, 0), t.ry || 0); spawnP(tileX(t.i) + _ev.x, t.y + _ev.y, tileZ(t.j) + _ev.z, 0.25 + Math.random() * 0.2, 0.7 + Math.random() * 0.3, (Math.random() - 0.5) * 0.2, 3.5, 0.6, { r: 0.55 + 0.3 * (1 - dirty), g: 0.55 + 0.3 * (1 - dirty), b: 0.58 + 0.3 * (1 - dirty), a: 0.5 * dirty + 0.15 }, 0.9); } }
    }
    for (const g of markers.values()) { g.userData.sprite.position.y = g.userData.base + Math.sin(tNow * 3) * 0.25; const s = 1 + ((tNow * 0.8) % 1) * 1.2; g.userData.ring.scale.set(s, s, 1); g.userData.ring.material.opacity = 0.9 * (1 - ((tNow * 0.8) % 1)); }
    if (targetRing.visible) targetRing.material.opacity = 0.6 + 0.4 * Math.sin(tNow * 4);
  }
  animLandmarks(dt, performance.now() / 1000); updateRouteGlow(performance.now() / 1000); updateNoRoadSigns(performance.now() / 1000); updateXings(performance.now() / 1000, dt);
  for (const t of tiles) if (t.extra && !t.extra.userData.kind) { if (t.extra.userData.spin) t.extra.userData.spin.forEach((g, i) => g.rotation.z += dt * (1.3 + i * 0.25)); else t.extra.rotation.z += dt * 1.6; }
  for (let q = anims.length - 1; q >= 0; q--) { const a = anims[q]; a.a += dt; const x = Math.min(1, a.a / a.d); const e = 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2);
    const ee = x >= 1 ? 1 : Math.max(0.01, e);
    if (a.t.h && a.t.big && fsize(a.t.type) > 1) { const b = a.t.big; setModelMatrix(a.t.h, new THREE.Matrix4().compose(new V3(b.cx, a.t.y, b.cz), new THREE.Quaternion().setFromEuler(new THREE.Euler(b.a, a.t.ry, 0, 'YXZ')), new V3(b.sc[0], b.sc[1] * ee, b.sc[0]))); }
    else if (a.t.h) setModelMatrix(a.t.h, placeMatrix(tileX(a.t.i), a.t.y, tileZ(a.t.j), a.t.ry, ee));
    if (x >= 1) anims.splice(q, 1); }
  waterNormal.offset.set(tNow * 0.02, tNow * 0.013);
  if (C) MAT.water.color.setHex(C.waterBad ? 0x5f8a6a : (MAPOPT.season === 'winter' ? 0x7fa8c2 : 0x1f6795));
  for (const c of clouds) { const a = Math.atan2(c.position.z, c.position.x) + c.userData.v * dt * 0.004, d = Math.hypot(c.position.x, c.position.z); c.position.x = Math.cos(a) * d; c.position.z = Math.sin(a) * d; }
  updateSky(dt); updateParticles(dt); extraFrame(dt);
  const tg = controls.target; tg.x = clamp(tg.x, -HALF - 4, HALF + 4); tg.z = clamp(tg.z, -HALF - 4, HALF + 4); tg.y = 0;
  if (!FP.on) controls.update(dt);
  waterU.uT.value = tNow;
  if (shouldDraw()) renderScene();
}
// 터치에서는 마우스 툴팁이 안 뜨니, 등급을 누르면 점수표를 보여줘요
$('#grade').addEventListener('click', () => { if (C) toast('🏅 ' + $('#grade').title.replace(/\n/g, ' · '), ''); });
// ---------- boot ----------
applyGfx((location.search.match(/gfx=(high|mid|low)/) || [])[1] || GFX.level, true);
genTerrain(); updateGround(); updateGridLines(); buildOuter();
renderer.setAnimationLoop(frame);
$('#bNew').disabled = true; $('#loadMsg').textContent = '🧱 Blender 3D 모델 불러오는 중…';
loadAssets(p => { $('#loadMsg').textContent = `🧱 Blender 3D 모델 불러오는 중… ${Math.round(p * 100)}%`; }).then(() => {
  $('#loadMsg').textContent = ''; $('#bNew').disabled = false; previewMap();
  if (/[?&]continue/.test(location.search)) { const s0 = loadSaved(); if (s0) setTimeout(() => startGame(s0), 50); }
}).catch(err => { $('#loadMsg').textContent = '⚠️ 3D 모델을 불러오지 못했어요. 새로고침해 주세요.'; console.error(err); });
window.__ev = () => floodEvent(); window.__game = { wx: () => ({ SNOW_U, WX }), fpP: () => fpPersonas().map(p => (p.job || p.gen) + ":" + p.dest.join("|")), fp: () => { startFirstPerson(); const r = FP.on ? [FP.name, FP.age, FP.job, FP.mode, FP.go, FP.path.length, FP.subj] : null; endFirstPerson(false); return r; }, carOverlap: () => { let n = 0; for (let a = 0; a < cars.length; a++) for (let b = a + 1; b < cars.length; b++) { const p = cars[a].pos, q = cars[b].pos; if (Math.hypot(p.x - q.x, p.z - q.z) < 0.45) n++; } return [cars.length, n]; }, placeIssue: (k, tl) => placeIssue(tiles[k], tl), inspect: k => inspect(tiles[k]), setTime: v => gameTime = v, get S() { return S; }, get C() { return C; }, tiles, dayTick, startGame, addProblem, openProblem, setTool, applySel, selection, tileAt, setSpeed, camera, controls, MAPOPT: () => MAPOPT, applySeason, cars, trains, pickVehicle, areaMix, tileX, tileZ, trains, tiles, ships: SHIP, DB, canPlace, placeIssue, applyAgreed: s => { debateAgreed = true; applySel(s); debateAgreed = false; }, unlockAll: () => { S.unlocked = Object.keys(DISTRICTS); }, buildCount, solReach, solAccepts, solSimilar, prepBuild, PROBLEMS, FAC, MODEL, GFX, renderer, applyGfx, BATCH, startScenario: id => startScenario(id), scene, addModel, placeMatrix, removeModel, lodName, DEVICE, setFixedDay: v => { fixedDay = v; } };
