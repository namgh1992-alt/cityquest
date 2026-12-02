// QEM(이차 오차) 엣지 붕괴 단순화 — 경계(패널 외곽선) 보존, 면 뒤집힘 방지
// 사용: node qem.mjs in.json out.json   (in: [{id, V:[x,y,z...], T:[a,b,c...], target}] )
import fs from 'fs';

class Heap { // min-heap of [cost, a, b, stamp]
  constructor() { this.c = []; this.a = []; this.b = []; this.s = []; }
  get size() { return this.c.length; }
  push(c, a, b, s) { const C = this.c; let i = C.length; C.push(c); this.a.push(a); this.b.push(b); this.s.push(s); this.up(i); }
  swap(i, j) { for (const k of ['c', 'a', 'b', 's']) { const A = this[k]; const t = A[i]; A[i] = A[j]; A[j] = t; } }
  up(i) { const C = this.c; while (i > 0) { const p = (i - 1) >> 1; if (C[p] <= C[i]) break; this.swap(i, p); i = p; } }
  down(i) { const C = this.c, n = C.length; for (;;) { const l = 2 * i + 1, r = l + 1; let m = i; if (l < n && C[l] < C[m]) m = l; if (r < n && C[r] < C[m]) m = r; if (m === i) break; this.swap(i, m); i = m; } }
  pop() { const r = [this.c[0], this.a[0], this.b[0], this.s[0]]; const last = this.c.length - 1; this.swap(0, last); for (const k of ['c', 'a', 'b', 's']) this[k].pop(); if (this.c.length) this.down(0); return r; }
}

