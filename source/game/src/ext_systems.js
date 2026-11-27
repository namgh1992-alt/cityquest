// ===================== 주민 토론 · 계절 · 업적 · 인구 변화 · 재개발 · 시나리오 =====================
const FACES = ['👩', '👨', '👵', '👴', '🧑', '👧', '👦', '👩‍🦱', '🧔', '👩‍🦳'];
const NAMES = ['김민지', '이준호', '박순자', '최영수', '윤재석', '정하은', '한서준', '조은비', '강도윤', '장미숙']; // FACES와 같은 순서(얼굴과 나이가 어울리는 이름)
function pickN(a, n) { const b = a.slice(); const o = []; while (b.length && o.length < n) o.push(b.splice((Math.random() * b.length) | 0, 1)[0]); return o; }
function nearCount(t, type, r) { let n = 0; for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) { const x = tileAt(t.i + di, t.j + dj); if (x && x.type === type && x.lvl > 0) n++; } return n; }

// ---------- 공통: 토론 창 ----------
function debateHtml(title, intro, pro, con) {
  const ids = pickN(FACES.map((_, i) => i), pro.length + con.length), fs = ids.map(i => FACES[i]), ns = ids.map(i => NAMES[i]);
  return `<h2>🗳️ ${title}</h2><p style="margin:0 0 6px;color:var(--sub);line-height:1.6">${intro}</p>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
    <div><h4 style="margin:4px 0;color:#1f9e5c">👍 찬성하는 주민</h4>${pro.map((p, i) => `<div class="bubble" style="margin:6px 0"><div class="face" style="font-size:26px;width:34px">${fs[i]}</div><div class="txt" style="font-size:13.5px;padding:7px 10px"><b>${ns[i]}</b>${p}</div></div>`).join('')}</div>
    <div><h4 style="margin:4px 0;color:#d6453d">👎 반대하는 주민</h4>${con.map((p, i) => `<div class="bubble r" style="margin:6px 0"><div class="face" style="font-size:26px;width:34px">${fs[pro.length + i]}</div><div class="txt" style="font-size:13.5px;padding:7px 10px"><b>${ns[pro.length + i]}</b>${p}</div></div>`).join('')}</div>
  </div><p class="fb mid" style="margin:8px 0">💡 지역 문제는 서로 다른 의견을 듣고 <b>대화와 타협</b>, <b>다수결</b>로 해결해요. 결정할 때 소수의 의견도 존중해야 해요.</p>`;
}
function choiceModal(html, options) { // options: [{label, fn}]
  openModal(html + `<div id="dOpts">${options.map((o, i) => `<button class="opt" data-dopt="${i}">${o.label}</button>`).join('')}</div>`);
  setTimeout(() => document.querySelectorAll('[data-dopt]').forEach(b => b.onclick = () => { const o = options[+b.dataset.dopt]; closeModal(); o.fn(); updateUI(); }), 0);
}
function voteModal(title, yes, onDone) {
  const y = clamp(Math.round(yes), 5, 95); const pass = y >= 50;
  openModal(`<h2>🗳️ ${title}</h2><p>주민 투표 결과</p><div class="hb" style="height:26px"><div style="width:${y}%;background:#2fb36b"></div><div style="width:${100 - y}%;background:#e5484d"></div></div>
    <div class="lg"><span><i style="background:#2fb36b"></i>찬성 ${y}%</span><span><i style="background:#e5484d"></i>반대 ${100 - y}%</span></div>
    <div class="fb ${pass ? 'good' : 'mid'}" style="margin-top:10px">${pass ? '✅ 찬성이 더 많아 계획대로 진행해요. 반대한 주민들의 걱정도 줄일 방법을 함께 찾아요.' : '🙇 반대가 더 많아요. 주민의 뜻을 따라 계획을 다시 생각해요.'}</div><div class="mrow"><button class="btn coral" data-close>확인</button></div>`, () => onDone(pass));
  S.votes = (S.votes || 0) + 1;
}

