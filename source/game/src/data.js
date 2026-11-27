// ===================== 게임 데이터 =====================
const N = 40;            // 격자 크기 (가운데 24×24에서 시작해 주변 지역을 넓혀요)
const HWY_ROW = 20;      // 서쪽에서 들어오는 고속도로 줄
const HWY = { name: '고속도로', icon: '🛣️', cost: 40, desc: '4차선 고속도로예요. 차가 빠르게 다니고 다른 도시와 이어져요. 집·가게는 고속도로에 바로 붙지 못하지만, 공업지구는 고속도로 3칸 안에 있으면 물류 가점을 받아요!' };
// 지역(구역) — 처음엔 가운데(core)만 우리 시 땅
const DISTRICTS = {
  core: { name: '시내', i: [8, 32], j: [8, 32] },
  w:  { name: '서쪽 고속도로 들판', icon: '🌾', i: [0, 8], j: [8, 32], cost: 2500, pop: 120, adj: ['core'], desc: '고속도로가 지나가는 평평한 들판. 물류 공업 단지에 알맞아요.' },
  e:  { name: '동쪽 강 건너 마을', icon: '🏞️', bonus: 'fishery', i: [32, 40], j: [8, 32], cost: 2500, pop: 120, adj: ['core'], desc: '강 건너편 조용한 땅. 어촌 나루의 어획량이 1.5배예요.' },
  n:  { name: '북쪽 언덕', icon: '⛰️', bonus: 'hill', i: [8, 32], j: [0, 8], cost: 3500, pop: 250, adj: ['core'], desc: '언덕이 많아 전망이 좋아요. 풍력·과수원·휴양림이 1.5배 효과예요.' },
  s:  { name: '남쪽 넓은 들', icon: '🌻', bonus: 'farm', i: [8, 32], j: [32, 40], cost: 3500, pop: 250, adj: ['core'], desc: '넓은 들판이에요. 논·밭을 지으면 생산량이 1.5배예요(들의 환경 이용).' },
  nw: { name: '북서쪽 숲', icon: '🌲', i: [0, 8], j: [0, 8], cost: 5000, pop: 500, adj: ['n', 'w'], desc: '울창한 숲이 있어요.' },
  ne: { name: '북동쪽 산자락', icon: '🗻', i: [32, 40], j: [0, 8], cost: 5000, pop: 500, adj: ['n', 'e'], desc: '산자락의 높은 땅이에요.' },
  sw: { name: '남서쪽 벌판', icon: '🚜', i: [0, 8], j: [32, 40], cost: 5000, pop: 500, adj: ['s', 'w'], desc: '넓은 벌판이에요.' },
  se: { name: '남동쪽 강가', icon: '🛶', i: [32, 40], j: [32, 40], cost: 5000, pop: 500, adj: ['s', 'e'], desc: '강이 흐르는 땅이에요.' },
};
function districtOf(i, j) { for (const [k, D] of Object.entries(DISTRICTS)) if (i >= D.i[0] && i < D.i[1] && j >= D.j[0] && j < D.j[1]) return k; return 'core'; }
const T = 2;             // 타일 한 칸 크기(월드 단위)
const DAY_SEC = 16;      // 1배속에서 하루 길이(초) — 천천히 진행

// 구역(지구)
const ZONES = {
  res: { name: '주거지구', icon: '🏠', color: 0x6cc57c, cost: 40, desc: '사람들이 사는 집과 아파트가 지어져요.', lv: ['빈 땅', '단독 주택·한옥', '2층 주택', '빌라', '아파트', '초고층 아파트'] },
  com: { name: '상업지구', icon: '🏬', color: 0x4f9fe8, cost: 60, desc: '가게, 시장, 회사가 들어와 일자리가 생겨요.', lv: ['빈 땅', '동네 가게', '근린 상가', '오피스 빌딩', '고층 오피스', '랜드마크 타워'] },
  ind: { name: '공업지구', icon: '🏭', color: 0xf0b941, cost: 80, desc: '공장이 들어와 일자리가 많아지지만 오염이 생길 수 있어요.', lv: ['빈 땅', '창고', '소규모 공장', '공장', '대형 공장', '첨단 산업 시설'] },
};
const MAXLV = 5;

