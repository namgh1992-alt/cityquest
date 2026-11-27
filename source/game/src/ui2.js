// ===================== 정책 · 탐구 · 자문 · 일지 · 주민의 하루 · 교류 =====================
function showEvent(html, onClose) { openModal(html, onClose); }
const pct = v => Math.round(v * 100) + '%';
function hbar(parts) { return `<div class="hb">${parts.map(([v, c]) => `<div style="width:${Math.max(0, v * 100)}%;background:${c}"></div>`).join('')}</div><div class="lg">${parts.map(([v, c, n]) => `<span><i style="background:${c}"></i>${n} ${pct(v)}</span>`).join('')}</div>`; }
function pie(parts, size = 120) {
  const tot = parts.reduce((a, p) => a + p[0], 0) || 1; let a0 = -Math.PI / 2, d = '';
  const r = size / 2 - 4, c = size / 2;
  for (const [v, col] of parts) { if (v <= 0) continue; const a1 = a0 + v / tot * Math.PI * 2; const large = a1 - a0 > Math.PI ? 1 : 0;
    if (v / tot > 0.999) d += `<circle cx="${c}" cy="${c}" r="${r}" fill="${col}"/>`;
    else d += `<path d="M${c},${c} L${c + r * Math.cos(a0)},${c + r * Math.sin(a0)} A${r},${r} 0 ${large} 1 ${c + r * Math.cos(a1)},${c + r * Math.sin(a1)} Z" fill="${col}" stroke="#fff" stroke-width="2"/>`; a0 = a1; }
  return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${d}</svg>`;
}

// ---------- 정책·예산 탭 ----------
function renderPolicyTab() {
  let h = `<div class="card"><h5>📜 시의 정책(조례)</h5><p>정책에는 좋은 점과 아쉬운 점이 함께 있어요. 잘 따져 보고 골라요.</p>
    ${Object.entries(POLICIES).map(([k, P]) => `<div class="tg"><div class="sw ${S.policies[k] ? 'on' : ''}" data-pol="${k}"></div><div><b style="font-size:13.5px">${P.icon} ${P.name}</b><p>👍 ${P.good}<br>👎 ${P.bad}</p></div></div>`).join('')}</div>`;
  h += `<div class="card"><h5>💰 부서별 예산</h5><p>예산을 늘리면 시설이 더 잘 돌아가고(효과·범위↑), 줄이면 돈은 아끼지만 서비스가 약해져요.</p>
    ${Object.entries(DEPTS).map(([k, D]) => `<div class="srow" style="margin-top:8px"><span>${D.icon} ${D.name}</span><span id="bv_${k}">${S.budget[k]}%</span></div><input class="slider" type="range" min="50" max="150" step="10" value="${S.budget[k]}" data-bud="${k}">`).join('')}</div>`;
  h += `<div class="card"><h5>⚠️ 재난 (홍수·산사태·화재)</h5><div class="tg"><div class="sw ${S.disasters ? 'on' : ''}" data-dis="1"></div><div><b style="font-size:13.5px">재난 일어나기</b><p>개발이 환경에 주는 영향을 배우려면 켜 두세요. 수업 상황에 따라 끌 수 있어요.</p></div></div>
    <div class="kv"><b>하천 정비</b><span>${S.riverMode === 'levee' ? '🧱 콘크리트 제방' : S.riverMode === 'eco' ? '🌿 생태 하천' : '아직 정하지 않음'}</span><b>재난 피해</b><span>${S.damage || 0}곳</span></div></div>`;
  return h;
}
$('#sideBody').addEventListener('input', e => { const s = e.target.closest('[data-bud]'); if (!s) return; S.budget[s.dataset.bud] = +s.value; $('#bv_' + s.dataset.bud).textContent = s.value + '%'; });
$('#sideBody').addEventListener('change', e => { const s = e.target.closest('[data-bud]'); if (!s) return; C = computeAll(); updateUI(); });

// ---------- 도시 탐구 탭 (4사10-01, 4사10-02, 4사07-02) ----------
function renderStudyTab() {
  const c = C, m = c.modes, a = c.ages, i3 = c.ind3, tot3 = i3.p1 + i3.p2 + i3.p3 || 1;
  const hr = Math.floor(hourNow()), rush = rushFactor();
  return `
  <div class="card"><h5>🌲 자연환경과 인문환경 <button class="btn ghost" data-view="nature" style="margin-left:auto;padding:3px 8px;font-size:11px">지도</button></h5>
    ${hbar([[c.forestR, '#2f9e4f', '자연환경'], [1 - c.forestR, '#f08a3c', '인문환경']])}
    <div class="kv"><b>💧 강물 수질</b><span>${Math.round(c.waterQ)} ${c.waterQ < 60 ? '😟' : '🙂'}</span><b>🌫️ 대기·🔊 소음·🟫 토양</b><span>${Math.round(c.avgPolAll)} · ${Math.round(c.avgNoise)} · ${Math.round(c.avgSoil)}</span><b>⛰️ 개발한 비탈</b><span>${Math.round(c.slopeDev)}곳</span></div>
    <button class="btn" data-study="journal" style="width:100%;margin-top:6px">📔 개발 일지 (전후 비교)</button></div>
  <div class="card"><h5>👥 인구 <button class="btn ghost" data-view="popn" style="margin-left:auto;padding:3px 8px;font-size:11px">밤</button><button class="btn ghost" data-view="popd" style="padding:3px 8px;font-size:11px">낮</button></h5>
    <div class="kv"><b>인구</b><span>${fmt(c.pop)}명</span><b>🌙 밤 인구(사는 곳)</b><span>주거지구 ${fmt(c.pop)}명</span><b>☀️ 낮 인구(일하는 곳)</b><span>일터 ${fmt(c.jobs)}명</span></div>
    ${hbar([[a.child, '#f5b623', '어린이'], [a.youth, '#8a5cf6', '청소년'], [a.adult, '#3a78f2', '어른'], [a.senior, '#e5484d', '어르신']])}</div>
  <div class="card"><h5>🚦 교통 <span class="pill ${rush > 1 ? 'red' : ''}" style="margin-left:auto">🕗 ${hr}시 ${rush > 1 ? '출퇴근 시간!' : rush < 1 ? '한밤' : ''}</span></h5>
    <p>사람들이 무엇을 타고 다닐까요? (교통수단 이용 비율)</p>
    ${hbar([[m.car, '#9aa3ad', '🚗자동차'], [m.bus, '#2fb36b', '🚌버스'], [m.subway, '#3a78f2', '🚇지하철'], [m.train, '#8a5cf6', '🚆기차'], [m.bike, '#f5b623', '🚲자전거'], [m.walk, '#f08a3c', '🚶걷기']])}
    <div class="kv"><b>교통 점수</b><span>${Math.round(c.traffic)}</span><b>고속도로</b><span>${c.hwyN}칸 ${c.connected ? '· 이웃 도시와 연결됨' : ''}</span></div></div>
  <div class="card"><h5>🏭 산업 (사람들이 하는 일)</h5>
    <div style="display:flex;gap:12px;align-items:center">${pie([[i3.p1, '#7fc97f'], [i3.p2, '#f5b623'], [i3.p3, '#3a78f2']], 96)}
    <div class="lg" style="flex-direction:column;gap:4px"><span><i style="background:#7fc97f"></i>1차(농사·고기잡이) ${Math.round(i3.p1 / tot3 * 100)}%</span><span><i style="background:#f5b623"></i>2차(공장) ${Math.round(i3.p2 / tot3 * 100)}%</span><span><i style="background:#3a78f2"></i>3차(가게·회사·서비스) ${Math.round(i3.p3 / tot3 * 100)}%</span></div></div>
    ${c.cbd >= 0 ? `<button class="btn ghost" data-study="cbd" style="width:100%;margin-top:8px">🏙️ 도심(중심지) 보기 — 땅값이 가장 높은 곳에 가게·회사가 모여요</button>` : ''}</div>
  <div class="card"><h5>🔄 다른 지역과의 교류</h5><p>${c.connected ? '고속도로·철도로 이웃 도시와 물건과 사람이 오가요.' : '아직 이웃 도시와 연결되지 않았어요. 고속도로를 이어 보세요.'}</p>
    <div class="kv"><b>보내는 것</b><span>🏭 공산품 ${c.goods} · 🌾 남는 농수산물 ${Math.max(0, c.foodSurplus)}</span><b>받는 것</b><span>${c.foodSurplus < 0 ? `🍚 먹을거리 ${-c.foodSurplus}` : '없음'} · 🧳 관광객</span><b>하루 교류 수입</b><span class="up">+${c.exportInc - c.importCost + c.tourism}</span></div>
    <button class="btn ghost" data-study="trade" style="width:100%">🗺️ 교류 그림 보기</button></div>
  <div class="card"><h5>🧑 도시 사람의 하루</h5><p>우리 시 주민 한 명을 골라 하루를 따라가 봐요. 촌락 주민의 하루와도 비교해요.</p>
    <button class="btn coral" data-study="life" style="width:100%">👣 주민의 하루 따라가기</button>
    <button class="btn" data-study="fp" style="width:100%;margin-top:6px">👀 1인칭으로 시민의 등굣길·출근길 체험하기</button></div>
  <div class="card"><h5>🏞️ 이웃 촌락과 비교하기</h5><p style="font-size:13px;margin:0 0 6px">산지촌·어촌·농촌은 자연환경에 따라 하는 일과 생활 모습이 달라요. 우리 도시와 비교하고 교류해 봐요.</p>
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px"><button class="btn ghost" data-study="v_mountain">⛰️ 산지촌</button><button class="btn ghost" data-study="v_sea">🌊 어촌</button><button class="btn ghost" data-study="v_plain">🌾 농촌</button></div></div>`;
}