// ---------- 1) 기피·선호 시설 주민 토론 ----------
var debateAgreed = false;
function needBonus(f) {
  if (f === 'power') return C.powerR < 1 ? 22 : -5; if (f === 'recycle') return C.pop > C.garbageCap ? 18 : -4; if (f === 'sewage') return C.waterQ < 75 ? 18 : -3;
  if (f === 'le_golf' || f === 'le_theme' || f === 'le_ski') return (C.unemp > 0.05 ? 10 : 0) - (C.env < 60 ? 8 : 0); return 0;
}
function openDebate(t, tl) {
  const F = FAC[tl.fac], d = F.debate, nearRes = nearCount(t, 'res', 4);
  const intro = `<b>${F.icon} ${F.name}</b>을(를) <b>${DISTRICTS[districtOf(t.i, t.j)].name}</b>에 지으려고 해요. 근처 4칸 안에 주거 건물이 <b>${nearRes}채</b> 있어요. 어떻게 결정할까요?`;
  const build = (extra = 0) => { debateAgreed = true; const keep = tool; setTool(tl); S.money -= extra; applySel([t]); debateAgreed = false; setTool(keep.kind === 'fac' ? keep : TOOLS[0]); };
  choiceModal(debateHtml(`주민 의견 듣기: ${F.name}`, intro, d.pro, d.con), [
    { label: `📢 주민 설명회를 열고 보완책(나무 심기·소음벽)을 약속해요 <small>(공사비 +20% 💰${fmt(Math.round(F.cost * 0.2))}, 참여 +3)</small>`, fn: () => { if (S.money < F.cost * 1.2) { toast('💸 예산이 부족해요!', 'bad'); return; } build(Math.round(F.cost * 0.2)); S.civic = Math.min(100, S.civic + 3); S.bonus.env += 0.5; S.moods.push({ v: 2, d: 15 }); toast('🤝 주민들과 약속을 지키며 짓기로 했어요.', 'good'); } },
    { label: '🗳️ 주민 투표로 정해요 <small>(다수결)</small>', fn: () => { const yes = 55 + (C.sat - 60) * 0.4 - nearRes * 2 + needBonus(tl.fac) + (Math.random() - 0.5) * 16; voteModal(`${F.name} 짓기 주민 투표`, yes, pass => { if (pass) { build(0); S.civic = Math.min(100, S.civic + 4); } else { S.civic = Math.min(100, S.civic + 2); toast('🙇 주민의 뜻에 따라 다른 곳을 찾아봐요.', ''); } }); } },
    { label: '💪 시장 권한으로 그냥 밀어붙여요 <small>(참여 −5, 만족도 ↓)</small>', fn: () => { build(0); S.civic -= 5; S.moods.push({ v: -6, d: 20 }); toast('😠 주민들이 "우리 의견은 듣지도 않았어요!"라며 화가 났어요.', 'bad'); } },
    { label: '🔍 다른 곳을 찾아볼게요', fn: () => toast('다른 자리를 골라 보세요.', '') },
  ]);
}