// 조경(land) · 공공시설(pub) · 대중교통(transit)
// r: 영향 범위(칸), lv: 땅값, pol: 오염 감소, cov: 서비스 종류, glob: 도시 전체 효과
const FAC = {
  tree:     { name: '숲', icon: '🌳', cat: 'land', cost: 10, upkeep: 0, r: 3, lv: 4, pol: 3, slope: true, desc: '공기를 맑게 하고 땅값을 올려요. 비탈에도 심을 수 있어요.' },
  tree2:    { name: '벚나무 숲', icon: '🌸', cat: 'land', cost: 14, upkeep: 0, r: 3, lv: 6, pol: 3, slope: true, desc: '봄에 꽃이 피는 예쁜 벚나무 숲이에요.' },
  tree3:    { name: '소나무 숲', icon: '🌲', cat: 'land', cost: 12, upkeep: 0, r: 3, lv: 4, pol: 4, slope: true, desc: '사계절 푸른 소나무 숲이에요.' },
  flower:   { name: '꽃밭', icon: '🌷', cat: 'land', cost: 15, upkeep: 0, r: 2, lv: 7, pol: 1, desc: '동네를 알록달록 꾸며 땅값을 올려요.' },
  park:     { name: '공원', icon: '🏞️', cat: 'land', cost: 200, upkeep: 2, r: 6, lv: 14, pol: 6, cov: ['park'], desc: '주민들이 쉬고 운동하는 곳이에요.' },
  plaza:    { name: '분수 광장', icon: '⛲', cat: 'land', cost: 380, upkeep: 3, r: 7, lv: 18, pol: 2, cov: ['park'], desc: '주민 모임과 축제를 할 수 있는 광장이에요.' },
  pond:     { name: '연못', icon: '🪷', cat: 'land', cost: 260, upkeep: 2, r: 5, lv: 14, pol: 3, cov: ['park'], desc: '징검다리가 있는 연못 공원이에요.' },
  pavilion: { name: '정자', icon: '⛩️', cat: 'land', cost: 300, upkeep: 2, r: 6, lv: 12, pol: 2, cov: ['park', 'senior'], desc: '우리 전통 건축 정자예요. 어르신들의 쉼터가 돼요.' },
  walk:     { name: '산책로', icon: '🚶', cat: 'land', cost: 120, upkeep: 1, r: 5, lv: 10, pol: 2, cov: ['park'], desc: '나무 사이로 걷는 산책길이에요.' },
  garden:   { name: '공동체 텃밭', icon: '🥬', cat: 'land', cost: 90, upkeep: 1, r: 4, lv: 6, pol: 2, desc: '주민들이 함께 채소를 길러요.' },
  statue:   { name: '조형물 광장', icon: '🗿', cat: 'land', cost: 350, upkeep: 2, r: 6, lv: 14, desc: '도시를 상징하는 멋진 조형물이에요.' },
  splash:   { name: '바닥분수', icon: '💦', cat: 'land', cost: 280, upkeep: 2, r: 6, lv: 10, cov: ['play'], desc: '여름에 어린이들이 물놀이를 해요.' },
  wetland:  { name: '생태 습지', icon: '🐸', cat: 'land', cost: 300, upkeep: 2, r: 6, lv: 10, pol: 8, desc: '물과 풀이 오염 물질을 걸러 줘요. 생물이 살아요.' },
  tower:    { name: '전망대', icon: '🗼', cat: 'land', cost: 700, upkeep: 4, r: 8, lv: 14, desc: '도시 전체를 내려다볼 수 있어요. 관광객이 찾아와요.' },

  cityhall: { name: '시청', icon: '🏛️', cat: 'pub', cost: 2000, upkeep: 10, r: 14, lv: 8, cov: ['admin'], unique: true, desc: '시장님이 일하는 곳. 주민 참여 점수가 올라가요. (한 곳만)' },
  community:{ name: '행정복지센터', icon: '🏢', cat: 'pub', cost: 600, upkeep: 4, r: 10, lv: 4, cov: ['admin'], desc: '주민등록, 복지 상담 같은 일을 도와줘요.' },
  post:     { name: '우체국', icon: '📮', cat: 'pub', cost: 400, upkeep: 3, r: 10, lv: 3, cov: ['admin'], desc: '편지와 택배를 보내요.' },
  daycare:  { name: '어린이집', icon: '🧸', cat: 'pub', cost: 350, upkeep: 3, r: 8, lv: 5, cov: ['play'], desc: '어린 아이들을 돌봐요.' },
  school:   { name: '초등학교', icon: '🏫', cat: 'pub', cost: 900, upkeep: 8, r: 10, lv: 6, cov: ['school'], desc: '어린이들이 배우는 곳. 아파트가 들어오려면 필요해요.' },
  middle:   { name: '중학교', icon: '🎒', cat: 'pub', cost: 1100, upkeep: 9, r: 11, lv: 6, cov: ['school'], desc: '체육관이 있는 중학교예요.' },
  univ:     { name: '대학교', icon: '🎓', cat: 'pub', cost: 2500, upkeep: 15, r: 15, lv: 10, cov: ['school', 'library'], size: 2, desc: '연구하는 곳. 첨단 산업 시설이 들어오려면 필요해요.' },
  library:  { name: '도서관', icon: '📚', cat: 'pub', cost: 650, upkeep: 5, r: 10, lv: 6, cov: ['library'], desc: '책을 읽고 공부하는 문화 시설이에요.' },
  museum:   { name: '박물관', icon: '🏺', cat: 'pub', cost: 1500, upkeep: 8, r: 13, lv: 10, cov: ['library'], desc: '우리 지역의 역사와 문화를 배워요. 관광객이 와요.' },
  arts:     { name: '문화예술회관', icon: '🎭', cat: 'pub', cost: 1800, upkeep: 9, r: 13, lv: 10, cov: ['library'], desc: '공연과 전시를 즐겨요.' },
  hospital: { name: '종합병원', icon: '🏥', cat: 'pub', cost: 1200, upkeep: 10, r: 13, lv: 4, cov: ['hospital'], size: 2, desc: '아픈 주민을 치료해요. 응급실과 헬기장이 있어요.' },
  clinic:   { name: '보건소', icon: '💉', cat: 'pub', cost: 450, upkeep: 4, r: 8, lv: 3, cov: ['hospital'], desc: '예방 접종과 건강 검진을 해요.' },
  safety:   { name: '통합 안전센터', icon: '🚨', cat: 'pub', cost: 1500, upkeep: 9, r: 8, lv: 2, cov: ['police', 'fire', 'hospital'], desc: '소방·경찰·구급이 한 건물에 모여 함께 출동해요. 작은 마을에 알맞아요. (효과 범위는 각각의 전문 시설보다 좁아요)' },
  police:   { name: '경찰서', icon: '🚓', cat: 'pub', cost: 800, upkeep: 7, r: 10, lv: 3, cov: ['police'], desc: '주민의 안전을 지켜요.' },
  fire:     { name: '소방서', icon: '🚒', cat: 'pub', cost: 800, upkeep: 7, r: 10, lv: 2, cov: ['fire'], desc: '불이 나면 빠르게 출동해요.' },
  senior:   { name: '노인 복지관', icon: '👵', cat: 'pub', cost: 700, upkeep: 5, r: 11, lv: 4, cov: ['senior'], desc: '어르신들이 모여 배우고 쉬는 곳이에요.' },
  play:     { name: '어린이 놀이터', icon: '🛝', cat: 'pub', cost: 220, upkeep: 2, r: 6, lv: 6, cov: ['play'], desc: '어린이들이 안전하게 노는 곳이에요.' },
  gym:      { name: '체육관', icon: '🏀', cat: 'pub', cost: 600, upkeep: 5, r: 10, lv: 5, cov: ['gym'], desc: '주민들이 함께 운동해요.' },
  pool:     { name: '수영장', icon: '🏊', cat: 'pub', cost: 900, upkeep: 6, r: 10, lv: 5, cov: ['gym', 'play'], desc: '여름엔 야외 수영장, 겨울엔 실내 수영장!' },
  stadium:  { name: '축구 경기장', icon: '🏟️', cat: 'pub', cost: 3000, upkeep: 14, r: 16, lv: 8, cov: ['gym'], size: 2, debate: { pro: ['⚽ 큰 경기를 보러 관광객이 와요.', '🏃 주민들이 운동할 곳이 생겨요.'], con: ['🚗 경기 날마다 길이 꽉 막혀요.', '🔊 응원 소리가 시끄러워요.', '💸 짓는 데 돈이 너무 많이 들어요.'] }, desc: '큰 경기가 열리면 관광객이 많이 와요.' },
  market:   { name: '전통시장', icon: '🏮', cat: 'pub', cost: 900, upkeep: 5, r: 9, lv: 8, glob: 'market', desc: '아케이드 지붕이 있는 전통시장. 상업 수요가 늘어요.' },
  recycle:  { name: '재활용 센터', icon: '♻️', cat: 'pub', cost: 600, upkeep: 5, r: 2, lv: -6, glob: 'recycle', debate: { pro: ['🗑️ 쓰레기가 쌓여 동네가 더러워지고 있어요.', '♻️ 자원을 다시 쓰면 환경을 지킬 수 있어요.'], con: ['👃 냄새가 날까 봐 걱정돼요.', '🚛 쓰레기 트럭이 동네를 지나다녀 위험해요.', '😟 왜 하필 우리 동네예요?'] }, desc: '쓰레기를 분리하고 다시 써요. 주민 300명마다 1곳이 필요해요.' },
  sewage:   { name: '하수 처리장', icon: '💧', cat: 'pub', cost: 900, upkeep: 6, r: 2, lv: -4, glob: 'sewage', size: 2, debate: { pro: ['🐟 더러운 물이 강으로 그냥 흘러가요. 강을 살려야 해요.', '💧 깨끗한 물은 모두의 권리예요.'], con: ['👃 냄새가 날까 봐 걱정돼요.', '🏠 우리 동네 이미지가 나빠질까 걱정돼요.'] }, desc: '더러운 물을 깨끗하게 해서 하천 오염을 막아요.' },
  waterworks:{ name: '정수장', icon: '🚰', cat: 'pub', cost: 800, upkeep: 5, r: 2, lv: 0, glob: 'water', desc: '깨끗한 수돗물을 만들어요. 복지가 좋아져요.' },
  solar:    { name: '태양광 발전소', icon: '☀️', cat: 'pub', cost: 700, upkeep: 3, r: 1, lv: 0, glob: 'solar', desc: '깨끗한 에너지로 도시 전체 오염을 줄여요.' },
  wind:     { name: '풍력 발전기', icon: '🌬️', cat: 'pub', cost: 900, upkeep: 3, r: 1, lv: 0, glob: 'solar', slope: true, desc: '바람으로 전기를 만들어요. 언덕 위에 세우면 좋아요.' },

  power:    { name: 'LNG 발전소', icon: '⚡', cat: 'pub', cost: 1500, upkeep: 8, r: 3, lv: -8, glob: 'power', size: 2, debate: { pro: ['⚡ 전기가 부족하면 공장도 집도 멈춰요.', '💼 발전소에서 일자리가 생겨요.', '💰 지역에 지원금이 나와요.'], con: ['🌫️ 굴뚝 연기로 공기가 나빠질까 걱정돼요.', '🔊 밤에도 소음이 들려요.', '🏠 우리 집값이 떨어질 거예요.'] }, desc: '전기를 많이 만들지만 대기 오염과 소음이 생겨요. (전기 +600)' },
  pump:     { name: '취수장', icon: '🚿', cat: 'pub', cost: 600, upkeep: 4, r: 2, lv: 0, glob: 'water', needWater: true, desc: '강물을 끌어와 수돗물을 만들어요. 물가에 지어야 해요. (수돗물 +300)' },
  levee:    { name: '제방', icon: '🧱', cat: 'pub', cost: 250, upkeep: 1, r: 3, lv: 0, needWater: true, desc: '강가에 쌓아 홍수를 막아요. 주변 3칸이 안전해져요.' },
  farm_rice:  { name: '논', icon: '🌾', cat: 'rural', cost: 120, upkeep: 0, r: 2, lv: 2, pol: 1, jobs: 6, food: 24, desc: '쌀을 생산해요. 넓은 들판(남쪽 들)에서 더 잘 자라요.' },
  farm_field: { name: '밭·비닐하우스', icon: '🥬', cat: 'rural', cost: 140, upkeep: 0, r: 2, lv: 2, jobs: 7, food: 20, desc: '채소를 길러요. 비닐하우스로 겨울에도 길러요.' },
  orchard:    { name: '과수원', icon: '🍎', cat: 'rural', cost: 160, upkeep: 0, r: 3, lv: 4, pol: 2, jobs: 6, food: 16, slope: true, desc: '사과·귤 같은 과일을 길러요. 언덕(비탈)에도 만들 수 있어요.' },
  ranch:      { name: '목장', icon: '🐄', cat: 'rural', cost: 180, upkeep: 0, r: 2, lv: 0, jobs: 5, food: 18, desc: '소를 길러 우유와 고기를 생산해요. 냄새 때문에 집과 떨어뜨리면 좋아요.' },
  fishery:    { name: '어촌 나루', icon: '🎣', cat: 'rural', cost: 200, upkeep: 0, r: 3, lv: 4, jobs: 6, food: 20, needWater: true, desc: '물고기를 잡아요. 물가에 지어야 해요. 물이 깨끗해야 많이 잡혀요.' },
  forestrest: { name: '자연휴양림', icon: '🏕️', cat: 'rural', cost: 300, upkeep: 2, r: 5, lv: 10, pol: 5, jobs: 3, slope: true, tour: 15, desc: '숲을 보존하며 쉬는 곳이에요. 관광객이 와요. 비탈에도 지을 수 있어요.' },
  lm_tower: { name: '전망 타워', icon: '🗼', cat: 'landmark', cost: 4000, upkeep: 10, r: 10, lv: 16, unique: true, tour: 60, theme: 'culture', desc: '도시의 상징이 되는 높은 타워. 관광객이 많이 와요.' },
  lm_hanok: { name: '한옥 마을', icon: '🏯', cat: 'landmark', cost: 2500, upkeep: 6, r: 8, lv: 14, unique: true, tour: 45, theme: 'history', size: 2, desc: '전통 한옥을 보존한 마을. 우리 지역의 역사를 알려요.' },
  lm_gate:  { name: '옛 성문', icon: '⛩', cat: 'landmark', cost: 3000, upkeep: 6, r: 9, lv: 14, unique: true, tour: 50, theme: 'history', desc: '옛 성곽의 문을 복원한 문화유산이에요.' },
  // ---- 지역 명소 (더 다양하게)
  lm_pagoda:    { name: '천년 석탑', icon: '🛕', cat: 'landmark', cost: 3000, upkeep: 5, r: 8, lv: 12, unique: true, tour: 45, theme: 'history', desc: '천 년 전 신라·고려 시대에 세운 돌탑이에요. 옛사람들의 솜씨를 보여 줘요.' },
  lm_fortress:  { name: '옛 산성', icon: '🏰', cat: 'landmark', cost: 3500, upkeep: 6, r: 9, lv: 12, unique: true, tour: 55, theme: 'history', size: 2, desc: '적을 막으려고 쌓은 돌 성벽과 문루예요. (2×2칸)' },
  lm_lighthouse:{ name: '빨간 등대', icon: '⚓', cat: 'landmark', cost: 2200, upkeep: 4, r: 8, lv: 12, unique: true, tour: 40, theme: 'nature', needWater: true, desc: '배가 안전하게 다니도록 불을 밝혀요. 물가에 지어요.' },
  lm_wheel:     { name: '대관람차', icon: '🎡', cat: 'landmark', cost: 4500, upkeep: 9, r: 10, lv: 14, unique: true, tour: 60, theme: 'culture', size: 2, desc: '도시와 자연을 한눈에 내려다보는 커다란 관람차예요. (2×2칸)' },
  lm_observ:    { name: '산 정상 전망대', icon: '🔭', cat: 'landmark', cost: 2800, upkeep: 4, r: 9, lv: 12, unique: true, tour: 45, theme: 'nature', slope: true, needHigh: 2.5, desc: '높은 산 위에서 산줄기와 들판을 내려다봐요. 높이 2.5 이상인 곳에 지어요.' },
  lm_fountain:  { name: '음악 분수 광장', icon: '⛲', cat: 'landmark', cost: 3200, upkeep: 6, r: 10, lv: 16, unique: true, tour: 40, theme: 'culture', size: 2, cov: ['park'], desc: '밤마다 음악에 맞춰 물줄기가 춤춰요. (2×2칸)' },
  lm_windmill:  { name: '풍차 꽃언덕', icon: '🌷', cat: 'landmark', cost: 1800, upkeep: 3, r: 8, lv: 12, unique: true, tour: 30, theme: 'nature', slope: true, desc: '꽃밭과 풍차가 있는 언덕이에요. 사진 찍으러 많이 와요.' },
  lm_cave:      { name: '석회 동굴', icon: '🦇', cat: 'landmark', cost: 2500, upkeep: 4, r: 8, lv: 10, unique: true, tour: 45, theme: 'nature', slope: true, needHigh: 1, desc: '빗물이 오랜 세월 바위를 녹여 만든 동굴이에요. 자연이 만든 명소예요.' },
  // ---- 레저 시설
  le_horse: { name: '승마장', icon: '🐎', cat: 'leisure', cost: 1800, upkeep: 5, r: 8, lv: 10, size: 2, tour: 22, jobs: 8, cov: ['gym'], season: { spring: 1.3, summer: 1, autumn: 1.3, winter: 0.6 }, desc: '말을 타고 달려요. 넓은 들판이 필요해요. (2×2칸)' },
  le_golf:  { name: '골프장', icon: '⛳', cat: 'leisure', cost: 4500, upkeep: 9, r: 8, lv: 14, size: 3, tour: 40, jobs: 14, golf: true, season: { spring: 1.2, summer: 1, autumn: 1.3, winter: 0.4 }, desc: '넓은 잔디밭에서 골프를 쳐요. 관광 수입이 많지만 농약·물을 많이 써요. (3×3칸)',
    debate: { pro: ['💰 관광객이 와서 돈을 쓰고 가요.', '💼 캐디·관리 일자리가 생겨요.', '🏨 호텔·식당 손님이 늘어요.'], con: ['🌲 숲을 베어 내고 잔디를 깔아요.', '🧪 잔디 농약이 땅과 강물로 스며들어요.', '💧 물을 너무 많이 써요.'] } },
  le_ski:   { name: '스키장', icon: '⛷️', cat: 'leisure', cost: 5000, upkeep: 10, r: 9, lv: 8, size: 3, slope: true, needHigh: 2, tour: 60, jobs: 18, ski: true, season: { spring: 0.4, summer: 0.15, autumn: 0.4, winter: 2.4 }, desc: '산비탈에 만드는 겨울 레저 시설. 겨울에 관광객이 몰려요. 높은 산비탈(높이 2 이상)에 지어요. (3×3칸)',
    debate: { pro: ['❄️ 겨울에도 관광객이 와요.', '💼 겨울철 일자리가 생겨요.', '🏔️ 산이 많은 우리 지역의 특색을 살려요.'], con: ['🌲 산의 나무를 많이 베어야 해요.', '🦌 산짐승이 살 곳이 사라져요.', '🌧️ 비가 많이 오면 산사태가 날 수 있어요.'] } },
  le_camp:  { name: '캠핑장', icon: '🏕️', cat: 'leisure', cost: 900, upkeep: 2, r: 6, lv: 6, size: 2, slope: true, pol: 1, tour: 18, jobs: 3, season: { spring: 1.4, summer: 1.3, autumn: 1.4, winter: 0.4 }, desc: '숲속에서 텐트를 치고 자연을 즐겨요. 비탈에도 지을 수 있어요. (2×2칸)' },
  le_water: { name: '워터파크', icon: '🌊', cat: 'leisure', cost: 3500, upkeep: 9, r: 9, lv: 8, size: 2, tour: 45, jobs: 12, cov: ['play'], water: 60, season: { spring: 0.7, summer: 2.2, autumn: 0.6, winter: 0.3 }, desc: '미끄럼틀과 파도 풀이 있어요. 여름에 손님이 몰려요. 수돗물을 많이 써요. (2×2칸)' },
  le_theme: { name: '놀이공원', icon: '🎢', cat: 'leisure', cost: 6000, upkeep: 14, r: 12, lv: 10, size: 3, tour: 75, jobs: 30, cov: ['play'], noise: 8, desc: '관람차·롤러코스터·회전목마가 있어요. 관광객이 많이 오지만 시끄럽고 길이 막혀요. (3×3칸)',
    debate: { pro: ['🎢 아이들이 놀 곳이 생겨요.', '💰 관광객이 많이 와요.', '💼 일자리가 30개나 생겨요.'], con: ['🔊 밤늦게까지 시끄러워요.', '🚗 주말마다 길이 꽉 막혀요.', '🌳 넓은 땅이 사라져요.'] } },
  le_marina:{ name: '요트 마리나', icon: '⛵', cat: 'leisure', cost: 2200, upkeep: 5, r: 7, lv: 12, size: 2, needWater: true, tour: 28, jobs: 5, season: { spring: 1, summer: 1.6, autumn: 1, winter: 0.4 }, desc: '요트와 카약을 타요. 2×2칸 중 부두 쪽 2칸은 물 위, 2칸은 땅에 지어요. 물이 깨끗해야 손님이 와요.' },
  le_market: { name: '컨테이너 푸드 마켓', icon: '🍔', cat: 'leisure', cost: 1800, upkeep: 4, r: 7, lv: 6, size: 2, tour: 22, jobs: 14, season: { spring: 1.1, summer: 1.3, autumn: 1.2, winter: 0.7 }, desc: '알록달록한 컨테이너 가게와 푸드코트, 루프탑 테라스, 야외 공연 무대가 있어요. 일자리가 많이 생겨요. (2×2칸)' },
  le_para:  { name: '패러글라이딩장', icon: '🪂', cat: 'leisure', cost: 800, upkeep: 2, r: 5, lv: 6, slope: true, needHigh: 1.5, tour: 16, jobs: 2, season: { spring: 1.3, summer: 1.1, autumn: 1.3, winter: 0.3 }, desc: '언덕 위에서 하늘을 날아요. 높이 1.5 이상 언덕에 지어요.' },
  foodmarket: { name: '컨테이너 푸드마켓', icon: '🍢', cat: 'leisure', cost: 1200, upkeep: 3, r: 7, lv: 6, tour: 20, jobs: 8, season: { spring: 1.2, summer: 1.3, autumn: 1.2, winter: 0.6 }, desc: '컨테이너 가게와 푸드트럭이 모인 먹거리 시장이에요. 청년 창업 일자리가 생기고 관광객이 와요.' },
  bus:      { name: '버스 정류장', icon: '🚏', cat: 'transit', cost: 150, upkeep: 2, r: 6, lv: 3, cov: ['bus'], desc: '버스로 자동차를 줄여 교통 혼잡을 해결해요.' },
  busterm:  { name: '버스 터미널', icon: '🚌', cat: 'transit', cost: 900, upkeep: 6, r: 10, lv: 4, cov: ['bus'], size: 2, desc: '여러 노선의 버스가 출발해요.' },
  subway:   { name: '지하철역', icon: '🚇', cat: 'transit', cost: 1500, upkeep: 8, r: 9, lv: 8, cov: ['bus'], desc: '땅속으로 다니는 지하철로 교통 혼잡이 크게 줄어요.' },
  station:  { name: '기차역', icon: '🚉', cat: 'transit', cost: 1800, upkeep: 8, r: 12, lv: 6, cov: ['bus'], needRail: true, desc: '철도 옆에 지으면 기차가 다녀요. 관광객과 일자리가 늘어요.' },
  bike:     { name: '공영 자전거', icon: '🚲', cat: 'transit', cost: 120, upkeep: 1, r: 5, lv: 3, cov: ['bus'], desc: '자전거를 빌려 타요. 환경에도 좋아요.' },
  bikepark: { name: '자전거 보관소', icon: '🚏', cat: 'transit', cost: 300, upkeep: 1, r: 5, lv: 2, desc: '지붕 있는 자전거 거치대예요. 자전거 도로와 함께 있으면 자전거 이용이 크게 늘어요.' },
  port_ferry: { name: '여객선 터미널', icon: '⛴️', cat: 'transit', cost: 3200, upkeep: 8, r: 9, lv: 8, size: 2, needWater: true, tour: 35, jobs: 10, desc: '배를 타고 다른 지역과 섬을 오가요. 관광객이 늘어요. 물가에 지어요. (2×2칸)' },
  port_cargo: { name: '화물 항구', icon: '🚢', cat: 'transit', cost: 5000, upkeep: 12, r: 8, lv: -6, size: 2, needWater: true, smoke: 4, noise: 6, jobs: 30, cargo: true, desc: '배로 물건을 실어 나르는 항구예요. 공장 물건을 팔기 쉬워져 공업 수입↑, 대신 시끄럽고 공기가 나빠져요. 물가에 지어요. (2×2칸)',
    debate: { pro: ['🚢 공장 물건을 다른 나라에 팔 수 있어요.', '💼 항구 일자리가 많이 생겨요.'], con: ['🔊 밤낮으로 크레인 소리가 나요.', '🌊 바다와 강이 더러워질까 걱정돼요.', '🚛 화물 트럭이 많이 다녀요.'] } },
  parklot:  { name: '공영 주차장', icon: '🅿️', cat: 'transit', cost: 900, upkeep: 4, r: 7, lv: 2, size: 2, cov: ['parking'], desc: '나무 그늘이 있는 넓은 평면 주차장이에요. 상가 주변 주차 문제를 해결해요. (2×2칸)' },
  parking:  { name: '주차 타워', icon: '🅿️', cat: 'transit', cost: 400, upkeep: 3, r: 5, lv: 0, cov: ['parking'], desc: '상가 주변 주차 문제를 해결해요.' },
};
// 도로 꾸미기 (도로 칸 양쪽에 설치)
const DECO = {
  tree: { name: '가로수', icon: '🌳', cost: 15, desc: '도로 양쪽에 가로수를 심어요. 땅값↑ 오염↓', lv: 3, pol: 1, r: 2 },
  lamp: { name: '가로등', icon: '💡', cost: 20, desc: '도로 양쪽에 가로등을 세워 밤길을 밝혀요. 안전↑', cov: 'cctv', r: 3 },
  cctv: { name: 'CCTV', icon: '📹', cost: 40, desc: '도로에 CCTV를 달아 범죄를 막아요. 안전↑↑', cov: 'cctv', r: 5 },
  bike: { name: '자전거 도로', icon: '🚲', cost: 25, desc: '곧은 도로 양쪽에 초록색 자전거 차로를 그려요. 자전거 타는 사람↑ 자동차↓ (자전거 보관소와 함께 두면 더 좋아요)', r: 0 },
  round: { name: '회전교차로', icon: '🔄', cost: 120, desc: '네거리를 신호등 없는 회전교차로로 바꿔요. 차가 멈추지 않고 돌아 나가 교통 흐름↑ 사고↓ (네거리에만)', r: 0 },
};
const TERRA = {
  up:   { name: '땅 올리기', icon: '⛰️', cost: 15, desc: '끌어서 고른 곳을 높여요. 주변이 자연스러운 비탈이 돼요.' },
  down: { name: '땅 내리기', icon: '🕳️', cost: 15, desc: '끌어서 고른 곳을 낮춰요.' },
  flat: { name: '평평하게', icon: '📏', cost: 10, desc: '처음 누른 칸의 높이로 평평하게 다듬어요. 건물은 평평한 땅에만 지을 수 있어요.' },
  water:{ name: '물길·연못 파기', icon: '🌊', cost: 30, desc: '평지(높이 0)에 물길이나 호수를 만들어요.' },
  fill: { name: '물 메우기', icon: '🧱', cost: 30, desc: '물을 메워 땅으로 만들어요.' },
};