export function simplify(Vin, Tin, target, opt = {}) {
  const BW = opt.boundaryWeight ?? 400, weld = opt.weld ?? 1e-5, maxErr = opt.maxErr ?? Infinity;
  // 용접
  const nv0 = Vin.length / 3, map = new Int32Array(nv0), key = new Map(), P = [];
  for (let i = 0; i < nv0; i++) { const k = Math.round(Vin[3 * i] / weld) + ',' + Math.round(Vin[3 * i + 1] / weld) + ',' + Math.round(Vin[3 * i + 2] / weld); let j = key.get(k); if (j === undefined) { j = P.length / 3; key.set(k, j); P.push(Vin[3 * i], Vin[3 * i + 1], Vin[3 * i + 2]); } map[i] = j; }
  const nv = P.length / 3; const F = []; for (let f = 0; f < Tin.length; f += 3) { const a = map[Tin[f]], b = map[Tin[f + 1]], c = map[Tin[f + 2]]; if (a !== b && b !== c && a !== c) F.push(a, b, c); }
  let nf = F.length / 3; const alive = new Uint8Array(nf).fill(1);
  const VF = Array.from({ length: nv }, () => []); for (let f = 0; f < nf; f++) for (let k = 0; k < 3; k++) VF[F[3 * f + k]].push(f);
  const Q = new Float64Array(nv * 10);
  const addQ = (v, a, b, c, d, w) => { const q = Q, o = v * 10; q[o] += w * a * a; q[o + 1] += w * a * b; q[o + 2] += w * a * c; q[o + 3] += w * a * d; q[o + 4] += w * b * b; q[o + 5] += w * b * c; q[o + 6] += w * b * d; q[o + 7] += w * c * c; q[o + 8] += w * c * d; q[o + 9] += w * d * d; };
  const fn = (f) => { const a = F[3 * f], b = F[3 * f + 1], c = F[3 * f + 2]; const ux = P[3 * b] - P[3 * a], uy = P[3 * b + 1] - P[3 * a + 1], uz = P[3 * b + 2] - P[3 * a + 2], vx = P[3 * c] - P[3 * a], vy = P[3 * c + 1] - P[3 * a + 1], vz = P[3 * c + 2] - P[3 * a + 2]; return [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx]; };
  for (let f = 0; f < nf; f++) { let [x, y, z] = fn(f); const l = Math.hypot(x, y, z); if (l < 1e-14) continue; x /= l; y /= l; z /= l; const a = F[3 * f]; const d = -(x * P[3 * a] + y * P[3 * a + 1] + z * P[3 * a + 2]); for (let k = 0; k < 3; k++) addQ(F[3 * f + k], x, y, z, d, l / 2); }
  // 경계 엣지: 면에 수직인 평면을 크게 가중
  const ecount = new Map(); const ek = (a, b) => a < b ? a * nv + b : b * nv + a;
  for (let f = 0; f < nf; f++) for (let k = 0; k < 3; k++) { const a = F[3 * f + k], b = F[3 * f + (k + 1) % 3]; const e = ek(a, b); ecount.set(e, (ecount.get(e) || 0) + 1); }
  const isB = new Uint8Array(nv);
  for (let f = 0; f < nf; f++) { const n = fn(f); const ln = Math.hypot(...n); if (ln < 1e-14) continue; for (let k = 0; k < 3; k++) { const a = F[3 * f + k], b = F[3 * f + (k + 1) % 3]; if (ecount.get(ek(a, b)) !== 1) continue; isB[a] = isB[b] = 1;
    const ex = P[3 * b] - P[3 * a], ey = P[3 * b + 1] - P[3 * a + 1], ez = P[3 * b + 2] - P[3 * a + 2]; const el = Math.hypot(ex, ey, ez); if (el < 1e-12) continue;
    let px = ey * n[2] - ez * n[1], py = ez * n[0] - ex * n[2], pz = ex * n[1] - ey * n[0]; const pl = Math.hypot(px, py, pz); if (pl < 1e-14) continue; px /= pl; py /= pl; pz /= pl; const d = -(px * P[3 * a] + py * P[3 * a + 1] + pz * P[3 * a + 2]);
    addQ(a, px, py, pz, d, BW * el); addQ(b, px, py, pz, d, BW * el); } }
  const heap = new Heap();
  const qerr = (o1, o2, x, y, z) => { const q = (i) => Q[o1 + i] + Q[o2 + i]; return q(0) * x * x + 2 * q(1) * x * y + 2 * q(2) * x * z + 2 * q(3) * x + q(4) * y * y + 2 * q(5) * y * z + 2 * q(6) * y + q(7) * z * z + 2 * q(8) * z + q(9); };
  const best = (a, b) => { const o1 = a * 10, o2 = b * 10; const q = (i) => Q[o1 + i] + Q[o2 + i];
    const A = [q(0), q(1), q(2), q(1), q(4), q(5), q(2), q(5), q(7)], B = [-q(3), -q(6), -q(8)];
    const det = A[0] * (A[4] * A[8] - A[5] * A[7]) - A[1] * (A[3] * A[8] - A[5] * A[6]) + A[2] * (A[3] * A[7] - A[4] * A[6]);
    const cands = [[P[3 * a], P[3 * a + 1], P[3 * a + 2]], [P[3 * b], P[3 * b + 1], P[3 * b + 2]], [(P[3 * a] + P[3 * b]) / 2, (P[3 * a + 1] + P[3 * b + 1]) / 2, (P[3 * a + 2] + P[3 * b + 2]) / 2]];
    if (Math.abs(det) > 1e-12) { const inv = 1 / det; const x = inv * (B[0] * (A[4] * A[8] - A[5] * A[7]) - A[1] * (B[1] * A[8] - A[5] * B[2]) + A[2] * (B[1] * A[7] - A[4] * B[2])); const y = inv * (A[0] * (B[1] * A[8] - A[5] * B[2]) - B[0] * (A[3] * A[8] - A[5] * A[6]) + A[2] * (A[3] * B[2] - B[1] * A[6])); const z = inv * (A[0] * (A[4] * B[2] - B[1] * A[7]) - A[1] * (A[3] * B[2] - B[1] * A[6]) + B[0] * (A[3] * A[7] - A[4] * A[6]));
      // 최적점이 엣지에서 너무 멀면 버려요(얇은 판 튐 방지)
      const L = Math.hypot(P[3 * a] - P[3 * b], P[3 * a + 1] - P[3 * b + 1], P[3 * a + 2] - P[3 * b + 2]); const m = cands[2]; if (Math.hypot(x - m[0], y - m[1], z - m[2]) < L * 1.5) cands.push([x, y, z]); }
    let bc = Infinity, bp = null; for (const c of cands) { const e = qerr(o1, o2, c[0], c[1], c[2]); if (e < bc) { bc = e; bp = c; } } return [Math.max(0, bc), bp]; };
  const seen = new Set(); for (let f = 0; f < nf; f++) for (let k = 0; k < 3; k++) { const a = F[3 * f + k], b = F[3 * f + (k + 1) % 3]; const e = ek(a, b); if (seen.has(e)) continue; seen.add(e); const [c] = best(a, b); heap.push(c, Math.min(a, b), Math.max(a, b), 0); }
  const vAlive = new Uint8Array(nv).fill(1); let live = 0; for (let f = 0; f < nf; f++) live++;
  const faceN = (f, sub, sx, sy, sz) => { const idx = [F[3 * f], F[3 * f + 1], F[3 * f + 2]]; const p = idx.map(i => i === sub ? [sx, sy, sz] : [P[3 * i], P[3 * i + 1], P[3 * i + 2]]); const ux = p[1][0] - p[0][0], uy = p[1][1] - p[0][1], uz = p[1][2] - p[0][2], vx = p[2][0] - p[0][0], vy = p[2][1] - p[0][1], vz = p[2][2] - p[0][2]; return [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx]; };
  // 힙 항목 유효성: 두 정점의 버전 합을 cost와 같이 저장하는 대신, 꺼낼 때 비용을 다시 계산해서 비교
  while (live > target && heap.size) {
    const [c, a, b] = heap.pop();
    if (!vAlive[a] || !vAlive[b]) continue;
    const [c2, p] = best(a, b); if (Math.abs(c2 - c) > 1e-12 * (1 + c)) { heap.push(c2, a, b, 0); continue; }
    if (c2 > maxErr) break;
    // a, b 를 공유하는 면 / 각 면 뒤집힘 검사
    const shared = VF[b].filter(f => alive[f] && (F[3 * f] === a || F[3 * f + 1] === a || F[3 * f + 2] === a));
    if (shared.length === 0) continue;
    // 링크 조건(위상 보존): a,b 의 공통 이웃 수 == 공유 면 수
    const nbr = (v) => { const s = new Set(); for (const f of VF[v]) if (alive[f]) for (let k = 0; k < 3; k++) s.add(F[3 * f + k]); s.delete(v); return s; };
    const na = nbr(a), nb2 = nbr(b); let common = 0; for (const x of na) if (nb2.has(x)) common++;
    if (common !== shared.length) continue;
    let flip = false;
    for (const v of [a, b]) for (const f of VF[v]) { if (!alive[f] || shared.includes(f)) continue; const n0 = fn(f); const n1 = faceN(f, v, p[0], p[1], p[2]); const l0 = Math.hypot(...n0), l1 = Math.hypot(...n1); if (l1 < 1e-16 || (n0[0] * n1[0] + n0[1] * n1[1] + n0[2] * n1[2]) < 0.25 * l0 * l1) { flip = true; break; } }
    if (flip) continue;
    // 붕괴: b → a
    P[3 * a] = p[0]; P[3 * a + 1] = p[1]; P[3 * a + 2] = p[2];
    for (const f of shared) { alive[f] = 0; live--; }
    for (const f of VF[b]) { if (!alive[f]) continue; for (let k = 0; k < 3; k++) if (F[3 * f + k] === b) F[3 * f + k] = a; VF[a].push(f); }
    VF[b] = []; vAlive[b] = 0; for (let i = 0; i < 10; i++) Q[a * 10 + i] += Q[b * 10 + i];
    VF[a] = VF[a].filter(f => alive[f]);
    for (const x of nbr(a)) { const [cc] = best(a, x); heap.push(cc, Math.min(a, x), Math.max(a, x), 0); }
  }
  const remap = new Int32Array(nv).fill(-1); const Vo = [], To = [];
  for (let f = 0; f < nf; f++) if (alive[f]) for (let k = 0; k < 3; k++) { const v = F[3 * f + k]; if (remap[v] < 0) { remap[v] = Vo.length / 3; Vo.push(P[3 * v], P[3 * v + 1], P[3 * v + 2]); } To.push(remap[v]); }
  return { V: Vo, T: To };
}

if (process.argv[1].endsWith('qem.mjs') && process.argv[2]) {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const out = [];
  for (const j of jobs) { const t = Date.now(); const r = simplify(j.V, j.T, j.target, j.opt || {}); out.push({ id: j.id, V: r.V.map(v => +v.toFixed(5)), T: r.T }); if (j.T.length / 3 > 20000) console.error(j.id, j.T.length / 3, '→', r.T.length / 3, (Date.now() - t) + 'ms'); }
  fs.writeFileSync(process.argv[3], JSON.stringify(out));
}