// ---------- 자문 탭 ----------
function renderAdviceTab() {
  const list = advise();
  const by = { env: [], econ: [], safety: [] }; list.forEach(x => by[x.who].push(x));
  return `<p style="font-size:12.5px;color:var(--sub);margin:2px 2px 8px">자문관들은 서로 다른 생각을 말하기도 해요. 여러 의견을 듣고 시장님이 균형 있게 결정해요.</p>` +
    Object.entries(ADVISORS).map(([k, A]) => `<div class="card" style="border-left:5px solid ${A.color}"><div class="adv"><div class="face">${A.face}</div><div><b>${A.name}</b>${by[k].length ? by[k].slice(0, 3).map(x => `<div class="msg">• ${x.msg}</div>`).join('') : '<div class="msg">• 지금은 특별한 걱정이 없어요. 👍</div>'}</div></div></div>`).join('');
}

// ---------- 개발 일지 ----------
const SNAP = { first: null, firstDay: 1, now: null, nowDay: 1 };
function captureSnap() { try { renderer.render(scene, camera); return renderer.domElement.toDataURL('image/jpeg', 0.7); } catch (e) { return null; } }
function lineChart(series, w = 600, h = 170) {
  const J = S.journal; if (J.length < 2) return '<p>10일마다 기록이 쌓여요. 조금 더 지나면 그래프가 보여요.</p>';
  const xs = i => 30 + i / (J.length - 1) * (w - 40);
  let svg = `<svg width="100%" viewBox="0 0 ${w} ${h + 24}"><line x1="30" y1="${h}" x2="${w - 10}" y2="${h}" stroke="#ccd"/>`;
  for (const [key, col, name, max] of series) {
    const mx = max || Math.max(1, ...J.map(r => r[key]));
    svg += `<path d="${J.map((r, i) => `${i ? 'L' : 'M'}${xs(i).toFixed(1)},${(h - r[key] / mx * (h - 10)).toFixed(1)}`).join('')}" fill="none" stroke="${col}" stroke-width="2.5"/>`;
  }
  svg += `<text x="30" y="${h + 18}" font-size="12" fill="#889">${J[0].day}일</text><text x="${w - 10}" y="${h + 18}" font-size="12" fill="#889" text-anchor="end">${J[J.length - 1].day}일</text></svg>`;
  return svg + `<div class="lg">${series.map(([, col, name]) => `<span><i style="background:${col}"></i>${name}</span>`).join('')}</div>`;
}
function openJournal() {
  SNAP.now = captureSnap(); SNAP.nowDay = S.day;
  const J = S.journal, f = J[0] || {}, l = J[J.length - 1] || {};
  const row = (n, k, u = '') => `<b>${n}</b><span>${f[k] ?? '-'}${u} → <b>${l[k] ?? '-'}${u}</b> ${l[k] > f[k] ? '⬆️' : l[k] < f[k] ? '⬇️' : ''}</span>`;
  openModal(`<h2>📔 개발 일지 — 우리 시는 어떻게 변했을까?</h2>
    <div class="cmp"><div>${SNAP.first ? `<img src="${SNAP.first}">` : '<div class="empty">처음 모습 사진이 없어요</div>'}<p style="text-align:center;font-size:13px;margin:4px 0">처음 (${SNAP.firstDay}일)</p></div>
    <div>${SNAP.now ? `<img src="${SNAP.now}">` : ''}<p style="text-align:center;font-size:13px;margin:4px 0">지금 (${SNAP.nowDay}일)</p></div></div>
    <div class="kv">${row('👥 인구', 'pop', '명')}${row('🌲 자연환경 비율', 'natural', '%')}${row('💧 강물 수질', 'water')}${row('🏗️ 건물·시설', 'built', '곳')}${row('🌾 농수산물 생산', 'food')}${row('🌿 환경 점수', 'env')}</div>
    ${lineChart([['natural', '#2f9e4f', '자연환경 비율', 100], ['water', '#3a78f2', '수질', 100], ['env', '#8a5cf6', '환경 점수', 100], ['pop', '#f08a3c', '인구(상대)']])}
    <div class="fb mid">🤔 <b>생각해 보기</b> — 개발로 좋아진 점은 무엇인가요? 대신 잃은 것은 무엇인가요? 환경을 지키면서 개발하려면 어떻게 해야 할까요?</div>
    <div class="mrow"><button class="btn ghost" id="reSnap">📸 지금 모습을 '처음'으로 저장</button><button class="btn" data-close>닫기</button></div>`);
  $('#reSnap').onclick = () => { SNAP.first = SNAP.now; SNAP.firstDay = SNAP.nowDay; toast('📸 저장했어요. 나중에 다시 비교해 보세요!', 'good'); };
}