const TOOLS = [
  { id: 'inspect', name: '살펴보기', icon: '🔍', kind: 'inspect' },
  { id: 'road', name: '도로', icon: '🛣️', kind: 'road', cost: 10 },
  { id: 'rail', name: '철도', icon: '🛤️', kind: 'rail', cost: 25 },
  { id: 'res', name: '주거', icon: '🏠', kind: 'zone', zone: 'res' },
  { id: 'com', name: '상업', icon: '🏬', kind: 'zone', zone: 'com' },
  { id: 'ind', name: '공업', icon: '🏭', kind: 'zone', zone: 'ind' },
  { id: 'land', name: '조경', icon: '🌳', kind: 'group', group: 'land' },
  { id: 'deco', name: '거리', icon: '💡', kind: 'group', group: 'deco' },
  { id: 'pub', name: '공공', icon: '🏛️', kind: 'group', group: 'pub' },
  { id: 'transit', name: '교통', icon: '🚇', kind: 'group', group: 'transit' },
  { id: 'rural', name: '촌락', icon: '🌾', kind: 'group', group: 'rural' },
  { id: 'landmark', name: '명소', icon: '🗼', kind: 'group', group: 'landmark' },
  { id: 'leisure', name: '레저', icon: '🎢', kind: 'group', group: 'leisure' },
  { id: 'terra', name: '지형', icon: '⛰️', kind: 'group', group: 'terra' },
  { id: 'redev', name: '재개발', icon: '🏗️', kind: 'redev' },
  { id: 'bulldoze', name: '철거', icon: '🚧', kind: 'bulldoze', cost: 5 },
];

