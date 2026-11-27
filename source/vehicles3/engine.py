# =====================================================================================
#  차체 서피스 엔진 — 패널별 독립 메시(같은 곡면 함수에서 잘라내 이음새가 정확히 맞물림)
#  내부 좌표(미터): x = 앞(+), y = 위, z = 오른쪽(+).  내보낼 때 스펙 좌표(X 앞=-X, Y 오른쪽, Z 위)로 바꿔요.
# =====================================================================================
import math, numpy as np

def smooth01(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))) if b != a else (1.0 if x >= b else 0.0); return t * t * (3 - 2 * t)

class Track:
    """키프레임 (x, v1, v2, ...) 을 단조 3차(PCHIP)로 보간"""
    def __init__(self, keys):
        k = sorted(keys, key=lambda r: r[0]); self.x = np.array([r[0] for r in k], float); self.v = np.array([r[1:] for r in k], float)
        n = len(self.x); h = np.diff(self.x); d = np.diff(self.v, axis=0) / h[:, None]
        m = np.zeros_like(self.v); m[0] = d[0]; m[-1] = d[-1]
        for i in range(1, n - 1):
            for c in range(self.v.shape[1]):
                a, b = d[i - 1, c], d[i, c]
                if a * b <= 0: m[i, c] = 0
                else: w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i, c] = (w1 + w2) / (w1 / a + w2 / b)
        self.m = m
    def __call__(self, x):
        X = self.x
        if x <= X[0]: return self.v[0].copy()
        if x >= X[-1]: return self.v[-1].copy()
        i = int(np.searchsorted(X, x) - 1); h = X[i + 1] - X[i]; t = (x - X[i]) / h
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t
        return h00 * self.v[i] + h10 * h * self.m[i] + h01 * self.v[i + 1] + h11 * h * self.m[i + 1]