// ---------- 2) 계절 순환과 계절 행사 ----------
const SEASON_ORDER = ['spring', 'summer', 'autumn', 'winter'], SEASON_LEN = 24;
function seasonTick() {
  if (!S.seasonStart) S.seasonStart = MAPOPT.season;
  const idx = (SEASON_ORDER.indexOf(S.seasonStart) + Math.floor((S.day - 1) / SEASON_LEN)) % 4, key = SEASON_ORDER[idx];
  if (key !== MAPOPT.season) {
    MAPOPT.season = key; applySeason(); const se = SEASONS[key];
    toast(`${se.icon} ${se.name}이 왔어요! ${key === 'winter' ? '스키장 손님이 몰려요.' : key === 'summer' ? '워터파크·바다 손님이 늘어요.' : '캠핑·승마하기 좋은 계절이에요.'}`, 'good');
    S.nextSeasonEvent = S.day + 4 + ((Math.random() * 8) | 0);
  }
  if (S.nextSeasonEvent && S.day >= S.nextSeasonEvent && !modalOpen()) { S.nextSeasonEvent = 0; seasonEvent(MAPOPT.season); }
}
function addEffect(k, v, days, label) { (S.effects = S.effects || []).push({ k, v, until: S.day + days, label }); }
function effectSum(k) { return (S.effects || []).filter(e => e.k === k && e.until >= S.day).reduce((a, e) => a + e.v, 0); }
function seasonEvent(key) {
  const E = {
    spring: [
      () => C.flowers + C.fac.tree2 >= 4 ? choiceModal(`<h2>🌸 봄꽃 축제</h2><p>벚꽃과 꽃밭이 활짝 피었어요! 축제를 열면 관광객이 찾아와요.</p>`, [
        { label: '🎪 축제를 크게 열어요 <small>(💰500, 10일 동안 관광 +40)</small>', fn: () => { if (S.money < 500) return toast('💸 예산 부족', 'bad'); S.money -= 500; addEffect('tour', 40, 10, '봄꽃 축제'); fireworks(0, 0, 6); } },
        { label: '🌷 주민끼리 작게 즐겨요 <small>(만족도 +3)</small>', fn: () => S.moods.push({ v: 3, d: 10 }) }]) : seasonEvent2('dust'),
      () => seasonEvent2('dust')],
    summer: [
      () => choiceModal(`<h2>🌧️ 장마와 집중 호우</h2><p>며칠 동안 많은 비가 온대요. 강 주변 마을이 걱정돼요.</p>`, [
        { label: '🧰 배수로·제방을 미리 점검해요 <small>(💰500, 홍수 위험 ↓)</small>', fn: () => { if (S.money < 500) return toast('💸 예산 부족', 'bad'); S.money -= 500; S.floodSafe = S.day + 20; toast('✅ 점검을 마쳤어요. 이번 장마는 안전해요.', 'good'); } },
        { label: '🤞 그냥 지켜봐요', fn: () => { if (Math.random() < 0.6 && S.disasters !== false) floodEvent(); else toast('다행히 큰 피해는 없었어요.', ''); } }]),
      () => choiceModal(`<h2>🥵 폭염</h2><p>낮 기온이 35℃를 넘었어요. 에어컨 사용이 늘어 전기가 많이 필요하고, 어르신들이 힘들어해요.</p>`, [
        { label: '🏫 무더위 쉼터를 열어요 <small>(💰300, 복지 +)</small>', fn: () => { if (S.money < 300) return toast('💸 예산 부족', 'bad'); S.money -= 300; S.bonus.welfare += 2; addEffect('power', 0.1, 10, '폭염'); } },
        { label: '😓 그냥 지나가길 기다려요 <small>(만족도 ↓, 전기 수요 ↑)</small>', fn: () => { S.moods.push({ v: -4, d: 10 }); addEffect('power', 0.2, 10, '폭염'); } }])],
    autumn: [
      () => C.foodOut >= 20 ? choiceModal(`<h2>🌾 수확 축제</h2><p>논밭과 과수원에서 농산물을 거두었어요. 다른 지역 사람들에게 팔 기회예요!</p>`, [
        { label: '🧺 직거래 장터를 열어요 <small>(💰300, 10일 동안 수출 +35, 관광 +15)</small>', fn: () => { if (S.money < 300) return toast('💸 예산 부족', 'bad'); S.money -= 300; addEffect('export', 35, 10, '수확 축제'); addEffect('tour', 15, 10, '수확 축제'); } },
        { label: '🏠 이웃과 나눠요 <small>(만족도 +4)</small>', fn: () => S.moods.push({ v: 4, d: 12 }) }]) : seasonEvent2('foliage'),
      () => seasonEvent2('foliage')],
    winter: [
      () => choiceModal(`<h2>❄️ 폭설</h2><p>밤새 눈이 30cm나 쌓였어요! 출근길이 걱정이에요.</p>`, [
        { label: '🚜 제설 작업을 해요 <small>(💰400)</small>', fn: () => { if (S.money < 400) return toast('💸 예산 부족', 'bad'); S.money -= 400; toast('✅ 길이 깨끗해졌어요.', 'good'); } },
        { label: '⛷️ 스키장 홍보 기회로 삼아요 <small>(스키장이 있어야 해요)</small>', fn: () => { if (C.fac.le_ski) { addEffect('tour', 50, 8, '눈 축제'); toast('⛷️ 눈 소식에 스키 손님이 몰려와요!', 'good'); } else { addEffect('traffic', -15, 7, '폭설'); toast('스키장이 없어 길만 막혔어요…', 'warn'); } } },
        { label: '⏳ 눈이 녹기를 기다려요 <small>(7일 동안 교통 −15)</small>', fn: () => { addEffect('traffic', -15, 7, '폭설'); S.moods.push({ v: -3, d: 7 }); } }]),
      () => choiceModal(`<h2>🥶 한파와 난방비</h2><p>영하 15℃의 추위! 난방 때문에 전기가 많이 필요하고, 형편이 어려운 집은 난방비가 걱정이에요.</p>`, [
        { label: '🔥 어려운 가구 난방비를 지원해요 <small>(💰400, 복지 +3)</small>', fn: () => { if (S.money < 400) return toast('💸 예산 부족', 'bad'); S.money -= 400; S.bonus.welfare += 3; addEffect('power', 0.1, 10, '한파'); } },
        { label: '🧣 절약 캠페인만 해요 <small>(만족도 −3)</small>', fn: () => { S.moods.push({ v: -3, d: 10 }); addEffect('power', 0.05, 10, '한파'); } }])],
  }[key];
  E[(Math.random() * E.length) | 0]();
}
function seasonEvent2(k) {
  if (k === 'dust') choiceModal(`<h2>😷 황사·미세먼지</h2><p>봄바람을 타고 먼지가 날아와 하늘이 뿌옇게 됐어요.</p>`, [
    { label: '😷 마스크를 나눠 주고 야외 활동을 줄여요 <small>(💰250)</small>', fn: () => { if (S.money < 250) return toast('💸 예산 부족', 'bad'); S.money -= 250; S.moods.push({ v: 1, d: 6 }); } },
    { label: '🌳 나무를 더 심겠다고 약속해요 <small>(이번 계절 나무 심기 목표)</small>', fn: () => { S.treePromise = { need: C.trees + 10, until: S.day + 20 }; toast('🌳 20일 안에 나무 10그루를 더 심어 보세요!', ''); } },
    { label: '🙈 어쩔 수 없어요', fn: () => S.moods.push({ v: -3, d: 8 }) }]);
  if (k === 'foliage') choiceModal(`<h2>🍁 단풍 구경</h2><p>산과 숲이 울긋불긋 물들었어요. ${C.trees >= 20 ? '우리 도시 숲이 넓어 관광객이 몰려와요!' : '숲이 넓으면 관광객이 더 많이 와요.'}</p>`, [
    { label: '🚌 단풍 관광 버스를 운행해요 <small>(💰200)</small>', fn: () => { if (S.money < 200) return toast('💸 예산 부족', 'bad'); S.money -= 200; addEffect('tour', Math.min(45, C.trees * 1.2), 10, '단풍 관광'); } },
    { label: '🍂 주민들이 조용히 즐겨요 <small>(만족도 +2)</small>', fn: () => S.moods.push({ v: 2, d: 10 }) }]);
}