const SEASONS = {
  spring: { name: '봄', icon: '🌸', grass: 0x86a456, leaf: [0x6c9242, 0x87a85a, 0x4f7a38], blossom: 0xf7b2cf, autumn: 0xf2c94c, hedge: 0x5aa548, snow: 0 },
  summer: { name: '여름', icon: '☀️', grass: 0x76944a, leaf: [0x4f7a38, 0x6c9242, 0x34573a], blossom: 0x6fb84f, autumn: 0x4f9a3f, hedge: 0x3f8a3a, snow: 0 },
  autumn: { name: '가을', icon: '🍁', grass: 0x9a9a5c, leaf: [0xc9802e, 0xb95a2e, 0xa8842f], blossom: 0xe86a2c, autumn: 0xf2b134, hedge: 0x8a8f3a, snow: 0 },
  winter: { name: '겨울', icon: '❄️', grass: 0xe4eaee, leaf: [0x6f8a7a, 0x91a596, 0x4f6f60], blossom: 0xdfe6ea, autumn: 0xc9d3d8, hedge: 0x7f958a, snow: 1 },
};
const RIVERS = { meander: '구불구불한 강', wide: '넓은 강', two: '강과 개울', lake: '호수', none: '강 없음' };
const RELIEF = { flat: '평야', hills: '언덕', mountain: '산악' };
const FOREST = { low: '적게', mid: '보통', high: '울창하게' };

