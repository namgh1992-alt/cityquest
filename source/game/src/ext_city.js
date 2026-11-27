// ===================== 역사 보존 · 건물 색 · 레저 입장료 · 도시 백과 · 화면 설정 =====================
// ---------- 건물 색 바꾸기 ----------
const TINTS = [[null, '원래 색'], [0xf3e2c0, '크림'], [0xc9def0, '하늘'], [0xcfe8d8, '민트'], [0xf2d2d2, '분홍'], [0xf2e3a0, '노랑'], [0xb9bcc2, '회색'], [0x8a8f98, '진회색']];
const TINT_MATS = /^(Plaster|White|Stone|Concrete|Roof_|BrickTan)/;
const _white = new THREE.Color(1, 1, 1), _tc = new THREE.Color();
function applyTint(t) {
  if (!t.h) return; const hex = S && S.tints ? S.tints[t.k] : null;
  for (const [B, id] of t.h) { const mn = B.bm.material.name; if (!TINT_MATS.test(mn)) continue; if (hex == null && !B.bm._colorsTexture) continue; B.bm.setColorAt(id, hex == null ? _white : _tc.setHex(hex)); }
}
// ---------- 역사 보존 건물 ----------
const isHist = t => !!(S && S.hist && S.hist[t.k]);
function histHtml(t) {
  if (!(isZone(t.type) && t.lvl > 0) && !(FAC[t.type] && FAC[t.type].cat === 'pub')) return '';
  const on = isHist(t), sw = TINTS.map(([hex, n], i) => `<button data-tint="${i}" title="${n}" style="width:26px;height:26px;border-radius:50%;border:2px solid ${(S.tints && S.tints[t.k] === hex) || (hex == null && !(S.tints && S.tints[t.k] != null)) ? '#3fa7ff' : 'rgba(0,0,0,.15)'};background:${hex == null ? 'linear-gradient(135deg,#fff 45%,#e5484d 50%,#fff 55%)' : '#' + hex.toString(16).padStart(6, '0')}"></button>`).join('');
  return `<div class="card" style="margin-top:8px"><h5>🎨 외벽 색 바꾸기</h5><div style="display:flex;gap:6px;flex-wrap:wrap">${sw}</div></div>
  ${isZone(t.type) ? `<div class="card" style="margin-top:8px"><h5>🏛️ 역사 보존 건물 ${on ? '<span class="pill green">지정됨</span>' : ''}</h5>
    <p style="font-size:13px;margin:0 0 6px">${on ? '이 건물은 옛 모습 그대로 지켜져요. 단계가 오르거나 버려지지 않고, 관광객이 찾아와요.' : '오래된 건물을 문화유산으로 지정하면 옛 모습을 지킬 수 있어요. 대신 더 높은 건물로 다시 지을 수 없어요.'}</p>
    <button class="btn ${on ? 'ghost' : 'coral'}" data-hist="${t.k}">${on ? '보존 지정 풀기' : '🏛️ 보존 건물로 지정하기'}</button></div>` : ''}`;
}
document.addEventListener('click', e => {
  const tb = e.target.closest('[data-tint]'); if (tb && INSPECTED) { const [hex] = TINTS[+tb.dataset.tint]; S.tints = S.tints || {}; if (hex == null) delete S.tints[INSPECTED.k]; else S.tints[INSPECTED.k] = hex; applyTint(INSPECTED); sfx('click'); inspect(INSPECTED); return; }
  const hb = e.target.closest('[data-hist]'); if (hb) { const t = tiles[+hb.dataset.hist]; S.hist = S.hist || {};
    if (isHist(t)) { delete S.hist[t.k]; toast('보존 지정을 풀었어요. 이제 다시 지을 수 있어요.', ''); inspect(t); return; }
    closeModal();
    choiceModal(debateHtml('이 건물을 역사 보존 건물로 지정할까요?', `<b>${ZONES[t.type].name} ${ZONES[t.type].lv[t.lvl]}</b> 건물을 옛 모습 그대로 지키려고 해요.`,
      ['🏛️ 우리 동네의 옛 모습과 이야기를 지킬 수 있어요.', '📸 관광객이 옛 건물을 보러 와요.'], ['🏗️ 더 크고 새 건물로 다시 지을 수 없어요.', '💸 건물 주인은 땅값만큼 돈을 벌 수 없어요.']), [
      { label: '🏛️ 보존 건물로 지정해요 <small>(💰200)</small>', fn: () => { if (S.money < 200) return toast('💸 예산 부족', 'bad'); S.money -= 200; S.hist[t.k] = S.day; toast('🏛️ 역사 보존 건물로 지정했어요!', 'good'); C = computeAll(); } },
      { label: '🗳️ 주민 투표로 정해요', fn: () => voteModal('역사 보존 지정 투표', 52 + (Math.random() - 0.5) * 30, pass => { if (pass) { S.hist[t.k] = S.day; C = computeAll(); } S.civic += 2; }) },
      { label: '다음에 할게요', fn: () => { } }]);
  }
});
let INSPECTED = null;

