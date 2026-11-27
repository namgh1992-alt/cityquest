// ===================== 이웃 촌락 비교 (산지촌·어촌·농촌) =====================
const VILLAGES = {
  mountain: { icon: '⛰️', name: '산지촌 · 솔골 마을', short: '산지촌', nature: '높은 산, 깊은 계곡, 울창한 숲. 여름에도 시원하고 겨울엔 눈이 많이 와요.', work: '고랭지 배추·감자, 산나물·버섯·약초 캐기, 목장, 숲 가꾸기, 휴양림·스키장 관광',
    pop: '약 120명 (어르신 38%)', traffic: '구불구불한 산길, 버스가 하루 4번', facility: '마을회관, 보건지소, 작은 분교', trouble: '교통이 불편하고 병원이 멀어요. 젊은이가 줄고, 비가 많이 오면 산사태 걱정이 있어요.',
    give: '🌲 목재·산나물·버섯, 🏕️ 휴양 관광', want: '🏥 의료 버스, 🚌 버스 노선', pact: { food: 10, tour: 18, cost: 600, upkeep: 3 } },
  sea: { icon: '🌊', name: '어촌 · 갈매기 마을', short: '어촌', nature: '푸른 바다와 갯벌, 모래사장, 바위섬. 바닷바람이 불어요.', work: '고기잡이, 김·굴·전복 양식, 소금 만들기, 수산물 시장, 해수욕장·갯벌 체험 관광',
    pop: '약 260명 (어르신 30%)', traffic: '해안 도로, 섬을 잇는 여객선', facility: '항구, 수산물 위판장, 등대, 마을회관', trouble: '태풍이 오면 배가 못 나가요. 바다가 더러워지면 물고기가 줄어요.',
    give: '🐟 생선·김·굴, 🏖️ 바다 관광', want: '🧊 냉동 창고, 🚚 판매 판로', pact: { food: 15, tour: 12, cost: 700, upkeep: 3 } },
  plain: { icon: '🌾', name: '농촌 · 너른들 마을', short: '농촌', nature: '넓고 평평한 들판, 들 사이로 흐르는 하천. 물을 대기 좋아요.', work: '벼농사, 비닐하우스 채소, 과수원, 소·돼지 기르기, 농산물 가공',
    pop: '약 340명 (어르신 28%)', traffic: '논길(농로)과 국도, 버스가 하루 8번', facility: '농협, 정미소, 마을회관, 초등학교', trouble: '일손이 부족하고 농산물 값이 들쭉날쭉해요. 농약이 하천을 더럽힐 수 있어요.',
    give: '🍚 쌀·채소·과일', want: '👷 일손, 🛒 직거래 장터', pact: { food: 22, tour: 6, cost: 500, upkeep: 2 } },
};
let vRenderer = null, vScene = null, vCam = null, vRAF = 0, vKey = 'mountain';
function vModel(g, name, x, z, ry = 0, s = 1, y = null, hf = null) {
  const M = MODEL[name]; if (!M) return; const grp = new THREE.Group();
  for (const p of M.parts) { const m = new THREE.Mesh(p.geo, GMAT[p.mat]); m.castShadow = true; m.receiveShadow = true; grp.add(m); }
  grp.position.set(x, y != null ? y : (hf ? hf(x, z) : 0), z); grp.rotation.y = ry; grp.scale.setScalar(s); g.add(grp); return grp;
}
function buildVillage(key) {
  const sc = new THREE.Scene(); sc.background = new THREE.Color(key === 'sea' ? 0xbfe3f5 : 0xcfe6f7); sc.fog = new THREE.Fog(sc.background, 40, 90);
  sc.add(new THREE.HemisphereLight(0xffffff, 0x8aa070, 1.6)); const sun = new THREE.DirectionalLight(0xfff2dd, 2.4); sun.position.set(14, 22, 10); sun.castShadow = true; sun.shadow.mapSize.set(1024, 1024); Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20 }); sc.add(sun);
  const r = rng(key.length * 77); const g = new THREE.Group(); sc.add(g);
  let hf;
  if (key === 'mountain') hf = (x, z) => Math.max(0, 7 * Math.exp(-((x + 7) ** 2 + (z + 8) ** 2) / 50) + 6 * Math.exp(-((x - 9) ** 2 + (z + 6) ** 2) / 40) + 3.2 * Math.exp(-((x - 2) ** 2 + (z + 14) ** 2) / 60) + 0.12 * Math.sin(x * 0.7) * Math.cos(z * 0.6) + (z > 4 ? 0 : 0) - 0.2) * (z < 7 ? 1 : 0.2);
  else if (key === 'sea') hf = (x, z) => z > 3 ? -0.6 - (z - 3) * 0.15 : (z > 1 ? (3 - z) * 0.08 : 0.16 + Math.max(0, 2.5 * Math.exp(-((x + 10) ** 2 + (z + 9) ** 2) / 30)));
  else hf = (x, z) => (Math.abs(z - 3.5 - Math.sin(x * 0.2) * 1.2) < 0.9 ? -0.35 : 0) + Math.max(0, 1.8 * Math.exp(-((x - 12) ** 2 + (z + 12) ** 2) / 40));
  const geo = new THREE.PlaneGeometry(44, 44, 88, 88); geo.rotateX(-Math.PI / 2); const pos = geo.attributes.position; const col = new Float32Array(pos.count * 3); const c = new THREE.Color();
  for (let k = 0; k < pos.count; k++) { const x = pos.getX(k), z = pos.getZ(k), h = hf(x, z); pos.setY(k, h);
    if (h < -0.1) c.set(key === 'sea' ? 0xd9c58e : 0x6f8f5a); else if (key === 'sea' && z > 0.8 && z < 3.2) c.set(0xe8d8a6); else if (h > 3.5 && key === 'mountain') c.set(0x6f7f5a); else c.set(key === 'plain' ? 0x8fc463 : 0x6faa4c);
    c.offsetHSL(0, 0, (Math.sin(x * 1.3) * Math.cos(z * 1.1)) * 0.03); col.set([c.r, c.g, c.b], k * 3); }
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
  const ground = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 })); ground.receiveShadow = true; g.add(ground);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(44, 44), new THREE.MeshStandardMaterial({ color: 0x3f97d6, roughness: 0.1, metalness: 0.2, transparent: true, opacity: 0.85 })); water.rotation.x = -Math.PI / 2; water.position.y = -0.18; g.add(water);
  const trees = (n, area, kinds) => { for (let q = 0; q < n; q++) { const x = (r() - 0.5) * area[0] + area[2], z = (r() - 0.5) * area[1] + area[3]; if (hf(x, z) < 0.05) continue; vModel(g, pick(r, kinds), x, z, r() * 6, 0.45 + r() * 0.35, null, hf); } };
  if (key === 'mountain') {
    trees(170, [44, 26, 0, -9], ['tree3', 'tree3', 'tree']);
    for (const [x, z, ry] of [[-2, 3, 0.2], [1, 4.2, -0.3], [3.4, 2.8, 0.5], [-4.5, 4.6, 0], [0.5, 1.2, 0.1]]) vModel(g, 'vl_neowa', x, z, ry, 1, null, hf);
    vModel(g, 'vl_hall', 5.5, 5, -0.4, 1, null, hf); vModel(g, 'vl_terrace', -6, -1, 0.2, 1.4, null, hf); vModel(g, 'vl_terrace', -8.5, 0.5, 0.3, 1.4, null, hf);
    vModel(g, 'ranch', 9, 2, 0, 1, null, hf); vModel(g, 'forestrest', -10, 4, 0.3, 1, null, hf); vModel(g, 'lm_observ', -7, -8, 0, 1, null, hf);
    for (let q = 0; q < 12; q++) { const x = -12 + q * 2.2, z = 6.5 + Math.sin(q * 0.8) * 1.2; const m = new THREE.Mesh(new THREE.BoxGeometry(2.3, 0.05, 0.7), new THREE.MeshStandardMaterial({ color: 0x8a8378 })); m.position.set(x, hf(x, z) + 0.03, z); m.rotation.y = -Math.cos(q * 0.8) * 0.8; g.add(m); }
  } else if (key === 'sea') {
    trees(60, [40, 10, 0, -10], ['tree3', 'tree']);
    for (const [x, z] of [[-6, -2], [-3, -3], [-8, 0], [0, -2.5], [3, -2], [-4.5, 0.2]]) vModel(g, 'vl_house', x, z, r() * 0.4 - 0.2, 1, null, hf);
    vModel(g, 'vl_market', 6, -0.5, 0, 1, null, hf); vModel(g, 'vl_pier', 4, 5.2, 0, 1, 0.05); vModel(g, 'lm_lighthouse', 11, 6, 0, 1, -0.4);
    for (const [x, z, ry] of [[2.6, 4.4, 0.3], [5.2, 6.2, -0.4], [2.8, 6.6, 0.1], [7, 3.8, 1.2]]) vModel(g, 'vl_boat', x, z, ry, 1.2, -0.12);
    for (const [x, z] of [[-6, 8], [-2, 9.5], [-9, 10]]) vModel(g, 'vl_aqua', x, z, 0, 1.4, -0.16);
    vModel(g, 'vl_hall', -1, -5, 0, 1, null, hf); vModel(g, 'fishery', -10, 2.4, Math.PI, 1, null, hf);
  } else {
    trees(40, [44, 6, 0, -17], ['tree', 'tree2']);
    for (let i = -4; i <= 3; i++) for (let j = -2; j <= 0; j++) vModel(g, 'farm_rice', i * 2.05 - 1, j * 2.05 + 0.2, 0, 1, 0.02);
    for (let q = 0; q < 6; q++) vModel(g, 'vl_greenhouse', -12 + q * 0.9, -6, 0, 1, 0.02);
    vModel(g, 'orchard', 7, -6, 0, 1, null, hf); vModel(g, 'orchard', 9.2, -6, 0, 1, null, hf); vModel(g, 'ranch', 11, -2, 0, 1, null, hf);
    for (const [x, z] of [[2, -6], [4, -7], [-2, -7.5], [0, -9]]) vModel(g, 'vl_house', x, z, r() * 0.4, 1, null, hf);
    vModel(g, 'vl_hall', -4, -9, 0, 1, null, hf); vModel(g, 'farm_field', -9, -9, 0, 1, null, hf);
    for (let q = 0; q < 10; q++) { const x = -18 + q * 4; trees(1, [1, 1, x, 6.5], ['tree2']); }
  }
  return sc;
}
function openVillages(key = vKey) {
  vKey = key; const V = VILLAGES[key];
  const myCity = { nature: `${Math.round(C.forestR * 100)}%가 자연(숲·강·들), 나머지는 건물·도로`, work: `상업 일자리 ${C.jobsC}개 · 공업 ${C.jobsI}개 · 촌락(농어업) ${C.jobs - C.jobsC - C.jobsI - C.jobsP}개`, pop: `${fmt(C.pop)}명 (어르신 ${Math.round(C.ages.senior * 100)}%)`, traffic: `도로 ${C.roads}칸, 자동차 ${Math.round(C.modes.car * 100)}% · 대중교통 ${Math.round((C.modes.bus + C.modes.subway) * 100)}%`, facility: `공공시설 ${Object.keys(FAC).filter(f => FAC[f].cat === 'pub').reduce((a, f) => a + C.fac[f], 0)}곳`, trouble: S.problems.length ? S.problems.map(p => PROBLEMS[p.type] ? PROBLEMS[p.type].name : p.type).slice(0, 3).join(', ') : '지금은 큰 문제가 없어요' };
  const rows = [['🏞️ 자연환경', 'nature'], ['💼 주로 하는 일', 'work'], ['👥 인구', 'pop'], ['🚌 교통', 'traffic'], ['🏢 생활 시설', 'facility'], ['😟 어려움', 'trouble']];
  const pacts = S.pacts || {}; const conn = C.connected;
  openModal(`<h2>🏞️ 이웃 촌락과 우리 도시 비교하기</h2>
    <div class="seg" id="vTabs" style="margin:2px 0 8px">${Object.entries(VILLAGES).map(([k, v]) => `<button data-vk="${k}" class="${k === key ? 'on' : ''}">${v.icon} ${v.short}</button>`).join('')}</div>
    <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:12px;align-items:start">
      <div><canvas id="vCanvas" style="width:100%;height:300px;border-radius:14px;display:block;background:#cfe6f7"></canvas><p style="font-size:12px;color:var(--sub);margin:4px 0 0">🖱️ 마우스로 끌면 돌려 볼 수 있어요</p></div>
      <div><h3 style="margin:0 0 6px">${V.icon} ${V.name}</h3><div class="kv" style="font-size:13.5px">${rows.map(([n, f]) => `<b>${n}</b><span>${V[f]}</span>`).join('')}</div></div>
    </div>
    <h4 style="margin:12px 0 4px">📊 한눈에 비교</h4>
    <div style="overflow:auto;width:100%"><table class="cmp" style="width:100%;min-width:100%;table-layout:fixed;border-collapse:collapse;font-size:12.5px"><tr><th></th>${Object.values(VILLAGES).map(v => `<th>${v.icon} ${v.short}</th>`).join('')}<th>🏙️ ${S.name}</th></tr>
    ${rows.map(([n, f]) => `<tr><td><b>${n}</b></td>${Object.values(VILLAGES).map(v => `<td>${v[f]}</td>`).join('')}<td style="background:#eef4ff">${myCity[f]}</td></tr>`).join('')}</table></div>
    <div class="card" style="margin-top:10px"><h5>🤝 ${V.short}과 교류하기</h5><p style="margin:0 0 6px;font-size:13.5px">촌락은 우리 도시에 <b>${V.give}</b>을(를) 보내 주고, 우리 도시는 <b>${V.want}</b>을(를) 도와줄 수 있어요. 서로 필요한 것을 주고받으면 둘 다 좋아져요.</p>
      ${pacts[key] ? `<p class="fb good" style="margin:0">✅ 교류 협약을 맺었어요! 매일 식량 +${V.pact.food}, 관광 +${V.pact.tour} (운영비 ${V.pact.upkeep})</p>`
      : `<button class="btn coral" id="vPact" ${conn ? '' : 'disabled'}>🤝 교류 협약 맺기 (💰${fmt(V.pact.cost)}, 하루 운영비 ${V.pact.upkeep})</button>${conn ? '' : '<p style="color:#e5484d;font-size:12.5px;margin:6px 0 0">🚧 고속도로나 기차역으로 다른 지역과 이어져야 교류할 수 있어요.</p>'}`}</div>
    <p class="fb mid" style="margin:8px 0">🤔 생각해 보기: ${key === 'mountain' ? '산지촌에 스키장을 지으면 어떤 점이 좋고, 어떤 점이 걱정될까요?' : key === 'sea' ? '바다가 더러워지면 어촌 사람들의 생활은 어떻게 바뀔까요?' : '농촌에 일손이 부족한 까닭은 무엇이고, 도시는 무엇을 도울 수 있을까요?'}</p>
    <div class="mrow"><button class="btn ghost" data-close>닫기</button></div>`, () => { cancelAnimationFrame(vRAF); $('#modal').style.width = ''; });
  $('#modal').style.width = 'min(980px,100%)';
  setTimeout(() => {
    document.querySelectorAll('[data-vk]').forEach(b => b.onclick = () => { cancelAnimationFrame(vRAF); openVillages(b.dataset.vk); });
    const pb = $('#vPact'); if (pb) pb.onclick = () => { if (S.money < V.pact.cost) return toast('💸 예산이 부족해요!', 'bad'); S.money -= V.pact.cost; S.pacts = { ...(S.pacts || {}), [key]: S.day }; sfx('win'); toast(`🤝 ${V.short}과 교류 협약을 맺었어요!`, 'good'); C = computeAll(); updateUI(); openVillages(key); };
    startVillageView(key);
  }, 30);
}
function startVillageView(key) {
  const cv = $('#vCanvas'); if (!cv) return;
  if (!vRenderer) { vRenderer = new THREE.WebGLRenderer({ antialias: true }); vRenderer.shadowMap.enabled = true; vRenderer.toneMapping = THREE.ACESFilmicToneMapping; vRenderer.outputColorSpace = THREE.SRGBColorSpace; }
  const w = cv.clientWidth, h = cv.clientHeight; vRenderer.setPixelRatio(Math.min(2, window.devicePixelRatio)); vRenderer.setSize(w, h, false);
  cv.replaceWith(vRenderer.domElement); vRenderer.domElement.id = 'vCanvas'; Object.assign(vRenderer.domElement.style, { width: '100%', height: '300px', borderRadius: '14px', display: 'block', cursor: 'grab' });
  vScene = buildVillage(key); vCam = new THREE.PerspectiveCamera(42, w / h, 0.1, 200);
  let ang = 0.6, drag = null; const el = vRenderer.domElement;
  el.onpointerdown = e => { drag = e.clientX; el.setPointerCapture(e.pointerId); }; el.onpointermove = e => { if (drag != null) { ang -= (e.clientX - drag) * 0.01; drag = e.clientX; } }; el.onpointerup = () => drag = null;
  const loop = () => { if (drag == null) ang += 0.002; vCam.position.set(Math.sin(ang) * 24, 13, Math.cos(ang) * 24); vCam.lookAt(0, 0.5, 0); vRenderer.render(vScene, vCam); vRAF = requestAnimationFrame(loop); };
  loop();
}
function pactEffects() { let food = 0, tour = 0, up = 0; for (const k of Object.keys(S.pacts || {})) { const P = VILLAGES[k].pact; food += P.food; tour += P.tour; up += P.upkeep; } return { food, tour, up }; }