// ---------- 지역 문제 ----------
// mediation choices are built from: compromise(타협안) + 다수결 + 독단 + 한쪽 편
const PROBLEMS = {
  traffic: {
    name: '교통 혼잡', icon: '🚗', cat: '교통',
    who: '🧑‍💼 회사원 김민수', say: '아침마다 도로가 꽉 막혀서 회사에 늦어요! 자동차가 너무 많아요.',
    cause: { q: '교통 혼잡이 생긴 까닭으로 가장 알맞은 것은?', opts: ['인구가 늘어 자동차는 많아졌는데 대중교통과 도로가 부족해서', '공원에 나무가 너무 많아서', '도서관이 너무 커서'], explain: '사람이 많아지면 자동차도 늘어나요. 버스 같은 대중교통이나 도로가 부족하면 길이 막혀요.' },
    sols: [
      { kind: 'build', fac: ['bus', 'busterm', 'subway', 'bike'], need: 1, r: 7, label: '버스 정류장·지하철역 설치하기', pros: '자동차가 줄고 환경에도 좋아요', cons: '정류장 근처가 붐빌 수 있어요' },
      { kind: 'policy', cost: 600, label: '도로 넓히기 공사', pros: '차가 빨리 다닐 수 있어요', cons: '돈이 많이 들고 공사 동안 불편해요', eff: { traffic: 14 } },
      { kind: 'policy', cost: 150, label: '걷기·자전거 타기 캠페인', pros: '돈이 적게 들고 건강에 좋아요', cons: '효과가 천천히 나타나요', eff: { traffic: 6, env: 2 } },
    ],
    med: { a: { who: '🧑‍🍳 가게 주인', say: '도로를 넓히면 가게 앞 주차 자리가 없어져서 손님이 줄어요!' }, b: { who: '🧑‍💼 회사원', say: '길이 막혀서 매일 지각해요. 빨리 해결해 주세요!' },
      deal: '주민 회의를 열어 버스를 늘리고, 가게 앞에는 잠깐 세울 수 있는 주차 구역을 만드는 타협안을 함께 정해요.' },
  },
  parking: {
    name: '주차 공간 부족', icon: '🅿️', cat: '교통',
    who: '👩 주민 이수진', say: '상가 앞 골목에 차들이 마구 세워져 있어서 지나가기 위험해요.',
    cause: { q: '주차 문제가 생긴 까닭은 무엇일까요?', opts: ['가게와 차는 많아졌는데 주차장이 부족해서', '비가 많이 와서', '학교가 많아서'], explain: '상업지구에 사람이 몰리는데 주차장이 없으면 길에 차를 세우게 돼요.' },
    sols: [
      { kind: 'build', fac: ['parklot', 'parking'], need: 1, r: 6, label: '공영 주차장·주차 타워 만들기', pros: '불법 주차가 크게 줄어요', cons: '땅과 돈이 필요해요' },
      { kind: 'policy', cost: 120, label: '요일별 주차장 함께 쓰기(학교·교회 주차장 개방)', pros: '돈이 적게 들어요', cons: '쓸 수 있는 시간이 정해져 있어요', eff: { traffic: 4 } },
      { kind: 'build', fac: ['bus', 'subway', 'bike'], need: 1, r: 7, label: '버스·지하철·자전거로 차 줄이기', pros: '자동차 자체가 줄어요', cons: '버스를 안 타는 사람도 있어요' },
    ],
    med: { a: { who: '👨‍🦳 학교 앞 주민', say: '학교 주차장을 열면 낯선 차가 많이 들어와 아이들이 위험해요.' }, b: { who: '🧑‍🍳 상인', say: '손님들이 차 세울 곳이 없어서 오지 않아요.' },
      deal: '학교 주차장은 방과 후와 주말에만 열고, 안전 요원을 두는 방법으로 서로 양보해요.' },
  },
  garbage: {
    name: '쓰레기 문제', icon: '🗑️', cat: '환경',
    who: '👵 할머니 박순자', say: '골목마다 쓰레기가 쌓여서 냄새가 나고 벌레가 꼬여요.',
    cause: { q: '쓰레기 문제가 생긴 까닭으로 알맞은 것은?', opts: ['인구가 늘어 쓰레기는 많아졌는데 처리 시설이 부족해서', '나무가 많아서', '버스 정류장이 많아서'], explain: '사람이 많아질수록 쓰레기도 많아져요. 재활용 센터와 분리배출이 필요해요.' },
    sols: [
      { kind: 'build', fac: ['recycle'], need: 1, r: 99, label: '재활용 센터 짓기', pros: '쓰레기를 다시 쓸 수 있어요', cons: '센터 근처 땅값이 조금 내려가요' },
      { kind: 'policy', cost: 100, label: '분리배출 캠페인', pros: '주민 스스로 쓰레기를 줄여요', cons: '모두가 참여해야 효과가 있어요', eff: { garbage: 120, env: 3 } },
      { kind: 'policy', cost: 300, label: '쓰레기 수거 횟수 늘리기', pros: '골목이 바로 깨끗해져요', cons: '매번 돈이 들어요', eff: { garbage: 80 } },
    ],
    med: { a: { who: '👨 센터 예정지 주민', say: '재활용 센터가 우리 집 옆에 생기면 냄새가 날 것 같아 싫어요!' }, b: { who: '👵 할머니', say: '도시 전체를 위해 꼭 필요한 시설이잖아요.' },
      deal: '공청회를 열어 센터를 집과 조금 떨어진 곳에 짓고, 주변에 나무를 심어 냄새를 막기로 함께 정해요.' },
  },
  air: {
    name: '공장 대기 오염', icon: '🏭', cat: '환경',
    who: '👩‍👧 엄마 최지혜', say: '공장 연기 때문에 우리 아이가 계속 기침을 해요. 공기가 너무 나빠요.',
    cause: { q: '대기 오염이 심해진 까닭은 무엇일까요?', opts: ['공장이 늘었는데 나무와 오염을 줄이는 시설이 부족해서', '도서관이 없어서', '주차장이 너무 많아서'], explain: '공장 연기는 공기를 더럽혀요. 나무를 심고 깨끗한 에너지를 쓰면 줄일 수 있어요.' },
    sols: [
      { kind: 'build', fac: ['tree', 'tree2', 'tree3', 'wetland'], need: 4, r: 5, label: '공장 주변에 나무 숲(완충 녹지) 만들기', pros: '먼지를 막고 경치가 좋아져요', cons: '나무가 자랄 곳이 필요해요' },
      { kind: 'build', fac: ['solar', 'wind'], need: 1, r: 99, label: '태양광·풍력 발전소 짓기', pros: '도시 전체 오염이 줄어요', cons: '돈이 많이 들어요' },
      { kind: 'policy', cost: 500, label: '공장에 오염 줄이는 장치 지원', pros: '공장도 계속 일할 수 있어요', cons: '도시 돈이 많이 들어요', eff: { pollution: 0.15 } },
    ],
    med: { a: { who: '👷 공장 사장', say: '공장을 줄이면 일자리가 없어지고 우리 도시 경제가 어려워져요.' }, b: { who: '👩‍👧 엄마', say: '아이들 건강이 더 중요해요. 공장을 옮겨 주세요!' },
      deal: '공장은 계속 운영하되 오염 줄이는 장치를 달고, 공장과 마을 사이에 숲을 만드는 타협안을 정해요.' },
  },
  noise: {
    name: '공장 소음', icon: '🔊', cat: '환경',
    who: '🧒 어린이 이도윤', say: '밤에도 공장 기계 소리가 시끄러워서 잠을 잘 수가 없어요.',
    cause: { q: '소음 문제가 생긴 까닭은 무엇일까요?', opts: ['집(주거지구) 바로 옆에 공장(공업지구)이 있어서', '공원이 너무 넓어서', '병원이 멀어서'], explain: '집과 공장이 너무 가까우면 소음 문제가 생겨요. 지구를 나눌 때 거리를 두는 것이 중요해요.' },
    sols: [
      { kind: 'build', fac: ['tree', 'tree2', 'tree3'], need: 2, r: 3, label: '집과 공장 사이에 나무 심기', pros: '소리를 막고 공기도 맑아져요', cons: '빈 땅이 필요해요' },
      { kind: 'policy', cost: 200, label: '밤에는 공장 기계 쉬기 약속', pros: '돈이 적게 들어요', cons: '공장 생산이 조금 줄어요', eff: { env: 3 } },
      { kind: 'policy', cost: 400, label: '방음벽 세우기', pros: '바로 조용해져요', cons: '경치가 답답해져요', eff: { env: 2 } },
    ],
    med: { a: { who: '👷 공장 직원', say: '밤에 기계를 멈추면 물건을 제때 만들 수 없어요.' }, b: { who: '🧒 어린이', say: '푹 자고 싶어요. 너무 시끄러워요!' },
      deal: '밤늦은 시간에는 시끄러운 기계만 멈추고, 공장과 집 사이에 나무를 심기로 서로 양보해요.' },
  },
  water: {
    name: '하천 오염', icon: '🐟', cat: '환경',
    who: '🎣 낚시꾼 정대호', say: '강물 색이 이상하고 물고기가 죽어서 떠올라요!',
    cause: { q: '하천이 오염된 까닭은 무엇일까요?', opts: ['공장과 집에서 나온 더러운 물이 그대로 흘러가서', '강에 다리가 있어서', '나무가 너무 많아서'], explain: '더러운 물을 깨끗하게 처리하지 않고 흘려보내면 하천이 오염돼요.' },
    sols: [
      { kind: 'build', fac: ['sewage', 'wetland'], need: 1, r: 99, label: '하수 처리장 짓기', pros: '하천이 깨끗해져요', cons: '돈이 많이 들어요' },
      { kind: 'policy', cost: 250, label: '하천 정화 봉사 활동', pros: '주민이 함께 참여해요', cons: '근본적인 해결은 어려워요', eff: { env: 4 } },
    ],
    med: { a: { who: '👷 공장 사장', say: '하수 처리 비용을 공장에서 내면 너무 부담돼요.' }, b: { who: '🎣 낚시꾼', say: '강은 모두의 것이에요. 오염시킨 쪽이 책임져야죠!' },
      deal: '시청과 공장이 비용을 나누어 내고, 주민들은 하천 감시단으로 함께 참여하기로 정해요.' },
  },
  park: {
    name: '쉴 곳(공원) 부족', icon: '🌲', cat: '시설',
    who: '👴 할아버지 오만복', say: '동네에 산책하고 쉴 만한 공원이 하나도 없어요.',
    cause: { q: '공원이 부족한 문제가 생긴 까닭은?', opts: ['인구는 늘었는데 녹지와 쉼터를 만들지 않아서', '도로가 너무 적어서', '공장이 적어서'], explain: '사람이 많아지면 쉴 수 있는 공원 같은 시설도 함께 늘려야 해요.' },
    sols: [
      { kind: 'build', fac: ['park', 'pond', 'walk'], need: 1, r: 7, label: '공원·연못·산책로 만들기', pros: '환경과 만족도가 크게 좋아져요', cons: '넓은 땅이 필요해요' },
      { kind: 'build', fac: ['plaza', 'pavilion'], need: 1, r: 7, label: '분수 광장·정자 만들기', pros: '축제도 열 수 있어요', cons: '돈이 많이 들어요' },
    ],
    med: { a: { who: '🧑‍💼 건물 주인', say: '그 땅에 공원 대신 상가를 지으면 돈을 더 벌 수 있어요.' }, b: { who: '👴 할아버지', say: '돈보다 주민이 쉴 곳이 더 필요해요.' },
      deal: '설문 조사로 주민 의견을 모은 뒤, 작은 공원과 상가를 함께 만드는 방법을 의논해 정해요.' },
  },
  school: {
    name: '학교 부족', icon: '🏫', cat: '시설',
    who: '🧒 어린이 김하늘', say: '학교가 너무 멀어서 아침마다 한 시간씩 걸어가요.',
    cause: { q: '학교 문제가 생긴 까닭은?', opts: ['새 주택이 많이 생겼는데 근처에 학교가 없어서', '공원이 많아서', '버스가 많아서'], explain: '새로운 동네가 생기면 학교 같은 교육 시설도 필요해요.' },
    sols: [
      { kind: 'build', fac: ['school', 'middle'], need: 1, r: 10, label: '학교 짓기', pros: '교육 환경이 좋아지고 땅값도 올라요', cons: '돈이 많이 들어요' },
      { kind: 'policy', cost: 200, label: '통학 버스 운행', pros: '빨리 시작할 수 있어요', cons: '학교 부족은 그대로예요', eff: { welfare: 4 } },
    ],
    med: { a: { who: '👨 학교 옆 주민', say: '학교가 생기면 아침마다 시끄럽고 차가 많아질 것 같아요.' }, b: { who: '👩 학부모', say: '아이들이 가까운 학교에 다니는 것이 중요해요.' },
      deal: '학교 앞에 안전한 등굣길(어린이 보호 구역)을 만들어 주민 불편도 줄이기로 함께 정해요.' },
  },
  library: {
    name: '문화 시설 부족', icon: '📚', cat: '시설',
    who: '👧 학생 윤서아', say: '책을 빌리고 공부할 도서관이 우리 동네에는 없어요.',
    cause: { q: '이 문제가 생긴 까닭은?', opts: ['주민은 많아졌는데 도서관 같은 문화 시설이 없어서', '도로가 너무 넓어서', '강이 있어서'], explain: '주민의 생활을 풍요롭게 하려면 도서관, 체육관 같은 문화 시설이 필요해요.' },
    sols: [
      { kind: 'build', fac: ['library', 'museum', 'arts'], need: 1, r: 10, label: '도서관 짓기', pros: '배우고 즐길 곳이 생겨요', cons: '운영비가 들어요' },
      { kind: 'build', fac: ['gym', 'pool'], need: 1, r: 10, label: '체육관 짓기', pros: '운동하며 이웃과 친해져요', cons: '도서관을 원하는 주민도 있어요' },
      { kind: 'policy', cost: 150, label: '이동 도서관 버스 운영', pros: '바로 시작할 수 있어요', cons: '책이 적어요', eff: { welfare: 4 } },
    ],
    med: { a: { who: '🧑 청년', say: '도서관보다 체육관이 더 필요해요!' }, b: { who: '👧 학생', say: '조용히 책 읽을 도서관이 필요해요!' },
      deal: '주민 회의에서 의견을 나누고, 먼저 지을 시설을 정한 뒤 다른 시설은 다음 해에 짓기로 약속해요.' },
  },
  play: {
    name: '놀이 공간 부족', icon: '🛝', cat: '시설',
    who: '🧒 어린이 박준', say: '놀 곳이 없어서 찻길에서 공놀이를 하다가 엄마한테 혼났어요.',
    cause: { q: '이 문제가 생긴 까닭은?', opts: ['어린이가 사는 집은 많은데 안전한 놀이 공간이 없어서', '공장이 많아서', '학교가 커서'], explain: '어린이들이 안전하게 놀 수 있는 놀이터가 필요해요.' },
    sols: [
      { kind: 'build', fac: ['play', 'splash', 'daycare'], need: 1, r: 6, label: '어린이 놀이터 만들기', pros: '안전하게 놀 수 있어요', cons: '조금 시끄러울 수 있어요' },
      { kind: 'build', fac: ['park', 'pond'], need: 1, r: 6, label: '공원 만들기', pros: '온 가족이 쉴 수 있어요', cons: '돈이 더 들어요' },
    ],
    med: { a: { who: '👵 이웃 할머니', say: '놀이터가 생기면 아이들 소리 때문에 시끄러울까 걱정이에요.' }, b: { who: '🧒 어린이', say: '안전하게 놀고 싶어요!' },
      deal: '밤 9시 이후에는 놀이터를 쉬게 하고, 할머니들이 쉴 벤치도 함께 만들기로 정해요.' },
  },
  senior: {
    name: '노인 복지 시설 부족', icon: '👵', cat: '복지',
    who: '👵 할머니 김옥순', say: '나이 든 사람들이 모여서 배우고 쉴 곳이 없어 외로워요.',
    cause: { q: '이 문제가 생긴 까닭은?', opts: ['어르신은 늘어나는데 복지 시설이 부족해서', '도로가 많아서', '나무가 많아서'], explain: '모든 주민이 행복하려면 어르신을 위한 복지 시설도 필요해요.' },
    sols: [
      { kind: 'build', fac: ['senior', 'pavilion'], need: 1, r: 99, label: '노인 복지관 짓기', pros: '어르신들이 건강하고 즐겁게 지내요', cons: '돈이 들어요' },
      { kind: 'policy', cost: 200, label: '마을 경로당 프로그램 지원', pros: '바로 시작할 수 있어요', cons: '공간이 좁아요', eff: { welfare: 5 } },
    ],
    med: { a: { who: '👩 젊은 엄마', say: '그 돈으로 어린이집을 먼저 지어 주세요.' }, b: { who: '👵 할머니', say: '어르신들도 우리 도시 주민이에요.' },
      deal: '어르신과 어린이가 함께 쓰는 세대 통합 복지관을 만들자고 제안해 모두의 의견을 모아요.' },
  },
  hospital: {
    name: '의료 시설 부족', icon: '🏥', cat: '복지',
    who: '🤒 주민 한상우', say: '아파도 병원이 멀어서 제때 치료를 받을 수 없어요.',
    cause: { q: '이 문제가 생긴 까닭은?', opts: ['도시가 커졌는데 병원이 부족해서', '공원이 많아서', '도로가 넓어서'], explain: '인구가 늘면 병원 같은 의료 시설도 늘려야 해요.' },
    sols: [
      { kind: 'build', fac: ['hospital', 'clinic'], need: 1, r: 12, label: '병원 짓기', pros: '주민 건강을 지켜요', cons: '돈이 많이 들어요' },
      { kind: 'policy', cost: 250, label: '찾아가는 이동 진료 버스', pros: '바로 시작할 수 있어요', cons: '큰 병은 치료하기 어려워요', eff: { welfare: 5 } },
    ],
    med: { a: { who: '🧑‍🍳 상인', say: '병원보다 시장을 고치는 데 돈을 먼저 써 주세요.' }, b: { who: '🤒 주민', say: '건강이 가장 중요해요!' },
      deal: '도시 예산을 공개하고 주민 의견을 들어, 급한 일부터 순서를 정해 차례대로 하기로 해요.' },
  },
  crime: {
    name: '밤길 안전 문제', icon: '🌙', cat: '안전',
    who: '👩‍🎓 학생 정예린', say: '밤에 골목이 너무 어두워서 집에 갈 때 무서워요.',
    cause: { q: '이 문제가 생긴 까닭은?', opts: ['가로등·CCTV와 경찰서가 부족해서', '꽃밭이 많아서', '버스가 많아서'], explain: '어두운 골목에는 가로등과 CCTV를 설치하고, 경찰서가 가까이 있으면 더 안전해요.' },
    sols: [
      { kind: 'build', deco: ['lamp', 'cctv'], need: 3, r: 4, label: '도로에 가로등·CCTV 설치', pros: '돈이 적게 들고 바로 밝아져요', cons: '빛 때문에 눈부시다는 주민도 있어요' },
      { kind: 'build', fac: ['police'], need: 1, r: 9, label: '경찰서 짓기', pros: '넓은 지역이 안전해져요', cons: '돈이 많이 들어요' },
      { kind: 'policy', cost: 120, label: '주민 자율 순찰대 만들기', pros: '이웃끼리 함께 지켜요', cons: '주민의 시간이 필요해요', eff: { safety: 6 } },
    ],
    med: { a: { who: '👨 주민', say: 'CCTV가 우리 집 창문을 비추면 사생활이 걱정돼요.' }, b: { who: '👩‍🎓 학생', say: '안전이 먼저예요. 꼭 설치해 주세요!' },
      deal: 'CCTV는 골목 길만 비추도록 방향을 정하고, 설치 장소를 주민들과 함께 정해요.' },
  },
  fire: {
    name: '화재 위험', icon: '🔥', cat: '안전',
    who: '🧑‍🚒 의용 소방대원', say: '불이 나면 소방차가 너무 멀리서 와야 해서 위험해요!',
    cause: { q: '이 문제가 생긴 까닭은?', opts: ['동네 가까이에 소방서가 없어서', '나무가 적어서', '도서관이 많아서'], explain: '소방서가 가까이 있어야 불이 났을 때 빠르게 출동할 수 있어요.' },
    sols: [
      { kind: 'build', fac: ['fire'], need: 1, r: 9, label: '소방서 짓기', pros: '빠르게 불을 끌 수 있어요', cons: '사이렌 소리가 날 수 있어요' },
      { kind: 'policy', cost: 150, label: '화재 예방 교육과 소화기 나눠 주기', pros: '돈이 적게 들어요', cons: '큰 불은 막기 어려워요', eff: { safety: 5 } },
    ],
    med: { a: { who: '👨 주민', say: '소방서 사이렌 소리가 시끄러울 것 같아요.' }, b: { who: '🧑‍🚒 소방대원', say: '생명을 지키려면 가까이 있어야 해요.' },
      deal: '밤에는 꼭 필요할 때만 사이렌을 켜기로 하고, 주민 설명회를 열어 이해를 구해요.' },
  },
  jobs: {
    name: '일자리 부족', icon: '💼', cat: '경제',
    who: '🧑 청년 서준호', say: '우리 도시에는 일할 곳이 없어서 다른 도시로 떠나야 할 것 같아요.',
    cause: { q: '일자리가 부족한 까닭은?', opts: ['주민은 많은데 상업지구와 공업지구가 부족해서', '공원이 많아서', '버스가 많아서'], explain: '사람들이 일할 수 있는 가게, 회사, 공장이 있어야 도시가 활기차요.' },
    sols: [
      { kind: 'build', zone: ['com', 'ind'], need: 4, r: 99, label: '상업·공업지구 늘리기', pros: '일자리가 많이 생겨요', cons: '교통과 오염을 함께 살펴야 해요' },
      { kind: 'policy', cost: 500, label: '기업 유치 설명회 열기', pros: '좋은 회사가 들어와요', cons: '돈이 들어요', eff: { demand: 0.4 } },
    ],
    med: { a: { who: '👩 주민', say: '공장이 더 생기면 공기가 나빠질까 걱정돼요.' }, b: { who: '🧑 청년', say: '일자리가 있어야 이 도시에 살 수 있어요.' },
      deal: '깨끗한 회사와 상점 위주로 유치하고, 공장은 집과 먼 곳에 두기로 함께 정해요.' },
  },
  market: {
    name: '상가 침체', icon: '🏪', cat: '경제',
    who: '🧑‍🍳 시장 상인 강복남', say: '손님이 줄어서 가게 문을 닫아야 할지도 몰라요.',
    cause: { q: '상가가 어려워진 까닭으로 알맞은 것은?', opts: ['가게는 많은데 찾아오는 손님과 볼거리가 적어서', '강물이 깨끗해서', '학교가 있어서'], explain: '사람들이 찾아오고 싶은 볼거리, 쉼터, 편리한 시설이 있으면 상가가 살아나요.' },
    sols: [
      { kind: 'build', fac: ['plaza', 'market', 'statue'], need: 1, r: 7, label: '상가 근처에 광장·전통시장 만들기', pros: '사람들이 모여들어요', cons: '돈이 많이 들어요' },
      { kind: 'policy', cost: 350, label: '시장 축제 열기', pros: '손님이 크게 늘어요', cons: '축제 기간에만 효과가 커요', eff: { demand: 0.3, money: 500 } },
      { kind: 'build', zone: ['res'], need: 4, r: 99, label: '주거지구 늘려 손님 늘리기', pros: '꾸준한 손님이 생겨요', cons: '시간이 걸려요' },
    ],
    med: { a: { who: '🏬 대형마트 직원', say: '축제 때문에 길이 막히면 우리 마트 손님도 불편해요.' }, b: { who: '🧑‍🍳 시장 상인', say: '축제가 있어야 손님이 와요!' },
      deal: '마트와 시장이 함께 참여하는 상생 축제를 열고, 교통 안내 요원을 두기로 해요.' },
  },
};