// ---------- 3) 업적 배지 ----------
const BADGES = [
  ['road', '🛣️', '첫 길', '도로 10칸', (c) => c.roads >= 10], ['p100', '🏘️', '작은 마을', '인구 100명', c => c.pop >= 100], ['p500', '🏙️', '북적이는 도시', '인구 500명', c => c.pop >= 500],
  ['p1000', '🌆', '큰 도시', '인구 1,000명', c => c.pop >= 1000], ['p2000', '🌃', '대도시', '인구 2,000명', c => c.pop >= 2000],
  ['gA', '🅰️', 'A등급 도시', '도시 평가 80점', c => c.rating >= 80], ['gS', '🌟', 'S등급 도시', '도시 평가 90점', c => c.rating >= 90],
  ['solve5', '🧩', '문제 해결사', '지역 문제 5개 해결', c => c.solved >= 5], ['solve15', '🏅', '해결의 달인', '지역 문제 15개 해결', c => c.solved >= 15],
  ['green', '🌿', '초록 도시', '환경 80점', c => c.env >= 80 && c.pop >= 200], ['carbon', '♻️', '탄소 제로', '발전소 없이 태양광·풍력 4곳 이상', c => c.fac.power === 0 && c.fac.solar + c.fac.wind >= 4 && c.powerR >= 1],
  ['transit', '🚇', '대중교통 도시', '버스·지하철 이용 40%', c => c.modes.bus + c.modes.subway >= 0.4 && c.pop >= 200], ['lm3', '🗺️', '명소 수집가', '지역 명소 3곳', c => Object.keys(FAC).filter(f => FAC[f].cat === 'landmark' && c.fac[f]).length >= 3],
  ['leisure3', '🎢', '레저 천국', '레저 시설 3곳', c => c.leisureN >= 3], ['tour100', '📸', '관광 도시', '관광 수입 하루 100', c => c.tourism >= 100],
  ['vote3', '🗳️', '민주 시장', '주민 투표 3번', () => (S.votes || 0) >= 3], ['rich', '💰', '알뜰 살림', '빚 없이 시 금고 20,000', () => S.money >= 20000 && !(S.loan > 0)],
  ['year', '🗓️', '사계절 시장', '사계절(96일) 운영', () => S.day >= 96], ['styles', '🏛️', '건축 박람회', '서로 다른 건물 양식 20가지', () => new Set(tiles.filter(t => isZone(t.type) && t.lvl > 0 && t.var).map(t => t.type + t.lvl + t.var)).size >= 20],
  ['redev', '🏗️', '새 단장', '재개발 완료', () => (S.redevDone || 0) >= 1], ['village', '🤝', '이웃 사촌', '촌락 3곳과 교류 협약', () => Object.keys(S.pacts || {}).length >= 3],
  ['fp', '👀', '시민의 눈', '1인칭으로 시민의 하루 체험', () => !!S.fpUsed], ['mission', '🎯', '미션 성공', '시나리오 미션 성공', () => (S.missionWins || 0) >= 1],
];
function badgeTick() {
  S.badges = S.badges || {};
  for (const [id, icon, name, desc, f] of BADGES) if (!S.badges[id]) { let ok = false; try { ok = f(C); } catch (e) { } if (ok) { S.badges[id] = S.day; toast(`🏆 업적 달성! ${icon} ${name} — ${desc}`, 'good'); sfx('win'); } }
}
function renderBadges() {
  const B = S.badges || {}; const got = BADGES.filter(b => B[b[0]]).length;
  return `<div class="card"><h5>🏆 업적 배지 ${got}/${BADGES.length}</h5><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px">${BADGES.map(([id, icon, name, desc]) => `<div title="${desc}" style="text-align:center;padding:6px 2px;border-radius:10px;background:${B[id] ? '#fff6dc' : 'var(--bg)'};opacity:${B[id] ? 1 : 0.45}"><div style="font-size:24px;filter:${B[id] ? 'none' : 'grayscale(1)'}">${icon}</div><div style="font-size:11px;font-weight:700;line-height:1.2">${name}</div><div style="font-size:10px;color:var(--sub)">${desc}</div></div>`).join('')}</div></div>`;
}

