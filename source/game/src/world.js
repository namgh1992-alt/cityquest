// ===================== 3D 엔진 · 에셋 · 지형 =====================
import * as THREE from 'three';
import { MapControls } from 'three/addons/controls/MapControls.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { Sky } from 'three/addons/objects/Sky.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const V3 = THREE.Vector3;
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const pick = (r, arr) => arr[Math.floor(r() * arr.length) % arr.length];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const idxOf = (i, j) => j * N + i;
const tileX = i => (i - N / 2 + 0.5) * T;
const tileZ = j => (j - N / 2 + 0.5) * T;
const HALF = N * T / 2;

// ---------- renderer / scene ----------
const view = document.getElementById('view');
// ---------- 기기 프로필: 학교 태블릿(iPad 10세대 · A14 · RAM 4GB · 1180×820pt @2x)에 맞춰 가볍게 ----------
// iPadOS 사파리는 'Macintosh'로 자신을 알리므로 터치 지점 수로 아이패드를 가려내요. ?tablet 을 붙이면 PC에서도 같은 설정으로 시험할 수 있어요.
const DEVICE = (() => {
  const ua = navigator.userAgent, q = location.search;
  const ipad = /iPad/.test(ua) || (/Macintosh/.test(ua) && (navigator.maxTouchPoints || 0) > 0);   // 터치 되는 맥은 없어요
  const tablet = /[?&]tablet/.test(q) || ipad || (/Android/i.test(ua) && !/Mobile/i.test(ua));
  const phone = !tablet && /Mobi|iPhone|Android/i.test(ua);
  return { ipad, tablet, phone, mobile: tablet || phone,
    lodNear: tablet || phone ? 15 : 24,              // 카메라에서 이 거리보다 먼 차·기차는 가벼운 모델(@lo)
    carCap: tablet || phone ? { low: 45, mid: 70, high: 100 } : { low: 80, mid: 130, high: 170 },
    parkCap: tablet || phone ? 260 : 650,             // 길가 주차 차량 수
    shadowMid: tablet || phone ? 1024 : 2048, shadowHigh: tablet || phone ? 2048 : 4096,
    batch0: 256 };                                    // 재질별 BatchedMesh 처음 칸 수(모자라면 2배씩 늘어나요)
})();
// 아이패드(애플 GPU)는 타일 기반이라 MSAA가 싸요 → 화소 비율 1에서 안티앨리어싱을 켜 둬요
const renderer = new THREE.WebGLRenderer({ antialias: !/gfx=low/.test(location.search) && (DEVICE.ipad || ((navigator.hardwareConcurrency || 4) > 4 && (navigator.deviceMemory || 8) > 4 && !DEVICE.mobile)), powerPreference: 'high-performance', stencil: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, DEVICE.mobile ? 1 : 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.92;
view.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const SKY_DAY = new THREE.Color(0x9fd3ff), SKY_DUSK = new THREE.Color(0xffb38a), SKY_NIGHT = new THREE.Color(0x101a36);
scene.background = SKY_DAY.clone();
scene.fog = new THREE.Fog(scene.background, 170, 380);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.4;

const camera = new THREE.PerspectiveCamera(34, window.innerWidth / window.innerHeight, 0.5, 600);
camera.position.set(28, 38, 40);
const controls = new MapControls(camera, renderer.domElement);
controls.enableDamping = true; controls.dampingFactor = 0.08;
controls.maxPolarAngle = 1.36; controls.minPolarAngle = 0.2;
controls.minDistance = 6; controls.maxDistance = 150;
controls.zoomToCursor = true;
controls.mouseButtons = { LEFT: THREE.MOUSE.PAN, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.ROTATE };
controls.touches = { ONE: THREE.TOUCH.PAN, TWO: THREE.TOUCH.DOLLY_ROTATE };

const hemi = new THREE.HemisphereLight(0xdbe6f0, 0x5d6b4c, 0.55);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff1dc, 3.0);
sun.castShadow = true;
sun.shadow.mapSize.set(DEVICE.shadowHigh, DEVICE.shadowHigh);
Object.assign(sun.shadow.camera, { left: -54, right: 54, top: 54, bottom: -54, near: 1, far: 240 });
sun.shadow.normalBias = 0.04; sun.shadow.bias = -0.0004; sun.shadow.intensity = 0.72;
scene.add(sun, sun.target);
window.addEventListener('resize', () => { camera.aspect = window.innerWidth / window.innerHeight; camera.updateProjectionMatrix(); renderer.setSize(window.innerWidth, window.innerHeight); pMat.uniforms.uScale.value = window.innerHeight * 0.5; });

// ---------- textures ----------
function canvasTex(w, h, draw, repeat = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t;
}
const waterNormal = canvasTex(256, 256, (g, w, h) => {
  const img = g.createImageData(w, h); const H = (x, y) => Math.sin(x * 0.098) * Math.cos(y * 0.074) + Math.sin((x + y) * 0.049) * 0.8 + Math.sin(x * 0.294 - y * 0.221) * 0.3;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = H(x + 1, y) - H(x - 1, y), dy = H(x, y + 1) - H(x, y - 1); const n = new V3(-dx, -dy, 1.3).normalize(); const k = (y * w + x) * 4;
    img.data[k] = (n.x * .5 + .5) * 255; img.data[k + 1] = (n.y * .5 + .5) * 255; img.data[k + 2] = (n.z * .5 + .5) * 255; img.data[k + 3] = 255;
  }
  g.putImageData(img, 0, 0);
});
waterNormal.colorSpace = THREE.NoColorSpace; waterNormal.repeat.set(6, 6);
function emojiTex(emoji, bg = null, size = 128) {
  return canvasTex(size, size, (g) => {
    if (bg) { g.fillStyle = bg; g.beginPath(); g.arc(size / 2, size / 2, size * 0.46, 0, 7); g.fill(); g.lineWidth = size * 0.05; g.strokeStyle = '#fff'; g.stroke(); }
    g.font = `${size * 0.56}px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(emoji, size / 2, size * 0.54);
  }, false);
}

// ---------- simple materials for procedural parts ----------
const MC = {};
function mat(color, o = {}) {
  const key = color + '|' + JSON.stringify(o);
  if (MC[key]) return MC[key];
  const m = new THREE.MeshStandardMaterial({ color, roughness: o.r ?? 0.85, metalness: o.m ?? 0, flatShading: !!o.flat });
  if (o.op) { m.transparent = true; m.opacity = o.op; m.depthWrite = false; }
  if (o.vc) m.vertexColors = true;
  return MC[key] = m;
}
const nightMats = [];
const MAT = {
  asphalt: mat(0x3b4048, { r: 0.92 }), sidewalk: mat(0xc9ccd2), line: mat(0xf4f4f4, { r: 0.6 }), yline: mat(0xf2c230, { r: 0.6 }),
  white: mat(0xf2f2f2), concrete: mat(0xb7bcc4), gravel: mat(0x9d968a), sleeper: mat(0x6b5a4a), rail: mat(0x9aa3ad, { r: 0.3, m: 0.8 }),
  water: new THREE.MeshStandardMaterial({ color: 0x2a78bf, roughness: 0.22, metalness: 0.0, envMapIntensity: 0.35, normalMap: waterNormal, normalScale: new THREE.Vector2(0.5, 0.5), transparent: true, opacity: 0.9 }),
};
const ZMAT = { res: mat(ZONES.res.color), com: mat(ZONES.com.color), ind: mat(ZONES.ind.color) };
const ZFILL = { res: mat(ZONES.res.color, { op: 0.55 }), com: mat(ZONES.com.color, { op: 0.55 }), ind: mat(ZONES.ind.color, { op: 0.55 }) };

// ---------- geometry kit (for roads/rails/markers merged into one layer) ----------
class Kit {
  constructor() { this.map = new Map(); }
  add(geo, m, x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0, s = null) {
    let g = geo.index ? geo.toNonIndexed() : geo.clone(); g.clearGroups();
    g.applyMatrix4(new THREE.Matrix4().compose(new V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), s || new V3(1, 1, 1)));
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal'].includes(k)) g.deleteAttribute(k);
    if (!this.map.has(m)) this.map.set(m, []);
    this.map.get(m).push(g); geo.dispose(); return this;
  }
  box(w, h, d, m, x = 0, y = 0, z = 0, ry = 0) { const sg = v => v > 0.3 ? Math.ceil(v / 0.25) : 1; return this.add(new THREE.BoxGeometry(w, h, d, sg(w), 1, sg(d)), m, x, y + h / 2, z, ry); }
  cyl(rt, rb, h, m, x = 0, y = 0, z = 0, seg = 10) { return this.add(new THREE.CylinderGeometry(rt, rb, h, seg), m, x, y + h / 2, z); }
  take(other, ox, oz, deform) {
    for (const [m, list] of other.map) for (const g of list) {
      const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) { const x = p.getX(i) + ox, z = p.getZ(i) + oz; p.setXYZ(i, x, p.getY(i) + (deform ? deform(x, z) : 0), z); }
      if (!this.map.has(m)) this.map.set(m, []); this.map.get(m).push(g);
    }
  }
  build(shadow = true) {
    const grp = new THREE.Group();
    for (const [m, list] of this.map) {
      if (!list.length) continue;
      const geo = list.length > 1 ? mergeGeometries(list) : list[0];
      if (list.length > 1) list.forEach(g => g.dispose());
      geo.computeVertexNormals();
      const mesh = new THREE.Mesh(geo, m); mesh.castShadow = shadow && !m.transparent; mesh.receiveShadow = true; grp.add(mesh);
    }
    return grp;
  }
}

// =========================================================== ASSETS (Blender GLB → BatchedMesh)
const MODEL = {};        // name -> { parts:[{mat, geo}], top, emit }
const GMAT = {};         // material name -> material
// 차체 위에 얇게 붙인 부품(검은 테·몰딩·램프·LED)은 깊이를 조금 앞으로, 유리는 조금 뒤로 → 멀리서 지직거림(z-fighting) 방지
const DECAL_MATS = /^(CarbonBlk|TrimBlack|WellBlack|ChromeDark|LampHouse|LampGlass|DRL|HeadLED|TailRed|TailDark|LightRed|Amber|LEDAmber|Plate|GlassDark|Sign_Blue)$/;
function decalOffset(m) {
  if (DECAL_MATS.test(m.name)) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -6; }
  else if (/^(CarGlass|GlassTint)$/.test(m.name)) { m.polygonOffset = true; m.polygonOffsetFactor = 2; m.polygonOffsetUnits = 6; }
}
const BATCH = {};        // material name -> {bm, geoIds:Map, active, max}
const batchRoot = new THREE.Group(); scene.add(batchRoot);
const PAINT_COLORS = [0xf2f2f2, 0x22252b, 0x9aa3ad, 0xc0392b, 0x2f5fb3, 0x1f7a5a, 0xe8c547, 0x7a2f3a, 0x5b6b7a, 0xf08a3c, 0x3a3f8f, 0xb8c2cc].map(c => new THREE.Color(c));

// ---- 표면 질감(벽돌·기와·콘크리트·아스팔트·나무·잔디 등): UV 없이 월드 좌표 삼면 투영으로 그린다
const SNOW_U = { value: 0 };
const SURF_KIND = n => /^Brick/.test(n) ? 1 : /^(Plaster|Stone|White$)/.test(n) ? 2 : /^(Concrete|Granite)/.test(n) ? 3 : /^(Roof_|Giwa)/.test(n) ? 4 : n === 'Asphalt' ? 5
  : /^(Paving|Gravel|Sand|Bunker)/.test(n) ? 6 : /^Wood/.test(n) ? 7 : /^(Grass|Lawn|Field|Turf|Hedge)/.test(n) ? 8 : /^(Metal|Steel|Container)/.test(n) ? 9 : /^Glass/.test(n) ? 10 : /^Soil/.test(n) ? 11 : 0;
const SURF_GLSL = `
varying vec3 vTp; varying vec3 vTn;
float tpH(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float tpN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(tpH(i), tpH(i + vec2(1, 0)), f.x), mix(tpH(i + vec2(0, 1)), tpH(i + vec2(1, 1)), f.x), f.y); }
float tpF(vec2 p){ return tpN(p) * 0.6 + tpN(p * 2.7) * 0.3 + tpN(p * 7.1) * 0.1; }
float surf(vec3 p, vec3 n){
  vec3 a = abs(n); bool top = a.y > 0.6; vec2 uv = top ? p.xz : vec2(a.x > a.z ? p.z : p.x, p.y);
  float k = 1.0;
#if SURF == 1
  if (top) return 0.95 + 0.1 * tpF(p.xz * 9.0);
  float row = floor(uv.y / 0.036); vec2 c = vec2(floor(uv.x / 0.092 + mod(row, 2.0) * 0.5), row);
  float bx = fract(uv.x / 0.092 + mod(row, 2.0) * 0.5), by = fract(uv.y / 0.036);
  float mortar = max(1.0 - smoothstep(0.0, 0.07, bx) * smoothstep(1.0, 0.93, bx), 1.0 - smoothstep(0.0, 0.14, by) * smoothstep(1.0, 0.86, by));
  k = mix(0.86 + 0.22 * tpH(c), 1.28, mortar) * (0.94 + 0.08 * tpF(uv * 30.0));
#elif SURF == 2
  k = 0.955 + 0.07 * tpF(uv * 7.0) + 0.03 * tpN(uv * 60.0);
  if (!top) k *= 0.97 + 0.03 * smoothstep(0.0, 0.02, fract(uv.y / 0.3));
#elif SURF == 3
  vec2 g = fract(uv / (top ? vec2(0.42) : vec2(0.32, 0.3)));
  float j = 1.0 - smoothstep(0.0, 0.015, g.x) * smoothstep(1.0, 0.985, g.x) * smoothstep(0.0, 0.02, g.y) * smoothstep(1.0, 0.98, g.y);
  k = (0.93 + 0.1 * tpF(uv * 5.0) + 0.04 * tpN(uv * 70.0)) * (1.0 - 0.16 * j);
#elif SURF == 4
  vec2 ruv = vec2(dot(p.xz, normalize(vec2(n.z, -n.x) + 1e-4)), p.y / max(0.25, a.y) + dot(p.xz, n.xz) * 0.0);
  float rr = fract(p.y / 0.045 + dot(p.xz, n.xz) * 8.0 * 0.0);
  float cc = fract((a.x > a.z ? p.z : p.x) / 0.07 + floor(p.y / 0.045) * 0.5);
  k = (0.8 + 0.22 * smoothstep(0.0, 0.85, rr)) * (0.94 + 0.08 * smoothstep(0.0, 0.08, cc) * smoothstep(1.0, 0.92, cc)) * (0.92 + 0.12 * tpH(floor(vec2(cc + p.x * 13.0, p.y / 0.045))));
  if (a.y > 0.98) k = 0.95 + 0.08 * tpF(p.xz * 8.0);
#elif SURF == 5
  k = 0.9 + 0.12 * tpF(p.xz * 1.3) + 0.09 * (tpH(floor(p.xz * 90.0)) - 0.5) - 0.06 * smoothstep(0.6, 0.9, tpF(p.xz * 0.7 + 3.0));
#elif SURF == 6
  vec2 g = fract(uv / 0.16 + vec2(floor(uv.y / 0.16) * 0.5, 0.0));
  float j = 1.0 - smoothstep(0.0, 0.05, g.x) * smoothstep(1.0, 0.95, g.x) * smoothstep(0.0, 0.05, g.y) * smoothstep(1.0, 0.95, g.y);
  k = (0.9 + 0.16 * tpH(floor(uv / 0.16 + vec2(floor(uv.y / 0.16) * 0.5, 0.0)))) * (1.0 - 0.2 * j) * (0.96 + 0.06 * tpN(uv * 40.0));
#elif SURF == 7
  float pl = top ? p.x : uv.y; float f = fract(pl / 0.06);
  float seam = 1.0 - smoothstep(0.0, 0.06, f) * smoothstep(1.0, 0.94, f);
  k = (0.88 + 0.18 * tpH(vec2(floor(pl / 0.06), 1.0))) * (0.9 + 0.14 * tpN(vec2((top ? p.z : uv.x) * 3.0, pl * 120.0))) * (1.0 - 0.25 * seam);
#elif SURF == 8
  k = 0.82 + 0.28 * tpF(p.xz * 2.2) + 0.1 * (tpN(p.xz * 45.0) - 0.5);
#elif SURF == 9
  k = 0.93 + 0.07 * tpN(vec2((a.x > a.z ? p.z : p.x) * 160.0, p.y * 6.0)) + 0.05 * tpF(uv * 4.0);
#elif SURF == 10
  k = 0.82 + 0.36 * smoothstep(0.15, 0.95, fract((p.y + (a.x > a.z ? p.z : p.x) * 0.45) / 2.2)) + 0.05 * tpN(uv * 3.0);
#elif SURF == 11
  k = 0.85 + 0.25 * tpF(p.xz * 6.0) + 0.1 * (tpH(floor(p.xz * 70.0)) - 0.5);
#endif
  return k;
}`;
function addSurface(m) {
  const kind = SURF_KIND(m.name); if (!kind) return;
  m.defines = Object.assign(m.defines || {}, { SURF: kind });
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vTp; varying vec3 vTn;')
      .replace('#include <project_vertex>', `#include <project_vertex>
  vec4 tpw = vec4(transformed, 1.0); vec3 tpn = objectNormal;
  #ifdef USE_BATCHING
  tpw = batchingMatrix * tpw; tpn = mat3(batchingMatrix) * tpn;
  #endif
  #ifdef USE_INSTANCING
  tpw = instanceMatrix * tpw; tpn = mat3(instanceMatrix) * tpn;
  #endif
  vTp = (modelMatrix * tpw).xyz; vTn = normalize(mat3(modelMatrix) * tpn);`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n' + SURF_GLSL)
      .replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb *= surf(vTp, normalize(vTn));\n  { vec3 sn = normalize(vTn); float sf = 1.0;\n  #if SURF == 5\n  sf = 0.12;\n  #elif SURF == 6\n  sf = 0.55;\n  #endif\n  float sk = sf * uSnow * smoothstep(0.55, 0.9, sn.y) * (0.75 + 0.25 * tpN(vTp.xz * 3.0)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.93, 0.95, 0.97), clamp(sk, 0.0, 1.0)); }');
    sh.uniforms.uSnow = SNOW_U; sh.fragmentShader = 'uniform float uSnow;\n' + sh.fragmentShader;
  };
  m.customProgramCacheKey = () => 'surf' + kind;
}
function tuneMaterial(m) {
  addSurface(m);
  m.side = THREE.DoubleSide;
  const n = m.name;
  if (/^Glass/.test(n)) { m.metalness = 0.35; m.roughness = 0.12; }
  if (/Lit$/.test(n)) { m.emissive = new THREE.Color(0xffd48a); m.emissiveIntensity = 0; nightMats.push({ mat: m, k: n.startsWith('GlassBlue') || n.startsWith('GlassTeal') || n.startsWith('GlassSilver') || n.startsWith('GlassGold') ? 0.75 : 1.1 }); }
  if (n === 'Lamp') { m.emissive = new THREE.Color(0xfff0c0); m.emissiveIntensity = 0; nightMats.push({ mat: m, k: 3 }); }
  if (/^Sign_/.test(n)) { m.emissive = m.color.clone(); m.emissiveIntensity = 0; nightMats.push({ mat: m, k: 0.8 }); }
  if (n === 'LightRed' || n === 'LightBlue') { m.emissive = m.color.clone(); m.emissiveIntensity = 0.9; }
  if (n === 'Water') { m.transparent = true; m.opacity = 0.85; m.roughness = 0.05; }
  if (n === 'Paint') { m.metalness = 0.45; m.roughness = 0.3; }
}
[['asphalt', 'Asphalt'], ['sidewalk', 'Paving'], ['gravel', 'Gravel'], ['concrete', 'Concrete'], ['sleeper', 'Wood']].forEach(([k, n]) => { MAT[k].name = n; addSurface(MAT[k]); });
const ASSET_STATE = { ok: false, err: null };
function loadAssets(onProgress) {
  // GLB 루트마다 재질별로 합친 형상을 MODEL 에 넣어요(같은 이름이면 나중 것이 덮어써요: 차량 GLB 의 v_911c 가 기존 것을 대신해요)
  const collect = (g) => {
    g.scene.updateMatrixWorld(true);
    for (const root of g.scene.children) {
      const parts = new Map(); const box = new THREE.Box3();
      root.traverse(o => {
        if (!o.isMesh) return;
        const geo = o.geometry.clone();
        for (const an of ['position', 'normal']) { const at = geo.attributes[an]; if (at && (!(at.array instanceof Float32Array) || at.normalized || at.isInterleavedBufferAttribute)) { const f = new Float32Array(at.count * 3); for (let q = 0; q < at.count; q++) { f[q * 3] = at.getX(q); f[q * 3 + 1] = at.getY(q); f[q * 3 + 2] = at.getZ(q); } geo.setAttribute(an, new THREE.BufferAttribute(f, 3)); } }
        geo.applyMatrix4(o.matrixWorld);
        for (const k of Object.keys(geo.attributes)) if (!['position', 'normal'].includes(k)) geo.deleteAttribute(k);
        if (!geo.index) geo.setIndex([...Array(geo.attributes.position.count).keys()]);
        const m = o.material; if (!GMAT[m.name]) { GMAT[m.name] = m; tuneMaterial(m); decalOffset(m); }
        if (!parts.has(m.name)) parts.set(m.name, []); parts.get(m.name).push(geo);
        geo.computeBoundingBox(); box.union(geo.boundingBox);
      });
      const list = [];
      for (const [mn, geos] of parts) list.push({ mat: mn, geo: geos.length > 1 ? mergeGeometries(geos) : geos[0] });
      let emit = []; try { emit = root.userData.emit ? JSON.parse(root.userData.emit) : []; } catch (e) { }
      MODEL[root.name] = { parts: list, top: box.max.y, emit };
    }
  };
  const finish = () => {
    const vtx = {}, idx = {};
    for (const M of Object.values(MODEL)) for (const p of M.parts) { vtx[p.mat] = (vtx[p.mat] || 0) + p.geo.attributes.position.count; idx[p.mat] = (idx[p.mat] || 0) + p.geo.index.count; }
    for (const mn of Object.keys(vtx)) {
      const max = DEVICE.batch0;   // 처음엔 작게(메모리 절약) — addModel 에서 모자라면 2배씩 늘려요
      const bm = new THREE.BatchedMesh(max, vtx[mn] + 64, idx[mn] + 64, GMAT[mn]);
      bm.castShadow = !/^Glass|Water/.test(mn) || /Lit$/.test(mn) === false; bm.receiveShadow = true; bm.frustumCulled = false; bm.perObjectFrustumCulled = true;
      if (mn === 'Water') bm.castShadow = false;
      batchRoot.add(bm); BATCH[mn] = { bm, geoIds: new Map(), active: 0, max };
    }
    for (const [name, M] of Object.entries(MODEL)) for (const p of M.parts) p.gid = BATCH[p.mat].bm.addGeometry(p.geo);
    ASSET_STATE.ok = true;
  };
  const b64ToBuf = (s) => fetch('data:application/octet-stream;base64,' + s).then(r => r.arrayBuffer()).catch(() => { const bin = atob(s); const buf = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i); return buf.buffer; });
  const parse = (ab) => new Promise((res, rej) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parse(ab, '', res, rej));
  if (onProgress) onProgress(0.1);
  return import('./city_glb.js').then(mod => { if (onProgress) onProgress(0.5); return b64ToBuf(mod.default); }).then(parse).then(g => { collect(g); if (onProgress) onProgress(0.75); })
    // 차량 GLB(KTX-I·포르쉐 911·원거리 차량)는 따로 받아요. 없거나 실패해도 게임은 기존 모델로 돌아가요
    .then(() => import('./veh_glb.js').then(mod => b64ToBuf(mod.default)).then(parse).then(collect).catch(e => console.warn('veh_glb', e)))
    .then(() => { if (onProgress) onProgress(0.95); finish(); })
    .catch(err => { ASSET_STATE.err = err; throw err; });
}
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = new V3(1, 1, 1), _p = new V3(), _e = new THREE.Euler();
function placeMatrix(x, y, z, ry = 0, sy = 1, s = 1) { _q.setFromEuler(_e.set(0, ry, 0)); _s.set(s, sy * s, s); _p.set(x, y, z); return _m4.compose(_p, _q, _s); }
const WHITE_C = new THREE.Color(1, 1, 1);
// 태블릿에서는 숲·가로수 나무를 늘 가벼운 모델로(나무가 화면 삼각형의 절반 가까이를 차지해요)
const LO_ALWAYS = new Set(DEVICE.mobile ? ['tree', 'tree2', 'tree3'] : []);
function addModel(name, mtx, color = null) {
  if (LO_ALWAYS.has(name) && MODEL[name + '@lo']) name += '@lo';
  const M = MODEL[name]; if (!M) return null;
  const h = [];
  for (const p of M.parts) {
    const B = BATCH[p.mat];
    if (B.active + 1 > B.max) { B.max *= 2; B.bm.setInstanceCount(B.max); }
    const id = B.bm.addInstance(p.gid); B.active++;
    B.bm.setMatrixAt(id, mtx);
    if (p.mat === 'Paint') B.bm.setColorAt(id, color || PAINT_COLORS[0]); else if (B.bm._colorsTexture) B.bm.setColorAt(id, WHITE_C);
    h.push([B, id]);
  }
  return h;
}
// 원거리 LOD: '<이름>@lo' 모델이 있으면 카메라에서 멀 때 가벼운 모델로 바꿔요(가까워지면 원래 모델). 경계에서 깜빡이지 않게 10% 여유를 둬요
function lodName(name, pos, cur) {
  const lo = name + '@lo'; if (!MODEL[lo]) return name;
  const near = DEVICE.lodNear * (cur === lo ? 0.9 : 1);
  return camera.position.distanceToSquared(pos) > near * near ? lo : name;
}
function setModelMatrix(h, mtx) { if (h) for (const [B, id] of h) B.bm.setMatrixAt(id, mtx); }
function removeModel(h) { if (h) for (const [B, id] of h) { B.bm.deleteInstance(id); B.active--; } }

// =========================================================== TERRAIN
const HN = N + 1;
const HC = new Float32Array(HN * HN);           // corner heights
const cI = (i, j) => j * HN + i;
const WATER = new Set();                         // water tile indices (dynamic)
let MAPOPT = { river: 'meander', relief: 'hills', forest: 'mid', season: 'spring', mountain: 1 };
function hash2(x, y) { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); }
function vnoise(x, y) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi), b = hash2(xi + 1, yi), c = hash2(xi, yi + 1), d = hash2(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; }
function fbm(x, y) { let s = 0, a = 0.5, f = 1; for (let o = 0; o < 4; o++) { s += a * vnoise(x * f, y * f); a *= 0.5; f *= 2.03; } return s; }

// river centre line (world x as function of world z) for each style
function riverDefs() {
  const R = MAPOPT.river; const out = [];
  if (R === 'meander') out.push({ axis: 'z', c: z => 13 + 3.6 * Math.sin(z * 0.2), w: 1.9 });
  if (R === 'wide') out.push({ axis: 'z', c: z => 12 + 2.0 * Math.sin(z * 0.12), w: 3.1 });
  if (R === 'two') { out.push({ axis: 'z', c: z => 13 + 3.0 * Math.sin(z * 0.18), w: 1.9 }); out.push({ axis: 'x', c: x => -14 + 2.2 * Math.sin(x * 0.3), w: 0.95, x1: 13 }); }
  if (R === 'lake') out.push({ axis: 'lake', cx: 13, cz: -12, r: 7.5 }, { axis: 'x', c: x => -12 + 1.5 * Math.sin(x * 0.4), w: 0.95, x1: 7, x0: -60, tail: true });
  return out;
}
function riverDepthAt(x, z) { // 0..1 how much "river" at world point (used outside the grid and for initial tiles)
  let best = 0;
  for (const r of riverDefs()) {
    let d;
    if (r.axis === 'z') d = Math.abs(x - r.c(z)) / (r.w * T / 2 + 0.01) * 1.0;
    else if (r.axis === 'x') { if (r.x1 !== undefined && x > r.x1 + 1) continue; d = Math.abs(z - r.c(x)) / (r.w * T / 2 + 0.01); }
    else d = Math.hypot(x - r.cx, z - r.cz) / r.r;
    best = Math.max(best, 1 - smooth(0.75, 1.15, d));
  }
  return best;
}
function genTerrain(seed = 7) {
  HC.fill(0); WATER.clear();
  const amp = { flat: 0, hills: 1.5, mountain: 3 }[MAPOPT.relief];
  if (amp) for (let j = 0; j < HN; j++) for (let i = 0; i < HN; i++) {
    const x = (i - N / 2) * T, z = (j - N / 2) * T;
    const edge = Math.max(Math.abs(x), Math.abs(z)) / HALF;      // 0 centre → 1 edge
    const n = fbm(x * 0.06 + seed, z * 0.06 - seed);
    const h = smooth(0.62, 1.0, edge) * Math.max(0, n - 0.36) * amp * 4;
    HC[cI(i, j)] = Math.round(h * 2) / 2;
  }
  NATURAL.clear();
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) if (riverDepthAt(tileX(i), tileZ(j)) > 0.5) {
    WATER.add(idxOf(i, j)); NATURAL.add(idxOf(i, j));
    for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) HC[cI(i + a, j + b)] = 0;
  }
}
function cornerH(i, j) { return HC[cI(clamp(i, 0, N), clamp(j, 0, N))]; }
function tileCorners(i, j) { return [cornerH(i, j), cornerH(i + 1, j), cornerH(i, j + 1), cornerH(i + 1, j + 1)]; }
function tileH(i, j) { const c = tileCorners(i, j); return (c[0] + c[1] + c[2] + c[3]) / 4; }
function tileFlat(i, j) { const c = tileCorners(i, j); return Math.max(...c) - Math.min(...c) < 0.02; }
// terrain height without water carving (roads/buildings)
function landH(x, z) {
  const u = clamp(x / T + N / 2, 0, N - 0.0001), v = clamp(z / T + N / 2, 0, N - 0.0001);
  const i = Math.floor(u), j = Math.floor(v); let fx = u - i, fz = v - j; fx = fx * fx * (3 - 2 * fx); fz = fz * fz * (3 - 2 * fz);
  const c = tileCorners(i, j);
  return c[0] * (1 - fx) * (1 - fz) + c[1] * fx * (1 - fz) + c[2] * (1 - fx) * fz + c[3] * fx * fz;
}
function waterCarve(x, z) {
  const u = x / T + N / 2, v = z / T + N / 2; const i = Math.floor(u), j = Math.floor(v);
  if (i < 0 || j < 0 || i >= N || j >= N || !WATER.has(idxOf(i, j))) return 0;
  const fx = u - i, fz = v - j;
  const isW = (a, b) => (a < 0 || b < 0 || a >= N || b >= N) ? true : WATER.has(idxOf(a, b));
  let e = 1;
  if (!isW(i - 1, j)) e = Math.min(e, fx); if (!isW(i + 1, j)) e = Math.min(e, 1 - fx);
  if (!isW(i, j - 1)) e = Math.min(e, fz); if (!isW(i, j + 1)) e = Math.min(e, 1 - fz);
  if (!isW(i - 1, j - 1)) e = Math.min(e, Math.hypot(fx, fz)); if (!isW(i + 1, j - 1)) e = Math.min(e, Math.hypot(1 - fx, fz));
  if (!isW(i - 1, j + 1)) e = Math.min(e, Math.hypot(fx, 1 - fz)); if (!isW(i + 1, j + 1)) e = Math.min(e, Math.hypot(1 - fx, 1 - fz));
  const mask = 0.7 * smooth(0.06, 0.42, e);
  if (NATURAL.has(idxOf(i, j))) return Math.min(mask, 0.7 * smooth(0.3, 0.8, riverDepthAt(x, z)) + 0.12 * smooth(0.25, 0.45, e));
  return mask;
}
const NATURAL = new Set();
// river banks: rocks, reeds, lily pads (instanced)
let bankDeco = [];
function buildBanks() {
  bankDeco.forEach(m => { scene.remove(m); m.dispose(); }); bankDeco = [];
  const dens = (typeof S !== 'undefined' && S && S.riverMode === 'eco') ? 2.2 : (S && S.riverMode === 'levee' ? 0.3 : 1);
  const r = rng(77), rock = new THREE.DodecahedronGeometry(0.16, 0), reed = new THREE.ConeGeometry(0.03, 0.55, 4), lily = new THREE.CylinderGeometry(0.12, 0.12, 0.01, 8);
  reed.translate(0, 0.27, 0);
  const R = new THREE.InstancedMesh(rock, mat(0x8a8780, { flat: true }), 900), Re = new THREE.InstancedMesh(reed, GMAT.LeafLight || mat(0x8fbf55), 1400), L = new THREE.InstancedMesh(lily, GMAT.Leaf || mat(0x4f9a3f), 300);
  let nr = 0, nre = 0, nl = 0; const o = new THREE.Object3D();
  for (const k of WATER) {
    const i = k % N, j = (k / N) | 0;
    for (let q = 0; q < 10 * dens; q++) {
      const x = tileX(i) + (r() - 0.5) * T, z = tileZ(j) + (r() - 0.5) * T; const c = waterCarve(x, z), h = groundH(x, z);
      if (c > 0.05 && c < 0.42 && nr < 900 && r() < 0.5) { o.position.set(x, h + 0.02, z); o.rotation.set(r() * 3, r() * 3, 0); const s = 0.5 + r() * 1.2; o.scale.set(s, s * 0.6, s); o.updateMatrix(); R.setMatrixAt(nr++, o.matrix); }
      else if (c > 0.02 && c < 0.3 && nre < 1400) for (let w = 0; w < 4; w++) { o.position.set(x + (r() - 0.5) * 0.3, h, z + (r() - 0.5) * 0.3); o.rotation.set((r() - 0.5) * 0.3, 0, (r() - 0.5) * 0.3); const s = 0.6 + r() * 0.8; o.scale.set(s, s, s); o.updateMatrix(); Re.setMatrixAt(nre++, o.matrix); }
      else if (c > 0.55 && nl < 300 && r() < 0.12) { o.position.set(x, WATER_Y + 0.02, z); o.rotation.set(0, r() * 6, 0); o.scale.set(1, 1, 1); o.updateMatrix(); L.setMatrixAt(nl++, o.matrix); }
    }
  }
  R.count = nr; Re.count = nre; L.count = nl; R.castShadow = Re.castShadow = true; R.receiveShadow = true;
  [R, Re, L].forEach(m => { scene.add(m); bankDeco.push(m); });
}
function groundH(x, z) { return landH(x, z) - waterCarve(x, z); }
const WATER_Y = -0.16;

// grid ground mesh
const SUB = 4;
const groundGeo = new THREE.PlaneGeometry(N * T, N * T, N * SUB, N * SUB); groundGeo.rotateX(-Math.PI / 2);
groundGeo.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(groundGeo.attributes.position.count * 3), 3));
const groundMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 });
groundMat.name = 'Grass'; addSurface(groundMat);
const ground = new THREE.Mesh(groundGeo, groundMat); ground.receiveShadow = true; scene.add(ground);
const GC = { locked: new THREE.Color(0x8a8f80), forestFloor: new THREE.Color(0x46663a), grass: new THREE.Color(), dirt: new THREE.Color(0x9c8158), rock: new THREE.Color(0x8d8a84), sand: new THREE.Color(0xd9c58e), snow: new THREE.Color(0xf4f7f9) };
function updateGround() {
  const p = groundGeo.attributes.position, col = groundGeo.attributes.color, c = new THREE.Color();
  const se = SEASONS[MAPOPT.season]; GC.grass.setHex(se.grass);
  for (let k = 0; k < p.count; k++) {
    const x = p.getX(k), z = p.getZ(k); const h = groundH(x, z); p.setY(k, h);
    const sl = Math.abs(landH(x + 0.3, z) - landH(x - 0.3, z)) + Math.abs(landH(x, z + 0.3) - landH(x, z - 0.3));
    const n = fbm(x * 0.15, z * 0.15);
    c.copy(GC.grass).multiplyScalar(0.88 + n * 0.25);
    if (sl > 0.12) c.lerp(se.snow ? GC.snow : GC.dirt, smooth(0.12, 0.5, sl) * 0.55);
    if (h > 2.6) c.lerp(se.snow ? GC.snow : GC.rock, smooth(2.6, 5, h) * 0.6);
    if (h < -0.03) c.lerp(GC.sand, smooth(-0.03, -0.12, h));
    const ti = Math.floor(x / T + N / 2), tj = Math.floor(z / T + N / 2);
    if (typeof tileLocked === 'function' && tileLocked(clamp(ti, 0, N - 1), clamp(tj, 0, N - 1))) { c.lerp(GC.locked, 0.28); c.multiplyScalar(0.82); }
    col.setXYZ(k, c.r, c.g, c.b);
  }
  p.needsUpdate = col.needsUpdate = true; groundGeo.computeVertexNormals(); groundGeo.computeBoundingSphere();
  try { updateWaterDepth(); } catch (e) { }
}
// outer terrain
let outer = null;
function buildOuter() {
  if (outer) { scene.remove(outer); outer.geometry.dispose(); }
  const S = 340, seg = 170; const g = new THREE.PlaneGeometry(S, S, seg, seg); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position; const col = new Float32Array(p.count * 3); const c = new THREE.Color();
  const amp = { flat: 5, hills: 18, mountain: 34 }[MAPOPT.relief] * MAPOPT.mountain;
  const se = SEASONS[MAPOPT.season];
  for (let k = 0; k < p.count; k++) {
    const x = p.getX(k), z = p.getZ(k);
    const d = Math.max(Math.abs(x), Math.abs(z)) - HALF;          // distance outside grid box
    let h;
    if (d <= 0) h = -0.4;
    else {
      const edgeH = landH(clamp(x, -HALF + 0.01, HALF - 0.01), clamp(z, -HALF + 0.01, HALF - 0.01));
      const rise = smooth(4, 55, d);
      const n = fbm(x * 0.018 + 3, z * 0.018 - 7), ridge = 1 - Math.abs(fbm(x * 0.01, z * 0.01) * 2 - 1);
      h = edgeH * (1 - smooth(0, 10, d)) + rise * (Math.pow(n, 1.6) * amp * 1.6 + ridge * amp * 0.5) + smooth(0, 30, d) * fbm(x * 0.08, z * 0.08) * 1.2;
      const rv = riverDepthAt(x, z); h = h * (1 - rv) - rv * 0.7;
      if (Math.abs(z - tileZ(HWY_ROW)) < 3.2 && x < -HALF) h = Math.min(h, 0.0) * 0 + Math.min(h, 0.02);   // highway corridor
    }
    p.setY(k, h);
    c.setHex(se.grass).multiplyScalar(0.72 + fbm(x * 0.05, z * 0.05) * 0.38); const pf = fbm(x * 0.02 + 5, z * 0.02); c.lerp(GC.forestFloor, smooth(0.45, 0.7, pf) * 0.6);
    if (h > amp * 0.55) c.lerp(se.snow ? GC.snow : GC.rock, smooth(amp * 0.55, amp * 0.85, h));
    if (h > amp * 0.85 && amp > 15) c.lerp(GC.snow, smooth(amp * 0.85, amp, h));
    if (h < -0.05) c.lerp(GC.sand, 0.8);
    col[k * 3] = c.r; col[k * 3 + 1] = c.g; col[k * 3 + 2] = c.b;
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  outer = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, flatShading: true }));
  outer.receiveShadow = true; scene.add(outer);
}
function outerH(x, z) { // approximate sample (for scatter)
  if (!outer) return 0; const S = 340, seg = 170; const p = outer.geometry.attributes.position;
  const i = clamp(Math.round((x + S / 2) / S * seg), 0, seg), j = clamp(Math.round((z + S / 2) / S * seg), 0, seg); return p.getY(j * (seg + 1) + i);
}
const waterPlane = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), MAT.water); waterPlane.rotation.x = -Math.PI / 2; waterPlane.position.y = WATER_Y; scene.add(waterPlane);

// outer forest (instanced, uses Blender leaf materials so seasons recolor them)
let forest = [];
function buildForest() {
  forest.forEach(m => { scene.remove(m); m.dispose(); }); forest = [];
  if (!ASSET_STATE.ok) return;
  const r = rng(11);
  const cnt = { low: 350, mid: 900, high: 1800 }[MAPOPT.forest];
  const trunk = new THREE.CylinderGeometry(0.07, 0.1, 0.8, 5); trunk.translate(0, 0.4, 0);
  const pine = new THREE.ConeGeometry(0.65, 1.8, 7); pine.translate(0, 1.55, 0);
  const round = new THREE.IcosahedronGeometry(0.75, 0); round.translate(0, 1.35, 0);
  const kinds = [[pine, GMAT.LeafDark], [round, GMAT.Leaf], [round, GMAT.LeafLight], [pine, GMAT.LeafDark]];
  const meshes = kinds.map(([g, m]) => new THREE.InstancedMesh(g, m, cnt));
  const tr = new THREE.InstancedMesh(trunk, GMAT.Trunk, cnt * 4);
  const counts = [0, 0, 0, 0]; let tc = 0; const o = new THREE.Object3D();
  for (let n = 0; n < cnt * 3 && tc < cnt * 3.5; n++) {
    const x = (r() - 0.5) * 300, z = (r() - 0.5) * 300; const d = Math.max(Math.abs(x), Math.abs(z)) - HALF;
    if (d < 2) continue;
    const h = outerH(x, z); if (h < 0.05) continue;
    const dens = fbm(x * 0.03 + 9, z * 0.03); if (dens < 0.42 + r() * 0.15) continue;
    if (h > { flat: 5, hills: 18, mountain: 34 }[MAPOPT.relief] * MAPOPT.mountain * 0.7) continue;
    const k = h > 6 ? (r() < 0.75 ? 0 : 3) : (r() * 4) | 0; if (counts[k] >= cnt) continue;
    const s = 0.8 + r() * 1.3; o.position.set(x, h - 0.05, z); o.rotation.y = r() * 6; o.scale.set(s, s * (0.9 + r() * 0.4), s); o.updateMatrix();
    meshes[k].setMatrixAt(counts[k]++, o.matrix); tr.setMatrixAt(tc++, o.matrix);
  }
  meshes.forEach((m, k) => { m.count = counts[k]; m.castShadow = true; m.receiveShadow = true; scene.add(m); forest.push(m); });
  tr.count = tc; tr.castShadow = true; scene.add(tr); forest.push(tr);
}
function applySeason() {
  const se = SEASONS[MAPOPT.season];
  const sc = (k, v) => { if (GMAT[k]) GMAT[k].color.setHex(v); };
  sc('Leaf', se.leaf[0]); sc('LeafLight', se.leaf[1]); sc('LeafDark', se.leaf[2]); sc('Blossom', se.blossom); sc('Autumn', se.autumn); sc('Hedge', se.hedge); sc('Grass', se.grass);
  if (GMAT.Lawn) GMAT.Lawn.color.copy(new THREE.Color(se.grass).offsetHSL(0, 0, 0.04)); sc('Field', se.snow ? 0xe8eef0 : 0x58ad4f);
  if (GMAT.Lawn_Park) GMAT.Lawn_Park.color.copy(new THREE.Color(se.grass).offsetHSL(0, 0, -0.02));
  updateGround(); buildOuter(); buildForest(); buildBanks();
}

// ---------- clouds ----------
const clouds = [];
(function () {
  const r = rng(5), cm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, transparent: true, opacity: 0.92, flatShading: true });
  for (let q = 0; q < 14; q++) {
    const k = new Kit();
    for (let p = 0; p < 5; p++) k.add(new THREE.IcosahedronGeometry(1.8 + r() * 1.8, 1), cm, (p - 2) * 2.1, r() * 0.8, (r() - 0.5) * 1.6);
    const c = k.build(false); c.children.forEach(m => m.castShadow = true);
    const ca = r() * Math.PI * 2, cd = 80 + r() * 50; c.position.set(Math.cos(ca) * cd, 38 + r() * 14, Math.sin(ca) * cd); c.userData.v = 0.6 + r() * 0.8;
    scene.add(c); clouds.push(c);
  }
})();

// ---------- particles ----------
const PMAX = 2000;
const pGeo = new THREE.BufferGeometry();
const pPos = new Float32Array(PMAX * 3), pCol = new Float32Array(PMAX * 3), pSize = new Float32Array(PMAX), pAlpha = new Float32Array(PMAX);
pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3)); pGeo.setAttribute('aColor', new THREE.BufferAttribute(pCol, 3));
pGeo.setAttribute('aSize', new THREE.BufferAttribute(pSize, 1)); pGeo.setAttribute('aAlpha', new THREE.BufferAttribute(pAlpha, 1));
const pMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, uniforms: { uScale: { value: window.innerHeight * 0.5 } },
  vertexShader: `attribute float aSize; attribute float aAlpha; attribute vec3 aColor; varying float vA; varying vec3 vC; uniform float uScale;
    void main(){ vA=aAlpha; vC=aColor; vec4 mv = modelViewMatrix*vec4(position,1.0); gl_PointSize = aSize * uScale / -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying float vA; varying vec3 vC; void main(){ float d=length(gl_PointCoord-0.5); float a=smoothstep(0.5,0.1,d)*vA; if(a<0.01) discard; gl_FragColor=vec4(vC,a); }`,
});
const points = new THREE.Points(pGeo, pMat); points.frustumCulled = false; scene.add(points);
const parts = []; for (let q = 0; q < PMAX; q++) parts.push({ life: 0 });
let pHead = 0;
function spawnP(x, y, z, vx, vy, vz, life, size, color, grow = 0.6, grav = 0) { const p = parts[pHead]; pHead = (pHead + 1) % PMAX; Object.assign(p, { x, y, z, vx, vy, vz, life, max: life, size, grow, grav, c: color }); }
function updateParticles(dt) {
  for (let q = 0; q < PMAX; q++) {
    const p = parts[q];
    if (p.life > 0) {
      p.life -= dt; p.vy -= p.grav * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.size += p.grow * dt;
      const t = p.life / p.max; pPos[q * 3] = p.x; pPos[q * 3 + 1] = p.y; pPos[q * 3 + 2] = p.z; pSize[q] = p.size; pAlpha[q] = Math.min(1, t * 2) * (p.c.a ?? 0.7);
      pCol[q * 3] = p.c.r; pCol[q * 3 + 1] = p.c.g; pCol[q * 3 + 2] = p.c.b;
    } else pAlpha[q] = 0;
  }
  pGeo.attributes.position.needsUpdate = pGeo.attributes.aColor.needsUpdate = pGeo.attributes.aSize.needsUpdate = pGeo.attributes.aAlpha.needsUpdate = true;
}
function fireworks(x, z, n = 3, y0 = 0) {
  const cols = [[1, .4, .3], [1, .85, .3], [.4, .8, 1], [.6, 1, .5], [1, .5, .9]];
  for (let b = 0; b < n; b++) {
    const c = cols[(Math.random() * cols.length) | 0], cx = x + (Math.random() - 0.5) * 4, cz = z + (Math.random() - 0.5) * 4, cy = y0 + 9 + Math.random() * 4;
    setTimeout(() => { for (let q = 0; q < 70; q++) { const v = new V3().randomDirection().multiplyScalar(3 + Math.random() * 2); spawnP(cx, cy, cz, v.x, v.y, v.z, 1.4, 0.35, { r: c[0], g: c[1], b: c[2], a: 1 }, -0.1, 3); } }, b * 250);
  }
}
function dust(x, z, y = 0) { for (let q = 0; q < 14; q++) spawnP(x + (Math.random() - 0.5) * 1.6, y + 0.2, z + (Math.random() - 0.5) * 1.6, (Math.random() - 0.5) * 0.8, 0.5 + Math.random() * 0.5, (Math.random() - 0.5) * 0.8, 0.9, 0.5, { r: .85, g: .8, b: .7, a: 0.6 }, 0.8); }

// ---------- highway west ----------
(function () { const hk = new Kit(); const z = tileZ(HWY_ROW); for (let q = 1; q <= 60; q++) { const x = tileX(0) - q * T; hk.box(2, 0.05, 2, MAT.asphalt, x, 0, z); hk.box(2, 0.16, 0.1, MAT.concrete, x, 0.05, z); for (const o of [-0.5, 0.5]) hk.box(0.45, 0.01, 0.05, MAT.line, x, 0.05, z + o); for (const o of [-0.95, 0.95]) hk.box(2, 0.1, 0.04, MAT.rail, x, 0.12, z + o); } scene.add(hk.build(false)); })();
// grid lines (follow terrain loosely; drawn slightly above)
const gridLines = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.14 }));
scene.add(gridLines);
const boundLines = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xffd23f, transparent: true, opacity: 0.95 }));
scene.add(boundLines);
function updateBounds() {
  const pts = []; const L = (i, j) => (i < 0 || j < 0 || i >= N || j >= N) ? true : tileLocked(i, j);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    if (L(i, j)) continue;
    const x0 = (i - N / 2) * T, z0 = (j - N / 2) * T;
    const seg = (ax, az, bx, bz) => { for (let s = 0; s < 4; s++) { const t0 = s / 4, t1 = (s + 1) / 4; const xa = ax + (bx - ax) * t0, za = az + (bz - az) * t0, xb = ax + (bx - ax) * t1, zb = az + (bz - az) * t1; pts.push(xa, Math.max(0, landH(xa, za)) + 0.15, za, xb, Math.max(0, landH(xb, zb)) + 0.15, zb); } };
    if (L(i, j - 1)) seg(x0, z0, x0 + T, z0); if (L(i, j + 1)) seg(x0, z0 + T, x0 + T, z0 + T);
    if (L(i - 1, j)) seg(x0, z0, x0, z0 + T); if (L(i + 1, j)) seg(x0 + T, z0, x0 + T, z0 + T);
  }
  boundLines.geometry.dispose(); boundLines.geometry = new THREE.BufferGeometry(); boundLines.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
}
function updateGridLines() {
  if (typeof tileLocked === 'function') updateBounds();
  const pts = [];
  for (let q = 0; q <= N; q++) for (let s = 0; s < N * 2; s++) {
    const a = (q - N / 2) * T, b0 = -HALF + s * T / 2, b1 = b0 + T / 2;
    pts.push(a, landH(a, b0) + 0.08, b0, a, landH(a, b1) + 0.08, b1);
    pts.push(b0, landH(b0, a) + 0.08, a, b1, landH(b1, a) + 0.08, a);
  }
  gridLines.geometry.dispose(); gridLines.geometry = new THREE.BufferGeometry(); gridLines.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
}