// ===================== 1인칭: 시민의 하루 길(등굣길·출근길·나들이) =====================
const FP = { on: false };
// 나이·세대에 맞는 시민 만들기 (이름·하는 일·목적지·이동 수단이 서로 어울리게)
const FP_SUR = ['김', '이', '박', '최', '정', '강', '조', '윤', '장', '임', '한', '오', '서', '신', '권'];
const FP_GIVEN = {
  kid: { m: ['서준', '도윤', '하준', '시우', '은우', '지호', '이준', '유준'], f: ['서아', '하윤', '지안', '아린', '하은', '지우', '수아', '채원'] },
  teen: { m: ['민준', '준서', '현우', '지훈', '건우', '우진'], f: ['서연', '민서', '지민', '예은', '수빈', '다은'] },
  young: { m: ['동현', '성민', '준혁', '태윤', '승현'], f: ['지은', '수진', '혜원', '유진', '소연'] },
  mid: { m: ['정훈', '성호', '재석', '상우', '진우', '민수'], f: ['은정', '미영', '선영', '지영', '현주', '혜진'] },
  senior: { m: ['영수', '정호', '광수', '병철', '종수', '만식'], f: ['순자', '영자', '말순', '정숙', '옥순', '복희'] },
};
function fpName(gen, g) { return pick(Math.random, FP_SUR) + pick(Math.random, FP_GIVEN[gen][g]); }
function destRoad(t) { // 목적지 가까이(2칸 안)의 도로: 큰 시설은 여러 칸 중 어디든
  const r = roadNear(t); if (r != null) return r;
  const n = (FAC[t.type] || {}).size || 1;
  const o = Math.floor((n - 1) / 2);
  for (let d = 1; d <= 2; d++) for (let dj = -o - d; dj < n - o + d; dj++) for (let di = -o - d; di < n - o + d; di++) { const x = tileAt(t.i + di, t.j + dj); if (x && x.type === 'road') return x.k; }
  return null;
}
const fpBat = w => (w.charCodeAt(w.length - 1) - 0xAC00) % 28 !== 0;
function fpPersonas() {
  const has = ty => tiles.some(t => t.type === ty && destRoad(t) != null);
  const work = tiles.some(t => (t.type === 'com' || t.type === 'ind') && t.lvl > 0 && roadNear(t) != null);
  const L = [];
  if (has('school')) L.push({ w: 3, gen: 'kid', age: [8, 12], job: '초등학생', dest: ['school'], trip: '등굣길', go: '학교' });
  if (has('middle')) L.push({ w: 2, gen: 'teen', age: [14, 16], job: '중학생', dest: ['middle'], trip: '등굣길', go: '학교' });
  if (has('univ')) L.push({ w: 1.5, gen: 'young', age: [20, 24], job: '대학생', dest: ['univ'], trip: '등굣길', go: '대학교' });
  if (work) L.push({ w: 6, gen: 'young', age: [25, 34], job: null, dest: ['com', 'ind'], trip: '출근길', go: '일터' },
    { w: 6, gen: 'mid', age: [35, 58], job: null, dest: ['com', 'ind'], trip: '출근길', go: '일터' });
  if (has('daycare') && work) L.push({ w: 1.5, gen: 'young', age: [30, 39], job: '맞벌이 부모', dest: ['daycare'], trip: '아이 등원길', go: '어린이집', note: '아이를 어린이집에 데려다주고 회사에 가요.' });
  const elder = ['senior', 'clinic', 'hospital', 'market', 'park', 'library'].filter(has);
  if (elder.length) L.push({ w: 3, gen: 'senior', age: [68, 82], job: '은퇴하신 어르신', dest: elder, trip: '나들이길', go: null });
  if (work) L.push({ w: 1, gen: 'senior', age: [61, 67], job: null, dest: ['com'], trip: '출근길', go: '일터', senior: true });
  return L;
}
const FP_PLACE = { school: '초등학교', middle: '중학교', univ: '대학교', daycare: '어린이집', senior: '노인 복지관', clinic: '보건소', hospital: '병원', market: '전통시장', park: '공원', library: '도서관', com: '일터', ind: '일터' };
function startFirstPerson() {
  const homes = tiles.filter(t => t.type === 'res' && t.lvl > 0 && roadNear(t) != null);
  const P = fpPersonas();
  if (!homes.length || !P.length) { toast('🏠 집과 🏢 일터(또는 학교)가 도로로 이어져 있어야 해요.', 'warn'); return; }
  let path = null, home, dest, per;
  for (let q = 0; q < 40 && !path; q++) {
    let r = Math.random() * P.reduce((a, b) => a + b.w, 0); per = P.find(p => (r -= p.w) <= 0) || P[0];
    const cand = tiles.filter(t => per.dest.includes(t.type) && ((t.type !== 'com' && t.type !== 'ind') || t.lvl > 0) && destRoad(t) != null); if (!cand.length) continue;
    dest = pick(Math.random, cand);
    // 어린 학생은 학교와 가까운 집에서 출발해요
    const hs = per.gen === 'kid' || per.gen === 'teen' ? homes.slice().sort((x, y) => Math.hypot(x.i - dest.i, x.j - dest.j) - Math.hypot(y.i - dest.i, y.j - dest.j)).slice(0, 6) : homes;
    home = pick(Math.random, hs); const p = roadPath(roadNear(home), destRoad(dest)); if (p && p.length >= 3) path = p;
  }
  if (!path) { toast('도로로 이어진 집과 목적지를 찾지 못했어요.', 'warn'); return; }
  closeModal();
  const g = Math.random() < 0.5 ? 'm' : 'f', age = per.age[0] + ((Math.random() * (per.age[1] - per.age[0] + 1)) | 0);
  const job = per.job || (per.senior ? pick(Math.random, dest.lvl > 1 ? ['아파트 경비원', '가게 사장님'] : ['가게 사장님', '시장 상인']) : dest.type === 'ind' ? pick(Math.random, ['공장 기술자', '물류 센터 직원', '연구원', '품질 관리원']) : pick(Math.random, ['회사원', '가게 사장님', '은행원', '요리사', '간호사', '디자이너']));
  // 이동 수단: 어린이·학생은 운전을 못 해요. 어르신은 주로 걷거나 버스를 타요.
  const M = C.modes, busOK = M.bus > 0.02, far = path.length > 8, rr = Math.random(); let mode;
  if (per.gen === 'kid') mode = far && busOK ? 'bus' : 'walk';
  else if (per.gen === 'teen' || per.job === '대학생') mode = far && busOK ? 'bus' : 'walk';
  else if (per.gen === 'senior' && !per.senior) mode = far ? (busOK ? 'bus' : (rr < 0.4 ? 'car' : 'walk')) : 'walk';
  else mode = rr < M.car ? 'car' : rr < M.car + M.bus ? 'bus' : 'walk';
  const go = per.go || FP_PLACE[dest.type];
  const face = per.gen === 'kid' ? (g === 'm' ? '👦' : '👧') : per.gen === 'senior' ? (g === 'm' ? '👴' : '👵') : (g === 'm' ? '👨' : '👩');
  const pts = path.map(k => { const t = tiles[k]; return new V3(tileX(t.i), 0, tileZ(t.j)); });
  pts.unshift(new V3(tileX(home.i), 0, tileZ(home.j))); pts.push(new V3(tileX(dest.i), 0, tileZ(dest.j)));
  Object.assign(FP, { on: true, pts, path, s: 0, mode, age, job, gen: per.gen, face, trip: per.trip, go, name: fpName(per.gen, g), home, work: dest, yawOff: 0, pitch: -0.05, notes: per.note ? [per.note] : [], seen: new Set(), time: 0, spd: 1, saved: { pos: camera.position.clone(), tgt: controls.target.clone(), near: camera.near, fov: camera.fov } });
  { const gv = FP.name.slice(1), kid = per.gen === 'kid'; FP.subj = kid ? gv + (fpBat(gv) ? '이가' : '가') : FP.name + '님이'; FP.poss = kid ? gv + (fpBat(gv) ? '이의' : '의') : FP.name + '님의'; }
  camera.near = 0.05; camera.fov = 78; camera.updateProjectionMatrix(); controls.enabled = false; S.fpUsed = true;
  let hud = $('#fpHud'); if (!hud) { hud = document.createElement('div'); hud.id = 'fpHud'; document.body.appendChild(hud); }
  hud.style.cssText = 'position:fixed;left:50%;top:84px;transform:translateX(-50%);z-index:40;background:rgba(20,28,52,.82);color:#fff;border-radius:16px;padding:10px 16px;min-width:420px;max-width:620px;font-size:14px;line-height:1.5;pointer-events:auto;backdrop-filter:blur(6px)';
  hud.style.display = 'block'; renderFPHud();
  const how = mode === 'car' ? (per.job === '맞벌이 부모' ? '🚗 아이와 함께 차를 타고' : '🚗 자동차를 타고') : mode === 'bus' ? '🚌 버스를 타고' : '🚶 걸어서';
  toast(`👀 ${FP.name}(${age}살, ${job})의 눈으로 ${how} ${go}에 가요!`, '');
}
function renderFPHud() {
  const hud = $('#fpHud'); if (!hud || !FP.on) return; const prog = Math.min(1, FP.s / (FP.pts.length - 1));
  hud.innerHTML = `<div style="display:flex;align-items:center;gap:10px"><span style="font-size:28px">${FP.face}</span><div style="flex:1"><b>${FP.name}</b> · ${FP.age}살 · ${FP.job} · ${FP.go}행 · ${FP.mode === 'car' ? '🚗 자동차' : FP.mode === 'bus' ? '🚌 버스' : '🚶 걷기'}
    <div style="height:6px;background:rgba(255,255,255,.2);border-radius:4px;margin-top:4px"><div style="height:100%;width:${prog * 100}%;background:#4cd964;border-radius:4px"></div></div></div>
    <button class="btn" id="fpSpd" style="padding:4px 10px;background:rgba(255,255,255,.18);color:#fff">${FP.spd}배</button><button class="btn coral" id="fpExit" style="padding:4px 12px">나가기</button></div>
    <div id="fpThought" style="margin-top:6px;font-size:14.5px">${FP.notes.length ? '💭 ' + FP.notes[FP.notes.length - 1] : FP.gen === 'kid' ? '💭 오늘 학교에서 뭐 하고 놀까?' : FP.gen === 'senior' && FP.trip === '나들이길' ? '💭 날씨가 좋으니 천천히 걸어 볼까.' : '💭 오늘도 힘내자!'}</div><div style="font-size:11.5px;opacity:.7">🖱️ 끌어서 둘러보기</div>`;
  $('#fpExit').onclick = () => endFirstPerson(false); $('#fpSpd').onclick = () => { FP.spd = FP.spd >= 3 ? 1 : FP.spd + 1; renderFPHud(); };
}
function fpThink(k) {
  if (FP.seen.has(k)) return; FP.seen.add(k); const t = tiles[k]; let msg = null;
  const pol = C.pol[k], no = C.noise[k], tr = C.tmap[k] || 0;
  if (FP.mode === 'walk' && tr > 0.8 && (FP.gen === 'kid' || FP.gen === 'teen')) msg = '🚸 차가 많아서 길 건너기가 무서워요. 어린이 보호구역이나 신호등이 있으면 좋겠어요.';
  else if (FP.mode === 'walk' && FP.gen === 'senior' && !C.cov.park[k] && FP.seen.size % 4 === 3) msg = '🪑 다리가 아파요. 쉬어 갈 벤치나 공원이 있으면 좋겠어요.';
  else if (tr > 1.1 && FP.mode !== 'walk') msg = `🚗 차가 꽉 막혀요… ${FP.mode === 'bus' ? '버스 전용 차로가 있으면 좋겠어요.' : '버스나 지하철이 있으면 차를 두고 올 텐데.'}`;
  else if (pol > 22) msg = '🌫️ 공기가 매캐해요. 공장이 가까운가 봐요.';
  else if (no > 22) msg = '🔊 너무 시끄러워요! 방음벽이나 나무가 있으면 좋겠어요.';
  else if (t.deco & 1) msg = '🌳 가로수 길이라 걷기 좋아요.';
  else if (C.cov.cctv[k] === 0 && hourNow() > 19) msg = '🌙 길이 어둡고 무서워요. 가로등이 있으면 좋겠어요.';
  else if (C.cov.park[k] > 0 && Math.random() < 0.5) msg = '🏞️ 공원 옆을 지나니 기분이 좋아요.';
  else if (t.bridge) msg = `🌉 다리를 건너요. 강물이 ${C.waterQ > 70 ? '맑아요!' : '탁해 보여요…'}`;
  if (msg && FP.notes[FP.notes.length - 1] !== msg) { FP.notes.push(msg); renderFPHud(); }
}
function updateFirstPerson(dt) {
  if (!FP.on) return;
  const k0 = FP.path[Math.max(0, Math.min(FP.path.length - 1, Math.floor(FP.s) - 1))]; const tr = C.tmap[k0] || 0;
  const v = (FP.mode === 'walk' ? 0.55 : FP.mode === 'bus' ? 0.9 : 1.2) / (FP.mode === 'walk' ? 1 : 1 + tr * 0.8);
  FP.s += dt * v * FP.spd; FP.time += dt * v;
  if (FP.s >= FP.pts.length - 1) { endFirstPerson(true); return; }
  const q = Math.floor(FP.s), f = FP.s - q, a = FP.pts[q], b = FP.pts[q + 1];
  const p = a.clone().lerp(b, f); const yaw = Math.atan2(b.x - a.x, b.z - a.z);
  const lane = FP.mode === 'walk' ? 0.6 : 0.4; p.x += Math.cos(yaw) * -lane; p.z += Math.sin(yaw) * lane;
  const eye = FP.mode === 'walk' ? 0.36 : FP.mode === 'bus' ? 0.48 : 0.3;
  p.y = Math.max(0, landH(p.x, p.z)) + eye + (tiles[FP.path[Math.min(FP.path.length - 1, Math.max(0, q - 1))]].bridge ? 0.18 : 0);
  FP.cy = FP.cy == null ? yaw : FP.cy + Math.atan2(Math.sin(yaw - FP.cy), Math.cos(yaw - FP.cy)) * (1 - Math.exp(-4 * dt));
  camera.position.copy(p); const ly = FP.cy + FP.yawOff;
  camera.lookAt(p.x + Math.sin(ly), p.y + Math.sin(FP.pitch), p.z + Math.cos(ly));
  if (q >= 1 && q - 1 < FP.path.length) fpThink(FP.path[q - 1]);
}
function endFirstPerson(arrived) {
  if (!FP.on) return; FP.on = false; const hud = $('#fpHud'); if (hud) hud.style.display = 'none';
  camera.position.copy(FP.saved.pos); controls.target.copy(FP.saved.tgt); camera.near = FP.saved.near; camera.fov = FP.saved.fov; camera.updateProjectionMatrix(); controls.enabled = true;
  if (!arrived) return; const mins = Math.round(FP.time * 6 + (FP.mode === 'bus' ? 8 : FP.mode === 'walk' ? 0 : 3));
  openModal(`<h2>🏁 ${FP.subj} ${FP.go}에 도착했어요!</h2><p>${FP.mode === 'car' ? '🚗 자동차' : FP.mode === 'bus' ? '🚌 버스' : '🚶 걸어서'}로 <b>약 ${mins}분</b> 걸렸어요. (${FP.path.length}칸)</p>
    <div class="card"><h5>💭 가는 길에 느낀 점</h5>${FP.notes.length ? FP.notes.map(n => `<p style="margin:3px 0">${n}</p>`).join('') : '<p>편안한 길이었어요! 😊</p>'}</div>
    <p class="fb mid">🤔 시장님, ${FP.poss} ${FP.trip}을 더 좋게 만들려면 무엇을 바꾸면 좋을까요? 불편했던 점이 바로 우리 지역의 <b>문제</b>예요.</p>
    <div class="mrow"><button class="btn ghost" data-close>닫기</button><button class="btn coral" id="fpAgain">👀 다른 시민 따라가기</button></div>`);
  setTimeout(() => { const b = $('#fpAgain'); if (b) b.onclick = () => startFirstPerson(); }, 0);
}
(() => { let d = null; window.addEventListener('pointerdown', e => { if (FP.on && e.target === renderer.domElement) d = [e.clientX, e.clientY]; }); window.addEventListener('pointermove', e => { if (FP.on && d) { FP.yawOff -= (e.clientX - d[0]) * 0.005; FP.pitch = clamp(FP.pitch - (e.clientY - d[1]) * 0.004, -0.8, 0.6); d = [e.clientX, e.clientY]; } }); window.addEventListener('pointerup', () => { d = null; if (FP.on) { /* ease back */ } }); window.addEventListener('keydown', e => { if (FP.on && e.key === 'Escape') endFirstPerson(false); }); })();