// ---------- 4) 인구 변화: 고령화 · 저출생 · 청년 유출 ----------
function populationTick() {
  if (C.pop < 120 || modalOpen()) return; S.popEv = S.popEv || {};
  const due = k => !S.popEv[k] || S.day > S.popEv[k];
  if (C.ages.senior > 0.2 && due('aging')) {
    S.popEv.aging = S.day + 60;
    choiceModal(`<h2>👵 고령화: 어르신이 많아졌어요</h2><p>우리 도시 주민 중 어르신(65세 이상)이 <b>${Math.round(C.ages.senior * 100)}%</b>나 돼요. 병원·복지관이 더 필요하고, 일할 사람은 줄어들어요.</p>
      <div class="bubble"><div class="face">👴</div><div class="txt"><b>박영철 할아버지</b>병원이 멀어서 버스를 두 번 갈아타야 해요. 친구들과 모일 곳도 없고요.</div></div>`, [
      { label: '🏥 어르신 돌봄 예산을 늘려요 <small>(복지 예산 +20%, 하루 운영비 ↑)</small>', fn: () => { S.budget.welfare = Math.min(150, (S.budget.welfare || 100) + 20); S.bonus.welfare += 3; toast('복지 예산을 늘렸어요. 복지관·병원을 더 지으면 좋아요.', 'good'); } },
      { label: '👨‍🌾 어르신 일자리(공공 텃밭·마을 해설사)를 만들어요 <small>(💰600, 만족도 +4)</small>', fn: () => { if (S.money < 600) return toast('💸 예산 부족', 'bad'); S.money -= 600; S.moods.push({ v: 4, d: 30 }); S.bonus.welfare += 2; } },
      { label: '⏳ 나중에 생각해요 <small>(만족도 −3)</small>', fn: () => S.moods.push({ v: -3, d: 20 }) }]);
    return;
  }
  if (C.ages.child < 0.13 && C.fac.school >= 2 && due('school')) {
    S.popEv.school = S.day + 80;
    choiceModal(debateHtml('저출생: 학교를 합칠까요?', `아이들이 줄어 초등학교 반이 텅텅 비었어요. (어린이 ${Math.round(C.ages.child * 100)}%) 학교 두 곳을 하나로 합치자는 의견이 나왔어요.`,
      ['💸 학교 운영비를 아껴 다른 곳에 쓸 수 있어요.', '👫 친구가 많은 학교가 더 즐거워요.'], ['🚶 학교가 멀어지면 아이들이 다니기 힘들어요.', '🏫 동네 학교는 마을의 중심이에요.']), [
      { label: '🏫 학교를 합치고 남은 건물을 도서관으로 바꿔요', fn: () => { const sc = tiles.filter(t => t.type === 'school'); const t = sc[sc.length - 1]; t.type = 'library'; rebuildTile(t.k); toast('📚 남은 학교 건물이 마을 도서관이 되었어요.', 'good'); C = computeAll(); } },
      { label: '👶 아이 키우기 좋은 도시 정책을 펴요 <small>(💰800: 어린이집·놀이터 지원, 어린이 ↑)</small>', fn: () => { if (S.money < 800) return toast('💸 예산 부족', 'bad'); S.money -= 800; S.childBoost = (S.childBoost || 0) + 0.04; S.moods.push({ v: 3, d: 30 }); } },
      { label: '🗳️ 학부모 투표로 정해요', fn: () => voteModal('학교 통합 투표', 45 + (Math.random() - 0.5) * 30, pass => { if (pass) { const sc = tiles.filter(t => t.type === 'school'); const t = sc[sc.length - 1]; t.type = 'library'; rebuildTile(t.k); C = computeAll(); } S.civic += 3; }) }]);
    return;
  }
  if (C.unemp > 0.12 && C.fac.univ === 0 && due('youth')) {
    S.popEv.youth = S.day + 70;
    choiceModal(`<h2>🎒 청년들이 떠나요</h2><p>일자리가 부족해서(실업률 ${Math.round(C.unemp * 100)}%) 젊은이들이 큰 도시로 떠나고 있어요.</p>
      <div class="bubble"><div class="face">🧑</div><div class="txt"><b>스물다섯 살 지훈</b>여기서 계속 살고 싶은데, 일할 곳이 없어요.</div></div>`, [
      { label: '🚀 청년 창업을 지원해요 <small>(💰1,000, 상업 수요 ↑)</small>', fn: () => { if (S.money < 1000) return toast('💸 예산 부족', 'bad'); S.money -= 1000; S.bonus.demand += 0.25; toast('🏪 청년 가게들이 문을 열기 시작했어요!', 'good'); } },
      { label: '🏭 기업을 유치해요 <small>(공업 지역을 넓히고 고속도로를 이어 보세요)</small>', fn: () => { S.bonus.demand += 0.12; toast('💡 공업지구를 고속도로·철도 가까이 두면 공장이 잘 들어와요.', ''); } },
      { label: '🎓 대학교를 지으라는 건의를 받아들여요', fn: () => toast('🎓 공공시설에서 대학교(2×2칸)를 지어 보세요. 첨단 산업도 들어와요.', '') }]);
  }
}

// ---------- 5) 재개발 ----------
function redevMap() { const m = new Map(); (S.redev || []).forEach(r => m.set(r.k, r)); return m; }
var REDEV = new Map();
function redevTargets(sel) { return sel.filter(t => t && (t.type === 'res' || t.type === 'com') && t.lvl >= 1 && t.lvl <= 3 && !REDEV.has(t.k) && !isHist(t) && !tileLocked(t.i, t.j)); }
function openRedev(sel) {
  const ts = redevTargets(sel); if (!ts.length) { toast('🏗️ 1~3단계의 오래된 주거·상업 건물을 골라 주세요.', 'warn'); return; }
  const people = ts.reduce((a, t) => a + (t.type === 'res' ? CAP.res[t.lvl] : 0), 0), shops = ts.filter(t => t.type === 'com').length;
  choiceModal(debateHtml(`재개발: 건물 ${ts.length}채 새로 짓기`, `낡은 건물 ${ts.length}채를 허물고 새로 지으려고 해요. 지금 살고 있는 주민 <b>${people}명</b>과 가게 <b>${shops}곳</b>은 공사하는 동안 다른 곳으로 옮겨야 해요.`,
    ['🏢 낡은 건물이 위험해요. 새 건물이 안전해요.', '🌆 동네가 깨끗해지고 땅값이 올라요.'], ['💸 새 집은 비싸서 다시 돌아올 수 없을지도 몰라요.', '👵 평생 살던 이웃들과 헤어지기 싫어요.', '🏪 단골손님이 다 떠날 거예요.']), [
    { label: `🏘️ 공공 임대주택을 함께 지어 원래 주민이 돌아오게 해요 <small>(💰${fmt(ts.length * 320)}, 12일, 2단계 ↑)</small>`, fn: () => startRedev(ts, 320, 12, 2, 'public') },
    { label: `🏗️ 민간 재개발로 빠르게 해요 <small>(💰${fmt(ts.length * 120)}, 10일, 2단계 ↑, 원래 주민 이주 → 만족도·참여 ↓)</small>`, fn: () => startRedev(ts, 120, 10, 2, 'private') },
    { label: `🔧 허물지 않고 고쳐 써요(리모델링) <small>(💰${fmt(ts.length * 160)}, 6일, 1단계 ↑)</small>`, fn: () => startRedev(ts, 160, 6, 1, 'remodel') },
    { label: '🔍 다시 생각해 볼게요', fn: () => { } }]);
}
function startRedev(ts, per, days, up, kind) {
  const cost = per * ts.length; if (S.money < cost) { toast('💸 예산이 부족해요!', 'bad'); return; }
  S.money -= cost; S.redev = S.redev || [];
  ts.forEach(t => { S.redev.push({ k: t.k, until: S.day + days, to: Math.min(5, t.lvl + up), kind }); t.lvl = 0; t.var = null; rebuildTile(t.k); });
  REDEV = redevMap(); flatDirty = true;
  if (kind === 'private') { S.civic -= 3; S.moods.push({ v: -5, d: 30 }); toast('😢 원래 살던 주민들이 다른 동네로 떠났어요.', 'warn'); }
  if (kind === 'public') { S.civic += 2; toast('🤝 원래 주민들이 다시 돌아올 수 있게 되었어요.', 'good'); }
  sfx('build'); C = computeAll(); updateUI();
}
function redevTick() {
  if (!S.redev || !S.redev.length) return;
  const done = S.redev.filter(r => S.day >= r.until); if (!done.length) return;
  S.redev = S.redev.filter(r => S.day < r.until); REDEV = redevMap();
  done.forEach(r => { const t = tiles[r.k]; if (!isZone(t.type)) return; t.lvl = r.to; t.age = 0; t.var = null; rebuildTile(t.k); fireworks(tileX(t.i), tileZ(t.j), 1, tileH(t.i, t.j) + 1); });
  S.redevDone = (S.redevDone || 0) + 1; toast(`🏗️ 재개발 공사가 끝났어요! 새 건물 ${done.length}채가 들어섰어요.`, 'good'); flatDirty = true;
}