def cr_curve(P, knots, s):
    """제어점 P(2D) 를 지나는 centripetal Catmull-Rom. knots: 각 제어점의 s 값(0..1)"""
    n = len(P); s = min(max(s, 0.0), 1.0)
    i = max(0, min(n - 2, int(np.searchsorted(knots, s, side='right') - 1)))
    u = (s - knots[i]) / (knots[i + 1] - knots[i])
    p0 = P[i - 1] if i > 0 else 2 * P[0] - P[1]; p1, p2 = P[i], P[i + 1]; p3 = P[i + 2] if i + 2 < n else 2 * P[-1] - P[-2]
    def tj(ti, a, b): return ti + max(1e-6, np.linalg.norm(b - a)) ** 0.5
    t0 = 0.0; t1 = tj(t0, p0, p1); t2 = tj(t1, p1, p2); t3 = tj(t2, p2, p3); t = t1 + (t2 - t1) * u
    A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
    B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
    return (t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2

# 단면 제어점의 s 위치: 바닥 가운데 → 바닥 끝 → 로커 → 아래 옆 → 위 옆 → 어깨 → 어깨 굴림 → 윗면 끝 → 윗면 → 가운데
BODY_KNOTS = np.array([0.0, 0.08, 0.15, 0.30, 0.50, 0.64, 0.73, 0.80, 0.91, 1.0])

class Car:
    def __init__(self, spec):
        self.S = spec; self.sec = Track(spec['sections']); self.cabT = Track(spec['cab']); self.L = spec['L']
        self.xf, self.xr = spec['L'] / 2, -spec['L'] / 2
        self.disp = spec.get('disp')            # 표면 변위 함수(x, s, side) -> (dy, dz) 바깥 +
        self.wheels = spec['wheels']; self.R = spec['R']; self.Ra = spec.get('arch', spec['R'] + 0.045)

    # ---------- 차체(어깨 아래) 단면 ----------
    def body_ctrl(self, x):
        hw, yb, ys, yte, ytc, tum, rr, low = self.sec(x)
        zr = hw * (1 - tum)
        P = np.array([[0, yb], [0.78 * hw, yb], [0.955 * hw, yb + 0.055], [hw * low, yb + 0.30 * (ys - yb)], [hw, yb + 0.70 * (ys - yb)],
                      [zr, ys], [zr - rr * 0.42, ys + (yte - ys) * 0.80], [zr - rr, yte], [0.45 * (zr - rr), 0.5 * (yte + ytc) + 0.006], [0, ytc]], float)
        return P
    def body_pt(self, x, s, side=1, off=0.0):
        P = self.body_ctrl(x); z, y = cr_curve(P, BODY_KNOTS, s)
        if self.disp is not None:
            dy, dz = self.disp(self, x, s, z, y); y += dy; z += dz
        if off:
            e = 0.004; z1, y1 = cr_curve(P, BODY_KNOTS, max(0, s - e)); z2, y2 = cr_curve(P, BODY_KNOTS, min(1, s + e))
            tz, ty = z2 - z1, y2 - y1; ln = math.hypot(tz, ty) or 1; z += off * ty / ln; y += -off * tz / ln
        return np.array([x, y, side * z])

    # ---------- 캐빈(유리 온실): s 0=벨트, 1=지붕 모서리, 2=지붕 가운데 ----------
    def cab_pt(self, x, s, side=1, off=0.0):
        roof, wr, rc = self.cabT(x)
        bp = self.body_pt(x, self.S['S_T'], 1); belt, wb = bp[1] - 0.002, bp[2] - 0.004
        roof = max(roof, belt); wr = min(wr, wb)
        h = max(roof - belt, 1e-4); k = min(1.0, h / 0.22); rc = rc * k
        def P(s):
            if s <= 1.0: return (wb + (wr - wb) * s, belt + (roof - 0.02 * k - rc - belt) * s)
            if s <= 1.35:
                t = (s - 1) / 0.35; a = np.array([wr, roof - 0.02 * k - rc]); q = np.array([wr, roof - 0.02 * k]); b = np.array([max(0, wr - rc * 1.4), roof - 0.004 * k])
                v = (1 - t) ** 2 * a + 2 * t * (1 - t) * q + t * t * b; return (v[0], v[1])
            t = (s - 1.35) / 0.65; return (max(0, wr - rc * 1.4) * (1 - t), roof - 0.004 * k * (1 - t) ** 2)
        z, y = P(s)
        if off:
            e = 0.01; za, ya = P(max(0, s - e)); zb, yb = P(min(2, s + e)); tz, ty = zb - za, yb - ya; ln = math.hypot(tz, ty) or 1
            z += off * ty / ln; y += -off * tz / ln
        return np.array([x, y, side * z])

    # ---------- 앞/뒤 끝면(페이셔) (u=-1..1 가로, v=0..1 세로) ----------
    def cap_pt(self, front, u, v, off=0.0):
        xe = self.xf if front else self.xr; P = self.body_ctrl(xe)
        ss = np.linspace(0, 1, 60); pts = np.array([cr_curve(P, BODY_KNOTS, q) for q in ss])
        if self.disp is not None:
            for i, q in enumerate(ss):
                dy, dz = self.disp(self, xe, q, pts[i, 0], pts[i, 1]); pts[i, 0] += dz; pts[i, 1] += dy
        ylo, yhi = pts[:, 1].min(), pts[:, 1].max(); y = ylo + (yhi - ylo) * v
        zs = [pts[i, 0] for i in range(len(pts) - 1) if (pts[i, 1] - y) * (pts[i + 1, 1] - y) <= 0]
        zmax = max(zs) if zs else 0.0
        b = self.S.get('cap_bulge', 0.05) * (1 - u * u) * math.sin(math.pi * min(1, max(0, v)))
        sg = 1 if front else -1
        return np.array([xe + sg * (b + off), y, u * zmax * 0.999])

    # ---------- 그리드로 패널 만들기 ----------
    def grid(self, fn, xs, ss, side=1, off=0.0, arch=True, flip=False):
        V = np.array([[fn(x, s, side, off) for s in ss] for x in xs])   # (nx, ns, 3)
        nx, ns = V.shape[:2]; keep = np.ones((nx - 1, ns - 1), bool)
        if arch and getattr(self, 'snap', True):
            for (xw) in self.wheels:
                Ra = self.Ra + (0.012 if off < 0 else 0.0)
                dx = V[:, :, 0] - xw; dy = V[:, :, 1] - self.R
                inside = (dx * dx + dy * dy < Ra * Ra) & (np.abs(V[:, :, 2]) > 0.3)
                sgn = np.where(dx >= 0, 1.0, -1.0)
                r = np.sqrt(dx * dx + dy * dy) + 1e-9
                up = inside & (dy > 0)                     # 위쪽 반원: 바퀴 중심에서 방사형으로 붙여 깨끗한 원호
                V[up, 0] = xw + dx[up] / r[up] * Ra; V[up, 1] = self.R + dy[up] / r[up] * Ra
                lo = inside & (dy <= 0)                    # 아래쪽: 높이 유지, 가로로 붙임
                V[lo, 0] = xw + sgn[lo] * np.sqrt(np.maximum(0, Ra * Ra - dy[lo] ** 2))
                for i in range(nx - 1):
                    for j in range(ns - 1):
                        q = [inside[i, j], inside[i + 1, j], inside[i, j + 1], inside[i + 1, j + 1]]
                        if sum(q) >= 3: keep[i, j] = False
                        elif sum(q) >= 1:
                            sg = [sgn[i, j], sgn[i + 1, j], sgn[i, j + 1], sgn[i + 1, j + 1]]
                            if min(sg) != max(sg): keep[i, j] = False
        verts = V.reshape(-1, 3); faces = []; uvs = []
        for i in range(nx - 1):
            for j in range(ns - 1):
                if not keep[i, j]: continue
                a, b, c_, d = i * ns + j, i * ns + j + 1, (i + 1) * ns + j + 1, (i + 1) * ns + j
                f = [a, b, c_, d]
                faces.append(f)
        uv = np.array([[i / (nx - 1), j / (ns - 1)] for i in range(nx) for j in range(ns)])
        return orient(verts, faces, flip_hint=(side, flip)), uv

def orient(V, F, flip_hint=(1, False)):
    """면 방향을 바깥(차체 중심에서 먼 쪽)으로 통일"""
    V = np.asarray(V); out = []
    cy = 0.7
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]; n = np.cross(b - a, c - a); m = V[f].mean(0)
        dirv = np.array([0.0, m[1] - cy, m[2]]) if abs(m[2]) > 0.05 or m[1] > cy else np.array([0.0, -1.0, 0.0])
        if flip_hint[1]: dirv = -dirv
        out.append(f if np.dot(n, dirv) >= 0 else f[::-1])
    return V, out