// ---------- 주민의 하루 ----------
let lifeTour = null;
function nearestTile(from, pred) { let best = null, bd = 1e9; for (const t of tiles) if (pred(t)) { const d = Math.abs(t.i - from.i) + Math.abs(t.j - from.j); if (d < bd) { bd = d; best = t; } } return best; }
function openLife() {
  const homes = tiles.filter(t => t.type === 'res' && t.lvl > 0);
  if (!homes.length) { toast('아직 사는 사람이 없어요. 주거지구를 만들어 주세요.', 'warn'); return; }
  const home = homes[(Math.random() * homes.length) | 0];
  const work = nearestTile(home, t => (t.type === 'com' || t.type === 'ind') && t.lvl > 0) || home;
  const lunch = nearestTile(work, t => t.type === 'com' && t.lvl > 0) || work;
  const after = nearestTile(home, t => ['park', 'library', 'gym', 'pool', 'plaza', 'walk', 'pond'].includes(t.type));
  const dist = Math.abs(home.i - work.i) + Math.abs(home.j - work.j);
  const sub = C.fac.subway && C.cov.bus[home.k] > 0, bus = C.cov.bus[home.k] > 0;
  const mode = dist <= 3 ? ['🚶', '걸어서', 3] : sub ? ['🚇', '지하철을 타고', 2.2] : bus ? ['🚌', '버스를 타고', 3.2] : C.fac.bike && Math.random() < 0.4 ? ['🚲', '자전거로', 2.6] : ['🚗', '자동차로', 2.4];
  const min = Math.max(5, Math.round(dist * mode[2] * (rushFactor() > 1 ? 1.4 : 1)));
  const names = ['김하늘', '이도윤', '박서연', '최지호', '정예린', '한민준'];
  const nm = names[(Math.random() * names.length) | 0];
  const job = work.type === 'ind' ? `${ZONES.ind.lv[work.lvl]}에서 물건을 만들어요` : work.type === 'com' ? `${ZONES.com.lv[work.lvl]}에서 일해요` : '집에서 일해요';
  const rural = tiles.find(t => FAC[t.type] && FAC[t.type].cat === 'rural');
  lifeTour = { pts: [home, work, lunch, work, after || home, home], i: -1, t: 0 };
  openModal(`<h2>👣 ${nm} 씨의 하루</h2>
    <p style="color:var(--sub);font-size:14px;margin:0">${ZONES.res.lv[home.lvl]}에 살고, ${job}. 집과 일터의 거리는 ${dist}칸이에요.</p>
    <div class="tl">
      <div><b>07:00</b> 🏠 ${ZONES.res.lv[home.lvl]}에서 일어나 출근 준비를 해요.</div>
      <div><b>07:40</b> ${mode[0]} ${mode[1]} 출근해요. ${rushFactor() > 1 || dist > 6 ? '출퇴근 시간이라 길이 막혀요!' : ''} (약 ${min}분)</div>
      <div><b>09:00</b> ${work.type === 'ind' ? '🏭' : '🏢'} ${job}.</div>
      <div><b>12:00</b> 🍜 가까운 ${ZONES.com.lv[lunch.lvl] || '가게'}에서 점심을 먹어요.</div>
      <div><b>18:00</b> ${mode[0]} 퇴근해요.</div>
      <div><b>19:00</b> ${after ? `${FAC[after.type].icon} ${FAC[after.type].name}에서 쉬어요.` : '🏠 근처에 쉴 곳이 없어 집에 있어요. (공원이 있으면 좋겠어요!)'}</div>
      <div><b>22:00</b> 🌙 잠자리에 들어요.</div></div>
    <div class="card"><h5>🌾 촌락에 사는 사람의 하루와 비교해요</h5><p>${rural ? `우리 시의 ${FAC[rural.type].icon} ${FAC[rural.type].name}에서 일하는 사람은` : '촌락에 사는 사람은'} 새벽 5시에 일어나 ${rural && rural.type === 'fishery' ? '배를 타고 고기를 잡으러 나가요' : '논밭에 나가 농작물을 돌봐요'}. 집과 일터가 가깝고, 자연환경을 이용해 일해요. 도시 사람은 회사·가게·공장에서 일하고, 교통이 복잡하지만 병원·문화 시설이 가까워요.</p></div>
    <div class="mrow"><button class="btn coral" id="lifeGo">🎥 지도에서 따라가기</button><button class="btn ghost" data-close>닫기</button></div>`);
  $('#lifeGo').onclick = () => { closeModal(); lifeTour.i = 0; lifeTour.t = 0; toast(`👣 ${nm} 씨를 따라가요: 집 → 일터 → 점심 → 일터 → 쉼터 → 집`, ''); };
}
function updateLifeTour(dt) {
  if (!lifeTour || lifeTour.i < 0) return;
  const p = lifeTour.pts[lifeTour.i]; const to = new V3(tileX(p.i), Math.max(0, tileH(p.i, p.j)), tileZ(p.j));
  const d = to.clone().sub(controls.target).multiplyScalar(1 - Math.exp(-3 * dt)); controls.target.add(d); camera.position.add(d);
  lifeTour.t += dt; if (lifeTour.t > 2.6) { lifeTour.t = 0; lifeTour.i++; if (lifeTour.i >= lifeTour.pts.length) lifeTour.i = -1; }
}

