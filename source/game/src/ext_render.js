// ===================== 실사 렌더링: 하늘 · 대기 · AO 후처리 · 깊이 있는 물 · 주차된 차 =====================
// ---- 그래픽 품질 ----
// 저장된 설정이 없으면 기기 성능에 맞춰 그래픽 단계를 고르기 (휴대기기·저사양은 보통/낮음)
function autoGfx() { const n = navigator.hardwareConcurrency || 4, mem = navigator.deviceMemory || 8, mob = DEVICE.mobile || (navigator.maxTouchPoints > 1 && innerWidth < 1100);
  if (mob || n <= 2 || mem <= 2) return 'low'; if (n <= 4 || mem <= 4) return 'mid'; return 'high'; }
const GFX = { level: 'low', device: autoGfx() };   // 시작은 언제나 '가볍게'(저사양 배려). 🎨 버튼으로 올릴 수 있어요
// ---- 물리 기반 하늘 ----
const sky = new Sky(); sky.scale.setScalar(450); sky.material.depthTest = false; sky.material.depthWrite = false; sky.renderOrder = -10; sky.frustumCulled = false;
sky.material.fragmentShader = 'uniform float skyGain;\n' + sky.material.fragmentShader.replace('gl_FragColor = vec4( texColor, 1.0 );', 'gl_FragColor = vec4( texColor * skyGain, 1.0 );');
sky.material.uniforms.skyGain = { value: 0.42 };
Object.entries({ turbidity: 5.5, rayleigh: 1.4, mieCoefficient: 0.004, mieDirectionalG: 0.82, cloudCoverage: 0.35, cloudDensity: 0.45, cloudScale: 0.0002, cloudSpeed: 0.00004, cloudElevation: 0.5 }).forEach(([k, v]) => { if (sky.material.uniforms[k]) sky.material.uniforms[k].value = v; });
scene.add(sky);
const envSky = new Sky(); envSky.scale.setScalar(100); envSky.material.uniforms.skyGain = { value: 0.42 };
envSky.material.fragmentShader = sky.material.fragmentShader;
const envScene = new THREE.Scene(); envScene.add(envSky);
const envGround = new THREE.Mesh(new THREE.CircleGeometry(60, 24), new THREE.MeshBasicMaterial({ color: 0x5a6b48 })); envGround.rotation.x = -Math.PI / 2; envGround.position.y = -2; envScene.add(envGround);
let envRT = null, envSunY = -9;
const HAZE_DAY = new THREE.Color(0xc4d3df), HAZE_DUSK = new THREE.Color(0xe9b894), HAZE_NIGHT = new THREE.Color(0x141c30);
scene.fog = new THREE.FogExp2(HAZE_DAY.clone(), 0.0024);
function updateRealSky(day, sunDir) {
  sky.material.uniforms.sunPosition.value.copy(sunDir); envSky.material.uniforms.sunPosition.value.copy(sunDir);
  if (sky.material.uniforms.time) sky.material.uniforms.time.value = performance.now() * 0.001;
  sky.visible = day > 0.04 && GFX.level !== 'low'; sky.material.uniforms.skyGain.value = 0.18 + 0.26 * day;
  const f = scene.fog.color; if (day > 0.5) f.copy(HAZE_DUSK).lerp(HAZE_DAY, (day - 0.5) * 2); else f.copy(HAZE_NIGHT).lerp(HAZE_DUSK, day * 2);
  scene.fog.density = 0.0021 + 0.001 * (1 - day);
  if (Math.abs(sunDir.y - envSunY) > (GFX.level === 'low' ? 0.2 : 0.04)) { // 하늘이 바뀌면 주변광(반사)도 새로 굽는다
    envSunY = sunDir.y; envSky.material.uniforms.skyGain.value = 0.05 + 0.07 * day;
    const rt = pmrem.fromScene(envScene, 0, 0.1, 200); if (envRT) envRT.dispose(); envRT = rt; scene.environment = rt.texture;
  }
}
// ---- 후처리: AO(구석 그림자) + 다중 샘플 안티앨리어싱 ----
let composer = null, gtao = null;
function setupComposer() {
  const w = window.innerWidth, h = window.innerHeight, pr = renderer.getPixelRatio();
  const rt = new THREE.WebGLRenderTarget(w * pr, h * pr, { type: THREE.HalfFloatType, samples: 4 });
  composer = new EffectComposer(renderer, rt); composer.setPixelRatio(pr); composer.setSize(w, h);
  composer.addPass(new RenderPass(scene, camera));
  gtao = new GTAOPass(scene, camera, w, h); gtao.output = GTAOPass.OUTPUT.Default; gtao.blendIntensity = 0.9;
  gtao.updateGtaoMaterial({ radius: 0.55, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 12, distanceFallOff: 1.0, screenSpaceRadius: false });
  gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, radiusExponent: 1, rings: 2, samples: 12 });
  composer.addPass(gtao); composer.addPass(new OutputPass());
}
window.addEventListener('resize', () => { if (composer) composer.setSize(window.innerWidth, window.innerHeight); });
function applyGfx(level, quiet) {
  GFX.level = level;
  const shadows = level !== 'low';
  if (renderer.shadowMap.enabled !== shadows) { renderer.shadowMap.enabled = shadows; sun.castShadow = shadows; scene.traverse(o => { if (o.material) o.material.needsUpdate = true; }); }
  const ms = level === 'high' ? DEVICE.shadowHigh : DEVICE.shadowMid; if (sun.shadow.mapSize.x !== ms) { sun.shadow.mapSize.set(ms, ms); if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } }
  // 태블릿: 가볍게·보통은 화소 비율 1(아이패드 1180×820 그대로), 실사도 1.5까지만
  renderer.setPixelRatio(level === 'low' ? Math.min(1, window.devicePixelRatio) : Math.min(window.devicePixelRatio, DEVICE.mobile ? (level === 'high' ? 1.5 : 1) : (level === 'high' ? 1.75 : 1.25)));
  if (level === 'high' && !composer) setupComposer();
  if (composer) composer.setSize(window.innerWidth, window.innerHeight);
  const b = document.getElementById('bGfx'); if (b) b.textContent = { high: '🎨 실사', mid: '🎨 보통', low: '🎨 가볍게' }[level];
  if (!quiet) toast({ high: '🎨 그래픽: 실사 (구석 그림자·고해상도 그림자)', mid: '🎨 그래픽: 보통', low: '🎨 그래픽: 가볍게 (그림자 끔)' }[level], '');
}
// 카메라가 멀어질수록 near 를 늘려 깊이 정밀도를 확보(얇은 면 지직거림 방지)
function tuneNear() {
  if (typeof FP !== 'undefined' && FP.on) return;
  const d = camera.position.distanceTo(controls.target), nn = Math.min(12, Math.max(0.5, d * 0.05));
  if (Math.abs(nn - camera.near) / camera.near > 0.05) { camera.near = nn; camera.updateProjectionMatrix(); }
}
function renderScene() { tuneNear(); if (GFX.level === 'high' && composer && !document.hidden) composer.render(); else renderer.render(scene, camera); }

