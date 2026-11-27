# ============ 승용차 3차: 캐릭터시트 스캔 기반 차체 (옆·위 실루엣을 이미지에서 읽어 로프트) ============
# 좌표: 미터, +x = 앞, y = 위, z = 폭.  _M 이 게임 크기로 줄여 줘요.  브랜드 로고·이름은 넣지 않아요.
import json as _json
_lib.PALETTE.update({'ChromeDark': (0x8d939b, 0.25, 0.9), 'LampHouse': (0x262c34, 0.35, 0.3), 'Amber': (0xffa31a, 0.3, 0.1),
                     'RimDark': (0x4a4f57, 0.3, 0.85), 'Plate': (0xf4f4f0, 0.6, 0.0), 'TailDark': (0x5a0d10, 0.15, 0.4), 'CarGlass': (0x3d4f63, 0.12, 0.35), 'LampGlass': (0x1f2730, 0.3, 0.1)})
_SCAN = _json.load(open('/home/claude/scan/scan.json'))

_interp_old = _interp
_surfY0_old = surfY0
def surfY0(keys, x, zf, p):
    y, hw = _surfY0_old(keys, x, zf, p); f = _DIP.get(id(keys)) if '_DIP' in globals() else None
    if f: y -= f(x) * max(0.0, 1 - (abs(zf) / 0.62) ** 2) ** 2
    return y, hw
def _interp(keys, x):
    """키가 많은 차체는 Catmull-Rom(매끈한 1차 연속)으로 보간 → 키마다 생기던 물결 제거"""
    n = len(keys)
    if n <= 12: return _interp_old(keys, x)
    asc = keys[0][0] < keys[-1][0]
    if (asc and x <= keys[0][0]) or (not asc and x >= keys[0][0]): return list(keys[0][1:])
    if (asc and x >= keys[-1][0]) or (not asc and x <= keys[-1][0]): return list(keys[-1][1:])
    lo, hi = 0, n - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if (keys[mid][0] <= x) == asc: lo = mid
        else: hi = mid
    i = lo; a, b = keys[i], keys[i + 1]; t = (x - a[0]) / (b[0] - a[0]) if b[0] != a[0] else 0
    p0 = keys[max(0, i - 1)]; p3 = keys[min(n - 1, i + 2)]; t2, t3 = t * t, t * t * t
    return [0.5 * (2 * a[k] + (-p0[k] + b[k]) * t + (2 * p0[k] - 5 * a[k] + 4 * b[k] - p3[k]) * t2 + (-p0[k] + 3 * a[k] - 3 * b[k] + p3[k]) * t3) for k in range(1, len(a))]

def _gauss(v, sg=2.0):
    import math as _m
    r = int(sg * 3); w = [_m.exp(-(k * k) / (2 * sg * sg)) for k in range(-r, r + 1)]; out = []
    for i in range(len(v)):
        s = ws = 0
        for k in range(-r, r + 1):
            j = min(len(v) - 1, max(0, i + k)); s += v[j] * w[k + r]; ws += w[k + r]
        out.append(s / ws)
    return out

def _smooth(v, k=2):
    out = []
    for i in range(len(v)):
        w = sorted(v[max(0, i - k): i + k + 1]); out.append(w[len(w) // 2])
    return out
def _lin(xs, ys, x):
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i]); return ys[i] + (ys[i + 1] - ys[i]) * t

class Prof:
    """스캔(또는 직접 만든) 실루엣: top(x) 지붕/보닛 선, belt(x) 벨트라인, hw(x) 반폭, 캐빈 x 범위, 바퀴"""
    def __init__(self, xs, top, hw, belt_a, belt_b, xws, xrw, wheels, R):
        self.xs, self.top, self.hwv = xs, top, hw
        self.ba, self.bb, self.xws, self.xrw, self.wheels, self.R = belt_a, belt_b, xws, xrw, wheels, R
        self.L = xs[-1] - xs[0]
    def T(self, x): return _lin(self.xs, self.top, x)
    def HW(self, x): return _lin(self.xs, self.hwv, x)
    def B(self, x): return self.ba + self.bb * x

def tighten(P, kf=0.68, kr=0.72):
    """유리창을 짧고 곧게: 앞유리·뒷유리 길이를 줄이고(더 세움) 보닛·트렁크를 그만큼 늘려요"""
    xs, top = P.xs, P.top; H = max(top)
    roof = [x for x, t in zip(xs, top) if t >= H - 0.05]; rf, rr = max(roof), min(roof)
    xws = rf + (P.xws - rf) * kf; xrw = rr - (rr - P.xrw) * kr
    ws_old, rw_old = P.xws, P.xrw
    def ease(u): return math.sin(min(1.0, max(0.0, u)) * math.pi / 2) ** 0.85
    nt = []
    for x, t in zip(xs, top):
        b = P.B(x)
        if rr <= x <= rf: nt.append(t)
        elif rf < x <= xws: nt.append(b + (H - b) * ease((xws - x) / (xws - rf)))
        elif xws < x <= ws_old + 0.02: nt.append(b + 0.01)                      # 늘어난 보닛 뒤쪽
        elif xrw <= x < rr: nt.append(b + (H - b) * ease((x - xrw) / (rr - xrw)))
        elif rw_old - 0.02 <= x < xrw: nt.append(max(b + 0.01, t if x < rw_old else b + 0.01))
        else: nt.append(t)
    P.top = nt; P.xws, P.xrw = xws, xrw
    return P