// ---------- 6) 시나리오 미션 ----------
const SCENARIOS = {
  river: { icon: '🐟', name: '오염된 강을 살려라', days: 150, money: 5000, brief: '강가에 공장이 줄지어 있어 강물이 더러워졌어요. 물고기가 사라지고 냄새가 난대요. 공장을 무작정 없애면 일자리가 사라져요. 어떻게 하면 강도 살리고 일자리도 지킬 수 있을까요?',
    tips: ['하수 처리장과 생태 습지를 지어요', '공장 매연 필터 정책, 친환경 농업 정책', '강가 공장을 고속도로 옆으로 옮겨요', '정책 탭에서 환경 예산을 늘려요'],
    goals: [['💧 하천 수질 80 이상', c => c.waterQ >= 80], ['🌿 환경 60 이상', c => c.env >= 60], ['👥 인구 250명 이상 유지', c => c.pop >= 250]], setup: 'river' },
  traffic: { icon: '🚗', name: '꽉 막힌 신도시', days: 120, money: 9000, brief: '아파트와 상가가 빽빽한 신도시인데 대중교통이 하나도 없어요. 출퇴근 시간마다 길이 꽉 막혀요!',
    tips: ['버스 정류장을 짓고 노선으로 이어요', '지하철역 2곳을 지하철 노선으로 이어요', '트램 선로를 깔아요', '공영 자전거·대중교통 우선 정책'],
    goals: [['🚗 교통 70점 이상', c => c.traffic >= 70], ['🚌 버스·지하철 이용 30% 이상', c => c.modes.bus + c.modes.subway >= 0.3], ['😊 만족도 55 이상', c => c.sat >= 55]], setup: 'traffic' },
  aging: { icon: '👵', name: '사람이 떠나는 시골 마을', days: 180, money: 4500, brief: '젊은이들이 도시로 떠나 어르신만 남은 마을이에요. 빈집이 늘고 학교는 문을 닫을 위기예요. 사람들이 다시 찾아오는 마을을 만들어 주세요.',
    tips: ['촌락 시설(논·과수원)로 일자리를 만들어요', '특산물·명소로 관광객을 불러요', '병원·복지관으로 어르신을 돌봐요', '고속도로·기차역으로 다른 지역과 이어요'],
    goals: [['👥 인구 250명 이상', c => c.pop >= 250], ['🏥 복지 60 이상', c => c.welfare >= 60], ['💼 일자리 120개 이상', c => c.jobs >= 120]], setup: 'aging' },
  debt: { icon: '💸', name: '빚더미 시청 살리기', days: 150, money: -2500, brief: '전 시장님이 시설을 마구 지어 운영비가 너무 많이 나가요. 시 금고는 바닥이고 빚도 있어요. 살림을 다시 일으켜 주세요!',
    tips: ['현황 탭에서 들어오고 나가는 돈을 살펴요', '쓰지 않는 시설은 철거하거나 예산을 줄여요', '세율을 조정해요 (너무 올리면 사람들이 떠나요)', '돈을 버는 사업과 관광을 시작해요'],
    goals: [['💰 시 금고 5,000 이상', () => S.money >= 5000], ['🏦 빚 모두 갚기', () => !(S.loan > 0)], ['😊 만족도 55 이상', c => c.sat >= 55]], setup: 'debt' },
  tour: { icon: '📸', name: '자연을 살린 관광 도시', days: 150, money: 8000, brief: '산과 강이 아름다운 작은 마을이에요. 자연을 망가뜨리지 않으면서 관광객이 많이 찾아오는 도시를 만들어 보세요.',
    tips: ['명소(등대·전망대·동굴·석탑)를 지어요', '레저 시설은 계절을 타요', '지역 알리기 사업을 해요', '숲을 너무 많이 베면 환경 점수가 떨어져요'],
    goals: [['📸 관광 수입 하루 150 이상', c => c.tourism >= 150], ['🌿 환경 65 이상', c => c.env >= 65]], setup: 'tour' },
};
function scnRoad(i0, j0, i1, j1) { for (let j = Math.min(j0, j1); j <= Math.max(j0, j1); j++) for (let i = Math.min(i0, i1); i <= Math.max(i0, i1); i++) { const t = tileAt(i, j); if (!t || t.type === 'hwy') continue; t.bridge = t.type === 'water' || WATER.has(t.k); t.type = 'road'; t.deco = 0; } }
function scnPut(i, j, type, lvl = 0) { const t = tileAt(i, j); if (!t || t.type === 'water' || t.type === 'road' || t.type === 'hwy' || t.type === 'part') return false; if (!tileFlat(i, j) && !(FAC[type] && FAC[type].slope)) return false; t.type = type; t.lvl = lvl; t.age = 0; t.var = null; return true; }
function scnFac(i, j, f) { const n = fsize(f); if (n > 1) { const fp = footprint(i, j, n); if (fp.some(x => !x || x.type !== 'grass' && !x.type.startsWith('tree') || !tileFlat(x.i, x.j))) return false; fp.forEach(x => { x.type = 'part'; x.ref = fp[0].k; }); fp[0].type = f; return true; } return scnPut(i, j, f); }
function scnBlocks(i0, i1, j0, j1, fn) { for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const t = tileAt(i, j); if (!t || t.type !== 'grass' && !t.type.startsWith('tree')) continue; const r = fn(i, j, t); if (r) scnPut(i, j, r[0], r[1]); } }
function nearWaterIJ(i, j, r) { for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) { const t = tileAt(i + di, j + dj); if (t && t.type === 'water') return true; } return false; }
function setupScenario(id) {
  const X = SCENARIOS[id]; S.money = X.money; S.mission = { id, start: 1, until: X.days + 1 };
  scnRoad(10, HWY_ROW, 28, HWY_ROW);
  if (id === 'river') {
    for (const j of [12, 16, 24, 28]) scnRoad(11, j, 29, j); for (const i of [11, 17, 23, 29]) scnRoad(i, 12, i, 28);
    scnBlocks(12, 28, 13, 27, (i, j) => nearWaterIJ(i, j, 2) ? ['ind', 3] : (i < 17 ? ['res', 1 + ((i + j) % 2)] : (j < 20 ? ['com', 2] : ['res', 1])));
    scnFac(12, 29, 'power'); scnFac(14, 29, 'waterworks'); scnFac(18, 11, 'school');
  } else if (id === 'traffic') {
    scnRoad(14, 12, 14, 28); scnRoad(26, 12, 26, 28);
    scnBlocks(15, 25, 13, 27, (i, j) => j === HWY_ROW ? null : ((i + j) % 5 === 0 ? ['com', 3] : ['res', 2 + ((i * 7 + j) % 2)]));
    scnFac(12, 14, 'power'); scnFac(12, 17, 'waterworks'); scnFac(12, 22, 'waterworks'); scnFac(12, 25, 'school'); scnFac(28, 14, 'hospital');
  } else if (id === 'aging') {
    scnRoad(16, 14, 16, 26); scnRoad(16, 17, 24, 17);
    scnBlocks(17, 20, 14, 16, () => ['res', 1]); scnBlocks(17, 19, 18, 19, () => ['com', 1]);
    scnBlocks(18, 26, 21, 26, (i, j) => j === HWY_ROW || (i + j) % 2 ? null : (i % 3 === 0 ? ['farm_field', 0] : ['farm_rice', 0]));
    scnFac(14, 15, 'orchard'); scnFac(14, 16, 'orchard'); scnFac(21, 15, 'clinic'); S.agingBoost = 0.14; S.childBoost = -0.06;
  } else if (id === 'debt') {
    for (const j of [14, 26]) scnRoad(12, j, 28, j); for (const i of [12, 20, 28]) scnRoad(i, 14, i, 26);
    scnBlocks(13, 27, 15, 25, (i, j) => j === HWY_ROW ? null : (i < 20 ? ['res', 1 + ((i + j) % 2)] : ['com', 1]));
    [['stadium', 15, 11], ['museum', 22, 12], ['arts', 24, 12], ['pool', 26, 12], ['power', 13, 28], ['waterworks', 16, 28], ['school', 19, 28], ['hospital', 22, 28], ['police', 25, 28], ['fire', 27, 28], ['tower', 30, 16], ['cityhall', 10, 15], ['univ', 9, 23], ['gym', 30, 20], ['library', 30, 22], ['senior', 30, 24], ['middle', 10, 18], ['busterm', 9, 26]].forEach(([f, i, j]) => scnFac(i, j, f));
    S.loan = 6000; S.loanRate = 0.005;
  } else if (id === 'tour') {
    scnRoad(18, 14, 18, 26); scnBlocks(19, 21, 15, 18, () => ['res', 1]); scnBlocks(19, 20, 22, 23, () => ['com', 1]); scnFac(16, 16, 'farm_rice'); scnFac(16, 17, 'farm_rice');
    for (const [i, j, h] of [[26, 13, 3.2], [12, 25, 2.6]]) for (let dj = -5; dj <= 5; dj++) for (let di = -5; di <= 5; di++) { const d = Math.hypot(di, dj); const k = cI(i + di, j + dj); if (k >= 0 && k < HC.length && !tileLocked(clamp(i + di, 0, N - 1), clamp(j + dj, 0, N - 1))) HC[k] = Math.max(HC[k], h * Math.max(0, 1 - d / 5.5)); }
  }
}
function missionTick() {
  const M = S.mission; if (!M || M.done) return; const X = SCENARIOS[M.id];
  const st = X.goals.map(([n, f]) => !!f(C));
  if (st.every(Boolean)) { M.done = 'win'; S.missionWins = (S.missionWins || 0) + 1; const left = M.until - S.day; const g = left > X.days * 0.5 ? '⭐⭐⭐' : left > X.days * 0.2 ? '⭐⭐' : '⭐';
    fireworks(0, 0, 10); sfx('win'); openModal(`<h2>🎉 미션 성공! ${X.icon} ${X.name}</h2><p style="font-size:22px;margin:6px 0">${g}</p><p>${S.day}일 만에 목표를 모두 이뤘어요! (남은 기간 ${left}일)</p><p class="fb good">시장님의 선택으로 우리 지역 문제가 해결되었어요. 어떤 방법이 가장 효과가 있었는지 📘기록장에 정리해 봐요.</p><div class="mrow"><button class="btn coral" data-close>계속 도시 운영하기</button></div>`); return; }
  if (S.day > M.until) { M.done = 'fail'; openModal(`<h2>⏰ 미션 기간이 끝났어요</h2><p>${X.icon} ${X.name}: ${st.filter(Boolean).length}/${st.length}개 목표를 이뤘어요.</p><div class="kv">${X.goals.map(([n], i) => `<b>${st[i] ? '✅' : '❌'}</b><span>${n}</span>`).join('')}</div><p class="fb mid">💡 힌트: ${X.tips.join(' · ')}</p><div class="mrow"><button class="btn ghost" data-close>자유롭게 계속하기</button></div>`); }
}
function missionCard() {
  const M = S.mission; if (!M) return ''; const X = SCENARIOS[M.id];
  return `<div class="card" style="border-color:var(--coral);background:#fff6f2"><h5>${X.icon} 미션: ${X.name} ${M.done === 'win' ? '✅ 성공' : M.done === 'fail' ? '⏰ 종료' : `· D-${Math.max(0, M.until - S.day)}`}</h5>
    <div class="kv">${X.goals.map(([n, f]) => `<b>${f(C) ? '✅' : '⬜'}</b><span>${n}</span>`).join('')}</div><p style="font-size:12.5px;color:var(--sub);margin:6px 0 0">💡 ${X.tips.join(' · ')}</p></div>`;
}
function openScenarioPicker() {
  openModal(`<h2>🎯 시나리오 미션</h2><p style="color:var(--sub)">문제가 있는 도시에서 시작해요. 정해진 기간 안에 목표를 이루면 성공!</p>
    ${Object.entries(SCENARIOS).map(([k, X]) => `<button class="opt" data-scn="${k}"><b style="font-size:16px">${X.icon} ${X.name}</b> <small style="color:var(--sub)">· ${X.days}일 · 시작 자금 ${fmt(X.money)}</small><br><span style="font-size:13.5px">${X.brief}</span><br><small style="color:var(--blue)">목표: ${X.goals.map(g => g[0]).join(' · ')}</small></button>`).join('')}
    <div class="mrow"><button class="btn ghost" data-close>닫기</button></div>`);
  setTimeout(() => document.querySelectorAll('[data-scn]').forEach(b => b.onclick = () => { closeModal(); startScenario(b.dataset.scn); }), 0);
}
function startScenario(id) {
  if (!ASSET_STATE.ok) return; const X = SCENARIOS[id];
  PENDING_SCN = id; $('#inName').value = { river: '강물시', traffic: '새빛신도시', aging: '솔바람마을', debt: '튼튼시', tour: '푸른산시' }[id];
  startGame(null);
}
var PENDING_SCN = null;
function afterNewGameSetup() { // called from startGame(null) after tiles are initialised
  if (!PENDING_SCN) return false; const id = PENDING_SCN; PENDING_SCN = null;
  setupScenario(id); if (id === 'tour') { updateGround(); }
  tiles.forEach(t => rebuildTile(t.k, false)); flatDirty = true; afterTerrain();
  return id;
}
function scenarioWelcome(id) {
  const X = SCENARIOS[id];
  openModal(`<h2>${X.icon} 미션: ${X.name}</h2><div class="bubble"><div class="face">🧑‍💼</div><div class="txt"><b>비서 한결</b>${X.brief}</div></div>
    <div class="card"><h5>🎯 ${X.days}일 안에 이뤄야 할 목표</h5><div class="kv">${X.goals.map(([n]) => `<b>⬜</b><span>${n}</span>`).join('')}</div></div><p style="font-size:13px;color:var(--sub)">💡 힌트: ${X.tips.join(' · ')}</p>
    <div class="mrow"><button class="btn coral" data-close>미션 시작!</button></div>`);
}

// ---------- 매일 호출 ----------
function extDayTick() {
  seasonTick(); weatherDaily(); badgeTick(); redevTick(); missionTick();
  if (S.day % 9 === 4) populationTick();
  if (S.treePromise && S.day > S.treePromise.until) { if (C.trees >= S.treePromise.need) { S.civic += 3; toast('🌳 나무 심기 약속을 지켰어요! (참여 +3)', 'good'); } else { S.civic -= 2; toast('약속한 나무를 다 심지 못했어요. (참여 −2)', 'warn'); } S.treePromise = null; }
  if (S.effects) S.effects = S.effects.filter(e => e.until >= S.day);
}