// ---------- 교류 그림 ----------
function openTrade() {
  const c = C;
  openModal(`<h2>🔄 우리 시와 다른 지역의 교류</h2>
    <svg width="100%" viewBox="0 0 640 300">
      <defs><marker id="ar" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#3a78f2"/></marker><marker id="ag" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#2fb36b"/></marker></defs>
      <circle cx="320" cy="150" r="78" fill="#eef4ff" stroke="#3a78f2" stroke-width="3"/><text x="320" y="140" text-anchor="middle" font-size="22">🏙️</text><text x="320" y="170" text-anchor="middle" font-size="17" font-weight="700">${S.name}</text>
      <circle cx="80" cy="80" r="55" fill="#f2f7ea" stroke="#7fc97f" stroke-width="2"/><text x="80" y="75" text-anchor="middle" font-size="20">🌾</text><text x="80" y="100" text-anchor="middle" font-size="13">농촌 마을</text>
      <circle cx="80" cy="230" r="55" fill="#fff6e5" stroke="#f5b623" stroke-width="2"/><text x="80" y="225" text-anchor="middle" font-size="20">🌊</text><text x="80" y="250" text-anchor="middle" font-size="13">바닷가 마을</text>
      <circle cx="560" cy="150" r="60" fill="#f3eefe" stroke="#8a5cf6" stroke-width="2"/><text x="560" y="145" text-anchor="middle" font-size="20">🌆</text><text x="560" y="170" text-anchor="middle" font-size="13">큰 도시</text>
      ${c.connected ? `
      <line x1="240" y1="125" x2="140" y2="95" stroke="#3a78f2" stroke-width="3" marker-end="url(#ar)"/><text x="190" y="100" text-anchor="middle" font-size="12">공산품 ${c.goods}</text>
      <line x1="140" y1="110" x2="240" y2="140" stroke="#2fb36b" stroke-width="3" marker-end="url(#ag)"/><text x="185" y="140" text-anchor="middle" font-size="12">${c.foodSurplus < 0 ? `쌀·채소 ${-c.foodSurplus}` : '쌀·채소'}</text>
      <line x1="140" y1="215" x2="240" y2="180" stroke="#2fb36b" stroke-width="3" marker-end="url(#ag)"/><text x="185" y="210" text-anchor="middle" font-size="12">수산물</text>
      <line x1="400" y1="140" x2="498" y2="140" stroke="#3a78f2" stroke-width="3" marker-end="url(#ar)"/><text x="450" y="130" text-anchor="middle" font-size="12">${c.foodSurplus > 0 ? `특산물 ${c.foodSurplus}` : '공산품'}</text>
      <line x1="498" y1="165" x2="400" y2="165" stroke="#2fb36b" stroke-width="3" marker-end="url(#ag)"/><text x="450" y="185" text-anchor="middle" font-size="12">관광객 🧳</text>` : `<text x="320" y="270" text-anchor="middle" font-size="15" fill="#e5484d">🚧 고속도로·철도가 이어지지 않아 교류가 어려워요</text>`}
    </svg>
    <div class="kv"><b>🏭 보내는 공산품</b><span>${c.goods}</span><b>🌾 우리 시 농수산물</b><span>생산 ${c.foodOut} / 필요 ${c.foodNeed}</span><b>💰 수출 수입</b><span class="up">+${c.exportInc}/일</span><b>🍚 사 오는 비용</b><span class="down">-${c.importCost}/일</span><b>🧳 관광 수입</b><span class="up">+${c.tourism}/일</span></div>
    <div class="fb good">💡 지역마다 자연환경과 잘하는 일이 달라요. 그래서 서로 필요한 것을 주고받으며 <b>서로 의존</b>하며 살아가요.</div>
    <div class="mrow"><button class="btn" data-close>닫기</button></div>`);
}