def _pchip(pts, x):
    """점 사이를 단조 매끈하게 잇기(오버슈트 없음)"""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; n = len(pts)
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if xs[i] <= x <= xs[i + 1]:
            h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
            return (2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h * m[i] + (-2 * t ** 3 + 3 * t * t) * ys[i + 1] + (t ** 3 - t * t) * h * m[i + 1]

SHEET = {
  # 시트 옆모습·위모습을 다시 재어 손으로 잡은 기준점 (x: 앞+, 미터)
  'avante': dict(L=4.84, W=1.86, R=0.335, wheels=(1.47, -1.36), belt=((0.86, 0.9), (-1.6, 0.99)), xws=0.86, xrw=-1.72,
                 top=[(-2.42, 0.93), (-2.3, 1.03), (-2.0, 1.02), (-1.72, 1.0), (-1.45, 1.17), (-1.1, 1.32), (-0.6, 1.42), (-0.15, 1.445),
                      (0.1, 1.42), (0.86, 0.9), (1.5, 0.84), (2.1, 0.78), (2.32, 0.72), (2.42, 0.64)],
                 hw=[(-2.42, 0.8), (-2.25, 0.9), (-1.9, 0.93), (1.7, 0.93), (2.1, 0.9), (2.32, 0.84), (2.42, 0.76)]),
  'p911': dict(L=4.54, W=1.85, R=0.345, wheels=(1.24, -1.21), belt=((0.55, 0.86), (-1.25, 0.93)), xws=0.55, xrw=-1.6,
               top=[(-2.27, 0.74), (-2.15, 0.82), (-1.95, 0.86), (-1.6, 0.93), (-1.3, 1.06), (-0.9, 1.2), (-0.4, 1.3), (-0.1, 1.29),
                    (0.55, 0.86), (1.0, 0.82), (1.45, 0.8), (1.9, 0.72), (2.15, 0.62), (2.27, 0.54)],
               hw=[(-2.27, 0.82), (-2.0, 0.92), (-1.3, 0.925), (-0.6, 0.86), (0.4, 0.86), (1.25, 0.9), (1.9, 0.86), (2.15, 0.78), (2.27, 0.66)],
               dip=[(0.55, 0.0), (0.85, 0.05), (1.5, 0.07), (2.0, 0.06), (2.27, 0.03)]),
}
_DIP = {}
def sheet_prof(name):
    d = SHEET[name]; L = d['L']; xs = [-L / 2 + L * i / 72 for i in range(73)]
    top = [_pchip(d['top'], x) for x in xs]; hw = [_pchip(d['hw'], x) for x in xs]
    (x0, y0), (x1, y1) = d['belt']; b = (y1 - y0) / (x1 - x0); a = y0 - b * x0
    P = Prof(xs, top, hw, a, b, d['xws'], d['xrw'], list(d['wheels']), d['R'])
    P.dip = d.get('dip'); return P

def scan_prof(name, R=0.34):
    d = _SCAN[name]; L, H = d['L'], d['H']
    S = sorted(d['side']); T = sorted(d['top'])
    xs = [p[0] for p in S]; top = _smooth([p[1] for p in S], 2)
    hw = _smooth([p[1] for p in T], 2); hx = [p[0] for p in T]
    hw = [_lin(hx, hw, x) for x in xs]
    mh = max(hw); hw = [max(h, mh * (0.84 + 0.16 * (1 - _ss(L / 2 - 0.7, L / 2, abs(x)))) if abs(x) > L / 2 - 0.7 else h) for h, x in zip(hw, xs)]   # 끝 모서리를 덜 둥글게(평면도)
    # 벨트라인: 유리 점 중 가장 긴 연속 구간 → 직선 맞춤(이상치 제거)
    pts = [(x, b) for (x, t, b) in S if b is not None and t - b > 0.12 and b > 0.55 * H]
    runs = []; cur = []
    for p in pts:
        if cur and p[0] - cur[-1][0] > 0.25: runs.append(cur); cur = []
        cur.append(p)
    if cur: runs.append(cur)
    run = max(runs, key=lambda r: r[-1][0] - r[0][0])
    for _ in range(3):
        n = len(run); mx = sum(p[0] for p in run) / n; my = sum(p[1] for p in run) / n
        sxx = sum((p[0] - mx) ** 2 for p in run) or 1; b = sum((p[0] - mx) * (p[1] - my) for p in run) / sxx; a = my - b * mx
        keep = [p for p in run if abs(p[1] - (a + b * p[0])) < 0.05]
        if len(keep) > 5: run = keep
    # 캐빈 범위: 지붕선이 벨트보다 확실히 높은 연속 구간(가운데 포함)
    above = [t - (a + b * x) > 0.035 for x, t in zip(xs, top)]
    i0 = min(range(len(xs)), key=lambda i: abs(xs[i])); lo = hi = i0
    while lo > 0 and above[lo - 1]: lo -= 1
    while hi < len(xs) - 1 and above[hi + 1]: hi += 1
    xrw, xws = xs[lo], xs[hi]
    # 보닛: 앞쪽 실루엣의 들쭉날쭉(미러·램프 돌출)을 없애고 벨트에서 부드럽게 내려가게
    env = top[:]; m_ = -1
    for i in range(len(xs) - 1, hi, -1):
        m_ = max(m_, top[i]); env[i] = m_
    bw = a + b * xws
    for i in range(hi + 1, len(xs)):
        u = _ss(xws, xws + 0.45, xs[i]); top[i] = bw + (min(env[i], bw + 0.02) - bw) * u
    whs = sorted([w for w in d['wheels'] if w[1] > 0.3], key=lambda w: -w[0])
    wheels = [whs[0][0], whs[-1][0]]
    P = tighten(Prof(xs, top, hw, a, b, xws, xrw, wheels, R)); P.top = _gauss(P.top, 1.6); P.hwv = _gauss(P.hwv, 3.0); return P

# ---------- 링(단면) 좌표 도우미: loft 와 같은 식 ----------
def ring_pt(keys, x, a_deg, pt, pb, off=0.0, sd=1):
    hw, yb, yt = _interp(keys, x); cy, hh = (yb + yt) / 2, (yt - yb) / 2
    a = math.radians(a_deg); c, s_ = math.cos(a), math.sin(a); p = pt if s_ > 0 else pb
    zn = math.copysign(abs(c) ** (2 / p), c); yn = math.copysign(abs(s_) ** (2 / p), s_)
    nz = math.copysign(abs(zn) ** (p - 1), zn) / max(hw, 1e-3); ny = math.copysign(abs(yn) ** (p - 1), yn) / max(hh, 1e-3)
    ln = math.hypot(nz, ny) or 1
    return (x, cy + hh * yn + off * ny / ln, sd * (hw * zn + off * nz / ln))
def ring_patch(M, keys, pt, pb, x0, x1, a0, a1, mat, off=0.006, n=6, m=4, sd=1, bulge=0.0):
    """a0/a1: 숫자 또는 (시작, 끝) — x 를 따라 바뀌는 각도 범위"""
    A0 = a0 if isinstance(a0, tuple) else (a0, a0); A1 = a1 if isinstance(a1, tuple) else (a1, a1)
    V = []
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t; lo = A0[0] + (A0[1] - A0[0]) * t; hi = A1[0] + (A1[1] - A1[0]) * t
        for j in range(m + 1): V.append(M.P(*ring_pt(keys, x, lo + (hi - lo) * j / m, pt, pb, off + bulge * 16 * t * (1 - t) * (j / m) * (1 - j / m), sd)))
    F = []
    for i in range(n):
        for j in range(m):
            F.append((i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j))
    # 바깥을 향하는 한 면만(겹친 앞뒷면이 얼룩지지 않게)
    a, b, c_ = V[F[0][0]], V[F[0][1]], V[F[0][2]]
    u = [b[k] - a[k] for k in range(3)]; w = [c_[k] - a[k] for k in range(3)]
    nrm = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    xm = (x0 + x1) / 2; cy = sum(_interp(keys, xm)[1:3]) / 2 * M.s
    out = (0, a[1] - cy, a[2])
    if nrm[1] * out[1] + nrm[2] * out[2] < 0: F = [tuple(reversed(q)) for q in F]
    M.m._add(V, F, mat, True)
def ring_line(M, keys, pt, pb, pts, t, mat, off=0.01, n=3, sd=1):
    for i in range(len(pts) - 1):
        (x0, a0), (x1, a1) = pts[i], pts[i + 1]
        for k in range(n):
            u, v = k / n, (k + 1) / n
            M.beam(ring_pt(keys, x0 + (x1 - x0) * u, a0 + (a1 - a0) * u, pt, pb, off, sd), ring_pt(keys, x0 + (x1 - x0) * v, a0 + (a1 - a0) * v, pt, pb, off, sd), t, mat)
def endX(keys, y, z, pt, pb, front=True):
    """가장 앞(또는 뒤) 차체 표면 x"""
    xe = keys[-1][0] if front else keys[0][0]; st = -0.004 if front else 0.004; x = xe
    for _ in range(220):
        hw, yb, yt = _interp(keys, x); cy, hh = (yb + yt) / 2, (yt - yb) / 2
        if abs(z) <= hw and yb <= y <= yt:
            p = pt if y >= cy else pb
            if (abs(z) / hw) ** p + (abs(y - cy) / hh) ** p <= 1: return x
        x += st
    return x
def ring_disc(M, keys, pt, pb, xc, ac, r, mat, off, sd=1, seg=16):
    """곡면 위 둥근 원판(프로젝터 렌즈 등)"""
    p0 = ring_pt(keys, xc, ac, pt, pb, 0, sd); p1 = ring_pt(keys, xc, ac + 1, pt, pb, 0, sd)
    dl = math.dist(p0, p1) or 1e-3; da = r / dl
    V = [M.P(*ring_pt(keys, xc, ac, pt, pb, off, sd))]
    for k in range(seg):
        t = 2 * math.pi * k / seg; V.append(M.P(*ring_pt(keys, xc + math.cos(t) * r, ac + math.sin(t) * da, pt, pb, off, sd)))
    F = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    a, b, c_ = V[F[0][0]], V[F[0][1]], V[F[0][2]]
    u = [b[k] - a[k] for k in range(3)]; w = [c_[k] - a[k] for k in range(3)]
    nrm = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    cy = sum(_interp(keys, xc)[1:3]) / 2 * M.s
    if nrm[1] * (a[1] - cy) + nrm[2] * a[2] < 0: F = [tuple(reversed(q)) for q in F]
    M.m._add(V, F, mat, True)

def end_slab(M, keys, pt, pb, pts, mat, out=0.006, t=0.012, front=True, sub=5, bulge=0.0, clamp=0.97):
    """앞/뒷면 곡면에 딱 붙는 얇은 판(격자로 나눠 표면을 따라감). pts = (y, z)"""
    sg = 1 if front else -1; off = out + t * 0.5
    xe = keys[-1][0] if front else keys[0][0]
    def P(y, z, ex=0.0):
        zm = side_z(keys, xe, y, pt, pb) * clamp; z = max(-zm, min(zm, z))     # 앞/뒷면 밖으로 넘어가지 않게
        return M.P(endX(keys, y, z, pt, pb, front) + sg * (off + ex), y, z)
    V = []; F = []
    if len(pts) == 4:
        (a, b, c_, d) = pts
        for i in range(sub + 1):
            u = i / sub
            for j in range(sub + 1):
                v = j / sub
                y = (a[0] * (1 - u) + b[0] * u) * (1 - v) + (d[0] * (1 - u) + c_[0] * u) * v
                z = (a[1] * (1 - u) + b[1] * u) * (1 - v) + (d[1] * (1 - u) + c_[1] * u) * v
                V.append(P(y, z, bulge * 16 * u * (1 - u) * v * (1 - v)))
        for i in range(sub):
            for j in range(sub):
                F.append((i * (sub + 1) + j, (i + 1) * (sub + 1) + j, (i + 1) * (sub + 1) + j + 1, i * (sub + 1) + j + 1))
    else:
        cy = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts); n = 3
        for k in range(len(pts)):
            A, B = pts[k], pts[(k + 1) % len(pts)]; base = len(V); idx = {}
            for i in range(n + 1):
                for j in range(n + 1 - i):
                    w0 = 1 - (i + j) / n; w1 = i / n; w2 = j / n
                    idx[(i, j)] = len(V); V.append(P(cy * w0 + A[0] * w1 + B[0] * w2, cz * w0 + A[1] * w1 + B[1] * w2))
            for i in range(n):
                for j in range(n - i):
                    F.append((idx[(i, j)], idx[(i + 1, j)], idx[(i, j + 1)]))
                    if i + j + 1 < n: F.append((idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    # 앞(뒤)쪽을 향하는 한 면만 남김
    good = []
    for f in F:
        a, b, c_ = V[f[0]], V[f[1]], V[f[2]]
        nx_ = (b[1] - a[1]) * (c_[2] - a[2]) - (b[2] - a[2]) * (c_[1] - a[1])
        good.append(f if nx_ * sg >= 0 else tuple(reversed(f)))
    M.m._add(V, good, mat, True)
def side_z(keys, x, y, pt, pb):
    hw, yb, yt = _interp(keys, x); cy, hh = (yb + yt) / 2, (yt - yb) / 2
    p = pt if y >= cy else pb; u = min(1.0, abs(y - cy) / hh)
    return hw * max(0.0, 1 - u ** p) ** (1 / p)
def side_disc(M, keys, pt, pb, xc, yc, r0, r1, mat, sd, off=0.004, seg=24, ymin=0.0):
    """옆면에 붙는 원판/고리(휠 아치 그림자·립): 반지름 r0~r1"""
    V = []; F = []
    for k in range(seg + 1):
        a = math.pi * k / seg * 2
        for r in (r0, r1):
            x = xc + math.cos(a) * r; y = max(ymin, yc + math.sin(a) * r)
            V.append(M.P(x, y, sd * (side_z(keys, x, y, pt, pb) + off)))
    for k in range(seg):
        q = (2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2); F += [q, tuple(reversed(q))]
    M.m._add(V, F, mat)

# ---------- 차체 만들기 ----------
# ---------- 블렌더 불리언으로 휠 아치 파내기 ----------
class _Cap:
    def __init__(self, M): self.s = M.s; self.P = M.P; self.m = self; self.V = []; self.F = []
    def _add(self, V, F, mat, smooth=False, *a, **k):
        b = len(self.V); self.V += [tuple(v) for v in V]; self.F += [[b + i for i in f] for f in F]

def loft_cut(M, keys, mat, x0, x1, nx, nr, pt, pb, arches, well='WellBlack'):
    """차체 로프트를 만든 뒤 바퀴 자리(원통)를 Blender Boolean(EXACT)으로 빼요. arches: [(x, y, 반지름, 안쪽 깊이 z)] (미터)"""
    cap = _Cap(M); loft(cap, keys, mat, x0, x1, nx=nx, nr=nr, pt=pt, pb=pb)
    f = _DIP.get(id(keys))
    if f:   # 보닛 가운데를 펜더보다 낮게(911식 앞모습)
        s_ = M.s; nv = []
        for (vx, vy, vz) in cap.V:
            x = vx / s_; hw, yb, yt = _interp(keys, x); cy = (yb + yt) / 2
            if vy / s_ > cy: zf = abs(vz / s_) / max(hw, 1e-3); vy -= f(x) * max(0.0, 1 - (zf / 0.62) ** 2) ** 2 * _ss(cy, yt, vy / s_) * s_
            nv.append((vx, vy, vz))
        cap.V = nv
    me = bpy.data.meshes.new('_body'); me.from_pydata(cap.V, [], cap.F); me.update(calc_edges=True)
    ob = bpy.data.objects.new('_body', me); bpy.context.scene.collection.objects.link(ob)
    CV, CF = [], []; seg = 48; s = M.s
    for (xw, yw, ra, zin) in arches:
        for sd in (-1, 1):
            b = len(CV); za, zb = sd * zin * s, sd * 3.0 * s
            for k in range(seg):
                a = 2 * math.pi * k / seg; px, py = (xw + math.cos(a) * ra) * s, (yw + math.sin(a) * ra) * s
                CV += [(px, py, za), (px, py, zb)]
            for k in range(seg):
                i, j = b + 2 * k, b + 2 * ((k + 1) % seg); CF.append([i, j, j + 1, i + 1])
            CF.append([b + 2 * k for k in range(seg)]); CF.append([b + 2 * k + 1 for k in reversed(range(seg))])
    cm = bpy.data.meshes.new('_cut'); cm.from_pydata(CV, [], CF); cm.update(calc_edges=True)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(cm); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(cm); bm.free()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    co = bpy.data.objects.new('_cut', cm); bpy.context.scene.collection.objects.link(co)
    mod = ob.modifiers.new('arch', 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.object = co; mod.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); res = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    V = [tuple(v.co) for v in res.vertices]
    Fp, Fw = [], []
    for p in res.polygons:
        f = list(p.vertices); cx = sum(V[i][0] for i in f) / len(f) / s; cy = sum(V[i][1] for i in f) / len(f) / s
        inside = any(math.hypot(cx - xw, cy - yw) <= ra + 0.004 for (xw, yw, ra, zin) in arches)
        (Fw if inside else Fp).append(f)
    M.m._add(V, Fp, mat, True); M.m._add(V, Fw, well, False)
    for o in (ob, co): bpy.data.objects.remove(o, do_unlink=True)
    for d in (me, cm, res): bpy.data.meshes.remove(d)

# ---------- 캐빈(유리 온실) 단면: 벨트에서 안쪽으로 기울어진 옆유리 → 둥근 지붕 모서리 → 살짝 볼록한 지붕 ----------
TUM = 0.91
def cab_geom(cab, x, s, sd=1, off=0.0):
    hwb, belt, yt = _interp(cab, x); h = max(yt - belt, 1e-4); k = min(1.0, h / 0.25)
    drop, rc = 0.018 * k, 0.055 * k; hwr = hwb * (1 - (1 - TUM) * k)
    def P(s):
        if s <= 1.0: t = s; return (hwb + (hwr - hwb) * t, belt + (yt - drop - rc - belt) * t)
        if s <= 1.3:
            t = (s - 1) / 0.3; a = (hwr, yt - drop - rc); q = (hwr, yt - drop); b = (hwr - rc, yt - drop)
            return ((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * q[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * q[1] + t * t * b[1])
        t = min(1.0, (s - 1.3) / 0.7); return ((hwr - rc) * (1 - t), yt - drop * (1 - t) ** 2)
    z, y = P(s); e = 0.01; z1, y1 = P(max(0, s - e)); z2, y2 = P(min(2, s + e))
    dz, dy = z2 - z1, y2 - y1; ln = math.hypot(dz, dy) or 1; nz, ny = dy / ln, -dz / ln
    return (x, y + off * ny, sd * (z + off * nz))

_CS = [0, 0.25, 0.5, 0.75, 1.0, 1.06, 1.12, 1.18, 1.24, 1.3, 1.42, 1.54, 1.66, 1.78, 1.9, 2.0]
def cab_loft(M, cab, mat, x0, x1, nx=28):
    rings = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx; hwb, belt, yt = _interp(cab, x)
        R = [(x, belt - 0.12, hwb * 0.96)] + [cab_geom(cab, x, s, 1) for s in _CS]
        R += [cab_geom(cab, x, s, -1) for s in reversed(_CS[:-1])] + [(x, belt - 0.12, -hwb * 0.96)]
        rings.append((R, belt))
    nr = len(rings[0][0]); V = []; F = []
    for R, _ in rings: V.extend(R)
    for i in range(nx):
        cy = rings[i][1]
        for k in range(nr):
            a, b, c_, d = i * nr + k, i * nr + (k + 1) % nr, (i + 1) * nr + (k + 1) % nr, (i + 1) * nr + k
            q = (a, b, c_, d); pa, pb_, pc = V[a], V[b], V[c_]
            u = [pb_[j] - pa[j] for j in range(3)]; w = [pc[j] - pa[j] for j in range(3)]
            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            fc = [sum(V[t][j] for t in q) / 4 for j in range(3)]
            if n[1] * (fc[1] - cy) + n[2] * fc[2] < 0: q = tuple(reversed(q))
            F.append(q)
    f0 = tuple(range(nr)); f1 = tuple(nx * nr + k for k in range(nr))
    F.append(f0 if (x1 < x0) else tuple(reversed(f0))); F.append(f1 if (x1 > x0) else tuple(reversed(f1)))
    M.m._add([M.P(*v) for v in V], F, mat, True)
def cab_patch(M, cab, x0, x1, s0, s1, mat, off=0.006, n=8, m=4, sd=1):
    S0 = s0 if isinstance(s0, tuple) else (s0, s0); S1 = s1 if isinstance(s1, tuple) else (s1, s1)
    V = []
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t; lo = S0[0] + (S0[1] - S0[0]) * t; hi = S1[0] + (S1[1] - S1[0]) * t
        for j in range(m + 1): V.append(M.P(*cab_geom(cab, x, lo + (hi - lo) * j / m, sd, off)))
    F = []
    for i in range(n):
        for j in range(m): F.append((i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j))
    a, b, c_ = V[F[0][0]], V[F[0][1]], V[F[0][2]]
    u = [b[k] - a[k] for k in range(3)]; w = [c_[k] - a[k] for k in range(3)]
    nrm = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    cy = _interp(cab, (x0 + x1) / 2)[1] * M.s
    if nrm[1] * (a[1] - cy) + nrm[2] * a[2] < 0: F = [tuple(reversed(q)) for q in F]
    M.m._add(V, F, mat, True)

def build_car(M, P, paint, pt=3.0, pb=7.0, cpt=2.4, glass='GlassTint', roof=None, hood_drop=0.0, wheelW=0.24, rim='RimSilver', cal='Caliper',
              spokes=5, double=False, clear=0.17, cab_scale=0.93, nx=56):
    xs = P.xs; L = P.L; xf, xr = xs[-1], xs[0]
    body = []
    for i in range(nx + 1):
        x = xr + (xf - xr) * i / nx; t = P.T(x); belt = P.B(x)
        yt = min(t, belt) if P.xrw - 0.1 <= x <= P.xws + 0.1 else t
        sheet = hasattr(P, 'dip')
        if not sheet:
            if x > xf - 0.14: t = P.T(xf - 0.14) - 0.09 * _ss(xf - 0.14, xf, x)
            if x < xr + 0.14: t = P.T(xr + 0.14) - 0.07 * _ss(-xr - 0.14, -xr, -x)
        if x > P.xws or x < P.xrw: yt = t
        e = max(_ss(xf - 0.55, xf, x), _ss(-xr - 0.55, -xr, -x))
        yb = clear + 0.13 * e
        body.append((x, P.HW(x) * (1 - (0 if sheet else 0.06) * e * e), yb, max(yt, yb + 0.12)))
    if getattr(P, 'dip', None):
        dp = P.dip; _DIP[id(body)] = lambda x: _pchip(dp, x) if dp[0][0] <= x <= dp[-1][0] else 0.0
    arches = []
    for xw in P.wheels:
        hw = _interp(body, xw)[0]; arches.append((xw, P.R, P.R + 0.04, hw - 0.36))
    loft_cut(M, body, paint, xr, xf, nx, 32, pt, pb, arches)
    cab = []; n = 20
    for i in range(n + 1):
        x = P.xrw + (P.xws - P.xrw) * i / n; belt = P.B(x); t = max(P.T(x), belt + 0.01)
        cab.append((x, P.HW(x) * cab_scale, belt, t))
    cab_loft(M, cab, glass, P.xrw, P.xws, nx=32)
    rt = max(c[3] for c in cab); rx = [c[0] for c in cab if c[3] >= rt - 0.07]
    r0, r1 = min(rx) - 0.04, max(rx) + 0.04
    for sd in (-1, 1): cab_patch(M, cab, r0, r1, 1.2, 2.0, roof or paint, off=0.005, n=12, m=8, sd=sd)
    return body, cab, (r0, r1)

def car_wheels(M, P, body, pt, pb, W=0.24, rim='RimSilver', cal='Caliper', spokes=5, double=False, lip='TrimBlack'):
    R = P.R
    for xw in P.wheels:
        for sd in (-1, 1):
            hw = min(side_z(body, xw, R + 0.2, pt, pb), side_z(body, xw, R, pt, pb))
            wheel_hi(M, xw, sd * (hw - W / 2 - 0.03), sd, R=R, Rr=R * 0.78, W=W, rim=rim, cal=cal or 'GunMetal', spokes=spokes, double=double, well=False)

class Ctx:
    """차 한 대의 곡면 정보: 앞/뒷면 높이를 0~1(u)로 다루게 해 줘요"""
    def __init__(self, M, P, body, cab, pt, pb, cpt, paint, roof):
        self.M, self.P, self.body, self.cab, self.pt, self.pb, self.cpt, self.paint = M, P, body, cab, pt, pb, cpt, paint
        self.xf, self.xr = body[-1][0], body[0][0]; self.r0, self.r1 = roof
        self.hf, self.ybf, self.ytf = body[-1][1], body[-1][2], body[-1][3]
        self.hr, self.ybr, self.ytr = body[0][1], body[0][2], body[0][3]
    def fy(self, u): return self.ybf + (self.ytf - self.ybf) * u
    def ry(self, u): return self.ybr + (self.ytr - self.ybr) * u
    def face(self, pts, mat, out=0.006, t=0.01, front=True, bulge=0.0, clamp=0.97):
        f = self.fy if front else self.ry; h = self.hf if front else self.hr
        end_slab(self.M, self.body, self.pt, self.pb, [(f(u), z * h) for u, z in pts], mat, out=out, t=t, front=front, bulge=bulge, clamp=clamp)
    def circ(self, u, z, r, mat, out, front=True, seg=14):
        f = self.fy if front else self.ry; h = self.hf if front else self.hr; y0 = f(u)
        end_slab(self.M, self.body, self.pt, self.pb, [(y0 + math.sin(2 * math.pi * k / seg) * r, z * h + math.cos(2 * math.pi * k / seg) * r) for k in range(seg)], mat, out=out, t=0.004, front=front)
    def wrap(self, sd, L, a_in, a_out, mat, off=0.006, front=True, n=8, bulge=0.0, x_rng=None):
        """모서리를 감싸는 패치: a_in=(뒤쪽 끝 하한, 앞쪽 끝 하한), a_out=(상한들)"""
        if front: x0, x1 = self.xf - L, self.xf - 0.012
        else: x0, x1 = self.xr + 0.012, self.xr + L
        if front and mat == 'LampHouse': x1 = self.xf - 0.002
        if x_rng: x0, x1 = x_rng
        ring_patch(self.M, self.body, self.pt, self.pb, x0, x1, a_in, a_out, mat, off=off, n=12, m=12, sd=sd, bulge=bulge)
    def wline(self, sd, pts, t, mat, off=0.012):
        ring_line(self.M, self.body, self.pt, self.pb, pts, t, mat, off=off, n=8, sd=sd)

def cowl_and_pillars(C, pillar='TrimBlack', frame='TrimBlack'):
    M, P, body, cab = C.M, C.P, C.body, C.cab
    xw = P.xws
    # 카울(유리 밑 검정 패널) + 와이퍼 + 보닛 절개선
    hood_patch(M, body, C.pt, xw - 0.04, xw + 0.035, (-0.86, -0.86), (0.86, 0.86), 'CarbonBlk', lift=0.004, n=2, m=16)
    hood_line(M, body, C.pt, [(xw + 0.04, -0.72), (xw + 0.0, -0.08)], 0.016, 'TrimBlack', lift=0.012, n=4)
    hood_line(M, body, C.pt, [(xw + 0.04, 0.04), (xw + 0.0, 0.66)], 0.016, 'TrimBlack', lift=0.012, n=4)
    hood_line(M, body, C.pt, [(xw + 0.085, -0.86), (xw + 0.085, 0.86)], 0.007, 'WellBlack', lift=0.003, n=12)
    for sd in (-1, 1):
        wl = xw - C.r1
        cab_patch(M, cab, xw - 0.12 * wl, xw - 0.005, 1.25, 2.0, 'CarbonBlk', off=0.003, n=3, m=6, sd=sd)
        cab_patch(M, cab, C.r1, C.r1 + 0.07 * wl, 1.25, 2.0, 'CarbonBlk', off=0.003, n=2, m=6, sd=sd)
        cab_patch(M, cab, P.xrw + 0.005, P.xrw + 0.08, 1.25, 2.0, 'CarbonBlk', off=0.003, n=2, m=6, sd=sd)
        hood_line(M, body, C.pt, [(xw + 0.085, sd * 0.86), (C.xf - 0.16, sd * 0.8)], 0.007, 'WellBlack', lift=0.003, n=8)
        # A 필러: 유리 아래 모서리에서 지붕 앞까지 앞유리 가장자리를 따라감
        # A 필러: 앞유리 옆 가장자리를 따라가는 곡면 띠(유리면에 붙음)
        cab_patch(M, cab, C.r1 - 0.04, xw, 0.9, 1.34, pillar, off=0.006, n=12, m=4, sd=sd)
        cab_patch(M, cab, C.r1 - 0.04, xw, 0.86, 0.9, frame, off=0.008, n=12, m=1, sd=sd)
        # 미러 삼각 받침(세일) + 하우징 + 거울 + 방향지시등
        bx = xw - 0.06; by = P.B(bx); p0 = cab_geom(cab, bx, 0.06, sd, 0.008)
        M.slab([(bx + 0.02, by, p0[2]), (bx - 0.2, by, p0[2]), (bx - 0.05, by + 0.13, p0[2] - sd * 0.02)], (0, 0, sd), 0.02, 'TrimBlack')
        mz = p0[2] + sd * 0.05; my = by + 0.04; mx = bx - 0.12
        M.beam((mx + 0.0, my + 0.02, p0[2]), (mx - 0.02, my + 0.04, mz + sd * 0.02), 0.04, 'TrimBlack')
        prof = [(mx - 0.13, my + 0.01), (mx - 0.02, my), (mx + 0.03, my + 0.02), (mx + 0.05, my + 0.055), (mx + 0.03, my + 0.09), (mx - 0.02, my + 0.105), (mx - 0.13, my + 0.1)]
        M.slab([(x, y, mz) for x, y in prof], (0, 0, sd), 0.15, C.paint)
        M.slab([(mx - 0.135, my + 0.01, mz + sd * 0.01), (mx - 0.135, my + 0.095, mz + sd * 0.01), (mx - 0.135, my + 0.095, mz + sd * 0.14), (mx - 0.135, my + 0.01, mz + sd * 0.14)], (-1, 0, 0), 0.006, 'GlassDark')
        M.beam((mx + 0.03, my + 0.02, mz + sd * 0.03), (mx - 0.02, my + 0.01, mz + sd * 0.145), 0.015, 'Amber')

def car_side(M, P, body, cab, pt, pb, cpt, paint, trim='TrimBlack', chrome_win=False, pillar='TrimBlack', cpillar=None, handles='Chrome', crease=True, roof=None):
    xf, xr = P.xs[-1], P.xs[0]; wf, wr = P.wheels; R = P.R
    xb = (P.xws + P.xrw) / 2 - 0.05
    r1 = roof[1] if roof else P.xws - 0.6
    win = 'Chrome' if chrome_win else trim
    for sd in (-1, 1):
        r0 = roof[0] if roof else P.xrw + 0.5
        cab_patch(M, cab, P.xrw + 0.05, P.xws - 0.04, 0.0, 0.04, win, off=0.006, n=16, m=1, sd=sd)          # 벨트 몰딩
        cab_patch(M, cab, r0 - 0.05, r1 + 0.02, 0.95, 1.0, win, off=0.006, n=16, m=1, sd=sd)                # 창 위 테
        cab_patch(M, cab, xb - 0.05, xb + 0.05, 0.0, 1.05, pillar, off=0.006, n=1, m=6, sd=sd)             # B 필러
        # C 필러(뒤 유리 옆 모서리) + 작은 쿼터 유리 칸막이
        xq = P.xrw + (r0 - P.xrw) * 0.55
        cab_patch(M, cab, P.xrw, r0 + 0.04, 0.9, 1.32, cpillar or pillar, off=0.006, n=8, m=3, sd=sd)
        cab_patch(M, cab, P.xrw, xq, (0.0, 0.0), (1.0, 1.0), cpillar or pillar, off=0.006, n=6, m=6, sd=sd)
        cab_patch(M, cab, xq + 0.16, xq + 0.2, 0.0, 1.0, pillar, off=0.007, n=1, m=4, sd=sd)
        # 문틈: 벨트에서 문턱까지, 휠 아치 쪽으로 살짝 굽음
        for xd in (wf - R - 0.1, xb, wr + R + 0.12):
            ring_line(M, body, pt, pb, [(xd + 0.01, -48), (xd + 0.02, -10), (xd, 30), (xd - 0.03, 66)], 0.008, 'WellBlack', off=0.003, n=3, sd=sd)
        # 매끈한 플러시 손잡이(크롬)
        for xh in (xb - 0.12, wr + R + 0.34):
            ring_patch(M, body, pt, pb, xh - 0.08, xh + 0.08, 40, 46, handles, off=0.006, n=2, m=1, sd=sd)
        if crease:   # 어깨 캐릭터 라인(빛이 맺히는 날) + 아래 오목선
            ring_line(M, body, pt, pb, [(xf - 0.4, 52), (0.3, 49), (xr + 0.4, 54)], 0.016, paint, off=0.005, n=10, sd=sd)
            ring_line(M, body, pt, pb, [(wf - R - 0.05, -14), (wr + R + 0.05, -8)], 0.012, paint, off=0.004, n=8, sd=sd)
        ring_line(M, body, pt, pb, [(wf - R - 0.04, -55), (wr + R + 0.04, -55)], 0.05, trim, off=0.004, n=8, sd=sd)    # 사이드 스커트

def car_top(M, cab, cpt, roof_rng, sunroof=True, fin=True, paint='Paint'):
    r0, r1 = roof_rng
    if sunroof:
        for sd in (-1, 1): cab_patch(M, cab, r0 + 0.25, r1 - 0.12, 1.62, 2.0, 'GlassDark', off=0.012, n=4, m=3, sd=sd)
    if fin:
        y = cab_geom(cab, r0 + 0.08, 2.0)[1]; M.slab([(r0 - 0.02, y, -0.02), (r0 + 0.16, y, -0.02), (r0 + 0.02, y + 0.06, -0.02)], (0, 0, 1), 0.04, paint)

def hood_disc(M, keys, p, xc, zfc, r, mat, lift, seg=16):
    hw = _interp(keys, xc)[0]
    P3 = [hood_pt(keys, p, xc + math.cos(2 * math.pi * k / seg) * r, zfc + math.sin(2 * math.pi * k / seg) * r / hw, lift) for k in range(seg)]
    M.slab(P3, (0, 1, 0), 0.006, mat)

def plate(M, keys, pt, pb, y, front=True):
    end_slab(M, keys, pt, pb, [(y - 0.08, -0.3), (y - 0.08, 0.3), (y + 0.08, 0.3), (y + 0.08, -0.3)], 'CarbonBlk', out=0.004, t=0.006, front=front)
    end_slab(M, keys, pt, pb, [(y - 0.06, -0.26), (y - 0.06, 0.26), (y + 0.06, 0.26), (y + 0.06, -0.26)], 'Plate', out=0.01, t=0.01, front=front)

def hex_mesh(C, u0, u1, z0, z1, rows, cols, mat='GunMetal', out=0.016, front=True):
    du = (u1 - u0) / rows; dz = (z1 - z0) / cols
    for i in range(rows):
        for j in range(cols):
            u = u0 + du * (i + 0.5); z = z0 + dz * (j + (0.5 if i % 2 == 0 else 1.0))
            if z > z1: continue
            r = min(du * (C.ytf - C.ybf), dz * C.hf) * 0.3
            C.face([(u, z - r * 0.6 / C.hf), ((u * (C.ytf - C.ybf) + r) / (C.ytf - C.ybf), z), (u, z + r * 0.6 / C.hf), ((u * (C.ytf - C.ybf) - r) / (C.ytf - C.ybf), z)], mat, out=out, t=0.006, front=front)

def rear_common(C, plate_u=0.6, diff='CarbonBlk', tips=None):
    """뒷면 공통: 트렁크 절개선, 범퍼 분할선, 디퓨저, 번호판, 머플러"""
    M = C.M
    hood_line(M, C.body, C.pt, [(C.xr + 0.3, -0.8), (C.xr + 0.3, 0.8)], 0.007, 'WellBlack', lift=0.003, n=10)
    C.face([(0.44, -0.9), (0.44, 0.9), (0.452, 0.9), (0.452, -0.9)], 'WellBlack', out=0.003, t=0.004, front=False)
    C.face([(0.0, -0.84), (0.0, 0.84), (0.22, 0.8), (0.22, -0.8)], diff, out=0.006, t=0.01, front=False)
    plate(M, C.body, C.pt, C.pb, C.ry(plate_u), front=False)
    for (z, kind) in (tips or []):
        y = C.ry(0.12); x = endX(C.body, y, z * C.hr, C.pt, C.pb, False)
        if kind == 'sq':
            C.face([(0.06, z - 0.07), (0.06, z + 0.07), (0.18, z + 0.07), (0.18, z - 0.07)], 'Chrome', out=0.014, t=0.01, front=False)
            C.face([(0.08, z - 0.055), (0.08, z + 0.055), (0.16, z + 0.055), (0.16, z - 0.055)], 'CarbonBlk', out=0.02, t=0.006, front=False)
        else:
            M.hcyl(0.045, 0.08, x - 0.03, y, z * C.hr, 'Chrome', seg=12, axis='x'); M.hcyl(0.032, 0.09, x - 0.03, y, z * C.hr, 'CarbonBlk', seg=10, axis='x')

def _ua(C, u, front=True):
    """앞/뒷면 높이 u(0~1)와 같은 높이가 되는 단면 각도(도)"""
    v = max(0.0, min(0.999, 2 * u - 1)); return math.degrees(math.asin(v ** (C.pt / 2)))

def head_std(C, sd, L=0.36, a_in=(40, 18), a_out=(52, 52), face_z=0.56, face_u=(0.72, 0.92), lens=2, drl='lower', seg=False):
    """감싸는 헤드램프: 어두운 하우징(모서리+앞면) · 크롬 반사판 · 렌즈 · 주간등"""
    u0, u1 = face_u; L = min(L, 0.3)
    a_in, a_out = _ua(C, u0 + 0.02), _ua(C, u1 - 0.01); a_in = (a_in + 8, a_in); a_out = (a_out - 6, a_out)
    am = lambda f: (a_in[0] + (a_out[0] - a_in[0]) * f, a_in[1] + (a_out[1] - a_in[1]) * f)
    # 1) 렌즈 커버: 모서리를 감싸는 하우징이 살짝 볼록(가운데가 더 나옴)
    C.wrap(sd, L, a_in, a_out, 'LampHouse', off=0.01, bulge=0.012)
    # 2) 눈꺼풀: 위쪽 가장자리를 따라 차체색 립이 살짝 솟음 → 하우징이 안으로 들어가 보이는 높이차
    C.wrap(sd, L + 0.02, (a_out[0] - 1, a_out[1] - 1), (a_out[0] + 3, a_out[1] + 3), C.paint, off=0.022, bulge=0.004)
    # 3) 모서리 쪽 프로젝터 2개: 크롬 컵(낮음) → 렌즈(높음) → 가운데 점(가장 높음)
    for k, fx in enumerate((0.35, 0.62)):
        xc = C.xf - L * fx; aa = am(0.55)
        for (r, mat, of) in ((0.042, 'Chrome', 0.018), (0.034, 'GunMetal', 0.024), (0.025, 'HeadLED', 0.03), (0.009, 'DRL', 0.036)):
            ring_disc(C.M, C.body, C.pt, C.pb, xc, aa[0], r, mat, of, sd)
    # 3-1) 반사판 질감: 프로젝터 아래 작은 크롬 점 줄(높이 살짝 다름)
    for k in range(7):
        xc = C.xf - L * (0.18 + 0.1 * k); aa = am(0.3)
        ring_disc(C.M, C.body, C.pt, C.pb, xc, aa[0] + (aa[1] - aa[0]) * (1 - (0.18 + 0.1 * k)), 0.011, 'ChromeDark', 0.02 + 0.003 * (k % 2), sd, seg=8)
    # 4) 면 쪽: 볼록한 하우징 + 세로 미세 리브(질감) + 층층이 쌓은 렌즈
    C.face([(u0, sd * 1.0), (u1, sd * 1.0), (u1 - 0.02, sd * face_z), (u0 + 0.08, sd * (face_z + 0.03))], 'LampHouse', out=0.01, t=0.01, bulge=0.012, clamp=0.998)
    for k in range(7):
        zz = face_z + 0.06 + k * (0.86 - face_z - 0.08) / 6
        C.face([(u0 + 0.06, sd * zz), (u0 + 0.06, sd * (zz + 0.008)), (u1 - 0.04, sd * (zz + 0.008)), (u1 - 0.04, sd * zz)], 'ChromeDark', out=0.02, t=0.004)
    for k in range(lens):
        zc = sd * (0.66 + k * 0.1); uc = (u0 + u1) / 2 + 0.01
        C.circ(uc, zc, 0.05, 'Chrome', 0.024); C.circ(uc, zc, 0.04, 'GunMetal', 0.03); C.circ(uc, zc, 0.03, 'HeadLED', 0.036); C.circ(uc, zc, 0.011, 'DRL', 0.042)
    if drl == 'lower':
        if seg:
            for k in range(4):
                xa = C.xf - L + 0.03 + k * (L - 0.04) / 4; xb_ = xa + (L - 0.04) / 4 * 0.7
                ring_patch(C.M, C.body, C.pt, C.pb, xa, xb_, a_in[0] + 1 - (a_in[0] - a_in[1]) * k / 4, a_in[0] + 5 - (a_in[0] - a_in[1]) * k / 4, 'DRL', off=0.02, n=3, m=2, sd=sd)
        else:
            for k in range(8):
                xa = C.xf - L + 0.02 + k * (L - 0.04) / 8; aa = am(0.08 + 0.0)
                C.wrap(sd, 0, (a_in[0] + 1 - (a_in[0] - a_in[1]) * k / 8,) * 2, (a_in[0] + 4.5 - (a_in[0] - a_in[1]) * k / 8,) * 2, 'DRL', off=0.026, x_rng=(xa, xa + (L - 0.04) / 8 * 0.72))
        C.face([(u0 + 0.01, sd * 0.9), (u0 + 0.045, sd * 0.9), (u0 + 0.11, sd * (face_z + 0.03)), (u0 + 0.075, sd * (face_z + 0.03))], 'DRL', out=0.03, t=0.006)
    elif drl == 'brow':
        for k in range(8):
            xa = C.xf - L + 0.02 + k * (L - 0.04) / 8
            C.wrap(sd, 0, (a_out[0] - 6 - (a_out[0] - a_out[1]) * k / 8,) * 2, (a_out[0] - 2.5 - (a_out[0] - a_out[1]) * k / 8,) * 2, 'DRL', off=0.026, x_rng=(xa, xa + (L - 0.04) / 8 * 0.72))
        C.face([(u1 - 0.02, sd * 0.86), (u1 - 0.035, sd * (face_z + 0.02))], 'DRL', out=0.016, t=0.006) if False else None

def tail_std(C, sd, L=0.3, a_in=(30, 16), a_out=(48, 50), face_z=0.45, face_u=(0.74, 0.93), leds=2):
    u0, u1 = face_u; L = min(L, 0.24)
    a_in, a_out = _ua(C, u0 + 0.02, False), _ua(C, u1 - 0.01, False); a_in = (a_in + 6, a_in); a_out = (a_out - 6, a_out)
    C.wrap(sd, L, a_in, a_out, 'TailRed', off=0.012, front=False)
    C.face([(u0, sd * 0.9), (u1, sd * 0.9), (u1 - 0.01, sd * face_z), (u0 + 0.05, sd * face_z)], 'TailDark', out=0.01, t=0.01, front=False)
    for k in range(leds):
        uu = u0 + 0.04 + k * (u1 - u0 - 0.08) / max(1, leds - 1) if leds > 1 else (u0 + u1) / 2
        C.face([(uu - 0.02, sd * 0.88), (uu + 0.02, sd * 0.88), (uu + 0.02, sd * (face_z + 0.03)), (uu - 0.02, sd * (face_z + 0.03))], 'TailRed', out=0.026, t=0.006, front=False)
        C.wline(sd, [(C.xr + 0.02, a_in[1] + 6 + k * 12), (C.xr + L * 0.8, a_in[0] + 6 + k * 8)], 0.014, 'TailRed', off=0.014) if False else None
    C.wrap(sd, L * 0.85, ((a_in[0] + a_out[0]) / 2 - 2, (a_in[1] + a_out[1]) / 2 - 3), ((a_in[0] + a_out[0]) / 2 + 2, (a_in[1] + a_out[1]) / 2 + 3), 'HeadLED', off=0.02, front=False)
    C.wrap(sd, L * 0.9, (a_in[0] + 1, a_in[1] + 1), (a_in[0] + 4, a_in[1] + 4), 'TailDark', off=0.018, front=False)

# ---------- 차종별 앞·뒤 ----------
def detail_a3(C):
    for sd in (-1, 1):
        head_std(C, sd, L=0.36, a_in=(42, 18), a_out=(54, 50), face_z=0.52, face_u=(0.64, 0.96), lens=2, seg=True)
        # 아래 모서리 흡입구 + 사선 날개
        C.face([(0.08, sd * 0.56), (0.08, sd * 0.84), (0.42, sd * 0.86), (0.36, sd * 0.6)], 'CarbonBlk', out=0.006, t=0.01)
        C.face([(0.1, sd * 0.6), (0.12, sd * 0.62), (0.4, sd * 0.84), (0.38, sd * 0.82)], 'ChromeDark', out=0.014, t=0.008)
        tail_std(C, sd, L=0.3, a_in=(28, 14), a_out=(50, 50), face_z=0.42, face_u=(0.66, 0.95), leds=2)
    G = [(0.16, -0.32), (0.16, 0.32), (0.3, 0.46), (0.68, 0.43), (0.76, 0.3), (0.76, -0.3), (0.68, -0.43), (0.3, -0.46)]
    C.face([(u, z * 1.06) for u, z in G], 'ChromeDark', out=0.006, t=0.008)
    C.face(G, 'CarbonBlk', out=0.012, t=0.008)
    hex_mesh(C, 0.2, 0.72, -0.4, 0.4, 6, 11, 'GunMetal', out=0.02)
    C.face([(0.0, -0.66), (0.0, 0.66), (0.05, 0.68), (0.05, -0.68)], 'CarbonBlk', out=0.01, t=0.012)
    plate(C.M, C.body, C.pt, C.pb, C.fy(0.3), front=True) if False else None
    for sd in (-1, 1): hood_line(C.M, C.body, C.pt, [(C.P.xws + 0.12, sd * 0.42), (C.xf - 0.2, sd * 0.36)], 0.014, C.paint, lift=0.004, n=6)
    rear_common(C, plate_u=0.58, tips=[(-0.55, 'sq'), (-0.35, 'sq'), (0.35, 'sq'), (0.55, 'sq')])
    y, hw = surfY(C.body, C.xr + 0.12, 0, C.pt); C.M.box(0.1, 0.025, hw * 1.5, C.xr + 0.12, y + 0.005, 0, C.paint)

def detail_avante(C):
    for sd in (-1, 1):
        head_std(C, sd, L=0.3, a_in=(44, 26), a_out=(54, 50), face_z=0.58, face_u=(0.7, 0.92), lens=3, drl='none')
        C.face([(0.12, sd * 0.68), (0.12, sd * 0.84), (0.46, sd * 0.86), (0.46, sd * 0.7)], 'CarbonBlk', out=0.006, t=0.01)
        C.face([(0.46, sd * 0.68), (0.46, sd * 0.86), (0.48, sd * 0.86), (0.48, sd * 0.68)], 'Chrome', out=0.012, t=0.008)
        # 뒤: 작은 감싸는 램프 + 가로 바로 이어짐
        tail_std(C, sd, L=0.22, a_in=(32, 22), a_out=(48, 48), face_z=0.7, face_u=(0.8, 0.94), leds=1)
    C.face([(0.955, -0.86), (0.955, 0.86), (0.975, 0.86), (0.975, -0.86)], 'HeadLED', out=0.012, t=0.006)        # 앞 라이트바
    C.face([(0.68, -0.45), (0.68, 0.45), (0.72, 0.42), (0.72, -0.42)], 'CarbonBlk', out=0.008, t=0.01)
    G = [(0.08, -0.56), (0.08, 0.56), (0.58, 0.64), (0.58, -0.64)]
    C.face(G, 'CarbonBlk', out=0.01, t=0.01)
    for j in range(3):
        for k in range(11):
            z = -0.52 + k * 0.1 + (0.05 if j % 2 else 0); u = 0.14 + j * 0.14
            if abs(z) > 0.56: continue
            C.face([(u, z), (u + 0.05, z + 0.04), (u + 0.1, z), (u + 0.05, z - 0.04)], 'ChromeDark', out=0.018, t=0.006)
    C.face([(0.88, -0.84), (0.88, 0.84), (0.91, 0.84), (0.91, -0.84)], 'TailRed', out=0.012, t=0.008, front=False)    # 뒤 H 라이트바
    for sd in (-1, 1): hood_line(C.M, C.body, C.pt, [(C.P.xws + 0.15, sd * 0.25), (C.xf - 0.2, sd * 0.18)], 0.014, C.paint, lift=0.004, n=6)
    rear_common(C, plate_u=0.58)
    for sd in (-1, 1): C.face([(0.24, sd * 0.4), (0.24, sd * 0.7), (0.26, sd * 0.7), (0.26, sd * 0.4)], 'TailRed', out=0.014, t=0.006, front=False)

def detail_sclass(C):
    for sd in (-1, 1):
        head_std(C, sd, L=0.38, a_in=(38, 16), a_out=(54, 52), face_z=0.5, face_u=(0.64, 0.95), lens=3, drl='brow')
        C.face([(0.1, sd * 0.6), (0.1, sd * 0.86), (0.32, sd * 0.86), (0.32, sd * 0.62)], 'CarbonBlk', out=0.006, t=0.01)
        C.face([(0.2, sd * 0.62), (0.2, sd * 0.86), (0.22, sd * 0.86), (0.22, sd * 0.62)], 'Chrome', out=0.012, t=0.008)
        tail_std(C, sd, L=0.34, a_in=(24, 10), a_out=(52, 52), face_z=0.44, face_u=(0.64, 0.95), leds=3)
    C.face([(0.34, -0.42), (0.34, 0.42), (0.88, 0.44), (0.88, -0.44)], 'Chrome', out=0.01, t=0.014)
    C.face([(0.37, -0.38), (0.37, 0.38), (0.85, 0.4), (0.85, -0.4)], 'CarbonBlk', out=0.018, t=0.008)
    for k in range(4):
        u = 0.44 + k * 0.11; C.face([(u, -0.38), (u, 0.38), (u + 0.025, 0.38), (u + 0.025, -0.38)], 'Chrome', out=0.026, t=0.008)
    C.face([(0.37, -0.015), (0.37, 0.015), (0.85, 0.015), (0.85, -0.015)], 'Chrome', out=0.028, t=0.008)
    C.face([(0.06, -0.52), (0.06, 0.52), (0.22, 0.5), (0.22, -0.5)], 'CarbonBlk', out=0.006, t=0.01)
    C.face([(0.24, -0.56), (0.24, 0.56), (0.26, 0.56), (0.26, -0.56)], 'Chrome', out=0.012, t=0.008)
    for sd in (-1, 1): hood_line(C.M, C.body, C.pt, [(C.P.xws + 0.12, sd * 0.3), (C.xf - 0.25, sd * 0.24)], 0.016, C.paint, lift=0.004, n=6)
    rear_common(C, plate_u=0.58, tips=[(-0.55, 'sq'), (0.55, 'sq')])
    C.face([(0.66, -0.5), (0.66, 0.5), (0.675, 0.5), (0.675, -0.5)], 'Chrome', out=0.012, t=0.006, front=False)

def detail_911(C):
    M = C.M
    for sd in (-1, 1):
        # 펜더 앞 경사면 위 둥근 헤드램프(시트처럼 위·앞을 봄): 크롬 테 → 하우징 → 반사판 → 렌즈 + LED 4점
        xl = C.xf - 0.3; zl = sd * 0.7
        for r, mat, lf in ((0.13, 'Chrome', 0.008), (0.112, 'LampHouse', 0.014), (0.075, 'ChromeDark', 0.02), (0.045, 'HeadLED', 0.026)):
            hood_disc(M, C.body, C.pt, xl, zl, r, mat, lf, seg=18)
        for k in range(4):
            a = k * math.pi / 2 + 0.78; hw = _interp(C.body, xl)[0]
            px, py, pz = hood_pt(C.body, C.pt, xl + math.cos(a) * 0.09, zl + math.sin(a) * 0.09 / hw, 0.028); M.box(0.022, 0.01, 0.022, px, py, pz, 'DRL')
        C.face([(0.1, sd * 0.5), (0.1, sd * 0.84), (0.4, sd * 0.82), (0.4, sd * 0.52)], 'CarbonBlk', out=0.006, t=0.01)
        C.face([(0.43, sd * 0.54), (0.43, sd * 0.8), (0.46, sd * 0.8), (0.46, sd * 0.54)], 'DRL', out=0.012, t=0.006)
        for k in range(2): C.face([(0.18 + k * 0.1, sd * 0.52), (0.18 + k * 0.1, sd * 0.82), (0.2 + k * 0.1, sd * 0.82), (0.2 + k * 0.1, sd * 0.52)], 'GunMetal', out=0.014, t=0.008)
        tail_std(C, sd, L=0.2, a_in=(30, 26), a_out=(46, 46), face_z=0.74, face_u=(0.78, 0.9), leds=1)
    C.face([(0.1, -0.38), (0.1, 0.38), (0.36, 0.36), (0.36, -0.36)], 'CarbonBlk', out=0.006, t=0.01)
    C.face([(0.0, -0.7), (0.0, 0.7), (0.05, 0.7), (0.05, -0.7)], 'CarbonBlk', out=0.012, t=0.012)
    for sd in (-1, 1): hood_line(M, C.body, C.pt, [(C.P.xws + 0.15, sd * 0.2), (C.xf - 0.15, sd * 0.14)], 0.012, C.paint, lift=0.004, n=6)
    for k in range(9):
        x = C.xr + 0.25 + k * 0.035; y, _ = surfY(C.body, x, 0, C.pt); M.box(0.014, 0.012, 0.55, x, y + 0.006, 0, 'CarbonBlk')
    C.face([(0.83, -0.86), (0.83, 0.86), (0.87, 0.86), (0.87, -0.86)], 'TailRed', out=0.012, t=0.008, front=False)
    rear_common(C, plate_u=0.56, tips=[(-0.45, 'round'), (0.45, 'round')])

def detail_generic(C, suv=False):
    for sd in (-1, 1):
        head_std(C, sd, L=0.32, a_in=(40, 20), a_out=(54, 52), face_z=0.56, face_u=(0.66, 0.95), lens=2)
        tail_std(C, sd, L=0.26, a_in=(26, 14), a_out=(52, 52), face_z=0.6, face_u=(0.7, 0.94), leds=2)
        C.face([(0.1, sd * 0.62), (0.1, sd * 0.84), (0.3, sd * 0.84), (0.3, sd * 0.64)], 'CarbonBlk', out=0.006, t=0.01)
    C.face([(0.34, -0.46), (0.34, 0.46), (0.7, 0.5), (0.7, -0.5)], 'CarbonBlk', out=0.008, t=0.012)
    for k in range(4):
        u = 0.39 + k * 0.08; C.face([(u, -0.46), (u, 0.46), (u + 0.02, 0.46), (u + 0.02, -0.46)], 'Chrome' if suv else 'GunMetal', out=0.018, t=0.008)
    C.face([(0.06, -0.5), (0.06, 0.5), (0.24, 0.46), (0.24, -0.46)], 'ChromeDark' if suv else 'CarbonBlk', out=0.008, t=0.01)
    rear_common(C, plate_u=0.56)


def made_prof(L, H, wb, belt, hood, deck, xws, xrw, roof_f, roof_r, W, R=0.33, rear_drop=0.0):
    """시트가 없는 차종용 실루엣 직접 만들기 (해치백·SUV)"""
    xf, xr = L / 2, -L / 2; xs = [xr + L * i / 48 for i in range(49)]; top = []
    for x in xs:
        if x >= xws: t = hood + (belt - hood) * _ss(xf, xws, x) - 0.12 * _ss(xf - 0.25, xf, x)
        elif x >= roof_f: t = belt + (H - belt) * _ss(xws, roof_f, x)
        elif x >= roof_r: t = H - 0.02 * _ss(roof_f, roof_r, x)
        elif x >= xrw: t = (H - 0.02) + (deck - H + 0.02) * _ss(roof_r, xrw, x)
        else: t = deck - rear_drop * _ss(xrw, xr, x)
        top.append(t)
    hw = [W / 2 * (1 - 0.1 * max(_ss(xf - 0.45, xf, x), _ss(-xr - 0.3, -xr, -x)) ** 2) for x in xs]
    return tighten(Prof(xs, top, hw, belt, 0.012, xws, xrw, [wb / 2 + 0.05, -wb / 2 + 0.05], R), 0.85, 0.9)

def make_car(m, kind, paint, Lg):
    FRAME = 'Chrome' if kind == 'sclass' else 'TrimBlack'
    if kind == 'a3':
        P = scan_prof('a3', 0.34); M = _M(m, Lg / P.L); pt, pb, cpt = 6.0, 5.5, 3.2
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass')
        car_wheels(M, P, body, pt, pb, 0.24, 'RimSilver', 'CaliperRed', 5, True)
        car_side(M, P, body, cab, pt, pb, cpt, paint, cpillar=paint, roof=rr); car_top(M, cab, cpt, rr, True, True, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C, frame=FRAME); detail_a3(C)
    elif kind == 'avante':
        P = sheet_prof('avante'); M = _M(m, Lg / P.L); pt, pb, cpt = 6.0, 5.5, 3.2
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass')
        car_wheels(M, P, body, pt, pb, 0.23, 'RimDark', None, 5, True)
        car_side(M, P, body, cab, pt, pb, cpt, paint, cpillar=None, roof=rr); car_top(M, cab, cpt, rr, False, True, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C, frame=FRAME); detail_avante(C)
        # 옆 Z자 캐릭터 라인
        for sd in (-1, 1): ring_line(M, body, pt, pb, [(P.wheels[0] - 0.45, -15), (0.2, 25), (P.wheels[1] + 0.45, 5)], 0.016, paint, off=0.004, n=8, sd=sd)
    elif kind == 'sclass':
        P = scan_prof('sclass', 0.35); M = _M(m, Lg / P.L); pt, pb, cpt = 6.0, 5.5, 3.2
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass')
        car_wheels(M, P, body, pt, pb, 0.24, 'Chrome', None, 10, False)
        car_side(M, P, body, cab, pt, pb, cpt, paint, chrome_win=True, cpillar=paint, crease=True, roof=rr); car_top(M, cab, cpt, rr, True, True, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C, frame=FRAME); detail_sclass(C)
        for sd in (-1, 1): ring_line(M, body, pt, pb, [(P.wheels[0] - 0.42, -30), (P.wheels[1] + 0.42, -30)], 0.014, 'Chrome', off=0.005, n=6, sd=sd)
    elif kind == 'p911':
        P = sheet_prof('p911'); M = _M(m, Lg / P.L); pt, pb, cpt = 3.6, 5.5, 2.6
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass', cab_scale=0.84)
        car_wheels(M, P, body, pt, pb, 0.26, 'GunMetal', 'Caliper', 10, False)
        car_side(M, P, body, cab, pt, pb, cpt, paint, cpillar=paint, crease=False, roof=rr); car_top(M, cab, cpt, rr, False, False, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C, frame=FRAME); detail_911(C)
    elif kind == 'hatch':
        P = made_prof(4.15, 1.5, 2.62, 0.94, 0.88, 1.08, 1.0, -1.98, 0.25, -1.72, 1.8, 0.32, rear_drop=0.04)
        M = _M(m, Lg / P.L); pt, pb, cpt = 6.0, 5.5, 3.2
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass')
        car_wheels(M, P, body, pt, pb, 0.22, 'RimSilver', None, 5, False)
        car_side(M, P, body, cab, pt, pb, cpt, paint, cpillar=None, roof=rr); car_top(M, cab, cpt, rr, False, True, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C); detail_generic(C)
    elif kind == 'suv':
        P = made_prof(4.65, 1.72, 2.76, 1.08, 1.02, 1.12, 1.25, -2.15, 0.45, -1.95, 1.9, 0.38, rear_drop=0.06)
        M = _M(m, Lg / P.L); pt, pb, cpt = 5.0, 6.0, 3.6
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass', clear=0.24)
        car_wheels(M, P, body, pt, pb, 0.26, 'RimSilver', None, 6, False, lip='CarbonBlk')
        car_side(M, P, body, cab, pt, pb, cpt, paint, cpillar=None, roof=rr); car_top(M, cab, cpt, rr, True, True, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C); detail_generic(C, suv=True)
        for sd in (-1, 1):   # 루프랙
            for x in (rr[0] + 0.1, rr[1] - 0.1):
                _, y, z = cab_geom(cab, x, 1.45, sd); M.box(0.06, 0.05, 0.06, x, y + 0.02, z, 'CarbonBlk')
            _, y, z = cab_geom(cab, (rr[0] + rr[1]) / 2, 1.45, sd); M.box(rr[1] - rr[0] - 0.1, 0.03, 0.04, (rr[0] + rr[1]) / 2, y + 0.05, z, 'ChromeDark')
    elif kind == 'van':     # 미니밴: 긴 지붕, 수직에 가까운 뒷문, 슬라이딩 도어
        P = made_prof(4.95, 1.82, 3.05, 1.05, 0.98, 1.2, 1.45, -2.38, 0.95, -2.2, 1.92, 0.35, rear_drop=0.04)
        M = _M(m, Lg / P.L); pt, pb, cpt = 5.5, 6.0, 3.6
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass', clear=0.2)
        car_wheels(M, P, body, pt, pb, 0.24, 'RimSilver', None, 6, False)
        car_side(M, P, body, cab, pt, pb, cpt, paint, cpillar=None, roof=rr); car_top(M, cab, cpt, rr, False, True, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C); detail_generic(C, suv=True)
        for sd in (-1, 1): ring_patch(M, body, pt, pb, -0.55, 0.15, 44, 47, 'TrimBlack', off=0.006, n=8, m=1, sd=sd)    # 슬라이딩 도어 레일
    elif kind == 'pickup':  # 픽업: 짧은 캐빈 + 뒤 적재함
        P = made_prof(5.3, 1.86, 3.2, 1.15, 1.12, 1.12, 1.05, -0.6, 0.55, -0.45, 1.95, 0.4, rear_drop=0.0)
        M = _M(m, Lg / P.L); pt, pb, cpt = 6.0, 6.0, 3.6
        body, cab, rr = build_car(M, P, paint, pt, pb, cpt, 'CarGlass', clear=0.3)
        car_wheels(M, P, body, pt, pb, 0.28, 'RimSilver', None, 6, False, lip='CarbonBlk')
        car_side(M, P, body, cab, pt, pb, cpt, paint, cpillar=None, roof=rr); car_top(M, cab, cpt, rr, False, False, paint); C = Ctx(M, P, body, cab, pt, pb, cpt, paint, rr); cowl_and_pillars(C); detail_generic(C, suv=True)
        hood_patch(M, body, pt, P.xs[0] + 0.08, P.xrw - 0.12, (-0.84, -0.84), (0.84, 0.84), 'CarbonBlk', lift=0.004, n=6, m=8)     # 적재함 바닥
        for sd in (-1, 1): hood_line(M, body, pt, [(P.xs[0] + 0.06, sd * 0.9), (P.xrw - 0.1, sd * 0.9)], 0.05, 'CarbonBlk', lift=0.01, n=8)   # 적재함 레일
        hood_line(M, body, pt, [(P.xrw - 0.1, -0.86), (P.xrw - 0.1, 0.86)], 0.05, 'CarbonBlk', lift=0.01, n=8)
    M.body, M.pt, M.pb, M.prof = body, pt, pb, P
    return M

for _n, _k, _p, _L in [('v_sedan', 'avante', 'Paint', 0.66), ('v_sedan2', 'a3', 'Paint', 0.66), ('v_lux', 'sclass', 'CarJet', 0.74),
                       ('v_coupe', 'p911', 'CarPearl', 0.62), ('v_hatch', 'hatch', 'Paint', 0.58), ('v_suv', 'suv', 'Paint', 0.7), ('v_van', 'van', 'Paint', 0.74), ('v_pickup', 'pickup', 'Paint', 0.78)]:
    def _mk6(k=_k, p=_p, L=_L, n=_n):
        def fn(m): make_car(m, k, p, L)
        fn.__name__ = 'car6_' + n; HERO.add(n); model(n)(fn)
    _mk6()

@hero('v_taxi')
def v_taxi6(m):
    M = make_car(m, 'avante', 'Orange', 0.66)
    M.box(0.42, 0.16, 0.18, -0.25, 1.5, 0, 'Sign_Yellow'); M.box(0.44, 0.03, 0.2, -0.25, 1.43, 0, 'CarbonBlk')
@hero('v_police')
def v_police6(m):
    M = make_car(m, 'avante', 'White', 0.66)
    M.box(0.5, 0.08, 0.95, -0.2, 1.5, 0, 'CarbonBlk'); M.box(0.22, 0.08, 0.42, -0.2, 1.56, 0.22, 'LightRed'); M.box(0.22, 0.08, 0.42, -0.2, 1.56, -0.22, 'LightBlue')
    P = M.prof
    for sd in (-1, 1): ring_patch(M, M.body, M.pt, M.pb, P.xs[0] + 0.3, P.xs[-1] - 0.35, 12, 30, 'Sign_Blue', off=0.008, n=10, m=3, sd=sd)