// ---- 물: 얕은 곳은 청록색, 깊은 곳은 짙은 파랑, 물가는 하얀 물거품 ----
const H_RES = 256, H_EXT = 200; const hData = new Uint16Array(H_RES * H_RES);
const hTex = new THREE.DataTexture(hData, H_RES, H_RES, THREE.RedFormat, THREE.HalfFloatType); hTex.magFilter = hTex.minFilter = THREE.LinearFilter; hTex.needsUpdate = true;
function updateWaterDepth() {
  for (let j = 0; j < H_RES; j++) for (let i = 0; i < H_RES; i++) {
    const x = (i / (H_RES - 1) - 0.5) * H_EXT * 2, z = (j / (H_RES - 1) - 0.5) * H_EXT * 2;
    hData[j * H_RES + i] = THREE.DataUtils.toHalfFloat((Math.abs(x) < HALF && Math.abs(z) < HALF) ? groundH(x, z) : -1.5);
  }
  hTex.needsUpdate = true;
}
const waterU = { uH: { value: hTex }, uExt: { value: H_EXT }, uWY: { value: WATER_Y }, uT: { value: 0 } };
MAT.water.onBeforeCompile = sh => {
  Object.assign(sh.uniforms, waterU);
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWP; uniform sampler2D uH; uniform float uExt; uniform float uWY; uniform float uT;
float wN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); float a = fract(sin(dot(i, vec2(127.1,311.7)))*43758.5); float b = fract(sin(dot(i+vec2(1,0), vec2(127.1,311.7)))*43758.5); float c = fract(sin(dot(i+vec2(0,1), vec2(127.1,311.7)))*43758.5); float d = fract(sin(dot(i+vec2(1,1), vec2(127.1,311.7)))*43758.5); return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }`)
    .replace('#include <color_fragment>', `#include <color_fragment>
  vec2 huv = vWP.xz / (uExt * 2.0) + 0.5; float gh = texture2D(uH, huv).r; float dep = max(0.0, uWY - gh);
  float sh = smoothstep(0.0, 0.42, dep);
  vec3 shallow = mix(vec3(0.36, 0.72, 0.68), diffuseColor.rgb, 0.25);
  diffuseColor.rgb = mix(shallow, diffuseColor.rgb * vec3(0.72, 0.85, 0.95), sh);
  float fo = (1.0 - smoothstep(0.0, 0.06, dep)) * (0.55 + 0.45 * wN(vWP.xz * 6.0 + vec2(uT * 0.6, uT * 0.4)));
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.94, 0.97, 0.98), clamp(fo, 0.0, 0.85));
  diffuseColor.a *= mix(0.6, 0.96, sh);`);
};
MAT.water.customProgramCacheKey = () => 'water-depth';
MAT.water.needsUpdate = true;

// ---- 길가에 주차된 차 ----
const PARK_COLORS = [0xe9e9e6, 0xe9e9e6, 0xa8adb3, 0x1f2226, 0x6d7176, 0x6d7176, 0x9e2a2b, 0x2d4f7c, 0xb9a98c, 0x3b5d46];
const PARK_C = PARK_COLORS.map(c => new THREE.Color(c));
let parked = [];
function rebuildParked() {
  for (const h of parked) removeModel(h); parked = [];
  if (!MODEL.v_sedan) return; let n = 0;
  for (const t of tiles) {
    if (t.type !== 'road' || t.bridge || (t.deco & 8) || n > DEVICE.parkCap) continue;
    const nbR = DIRS.map(([dx, dz]) => { const q = tileAt(t.i + dx, t.j + dz); return q && isDrive(q.type); });
    if (nbR.filter(Boolean).length >= 3) continue;                 // 교차로에는 세우지 않음
    DIRS.forEach(([dx, dz], d) => {
      const q = tileAt(t.i + dx, t.j + dz); if (!q || !(q.type === 'res' || q.type === 'com') || q.lvl < 2) return;
      if (nbR[d]) return;
      const along = dx !== 0 ? [0, 1] : [1, 0];                    // 도로 방향
      for (const s of [-0.48, 0.02, 0.5]) {
        const seed = (t.k * 7 + d * 13 + Math.round(s * 10) * 3) % 100; if (seed > (q.type === 'com' ? 62 : 45)) continue;
        const x = tileX(t.i) + dx * 0.56 + along[0] * s, z = tileZ(t.j) + dz * 0.56 + along[1] * s;
        const ry = along[0] ? (seed % 2 ? 0 : Math.PI) : (seed % 2 ? Math.PI / 2 : -Math.PI / 2);
        const base = ['v_sedan', 'v_sedan', 'v_hatch', 'v_suv'][seed % 4], name = MODEL[base + '@lo'] ? base + '@lo' : base;   // 세워 둔 차는 늘 가벼운 모델
        parked.push(addModel(name, placeMatrix(x, Math.max(0, landH(x, z)) + 0.07, z, ry), PARK_C[seed % PARK_C.length])); n++;
      }
    });
  }
}

// ---- 회전교차로 (네거리 장식) ----
function roundaboutKit(k, t, y0) {
  k.cyl(0.46, 0.46, 0.08, MAT.concrete, 0, y0, 0, 28); k.cyl(0.41, 0.41, 0.1, MAT.grassK || (MAT.grassK = (() => { const m = mat(0x6f8f48, { r: 0.95 }); m.name = 'Grass'; addSurface(m); return m; })()), 0, y0, 0, 28);
  for (let a = 0; a < 20; a++) { if (a % 2) continue; const ang = a / 20 * Math.PI * 2; k.box(0.18, 0.006, 0.035, MAT.line, Math.cos(ang) * 0.68, y0 + 0.002, Math.sin(ang) * 0.68, -ang + Math.PI / 2); }
}

// ---- 도로 세부: 정지선 · 진행 방향 화살표 · 맨홀 · 소화전 · 자전거 도로 ----
const RD = { hyd: mat(0xc2392e, { r: 0.5 }), man: mat(0x3a3c40, { r: 0.6, m: 0.6 }), bike: mat(0x4f9a5a, { r: 0.9 }), bikeW: mat(0xf2f2f2, { r: 0.7 }) };
function roadDetail(k, t, mask, cnt, straight, y0) {
  const h = (t.k * 2654435761) >>> 0, r = n => ((h >>> n) & 255) / 255;
  for (let d = 0; d < 4; d++) {
    if (!mask[d]) continue; const [dx, dz] = DIRS[d]; const horiz = dx !== 0;
    const rx = dz, rz = -dx;                                           // 들어오는 차로 쪽(오른쪽 통행)
    if (cnt >= 3 && !(t.deco & 16)) {
      k.box(horiz ? 0.05 : 0.6, 0.011, horiz ? 0.6 : 0.05, MAT.line, dx * 0.57 + rx * 0.33, y0, dz * 0.57 + rz * 0.33);
      const ax = dx * 0.4 + rx * 0.33, az = dz * 0.4 + rz * 0.33, ry = Math.atan2(-dx, -dz);
      k.box(0.03, 0.011, 0.14, MAT.line, ax, y0, az, ry);
      k.box(0.03, 0.011, 0.07, MAT.line, ax - dx * 0.07 + Math.cos(ry) * 0.02, y0, az - dz * 0.07 - Math.sin(ry) * 0.02, ry + 0.6);
      k.box(0.03, 0.011, 0.07, MAT.line, ax - dx * 0.07 - Math.cos(ry) * 0.02, y0, az - dz * 0.07 + Math.sin(ry) * 0.02, ry - 0.6);
    }
  }
  if (r(3) < 0.3) k.cyl(0.07, 0.07, 0.012, RD.man, (r(5) - 0.5) * 0.6, y0, (r(9) - 0.5) * 0.6, 12);
  for (let d = 0; d < 4; d++) {
    if (mask[d] || r(11 + d) > 0.22) continue; const [dx, dz] = DIRS[d]; const s = (r(17) - 0.5) * 1.2;
    const x = dx * 0.8 + (dx ? 0 : s), z = dz * 0.8 + (dz ? 0 : s);
    k.cyl(0.03, 0.035, 0.1, RD.hyd, x, y0 + 0.03, z, 8); k.cyl(0.035, 0.035, 0.02, RD.hyd, x, y0 + 0.13, z, 8);
  }
  if ((t.deco & 32) && straight) {
    const horizRoad = mask[1] && mask[3];
    for (const sd of [-1, 1]) {
      if (horizRoad) { k.box(2, 0.012, 0.13, RD.bike, 0, y0, sd * 0.58); k.box(2, 0.013, 0.02, RD.bikeW, 0, y0, sd * 0.5); k.box(0.12, 0.014, 0.06, RD.bikeW, sd * 0.4, y0, sd * 0.58); }
      else { k.box(0.13, 0.012, 2, RD.bike, sd * 0.58, y0, 0); k.box(0.02, 0.013, 2, RD.bikeW, sd * 0.5, y0, 0); k.box(0.06, 0.014, 0.12, RD.bikeW, sd * 0.58, y0, sd * 0.4); }
    }
  }
}

// ---- 날씨: 비·눈 내리기, 겨울 눈 쌓임 ----
const WX = { kind: 'clear', n: 2600, t: 0 };
const wxGeo = new THREE.BufferGeometry(); const wxPos = new Float32Array(WX.n * 3), wxVel = new Float32Array(WX.n);
for (let q = 0; q < WX.n; q++) { wxPos[q * 3] = (Math.random() - 0.5) * 70; wxPos[q * 3 + 1] = Math.random() * 30; wxPos[q * 3 + 2] = (Math.random() - 0.5) * 70; wxVel[q] = 0.7 + Math.random() * 0.6; }
wxGeo.setAttribute('position', new THREE.BufferAttribute(wxPos, 3));
const wxMat = new THREE.PointsMaterial({ color: 0xffffff, size: 0.12, transparent: true, opacity: 0.85, depthWrite: false, sizeAttenuation: true });
const wxPts = new THREE.Points(wxGeo, wxMat); wxPts.frustumCulled = false; wxPts.visible = false; scene.add(wxPts);
const WX_INFO = { clear: '', rain: '🌧️ 비가 와요', snow: '🌨️ 눈이 와요', heavy: '⛈️ 큰비가 와요' };
function weatherDaily() {
  const se = MAPOPT.season, r = Math.random();
  const p = { spring: [0.16, 0], summer: [0.3, 0], autumn: [0.14, 0], winter: [0.06, 0.38] }[se] || [0.1, 0];
  const prev = WX.kind;
  WX.kind = r < p[1] ? 'snow' : r < p[1] + p[0] ? (se === 'summer' && Math.random() < 0.3 ? 'heavy' : 'rain') : 'clear';
  if (WX.kind !== prev && WX.kind !== 'clear') toast(`${WX_INFO[WX.kind]} ${WX.kind === 'snow' ? '길이 미끄러워 차가 천천히 다녀요.' : '레저 시설 손님이 줄어요.'}`, '');
  if (WX.kind === 'rain' || WX.kind === 'heavy') addEffect('tour', -10, 1, '비'); if (WX.kind === 'snow') addEffect('traffic', -4, 1, '눈');
}
function updateWeather(dt) {
  const target = MAPOPT.season === 'winter' ? (WX.kind === 'snow' ? 0.95 : 0.7) : 0;
  SNOW_U.value += (target - SNOW_U.value) * Math.min(1, dt * 0.6);
  const on = WX.kind !== 'clear' && GFX.level !== 'low'; wxPts.visible = on; if (!on) return;
  const snow = WX.kind === 'snow', heavy = WX.kind === 'heavy';
  wxMat.size = snow ? 0.13 : 0.05; wxMat.color.setHex(snow ? 0xffffff : 0xb8cde0); wxMat.opacity = snow ? 0.9 : 0.55;
  const tg = controls.target; wxPts.position.set(tg.x, 0, tg.z);
  const fall = (snow ? 1.4 : heavy ? 16 : 11) * dt; WX.t += dt;
  const cnt = snow ? WX.n : heavy ? WX.n : Math.floor(WX.n * 0.7);
  for (let q = 0; q < WX.n; q++) {
    if (q >= cnt) { wxPos[q * 3 + 1] = -50; continue; }
    wxPos[q * 3 + 1] -= fall * wxVel[q];
    if (snow) { wxPos[q * 3] += Math.sin(WX.t * 0.8 + q) * dt * 0.3; }
    if (wxPos[q * 3 + 1] < 0) { wxPos[q * 3 + 1] = 25 + Math.random() * 5; wxPos[q * 3] = (Math.random() - 0.5) * 70; wxPos[q * 3 + 2] = (Math.random() - 0.5) * 70; }
  }
  wxGeo.attributes.position.needsUpdate = true;
}

// 가볍게 모드·태블릿: 화면을 만지거나 카메라가 움직이는 동안은 매 프레임, 가만히 있을 때는 초당 30번만 다시 그려요(게임 계산은 그대로)
// → 아이패드가 덜 뜨거워지고 배터리가 오래가요(수업 40분 내내)
let _lastDraw = 0, _lastTouch = 0; const _camPrev = new THREE.Vector3();
['pointerdown', 'pointermove', 'wheel', 'touchmove'].forEach(ev => window.addEventListener(ev, e => { if (ev !== 'pointermove' || e.buttons || e.pointerType === 'touch') _lastTouch = performance.now(); }, { passive: true }));
function shouldDraw() {
  if (GFX.level !== 'low' && !DEVICE.mobile) return true;
  const t = performance.now();
  const moving = _camPrev.distanceToSquared(camera.position) > 1e-6; _camPrev.copy(camera.position);
  if (moving || t - _lastTouch < 400) { _lastDraw = t; return true; }
  if (t - _lastDraw < 31) return false; _lastDraw = t; return true;
}