// ---------- 레저 입장료 ----------
const TICKETS = [{ n: '무료', tour: 1.25, fee: 0, sat: 2 }, { n: '보통', tour: 1, fee: 0.35, sat: 0 }, { n: '비싸게', tour: 0.68, fee: 0.8, sat: -2 }];
function ticketCard() {
  const lv = S.ticket ?? 1, L = S.ledger || {};
  return `<div class="card"><h5>🎟️ 레저 시설 입장료</h5><p style="font-size:12.5px;color:var(--sub);margin:0 0 6px">입장료가 싸면 손님(관광객)이 많이 오고 주민이 좋아해요. 비싸면 손님은 줄지만 한 명에게서 버는 돈이 늘어요. 어느 쪽이 더 이익일까요?</p>
    <div class="seg" style="display:inline-flex">${TICKETS.map((T, i) => `<button data-ticket="${i}" class="${i === lv ? 'on' : ''}">${T.n}</button>`).join('')}</div>
    <div class="kv" style="margin-top:6px"><b>입장료 수입</b><span>하루 ${fmt(Math.round(L.ticket || 0))}</span><b>레저 손님(관광)</b><span>×${TICKETS[lv].tour}</span></div></div>`;
}
document.addEventListener('click', e => { const b = e.target.closest('[data-ticket]'); if (!b) return; S.ticket = +b.dataset.ticket; C = computeAll(); updateUI(); renderSide(); sfx('click'); });