// ---------- 매 프레임 추가 처리 ----------
let cbdSprite = null, clockAcc = 0;
function extraFrame(dt) {
  if (!running) return;
  updateFires(dt * (speed ? 1 : 0.3)); updateLifeTour(dt); updateTransit(dt); updateFirstPerson(dt); updateWeather(dt);
  if (floodT > 0) { floodT -= dt; const k = floodT > 6 ? (9 - floodT) / 3 : floodT > 2 ? 1 : floodT / 2; waterPlane.position.y = WATER_Y + 0.42 * Math.max(0, k); }
  else waterPlane.position.y = WATER_Y;
  clockAcc += dt; if (clockAcc > 0.5) { clockAcc = 0; const h = Math.floor(hourNow()); const el = $('#sClock'); if (el) el.textContent = ` ${String(h).padStart(2, '0')}시${rushFactor() > 1 ? '🚗' : ''}`; }
  if (C && C.cbd >= 0) {
    if (!cbdSprite) { cbdSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: canvasTex(256, 64, (g) => { g.fillStyle = 'rgba(29,39,66,.85)'; g.beginPath(); g.roundRect(4, 4, 248, 56, 18); g.fill(); g.fillStyle = '#fff'; g.font = 'bold 30px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('🏙️ 도심', 128, 34); }, false), depthTest: false })); cbdSprite.scale.set(3, 0.75, 1); cbdSprite.renderOrder = 9; scene.add(cbdSprite); }
    const t = tiles[C.cbd]; const top = modelFor(t) && MODEL[modelFor(t)] ? MODEL[modelFor(t)].top : 2; cbdSprite.position.set(tileX(t.i), tileH(t.i, t.j) + top + 1.2, tileZ(t.j)); cbdSprite.visible = C.com >= 6;
  }
}