def lin(a, b, n, ease=None):
    t = np.linspace(0, 1, n)
    if ease == 'both': t = 0.5 - 0.5 * np.cos(np.pi * t)
    return a + (b - a) * t

def xs_range(car, x0, x1, step=0.028):
    n = max(2, int(abs(x1 - x0) / step) + 1); return np.linspace(x0, x1, n)

# ---------- 회전체(바퀴 등) ----------
def lathe(profile, seg, center, axis_z_sign=1):
    """profile: [(r, w)] (w 는 바퀴 축 방향 위치). 축은 z. center=(x,y,z)"""
    V = []; F = []; n = len(profile)
    for k in range(seg):
        a = 2 * math.pi * k / seg; ca, sa = math.cos(a), math.sin(a)
        for (r, w) in profile: V.append((center[0] + r * ca, center[1] + r * sa, center[2] + w))
    for k in range(seg):
        k2 = (k + 1) % seg
        for i in range(n - 1): F.append([k * n + i, k * n + i + 1, k2 * n + i + 1, k2 * n + i])
    return np.array(V), F

def box(cx, cy, cz, sx, sy, sz, ry=0.0, rz=0.0):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    P = np.array([[-hx, -hy, -hz], [hx, -hy, -hz], [hx, hy, -hz], [-hx, hy, -hz], [-hx, -hy, hz], [hx, -hy, hz], [hx, hy, hz], [-hx, hy, hz]])
    if rz:
        c, s = math.cos(rz), math.sin(rz); P = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    if ry:
        c, s = math.cos(ry), math.sin(ry); P = P @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    P = P + np.array([cx, cy, cz])
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 4, 7, 3]]
    return P, F