// ---------- 도시 백과 ----------
const ENCY_CONCEPT = [
  ['📚 교과', '자연환경', '산, 들, 강, 바다, 날씨처럼 사람이 만들지 않은 환경이에요. 🗺️ 데이터 지도의 "자연·인문"에서 초록색으로 보여요.'],
  ['📚 교과', '인문환경', '도로, 건물, 다리, 공장처럼 사람이 만든 환경이에요. 도시가 커질수록 인문환경이 늘어나요.'],
  ['📚 교과', '촌락', '자연환경을 이용해 농사·고기잡이·임업을 하며 사는 마을이에요. 농촌, 어촌, 산지촌이 있어요. 🧭탐구 탭에서 비교해 봐요.'],
  ['📚 교과', '도시', '사람이 많이 모여 살고 상점·회사·공장·공공시설이 모여 있는 곳이에요. 교통이 편리하고 일자리가 많아요.'],
  ['📚 교과', '지역 문제', '지역 주민 여럿이 함께 겪는 불편이에요. 교통 체증, 환경 오염, 주차 문제, 시설 부족, 고령화 등이 있어요.'],
  ['📚 교과', '지역 문제 해결 과정', '① 문제 확인 → ② 원인 찾기 → ③ 해결 방안 찾기 → ④ 의견 모아 결정하기 → ⑤ 실천하기. 📮 민원함이 이 순서로 진행돼요.'],
  ['📚 교과', '주민 참여', '주민이 지역 일에 의견을 내고 함께 결정하는 것이에요. 주민 투표, 공청회(설명회), 민원 등이 있어요.'],
  ['📚 교과', '다수결과 소수 의견', '의견이 다를 때 많은 사람의 뜻을 따르는 방법이 다수결이에요. 그래도 소수의 의견을 존중하고 걱정을 줄이는 방법을 함께 찾아야 해요.'],
  ['📚 교과', '대화와 타협', '서로의 입장을 듣고 조금씩 양보해 모두 받아들일 수 있는 방법을 찾는 거예요. 주민 설명회 선택지가 그 예예요.'],
  ['📚 교과', '기피 시설과 선호 시설', '쓰레기장·발전소처럼 꼭 필요하지만 내 동네엔 싫은 시설이 기피 시설, 공원·도서관처럼 가까이 있으면 좋은 시설이 선호 시설이에요.'],
  ['📚 교과', '문화유산 보존', '옛 건물과 장소에는 지역의 역사가 담겨 있어요. 보존하면 이야기와 관광이 남지만, 새로 개발하기는 어려워져요.'],
  ['📚 교과', '고령화와 저출생', '어르신 비율이 높아지는 것이 고령화, 태어나는 아이가 줄어드는 것이 저출생이에요. 복지 시설과 아이 키우기 좋은 정책이 필요해요.'],
  ['💰 경제', '세금', '주민·가게·공장이 내는 돈으로 시는 도로와 공공시설을 운영해요. 세율이 높으면 수입은 늘지만 사람들이 오기 싫어해요.'],
  ['💰 경제', '땅값', '살기 좋고 편리한 곳일수록 땅값이 높아요. 공원·학교·대중교통이 가까우면 오르고, 오염·소음이 심하면 내려요.'],
  ['💰 경제', '공장의 입지 조건', '공장은 물건을 나르기 좋고(교통), 일할 사람이 많고, 전기·물을 쓸 수 있고, 땅값이 너무 비싸지 않은 곳에 자리 잡아요.'],
  ['💰 경제', '입장료와 손님', '값이 싸면 많이 사고, 비싸면 적게 사요. 입장료를 바꾸면 손님 수와 수입이 어떻게 바뀌는지 비교해 봐요.'],
  ['🚌 교통', '대중교통', '버스·지하철·트램·기차처럼 여러 사람이 함께 타는 교통수단이에요. 노선을 이어야 제대로 쓰여요.'],
  ['🚌 교통', '자전거 도로', '자동차와 분리된 자전거 길이 있으면 자전거를 타는 사람이 늘어 교통 체증과 대기 오염이 줄어요.'],
  ['🚌 교통', '회전교차로', '신호등 대신 가운데 섬을 돌아 나가는 교차로예요. 차가 멈추지 않아 흐름이 좋아지고 큰 사고가 줄어요.'],
  ['🌿 환경', '대기 오염', '공장 굴뚝·자동차 배기가스로 공기가 나빠지는 것이에요. 나무를 심고 태양광·풍력 발전, 매연 필터 정책으로 줄여요.'],
  ['🌿 환경', '수질 오염', '공장 폐수·생활 하수로 강물이 더러워지는 것이에요. 하수 처리장과 생태 습지가 강을 깨끗하게 해요.'],
  ['🌿 환경', '계절과 날씨', '계절마다 날씨와 관광객이 달라요. 겨울엔 눈이 쌓이고 스키장 손님이, 여름엔 비와 워터파크 손님이 늘어요.'],
];
function encyEntries() {
  const out = ENCY_CONCEPT.map(([c, n, d]) => ({ c, n, d }));
  Object.entries(ZONES).forEach(([k, Z]) => out.push({ c: '🏙️ 지구', n: `${Z.icon} ${Z.name}`, d: `${Z.desc || ''} 단계: ${Z.lv.slice(1).join(' → ')}` }));
  Object.entries(FAC).forEach(([k, F]) => out.push({ c: { pub: '🏛️ 공공시설', transit: '🚇 교통 시설', land: '🌳 조경', rural: '🌾 촌락 시설', landmark: '🗼 명소', leisure: '🎢 레저' }[F.cat] || '🏗️ 시설', n: `${F.icon} ${F.name}`, d: `${F.desc} · 짓는 비용 💰${fmt(F.cost)} · 하루 운영비 ${F.upkeep}${F.size > 1 ? ` · ${F.size}×${F.size}칸` : ''}` }));
  Object.entries(POLICIES).forEach(([k, P]) => out.push({ c: '📜 정책', n: `${P.icon || '📜'} ${P.name}`, d: `${P.desc || ''}${P.cost ? ` · 하루 비용 ${P.cost}` : ''}` }));
  Object.entries(DECO).forEach(([k, D]) => out.push({ c: '💡 거리 꾸미기', n: `${D.icon} ${D.name}`, d: `${D.desc} · 💰${D.cost}` }));
  return out;
}
function openEncyclopedia(q = '', cat = '') {
  const all = encyEntries(), cats = [...new Set(all.map(e => e.c))];
  const list = all.filter(e => (!cat || e.c === cat) && (!q || (e.n + e.d).includes(q)));
  openModal(`<h2>📖 도시 백과</h2><input id="encyQ" placeholder="🔍 찾고 싶은 낱말 (예: 땅값, 고령화, 버스)" value="${q.replace(/"/g, '')}" style="width:100%;font:inherit;font-size:15px;padding:10px 12px;border:2px solid var(--line);border-radius:12px;margin:2px 0 8px">
    <div style="display:flex;flex-wrap:wrap;gap:5px;margin-bottom:8px"><button class="pill" data-ecat="" style="cursor:pointer;${!cat ? 'background:var(--ink);color:#fff' : ''}">전체</button>${cats.map(c => `<button class="pill" data-ecat="${c}" style="cursor:pointer;${c === cat ? 'background:var(--ink);color:#fff' : ''}">${c}</button>`).join('')}</div>
    <div style="max-height:52vh;overflow:auto">${list.map(e => `<div class="card"><h5 style="margin:0 0 3px">${e.n} <span class="pill">${e.c}</span></h5><p style="margin:0;font-size:13.5px;line-height:1.6">${e.d}</p></div>`).join('') || '<p class="empty">찾는 낱말이 없어요.</p>'}</div>
    <div class="mrow"><button class="btn ghost" data-close>닫기</button></div>`);
  setTimeout(() => { const i = $('#encyQ'); if (i) { i.focus(); i.setSelectionRange(i.value.length, i.value.length); i.oninput = () => { clearTimeout(i._t); i._t = setTimeout(() => openEncyclopedia(i.value.trim(), cat), 250); }; }
    document.querySelectorAll('[data-ecat]').forEach(b => b.onclick = () => openEncyclopedia($('#encyQ').value.trim(), b.dataset.ecat)); }, 0);
}