// ---------- 사업 유치 ----------
PROBLEMS.power = {
  name: '전기 부족(정전)', icon: '⚡', cat: '시설',
  who: '👩‍💻 주민 오은비', say: '저녁마다 전기가 끊겨서 숙제도 못 하고 냉장고 음식도 상했어요!',
  cause: { q: '정전이 자주 일어나는 까닭은?', opts: ['도시가 커져 전기 사용량은 늘었는데 발전소가 부족해서', '나무가 많아서', '도서관이 많아서'], explain: '건물이 늘어나면 전기도 더 필요해요. 만드는 전기보다 쓰는 전기가 많으면 정전이 일어나요.' },
  sols: [
    { kind: 'build', fac: ['solar', 'wind'], need: 2, r: 99, label: '태양광·풍력 발전소 늘리기', pros: '깨끗한 에너지예요', cons: '한 곳에서 만드는 전기가 적어요' },
    { kind: 'build', fac: ['power'], need: 1, r: 99, label: 'LNG 발전소 짓기', pros: '전기를 많이 만들어요', cons: '대기 오염과 소음이 생겨요' },
    { kind: 'policy', cost: 100, label: '에너지 절약 캠페인', pros: '돈이 적게 들어요', cons: '불편하다는 주민도 있어요', eff: { power: 0.15 } },
  ],
  med: { a: { who: '👨 발전소 예정지 주민', say: '우리 동네 옆에 발전소가 생기면 공기가 나빠질 거예요.' }, b: { who: '👩‍💻 주민', say: '정전 때문에 생활이 너무 불편해요!' },
    deal: '발전소는 집과 먼 곳에 짓고, 주민들은 전기를 아껴 쓰는 약속을 함께 해요.' },
};
PROBLEMS.watersup = {
  name: '수돗물 부족', icon: '🚰', cat: '시설',
  who: '👵 할머니 문정자', say: '수도꼭지를 틀어도 물이 졸졸 나와요. 빨래도 못 하겠어요.',
  cause: { q: '수돗물이 부족한 까닭은?', opts: ['인구가 늘었는데 정수장·취수장이 부족해서', '공원이 많아서', '도로가 넓어서'], explain: '사람이 많아지면 물도 많이 써요. 강물을 끌어와 깨끗하게 만드는 시설이 필요해요.' },
  sols: [
    { kind: 'build', fac: ['pump', 'waterworks'], need: 1, r: 99, label: '취수장·정수장 짓기', pros: '물을 많이 공급해요', cons: '돈이 들어요' },
    { kind: 'policy', cost: 120, label: '물 아껴 쓰기 캠페인', pros: '돈이 적게 들어요', cons: '효과가 작아요', eff: { water: 0.15 } },
  ],
  med: { a: { who: '🎣 낚시꾼', say: '강물을 너무 많이 끌어 쓰면 물고기가 살기 어려워요.' }, b: { who: '👵 할머니', say: '물이 없으면 살 수가 없어요!' },
    deal: '필요한 만큼만 강물을 쓰고, 빗물 저금통과 절수 기구를 함께 쓰기로 정해요.' },
};
const PROJECTS = {
  festival: { name: '우리 동네 꽃 축제', icon: '🌸', cost: 400, days: 4, req: s => s.flowers + s.parks * 3 >= 8, reqText: '꽃밭+공원 점수 8 이상 (공원 1개=3점)', reward: '한 번에 1,200 수입, 만족도 상승', once: 1200, repeat: 25 },
  market:   { name: '전통시장 살리기', icon: '🏮', cost: 900, days: 6, req: s => s.com >= 6, reqText: '상업지구 건물 6개 이상', reward: '매일 +30 수입', daily: 30 },
  culture:  { name: '문화 예술 거리', icon: '🎨', cost: 1200, days: 6, req: s => s.fac.library >= 1 && s.com >= 8, reqText: '도서관 1개, 상업 건물 8개 이상', reward: '매일 +35 수입, 만족도 +3', daily: 35, sat: 3 },
  smart:    { name: '스마트 교통 시스템', icon: '🚦', cost: 1500, days: 6, req: s => s.fac.bus + s.fac.busterm + s.fac.subway >= 3, reqText: '버스 정류장·터미널·지하철역 3개 이상', reward: '교통 +12, 매일 +10', daily: 10, traffic: 12 },
  eco:      { name: '생태 관광 단지', icon: '🦋', cost: 1800, days: 8, req: s => s.trees >= 25 && s.env >= 60 && (s.fac.wetland + s.fac.tower) >= 1, reqText: '나무 25 이상, 환경 60 이상, 생태습지나 전망대', reward: '매일 +60 관광 수입', daily: 60 },
  energy:   { name: '친환경 에너지 마을', icon: '🔋', cost: 2000, days: 8, req: s => s.fac.solar + s.fac.wind >= 2, reqText: '태양광·풍력 발전소 2개 이상', reward: '매일 +40, 도시 오염 -15%', daily: 40, pollution: 0.15 },
  rail:     { name: '관광 열차 노선', icon: '🚂', cost: 2200, days: 8, req: s => s.fac.station >= 2 && s.rails >= 12, reqText: '기차역 2개, 철도 12칸 이상', reward: '매일 +70 관광 수입', daily: 70 },
  sports:   { name: '전국 체육 대회 유치', icon: '🏅', cost: 1500, days: 5, req: s => s.fac.stadium >= 1, reqText: '축구 경기장 1개', reward: '한 번에 3,500 수입, 만족도 상승', once: 3500, repeat: 40 },
  tech:     { name: '첨단 산업 단지 유치', icon: '🔬', cost: 2600, days: 10, req: s => s.ind >= 6 && s.fac.univ >= 1, reqText: '공업 건물 6개, 대학교 1개 이상', reward: '매일 +90 수입', daily: 90 },
};

// ---------- 목표(퀘스트) ----------
const QUESTS = [
  { t: '도로를 6칸 놓아요', c: s => s.roads >= 6, r: 200 },
  { t: '주거지구를 6칸 지정해요', c: s => s.zoned.res >= 6, r: 200 },
  { t: '상업지구를 4칸 지정해요', c: s => s.zoned.com >= 4, r: 200 },
  { t: '공업지구를 3칸 지정해요 (집과 조금 떨어뜨려요!)', c: s => s.zoned.ind >= 3, r: 250 },
  { t: '숲·꽃밭을 5칸 꾸며요', c: s => s.planted >= 5, r: 150 },
  { t: '도로에 가로수·가로등을 6칸 설치해요', c: s => s.decoN >= 6, r: 200 },
  { t: '인구 50명을 만들어요', c: s => s.pop >= 50, r: 300 },
  { t: '🗺️ 지역 확장으로 새 땅을 넓혀요', c: s => s.districts >= 2, r: 800 },
  { t: '고속도로 옆에 공업지구를 만들어 물류 가점을 받아요', c: s => s.logiN >= 3, r: 900 },
  { t: '첫 번째 지역 문제를 해결해요', c: s => s.solved >= 1, r: 500 },
  { t: '공원을 만들어요', c: s => s.parks >= 1, r: 300 },
  { t: '사업을 하나 유치해요', c: s => s.projectsDone >= 1, r: 600 },
  { t: '인구 300명을 만들어요', c: s => s.pop >= 300, r: 800 },
  { t: '지역 문제 5개를 해결해요', c: s => s.solved >= 5, r: 1000 },
  { t: '철도를 놓고 기차역을 지어요', c: s => s.fac.station >= 1, r: 800 },
  { t: '땅을 올려 언덕을 만들고 전망대를 세워요', c: s => s.fac.tower >= 1, r: 600 },
  { t: '논·밭·어촌 같은 촌락을 3곳 만들어요', c: s => s.ruralN >= 3, r: 600 },
  { t: '우리 지역을 홍보해요 (사업 탭)', c: s => s.promoDone >= 1, r: 800 },
  { t: '도시 평가 A등급을 받아요', c: s => s.rating >= 80, r: 1500 },
  { t: '랜드마크 타워(상업 5단계)를 세워요', c: s => s.lv5com >= 1, r: 2500 },
  { t: '인구 800명의 큰 도시를 만들어요', c: s => s.pop >= 800, r: 2000 },
];

// ---------- 시장님께 질문 ----------
const QUIZ = [
  { who: '🧒 어린이 기자', q: '시장님! 지역 문제를 해결하는 순서로 알맞은 것은 무엇인가요?', opts: ['문제 확인 → 원인 찾기 → 해결 방안 찾기 → 결정하기 → 실천하기', '실천하기 → 문제 확인 → 결정하기', '결정하기 → 실천하기 → 원인 찾기'], explain: '먼저 문제와 원인을 알아야 알맞은 해결 방법을 찾을 수 있어요.' },
  { who: '👩 주민', q: '주민이 지역 문제 해결에 참여하는 방법이 아닌 것은?', opts: ['문제를 모른 척하고 그냥 지나가기', '시청 누리집에 의견 올리기', '주민 회의에 참여하기'], explain: '누리집 민원, 주민 회의, 서명 운동, 캠페인 등으로 참여할 수 있어요.' },
  { who: '🧒 어린이 기자', q: '의견이 서로 다를 때 가장 바람직한 태도는?', opts: ['서로의 의견을 듣고 양보하며 타협하기', '목소리가 큰 사람 의견 따르기', '말싸움으로 이기기'], explain: '대화와 타협은 민주적으로 문제를 해결하는 중요한 방법이에요.' },
  { who: '👴 할아버지', q: '다수결로 정할 때 꼭 함께 지켜야 할 것은?', opts: ['적은 수의 의견(소수 의견)도 존중하기', '진 쪽은 무조건 따르지 않기', '투표하지 않은 사람 의견만 듣기'], explain: '다수결로 정하더라도 소수의 의견을 존중하고 반영하려고 노력해야 해요.' },
  { who: '🧑 청년', q: '우리 지역에 꼭 필요한 시설이지만 "우리 동네에는 안 돼!" 하고 반대하는 모습을 무엇이라고 할까요?', opts: ['지역 이기주의', '주민 참여', '공공 시설'], explain: '모두에게 필요한 시설을 내 동네에만 반대하는 것을 지역 이기주의라고 해요. 대화로 함께 해결해야 해요.' },
  { who: '👩‍🏫 선생님', q: '공공 기관(시청, 경찰서, 소방서 등)의 공통점은?', opts: ['주민 모두의 생활을 돕기 위해 나라나 지역이 세운 곳', '개인이 돈을 벌려고 만든 가게', '아무도 쓰지 않는 건물'], explain: '공공 기관은 주민 전체의 편리하고 안전한 생활을 위해 일해요.' },
  { who: '🧒 어린이 기자', q: '지역 문제의 원인을 알아보는 방법으로 알맞지 않은 것은?', opts: ['혼자 상상해서 정하기', '주민 면담하기', '신문·누리집 자료 찾아보기'], explain: '면담, 설문 조사, 자료 조사로 문제의 원인을 정확하게 알아봐요.' },
  { who: '👩 주민', q: '해결 방안을 고를 때 생각해야 할 기준으로 알맞은 것은?', opts: ['비용, 효과, 실천 가능성, 주민의 의견', '가장 비싼 방법', '가장 빨리 잊어버릴 방법'], explain: '좋은 해결 방안은 효과가 있고, 실천할 수 있으며, 많은 사람의 의견을 반영해요.' },
  { who: '👷 공사 반장', q: '주거지구와 공업지구를 너무 가깝게 두면 어떤 문제가 생길까요?', opts: ['소음과 대기 오염 문제', '도서관이 많아지는 문제', '나무가 너무 잘 자라는 문제'], explain: '그래서 도시를 계획할 때 지구를 나누고 사이에 나무나 공원을 두어요.' },
  { who: '🧒 어린이', q: '주민 회의에서 내 의견을 말할 때 바른 태도는?', opts: ['까닭을 들어 차례를 지켜 말하기', '다른 사람 말을 끊고 말하기', '화를 내며 말하기'], explain: '까닭을 들어 말하고, 다른 사람의 의견도 끝까지 들어요.' },
  { who: '👵 할머니', q: '지역 문제를 해결할 때 시청(지방 자치 단체)이 하는 일은?', opts: ['주민 의견을 듣고 시설을 만들거나 정책을 실천한다', '주민 의견을 절대 듣지 않는다', '문제를 다른 도시로 보낸다'], explain: '시청은 주민의 의견을 모아 예산을 세우고 해결 방안을 실천해요.' },
  { who: '🧑‍🔬 환경 연구원', q: '환경 문제를 줄이기 위해 주민이 실천할 수 있는 일은?', opts: ['분리배출하고 대중교통 이용하기', '쓰레기 아무 데나 버리기', '가까운 곳도 자동차 타기'], explain: '작은 실천이 모이면 우리 지역의 환경이 좋아져요.' },
];

QUIZ.push(
  { who: '🧒 어린이 기자', q: '다음 중 인문환경에 해당하는 것은?', opts: ['도로와 건물', '산과 강', '들과 바다'], explain: '자연환경은 산·강·들처럼 자연 그대로의 환경, 인문환경은 도로·건물·시설처럼 사람이 만든 환경이에요.' },
  { who: '👩‍🌾 농부', q: '넓은 들판이 있는 지역 사람들이 환경을 이용하는 모습으로 알맞은 것은?', opts: ['논과 밭에서 농사를 지어요', '배를 타고 고기를 잡아요', '스키장을 만들어요'], explain: '사람들은 자기 지역의 자연환경을 이용해 생활해요. 들에서는 농사, 바닷가에서는 고기잡이를 해요.' },
  { who: '🧑‍🔬 연구원', q: '숲을 많이 없애고 개발하면 생길 수 있는 일은?', opts: ['비가 많이 올 때 산사태와 홍수 위험이 커져요', '공기가 더 맑아져요', '동물이 더 많아져요'], explain: '숲은 빗물을 머금어 줘요. 개발할 때는 환경에 미치는 영향도 함께 생각해야 해요.' },
  { who: '🚇 기관사', q: '도시의 교통 특징으로 알맞은 것은?', opts: ['출퇴근 시간에 교통이 복잡하고 대중교통이 발달했어요', '자동차가 거의 없어요', '버스가 하루에 한 대 다녀요'], explain: '도시는 인구가 많아 출퇴근 시간에 교통이 붐비고, 지하철·버스 같은 대중교통이 발달해요.' },
  { who: '👷 회사원', q: '도시에서 많은 사람이 하는 일(산업)로 알맞은 것은?', opts: ['회사·가게·병원 같은 서비스업과 공업', '대부분 농사', '대부분 고기잡이'], explain: '도시에는 공장, 회사, 가게, 병원처럼 2차·3차 산업에서 일하는 사람이 많아요.' },
  { who: '🧑‍🍳 상인', q: '우리 시와 이웃 지역이 서로 물건을 주고받는 까닭은?', opts: ['지역마다 잘 만드는 것이 달라 서로 필요하기 때문에', '심심해서', '물건이 남아서 버리려고'], explain: '지역마다 환경과 산업이 달라 서로 필요한 것을 주고받으며 상호 의존해요.' },
  { who: '🗺️ 관광 안내사', q: '지역을 알리려는 노력으로 알맞지 않은 것은?', opts: ['문화유산을 허물어 버리기', '지역 축제 열기', '특산물 브랜드 만들기'], explain: '축제, 특산물 브랜드, 문화유산 해설 등으로 지역의 자연·역사·문화·생산물을 알려요.' },
);
const MED_GENERIC = [
  { t: '주민 투표를 해서 많은 사람이 원하는 쪽으로 정해요.', q: 1, fb: '다수결도 민주적인 방법이에요. 하지만 소수 의견도 귀 기울여 듣고 반영하려는 노력이 필요해요.' },
  { t: '시장인 내가 혼자 바로 결정해요.', q: 0, fb: '주민의 의견을 듣지 않고 정하면 갈등이 더 커질 수 있어요. 함께 의논하는 과정이 중요해요.' },
  { t: '__A__ 의견만 따르고 다른 쪽은 무시해요.', q: 0, fb: '한쪽 편만 들면 다른 주민들이 불만을 가져요. 서로 양보하고 타협하는 방법을 찾아보세요.' },
];