// ---------- 화면 설정 (투명도 · 도구 크기) ----------
const UIS = (() => { try { return JSON.parse(localStorage.getItem('mayor_ui') || '{}'); } catch (e) { return {}; } })();
function applyUISettings() {
  const r = document.documentElement.style; r.setProperty('--uiA', String(UIS.alpha ?? 0.86)); r.setProperty('--tScale', String(UIS.tool ?? 1));
  try { localStorage.setItem('mayor_ui', JSON.stringify(UIS)); } catch (e) { }
  if (window.__toolbarUpd) setTimeout(window.__toolbarUpd, 50);
}
function openSettings() {
  openModal(`<h2>⚙️ 화면 설정</h2>
    <div class="card"><h5>🪟 패널 투명도</h5><input type="range" id="setA" min="0.45" max="0.98" step="0.01" value="${UIS.alpha ?? 0.86}" style="width:100%"><p style="font-size:12.5px;color:var(--sub);margin:4px 0 0">왼쪽으로 옮길수록 패널이 투명해져 도시가 더 잘 보여요.</p></div>
    <div class="card"><h5>🧰 아래 도구 막대 크기</h5><input type="range" id="setT" min="0.8" max="1.3" step="0.05" value="${UIS.tool ?? 1}" style="width:100%"></div>
    <div class="card"><h5>🎨 그래픽 품질</h5><div class="seg" style="display:inline-flex">${[['high', '실사'], ['mid', '보통'], ['low', '가볍게']].map(([k, n]) => `<button data-gfx="${k}" class="${GFX.level === k ? 'on' : ''}">${n}</button>`).join('')}</div></div>
    <div class="mrow"><button class="btn coral" data-close>확인</button></div>`);
  setTimeout(() => { $('#setA').oninput = e => { UIS.alpha = +e.target.value; applyUISettings(); }; $('#setT').oninput = e => { UIS.tool = +e.target.value; applyUISettings(); };
    document.querySelectorAll('[data-gfx]').forEach(b => b.onclick = () => { applyGfx(b.dataset.gfx); document.querySelectorAll('[data-gfx]').forEach(x => x.classList.toggle('on', x === b)); }); }, 0);
}