// ---------- 정책(조례) ----------
const POLICIES = {
  carfree:   { name: '차 없는 거리', icon: '🚶', cost: 3, desc: '상가 주변에 차가 못 들어와요.', good: '상업지구 대기 오염·소음 30%↓, 걷는 사람↑', bad: '상업 수요 조금↓, 하루 💰3' },
  truckban:  { name: '대형 트럭 시내 통행 금지', icon: '🚫', cost: 0, desc: '큰 트럭은 고속도로로만 다녀요.', good: '주거지 소음·대기 오염↓, 고속도로 옆 공장은 영향 없음', bad: '고속도로에서 먼 공장 성장 30%↓' },
  recycle:   { name: '분리배출 의무화', icon: '♻️', cost: 0, desc: '모든 집이 쓰레기를 나눠 버려요.', good: '쓰레기 처리 능력 +150명, 토양 오염↓', bad: '주민 만족도 -2 (귀찮아요)' },
  filter:    { name: '공장 오염 저감 장치', icon: '🏭', cost: 0, desc: '공장에 필터를 달아요.', good: '공장 대기·토양 오염 40%↓', bad: '공장 1곳당 하루 💰0.6' },
  transit:   { name: '대중교통 요금 할인', icon: '🎫', cost: 10, desc: '버스·지하철 요금을 깎아 줘요.', good: '대중교통 이용률 +10%, 교통 +5', bad: '하루 💰10' },
  highspeed: { name: '고속도로 속도 제한 해제', icon: '🏎️', cost: 0, desc: '고속도로에서 더 빨리 달려요.', good: '교통 +4, 고속도로 차 30% 빨라짐', bad: '고속도로 주변 소음 1.6배, 사고 위험' },
  greenbelt: { name: '녹지 보전 조례', icon: '🌳', cost: 2, desc: '숲과 녹지를 함부로 개발하지 못하게 해요.', good: '환경 +4, 숲 주변 땅값↑, 산사태 위험↓', bad: '숲 철거 비용 5배, 새 건물 성장 10%↓' },
  energy:    { name: '에너지 절약 캠페인', icon: '💡', cost: 1, desc: '주민과 회사가 전기를 아껴 써요.', good: '전기 사용량 15%↓', bad: '만족도 -1' },
  organic:   { name: '친환경 농업 지원', icon: '🐞', cost: 4, desc: '농약 대신 친환경 방법으로 농사지어요.', good: '농촌 토양·수질 오염 0, 농산물 인기↑(수출 +20%)', bad: '농산물 생산량 20%↓, 하루 💰4' },
};
// ---------- 부서별 예산 ----------
const DEPTS = {
  edu:     { name: '교육', icon: '🎓', covs: ['school', 'library'], fac: ['school', 'middle', 'univ', 'library', 'museum', 'arts', 'daycare'] },
  safety:  { name: '안전', icon: '🛡️', covs: ['police', 'fire', 'cctv'], fac: ['police', 'fire', 'levee', 'safety'] },
  welfare: { name: '복지·의료', icon: '🏥', covs: ['hospital', 'senior', 'play', 'gym', 'park', 'admin'], fac: ['hospital', 'clinic', 'senior', 'play', 'gym', 'pool', 'stadium', 'community', 'post', 'cityhall'] },
  transit: { name: '교통', icon: '🚌', covs: ['bus', 'parking'], fac: ['bus', 'busterm', 'subway', 'station', 'bike', 'parking', 'parklot', 'bikepark', 'port_ferry', 'port_cargo'] },
  env:     { name: '환경', icon: '🌿', covs: [], fac: ['recycle', 'sewage', 'waterworks', 'pump', 'solar', 'wind', 'power'] },
};
// ---------- 자문관 ----------
const ADVISORS = {
  env:    { name: '환경 자문관 숲이', face: '🧑‍🌾', color: '#2fb36b' },
  econ:   { name: '경제 자문관 돈이', face: '🧑‍💼', color: '#f5b623' },
  safety: { name: '안전 자문관 지킴이', face: '👮', color: '#3a78f2' },
};
// ---------- 지역 홍보 (4사09-02) ----------
const PROMO = {
  nature:  { name: '자연환경 알리기', icon: '🏞️', req: s => s.fac.forestrest + s.fac.wetland + s.fac.tower + s.fac.pond + s.fac.lm_lighthouse + s.fac.lm_observ + s.fac.lm_cave + s.fac.lm_windmill + s.fac.le_camp >= 2, reqText: '휴양림·습지·전망대·연못·등대·산 전망대·동굴·풍차 언덕·캠핑장 중 2곳', how: '생태 탐방 지도와 숲 체험 프로그램을 만들어요.' },
  history: { name: '역사·문화유산 알리기', icon: '🏯', req: s => s.fac.lm_hanok + s.fac.lm_gate + s.fac.museum + s.fac.lm_pagoda + s.fac.lm_fortress >= 1, reqText: '한옥 마을·옛 성문·박물관·석탑·산성 중 1곳', how: '문화유산 해설사와 역사 탐방 코스를 운영해요.' },
  culture: { name: '문화·축제 알리기', icon: '🎭', req: s => s.fac.arts + s.fac.lm_tower + s.fac.stadium + s.fac.plaza + s.fac.lm_wheel + s.fac.lm_fountain + s.fac.le_theme >= 2, reqText: '문화예술회관·전망 타워·경기장·광장·대관람차·음악 분수·놀이공원 중 2곳', how: '지역 축제와 공연을 열고 누리집에 소개해요.' },
  product: { name: '지역 특산물 알리기', icon: '🍎', req: s => s.foodOut >= 30 && s.fac.market >= 1, reqText: '농수산물 생산 30 이상, 전통시장 1곳', how: '특산물 직거래 장터와 브랜드(상표)를 만들어요.' },
};
for (const [k, P] of Object.entries(PROMO)) PROJECTS['promo_' + k] = { name: P.name, icon: P.icon, cost: 600, days: 6, req: P.req, reqText: P.reqText, reward: `관광 수입 +25% · ${P.how}`, promo: true };

// ===================== 같은 단계라도 다양한 건물 양식 =====================
// tags: low(저층·자연), green(초록), art(예술·문화), tower(대중교통·도심), shop(유동인구), car(자동차 이용), old(전통),
//       tour(관광), logi(고속도로 물류), heavy(중공업), water(물가), farm(농산물), clean(첨단·깨끗함)
const STYLES = {
  res1: { a: ['단독주택', []], b: ['한옥', ['old', 'green']], c: ['모던 큐브 주택', ['art', 'low']], d: ['텃밭 전원주택', ['green', 'low', 'farm']] },
  res2: { a: ['다가구 주택', []], b: ['타운하우스', ['low']], c: ['벽돌 다세대 주택', []], d: ['상가주택', ['shop']], e: ['연립 타운하우스', ['low', 'green']] },
  res3: { a: ['필로티 빌라', []], b: ['옥상정원 빌라', ['green']], c: ['계단식 테라스 하우스', ['green', 'low']], d: ['중정형 타운하우스', ['low', 'art']], e: ['1층 상가 주택', ['shop', 'tower']] },
  res4: { a: ['판상형 아파트', []], b: ['탑상형 아파트', ['tower']], c: ['붉은 벽돌 아파트', []], d: ['옥상정원 테라스 아파트', ['green']] },
  res5: { a: ['초고층 주상복합', ['tower']], b: ['고급 스카이 타워', ['tower']], c: ['수영장 딸린 고급 저택', ['low', 'water']], d: ['예술가의 곡선 주택', ['art']], e: ['고급 저층 빌라 단지', ['low', 'green']] },
  com1: { a: ['편의점', []], b: ['카페와 빵집', ['art']], c: ['분식·꽃집 골목', ['shop']], d: ['주유소', ['car']] },
  com2: { a: ['근린 상가', ['shop']], b: ['상점가 아케이드', ['shop']], c: ['은행 지점', ['tower']], d: ['대형 마트', ['car']] },
  com3: { a: ['리본창 오피스', ['tower']], b: ['쇼핑몰', ['shop']], c: ['호텔', ['tour', 'water']], d: ['영화관 복합몰', ['art', 'shop']] },
  com4: { a: ['유리 오피스 빌딩', ['tower']], b: ['헬리패드 타워', ['tower']], c: ['원통형 오피스 타워', ['tower', 'art']], d: ['백화점', ['shop']] },
  com5: { a: ['랜드마크 마천루', ['tower']], b: ['쌍둥이 타워', ['tower']], c: ['트위스트 타워', ['art', 'tower']], d: ['컨벤션 센터', ['tour', 'car']] },
  ind1: { a: ['창고', []], b: ['물류센터', ['logi']], c: ['목재소', ['green']], d: ['자동차 정비소', ['car']], e: ['작은 철공소', []], f: ['택배 물류 창고', ['logi']] },
  ind2: { a: ['작은 벽돌 공장', []], b: ['철강 작업장', ['heavy']], c: ['식품 공장', ['farm']], d: ['섬유·인쇄 공장', []], e: ['음료 공장', ['water']], f: ['가구 공장', ['green']] },
  ind3: { a: ['굴뚝 공장', ['heavy']], b: ['화학 공장', ['heavy', 'water']], c: ['자동차 조립 공장', ['logi']], d: ['크레인 물류 야드', ['logi', 'water']], e: ['조선 블록 공장', ['water', 'heavy']], f: ['전자 부품 공장', ['clean']] },
  ind4: { a: ['대형 종합 공장', ['heavy']], b: ['제철소', ['heavy']], c: ['정유 공장', ['heavy', 'water']], d: ['시멘트 공장', ['heavy']], e: ['배터리 공장', ['clean', 'logi']], f: ['제지 공장', ['heavy', 'green']] },
  ind5: { a: ['첨단 연구 캠퍼스', ['clean']], b: ['반도체 클린룸', ['clean']], c: ['데이터 센터', ['clean']], d: ['바이오 연구소', ['clean', 'green']], e: ['우주항공 연구소', ['clean']], f: ['스마트 팩토리', ['clean', 'green']] },
};
// ===================== 경제 =====================
const TAX_DEF = { res: 9, com: 9, ind: 9 };           // %, 0~20
const LOANS = [{ amt: 2000, rate: 0.004, name: '작은 대출' }, { amt: 6000, rate: 0.005, name: '큰 대출' }];
const IND_POP = [0, 0, 40, 120, 250, 400];             // 공업지구 단계별 필요 도시 인구(일할 사람)
const IND_LVCAP = [0, 0, 72, 66, 62, 85];              // 이보다 땅값이 비싸면 공장을 넓히기 어려움
QUESTS.forEach(q => q.r = Math.round(q.r * 0.6 / 10) * 10);
