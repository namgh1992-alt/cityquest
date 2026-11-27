# ===================== HERO BUILDINGS (10, highly detailed) =====================
# executed inside models.py after detail.py
import lib as _lib
_lib.PALETTE.update({
    'Iron': (0x8a6c4a, 0.55, 0.55), 'IronDark': (0x5e4a35, 0.6, 0.5), 'RedPillar': (0x8e2a22, 0.6, 0), 'Dancheong': (0x3f8a76, 0.6, 0), 'DanBlue': (0x2f5d8a, 0.6, 0),
    'HanjiWall': (0xefe6d2, 0.9, 0), 'StoneWall': (0xc9bda4, 0.9, 0), 'StoneDark': (0x9d9282, 0.9, 0), 'Rock': (0xa89c88, 0.95, 0), 'Black': (0x15161a, 0.9, 0),
    'Beige': (0xe4d3b5, 0.85, 0), 'PeachWall': (0xeeaaa6, 0.85, 0), 'RoofYellow': (0xe9b93a, 0.6, 0), 'Track': (0xc4593f, 0.95, 0), 'Clock': (0xf6f4ee, 0.5, 0),
    'PostRed': (0xd2312b, 0.5, 0), 'Flag': (0xf4f4f4, 0.8, 0),
})
HERO = set()
def hero(name):
    def deco(fn):
        HERO.add(name); return model(name)(fn)
    return deco

def _beam(self, a, b, t, m):
    ax, ay, az = a; bx, by, bz = b
    dx, dy, dz = bx - ax, by - ay, bz - az; L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1e-6
    d = (dx / L, dy / L, dz / L)
    up = (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)
    u = (d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0]); ul = math.sqrt(sum(c * c for c in u)); u = tuple(c / ul * t / 2 for c in u)
    v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); vl = math.sqrt(sum(c * c for c in v)) or 1e-6; v = tuple(c / vl * t / 2 for c in v)
    V = []
    for P in (a, b):
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(tuple(P[i] + su * u[i] + sv * v[i] for i in range(3)))
    F = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    self._add(V, F, m)
Model.beam = _beam


def kroof(m, w, d, h, x, y, z, mat='Giwa', ry=0, over=0.12, lift=None, t=0.035):
    """korean hip-and-gable style roof: hipped, sagging eaves with upturned corners (처마 곡선)."""
    if d > w: w, d, ry = d, w, ry + math.pi / 2
    lift = h * 0.28 if lift is None else lift
    w2, d2 = w / 2 + over, d / 2 + over; rl = (w - d) / 2 + d * 0.12
    C = [(-w2, lift, -d2), (w2, lift, -d2), (w2, lift, d2), (-w2, lift, d2)]
    M = [(0, 0, -d2 * 0.98), (w2 * 0.98, 0.0, 0), (0, 0, d2 * 0.98), (-w2 * 0.98, 0.0, 0)]
    R0, R1 = (-rl, h, 0), (rl, h, 0)
    tops = [(C[0], M[0], R0), (M[0], R1, R0), (M[0], C[1], R1), (C[1], M[1], R1), (M[1], C[2], R1), (C[2], M[2], R1), (M[2], R0, R1), (M[2], C[3], R0), (C[3], M[3], R0), (M[3], C[0], R0)]
    ring = [C[0], M[0], C[1], M[1], C[2], M[2], C[3], M[3]]
    V = []; F = []
    def tri(a, b, c, up=True):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        ny = uz * vx - ux * vz
        if (ny > 0) != up: b, c = c, b
        k = len(V); V.extend([a, b, c]); F.append((k, k + 1, k + 2))
    for (a, b, c) in tops: tri(a, b, c, True)
    low = [(p[0], p[1] - t, p[2]) for p in ring]; ctr = (0, h * 0.4, 0)
    for i in range(8):
        a, b = ring[i], ring[(i + 1) % 8]; la, lb = low[i], low[(i + 1) % 8]
        k = len(V); V.extend([a, b, lb, la])
        nx, nz = (a[0] + b[0]) / 2, (a[2] + b[2]) / 2
        ex, ez = b[0] - a[0], b[2] - a[2]
        F.append((k, k + 1, k + 2, k + 3) if (ez * nx - ex * nz) * 1 < 0 else (k + 3, k + 2, k + 1, k))
        tri(la, lb, ctr, False)
    m._add(V, F, mat, False, ry, (x, y, z))
    c, s = math.cos(ry), math.sin(ry)
    m.box(2 * rl + 0.04, 0.035, 0.045, x, y + h - 0.012, z, 'StoneDark' if mat == 'Stone' else 'WinFrame', ry)

def arch(m, w, h, x, y, z, depth, m_in='Black', ry=0, n=8):
    """dark arched opening (passes through a wall of given depth)."""
    c, s = math.cos(ry), math.sin(ry)
    m.box(w, h - w / 2, depth, x, y, z, m_in, ry)
    for k in range(n):
        t0 = k / n; ww = w * math.sqrt(max(0, 1 - t0 * t0)); hh = (w / 2) / n
        m.box(ww, hh, depth, x, y + h - w / 2 + k * hh, z, m_in, ry)
def crenel(m, x0, z0, x1, z1, y, mat='StoneWall', step=0.12, mw=0.07, mh=0.07, t=0.06):
    L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0); n = max(1, int(L / step))
    for k in range(n):
        f = (k + 0.5) / n; m.box(mw, mh, t, x0 + (x1 - x0) * f, y, z0 + (z1 - z0) * f, mat, -a)
def pavilion(m, x, y, z, w, d, tiers=1, ry=0, col='RedPillar', roof='Giwa', sc=1.0):
    """korean wooden pavilion (누각): columns, dancheong beams, curved hip roofs."""
    for t in range(tiers):
        ww, dd = w * (1 - 0.18 * t), d * (1 - 0.18 * t); hh = 0.32 * sc
        m.box(ww - 0.04, 0.03, dd - 0.04, x, y, z, 'Wood', ry)
        nx, nz = max(2, int(ww / 0.16) + 1), max(2, int(dd / 0.16) + 1)
        c, s = math.cos(ry), math.sin(ry)
        def P(u, v): return (x + u * c + v * s, z - u * s + v * c)
        for i in range(nx):
            for side in (-1, 1):
                u = -ww / 2 + 0.04 + i * (ww - 0.08) / (nx - 1); px, pz = P(u, side * (dd / 2 - 0.04)); m.cyl(0.018 * sc, hh, px, y + 0.03, pz, col, seg=8)
        for j in range(1, nz - 1):
            for side in (-1, 1):
                v = -dd / 2 + 0.04 + j * (dd - 0.08) / (nz - 1); px, pz = P(side * (ww / 2 - 0.04), v); m.cyl(0.018 * sc, hh, px, y + 0.03, pz, col, seg=8)
        m.box(ww - 0.02, 0.05, dd - 0.02, x, y + 0.03 + hh - 0.05, z, 'Dancheong', ry); m.box(ww, 0.02, dd, x, y + 0.03 + hh - 0.07, z, 'DanBlue', ry)
        m.box(ww * 0.7, hh * 0.6, dd * 0.55, x, y + 0.05, z, 'HanjiWall', ry)
        kroof(m, ww + 0.1, dd + 0.08, 0.24 * sc, x, y + 0.03 + hh, z, roof, ry, over=0.1)
        y = y + 0.03 + hh + 0.1 * sc
    return y

# ---------------------------------------------------------------- 1. 전망 타워 (격자 철탑)
@hero('lm_tower')
def lm_tower3(m):
    m.lot('Lawn')
    for (x0, z0, x1, z1) in [(-1, 0, 1, 0), (0, -1, 0, 1)]: m.box(abs(x1 - x0) or 0.3, 0.012, abs(z1 - z0) or 0.3, 0, 0.06, 0, 'Paving')
    m.box(0.9, 0.012, 0.9, 0, 0.061, 0, 'Gravel')
    hw = lambda y: 0.06 + 0.55 * math.exp(-y * 1.55)
    ys = [0.06 + q * 0.12 for q in range(30)]; top = ys[-1]
    for sx in (-1, 1):
        for sz in (-1, 1):
            for q in range(len(ys) - 1):
                y0, y1 = ys[q], ys[q + 1]; th = 0.055 * (1 - q / 40)
                m.beam((sx * hw(y0), y0, sz * hw(y0)), (sx * hw(y1), y1, sz * hw(y1)), th, 'Iron')
                m.beam((sx * (hw(y0) - 0.05), y0, sz * (hw(y0) - 0.05)), (sx * (hw(y1) - 0.03), y1, sz * (hw(y1) - 0.03)), th * 0.5, 'IronDark') if q < 8 else None
    for q in range(len(ys) - 1):
        y0, y1 = ys[q], ys[q + 1]; a, b = hw(y0), hw(y1)
        for (p0, p1, p2, p3) in [((-a, -a), (a, -a), (-b, -b), (b, -b)), ((a, -a), (a, a), (b, -b), (b, b)), ((a, a), (-a, a), (b, b), (-b, b)), ((-a, a), (-a, -a), (-b, b), (-b, -b))]:
            if q < 4: continue
            m.beam((p0[0], y0, p0[1]), (p3[0], y1, p3[1]), 0.012, 'Iron'); m.beam((p1[0], y0, p1[1]), (p2[0], y1, p2[1]), 0.012, 'Iron')
        if q % 2 == 0:
            for (p, r) in [((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a))]: m.beam((p[0], y0, p[1]), (r[0], y0, r[1]), 0.014, 'IronDark')
    # base arches between legs
    for face in range(4):
        for k in range(12):
            t0, t1 = k / 12, (k + 1) / 12
            def pt(t):
                a = hw(0.5); u = -a + 2 * a * t; yy = 0.12 + 0.42 * math.sin(math.pi * t)
                return {0: (u, yy, -a), 1: (a, yy, u), 2: (-u, yy, a), 3: (-a, yy, -u)}[face]
            m.beam(pt(t0), pt(t1), 0.035, 'Iron')
    for (py, ext) in [(0.66, 0.08), (1.38, 0.05)]:
        a = hw(py) + ext; m.box(2 * a, 0.05, 2 * a, 0, py, 0, 'IronDark')
        for (p, r) in [((-a, -a), (a, -a)), ((a, -a), (a, a)), ((a, a), (-a, a)), ((-a, a), (-a, -a))]: m.beam((p[0], py + 0.1, p[1]), (r[0], py + 0.1, r[1]), 0.01, 'IronDark')
        m.box(2 * a - 0.12, 0.08, 2 * a - 0.12, 0, py + 0.05, 0, 'GlassLit')
    m.box(0.16, 0.12, 0.16, 0, top, 0, 'GlassLit'); m.box(0.2, 0.03, 0.2, 0, top + 0.12, 0, 'IronDark')
    m.cyl(0.03, 0.18, 0, top + 0.15, 0, 'Iron', seg=8, r2=0.02); m.cyl(0.01, 0.3, 0, top + 0.33, 0, 'Steel', seg=5)
    for (x, z) in [(-0.85, -0.85), (0.85, -0.85), (-0.85, 0.85), (0.85, 0.85), (-0.85, 0), (0.85, 0)]: m.tree(x, z, 0.55, 'round', y=0.06)
    for (x, z) in [(-0.5, 0.85), (0.5, 0.85)]: m.bench(x, z, 0, 0.06)

# ---------------------------------------------------------------- 2. 한옥 마을 (2x2)
def hanok_house(m, x, z, w, d, ry=0, big=False):
    m.box(w + 0.12, 0.08, d + 0.12, x, 0.06, z, 'StoneWall', ry)                     # 기단
    m.box(w + 0.13, 0.015, d + 0.13, x, 0.14, z, 'StoneDark', ry)
    h = 0.34 if big else 0.28
    m.box(w, h, d, x, 0.155, z, 'HanjiWall', ry)
    c, s = math.cos(ry), math.sin(ry)
    def P(u, v): return (x + u * c + v * s, z - u * s + v * c)
    n = max(3, int(w / 0.18) + 1)
    for i in range(n):
        u = -w / 2 + i * w / (n - 1)
        for side in (-1, 1): px, pz = P(u, side * d / 2); m.box(0.035, h, 0.035, px, 0.155, pz, 'WoodDark', ry)
    for i in range(n - 1):
        u = -w / 2 + (i + 0.5) * w / (n - 1); px, pz = P(u, d / 2 + 0.004)
        m.box(w / (n - 1) * 0.7, h * 0.6, 0.008, px, 0.2, pz, 'Wood', ry)
        for q in range(3): m.box(w / (n - 1) * 0.7, 0.006, 0.01, px, 0.24 + q * 0.06, pz, 'WoodDark', ry)
    px, pz = P(0, d / 2 + 0.08); m.box(w, 0.025, 0.14, px, 0.15, pz, 'Wood', ry)          # 툇마루
    m.box(w + 0.02, 0.04, d + 0.02, x, 0.155 + h, z, 'Dancheong', ry)
    kroof(m, w + 0.08, d + 0.06, 0.3 if big else 0.24, x, 0.195 + h, z, 'Giwa', ry, over=0.1)
@hero('lm_hanok')
def lm_hanok3(m):
    m.box(3.96, 0.06, 3.96, 0, 0, 0, 'Gravel'); m.box(2.8, 0.008, 2.4, 0, 0.06, -0.2, 'Paving')
    # 돌담 + 기와 지붕 담
    W = 3.5
    for (x0, z0, x1, z1) in [(-W / 2, -W / 2, W / 2, -W / 2), (W / 2, -W / 2, W / 2, W / 2), (-W / 2, -W / 2, -W / 2, W / 2), (-W / 2, W / 2, -0.35, W / 2), (0.35, W / 2, W / 2, W / 2)]:
        L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        m.box(L, 0.26, 0.1, cx, 0.06, cz, 'StoneWall', -a); m.box(L, 0.08, 0.06, cx, 0.12, cz, 'HanjiWall', -a)
        m.gable(0.12, L + 0.02, 0.06, cx, 0.32, cz, 'Giwa', ry=-a + math.pi / 2, over=0.02)
    # 솟을대문
    m.box(0.7, 0.36, 0.22, 0, 0.06, W / 2, 'HanjiWall'); m.box(0.32, 0.3, 0.24, 0, 0.06, W / 2, 'Wood'); m.box(0.012, 0.3, 0.25, 0, 0.06, W / 2, 'WoodDark')
    kroof(m, 0.42, 0.3, 0.16, 0, 0.42, W / 2, 'Giwa', over=0.08); m.gable(0.2, 0.74, 0.08, 0, 0.42, W / 2, 'Giwa', ry=math.pi / 2, over=0.02)
    hanok_house(m, 0, -0.9, 1.5, 0.62, 0, big=True)                                       # 안채
    hanok_house(m, -1.05, 0.25, 0.9, 0.5, math.pi / 2)                                     # 사랑채
    hanok_house(m, 1.05, 0.25, 0.9, 0.5, -math.pi / 2)
    hanok_house(m, -0.95, 1.3, 0.55, 0.4, 0)
    # 장독대 · 우물 · 마당 소품
    m.box(0.5, 0.06, 0.32, 1.05, 0.06, -1.25, 'StoneWall')
    for i in range(5): m.sphere(0.055, 0.85 + (i % 3) * 0.13, 0.12, -1.3 + (i // 3) * 0.12, 'Soil', seg=8, rings=5, sy=1.2)
    m.cyl(0.09, 0.08, 0.55, 0.06, 0.7, 'StoneWall', seg=10); m.cyl(0.07, 0.01, 0.55, 0.14, 0.7, 'Water', seg=10)
    for (x, z, k) in [(-1.55, -1.5, 'blossom'), (1.55, 1.5, 'blossom'), (1.5, -0.5, 'blossom'), (-1.55, 0.9, 'round'), (0.8, 1.2, 'pine'), (-0.3, 0.4, 'blossom')]: m.tree(x, z, 0.75, k, y=0.06)
    for (x, z) in [(-0.3, -0.25), (0.3, -0.25)]: m.box(0.05, 0.25, 0.05, x, 0.06, z, 'StoneDark'); m.box(0.09, 0.04, 0.09, x, 0.31, z, 'Lamp')

# ---------------------------------------------------------------- 3. 옛 성문
@hero('lm_gate')
def lm_gate3(m):
    m.lot('Gravel'); m.box(0.5, 0.008, 1.96, 0, 0.06, 0, 'Paving')
    W, D, H = 1.5, 0.75, 0.62
    for r in range(6):
        for c in range(9):
            off = (r % 2) * 0.08; x = -W / 2 + 0.09 + c * 0.165 + off
            if x > W / 2 - 0.05: continue
            m.box(0.16, 0.1, D, x, 0.06 + r * 0.1, 0, m.r.choice(['StoneWall', 'StoneWall', 'StoneDark', 'Stone']))
    m.box(W, 0.02, D + 0.01, 0, 0.06 + H - 0.02, 0, 'StoneDark')
    arch(m, 0.34, 0.42, 0, 0.06, 0, D + 0.02)
    m.box(0.36, 0.03, 0.02, 0, 0.48, D / 2 + 0.012, 'StoneDark')
    crenel(m, -W / 2, -D / 2 + 0.03, W / 2, -D / 2 + 0.03, 0.06 + H, 'StoneWall'); crenel(m, -W / 2, D / 2 - 0.03, W / 2, D / 2 - 0.03, 0.06 + H, 'StoneWall')
    for sx in (-1, 1):  # side stairs
        for q in range(7): m.box(0.18, 0.09, 0.2 - 0.0, sx * (W / 2 + 0.12), 0.06 + q * 0.085, -D / 2 + 0.06 + q * 0.0, 'StoneWall') if False else m.box(0.2, 0.085, 0.14, sx * (W / 2 + 0.11), 0.06, -0.3 + q * 0.09, 'StoneDark') if q == 0 else m.box(0.2, 0.085 * (q + 1), 0.09, sx * (W / 2 + 0.11), 0.06, -0.3 + q * 0.09, 'StoneWall')
    y = pavilion(m, 0, 0.06 + H, 0, 1.0, 0.5, tiers=2)
    for sx in (-1, 1): m.cyl(0.008, 0.45, sx * 0.62, 0.06 + H, D / 2 - 0.05, 'Wood', seg=4); m.box(0.12, 0.08, 0.004, sx * 0.62 + 0.06, 0.06 + H + 0.36, D / 2 - 0.05, 'Sign_Red')
    for (x, z) in [(-0.85, 0.75), (0.85, 0.75), (-0.88, -0.78), (0.88, -0.78)]: m.tree(x, z, 0.6, 'pine', y=0.06)

# ---------------------------------------------------------------- 4. 천년 석탑
@hero('lm_pagoda')
def lm_pagoda3(m):
    m.lot('Gravel'); m.box(0.3, 0.008, 0.8, 0, 0.06, 0.6, 'Paving')
    m.box(1.3, 0.08, 1.3, 0, 0.06, 0, 'StoneWall'); m.box(1.2, 0.02, 1.2, 0, 0.14, 0, 'StoneDark')
    for side in range(4):  # 난간
        a = side * math.pi / 2; c, s = math.cos(a), math.sin(a)
        for q in range(9):
            u = -0.55 + q * 0.1375; x, z = u * c + 0.6 * s, -u * s + 0.6 * c
            if side == 0 and abs(u) < 0.15: continue
            m.box(0.03, 0.12, 0.03, x, 0.16, z, 'Stone')
        if side != 0: m.box(1.16, 0.025, 0.03, 0.6 * s, 0.26, 0.6 * c, 'Stone', a)
        else:
            for sx in (-1, 1): m.box(0.4, 0.025, 0.03, sx * 0.35, 0.26, 0.6, 'Stone')
    for q in range(3): m.box(0.3, 0.03, 0.08, 0, 0.06 + q * 0.03, 0.72 - q * 0.06, 'StoneWall')
    m.box(0.62, 0.1, 0.62, 0, 0.16, 0, 'Stone'); m.box(0.56, 0.18, 0.56, 0, 0.26, 0, 'StoneWall')   # 기단 2층
    for sx in (-1, 0, 1): m.box(0.02, 0.16, 0.565, sx * 0.18, 0.27, 0, 'StoneDark')
    m.box(0.62, 0.05, 0.62, 0, 0.44, 0, 'Stone')
    y = 0.49; w = 0.44
    for k in range(5):
        bh = 0.2 if k == 0 else 0.11
        m.box(w * 0.62, bh, w * 0.62, 0, y, 0, 'StoneWall'); m.box(0.012, bh, w * 0.63, -w * 0.31 + 0.006, y, 0, 'StoneDark'); m.box(0.012, bh, w * 0.63, w * 0.31 - 0.006, y, 0, 'StoneDark')
        y += bh
        for st in range(3): m.box(w * (0.7 + st * 0.12), 0.018, w * (0.7 + st * 0.12), 0, y + st * 0.018, 0, 'StoneDark' if st == 0 else 'Stone')
        y += 0.054
        kroof(m, w * 0.95, w * 0.95, 0.06, 0, y, 0, 'Stone', over=0.04, lift=0.025, t=0.02); y += 0.05; w *= 0.88
    for q, (r, h) in enumerate([(0.04, 0.06), (0.03, 0.05), (0.045, 0.04), (0.035, 0.04), (0.025, 0.05), (0.012, 0.1)]): m.cyl(r, h, 0, y, 0, 'StoneDark', seg=10); y += h
    for (x, z) in [(-0.85, -0.85), (0.85, -0.85), (-0.85, 0.85), (0.85, 0.85)]: m.tree(x, z, 0.6, 'pine' if x < 0 else 'round', y=0.06)
    m.box(0.25, 0.3, 0.06, 0.6, 0.06, 0.88, 'Stone'); m.box(0.2, 0.12, 0.02, 0.6, 0.22, 0.915, 'StoneDark')

# ---------------------------------------------------------------- 5. 옛 산성 (2x2)
@hero('lm_fortress')
def lm_fortress3(m):
    m.box(3.96, 0.06, 3.96, 0, 0, 0, 'Grass')
    for (x, z, r, sy) in [(0, -0.2, 1.75, 0.45), (-0.9, -0.6, 1.0, 0.55), (0.9, -0.5, 1.0, 0.5), (0, -0.9, 1.1, 0.6), (-1.3, 0.8, 0.7, 0.35), (1.3, 0.8, 0.7, 0.35)]:
        m.sphere(r, x, 0.0, z, 'Grass', seg=12, rings=6, sy=sy, half=True, smooth=False)
    for i in range(26):
        a = i / 26 * 6.283 + m.r.uniform(-0.1, 0.1); rr = m.r.uniform(1.35, 1.8)
        m.sphere(m.r.uniform(0.12, 0.24), math.cos(a) * rr, m.r.uniform(-0.05, 0.25), -0.2 + math.sin(a) * rr * 0.95, 'Rock', seg=6, rings=4, sy=m.r.uniform(0.7, 1.3), smooth=False)
    top = 0.78
    m.cyl(1.15, 0.05, 0, top - 0.05, -0.2, 'Grass', seg=24)
    pts = [(math.cos(a) * 1.05, -0.2 + math.sin(a) * 0.95) for a in [i / 16 * 6.283 for i in range(16)]]
    for i in range(16):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % 16]
        if i == 4: continue
        L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0)
        m.box(L + 0.02, 0.24, 0.1, (x0 + x1) / 2, top - 0.05, (z0 + z1) / 2, 'StoneWall', -a)
        crenel(m, x0, z0, x1, z1, top + 0.19, 'StoneWall', step=0.11, mw=0.06, mh=0.06, t=0.1)
    gx, gz = pts[4][0] * 0.5 + pts[5][0] * 0.5, (pts[4][1] + pts[5][1]) / 2
    m.box(0.6, 0.42, 0.2, gx, top - 0.05, gz, 'StoneWall'); arch(m, 0.18, 0.28, gx, top - 0.05, gz, 0.22)
    crenel(m, gx - 0.3, gz + 0.1, gx + 0.3, gz + 0.1, top + 0.37, 'StoneWall', step=0.1, mw=0.06, mh=0.06, t=0.06)
    pavilion(m, gx, top + 0.37, gz - 0.04, 0.46, 0.24, tiers=1, sc=0.8)
    for q in range(9): m.box(0.32, 0.03 + q * 0.085, 0.1, gx, 0.0, gz + 0.85 - q * 0.08, 'StoneWall' if q % 2 else 'Stone')
    for sx in (-1, 1): m.cyl(0.006, 0.4, gx + sx * 0.3, top + 0.37, gz + 0.05, 'Wood', seg=4); m.box(0.1, 0.06, 0.004, gx + sx * 0.3 + 0.05, top + 0.7, gz + 0.05, 'Sign_Red')
    for i in range(34):
        a = m.r.uniform(0, 6.283); rr = m.r.uniform(0.2, 1.9); x, z = math.cos(a) * rr, -0.2 + math.sin(a) * rr
        if abs(x - gx) < 0.3 and z > gz - 0.1: continue
        y = top if rr < 0.95 else max(0.06, 0.06 + (1.8 - rr) * 0.8)
        if 0.95 < rr < 1.12: continue
        m.tree(x, z, m.r.uniform(0.45, 0.7), m.r.choice(['pine', 'round', 'round']), y=y)
    m.box(0.5, 0.25, 0.35, -0.3, top, -0.6, 'HanjiWall'); kroof(m, 0.56, 0.38, 0.2, -0.3, top + 0.25, -0.6, 'Giwa', over=0.08)

# ---------------------------------------------------------------- 6. 시청
@hero('cityhall')
def cityhall3(m):
    m.lot('Paving'); m.box(1.96, 0.006, 0.5, 0, 0.06, 0.72, 'Granite')
    for sx in (-1, 1):
        m.box(0.62, 0.95, 0.85, sx * 0.62, 0.06, -0.35, 'Beige'); m.windows(0.62, 0.85, 0.06, 3, 0.3, sx * 0.62, -0.35, bw=0.2, lit=0.45, glass='GlassBlue', sides=(1, 1, 1, 1))
        m.box(0.66, 0.06, 0.89, sx * 0.62, 1.01, -0.35, 'White')
        for q in range(4): m.box(0.025, 0.9, 0.03, sx * 0.62 - 0.3 + q * 0.2, 0.06, 0.085, 'White')
    m.cyl(0.42, 1.25, 0, 0.06, -0.2, 'GlassBlue', seg=20)
    for q in range(20): a = q / 20 * 6.283; m.box(0.02, 1.25, 0.02, math.cos(a) * 0.425, 0.06, -0.2 + math.sin(a) * 0.425, 'White')
    for f in range(4): m.cyl(0.435, 0.025, 0, 0.36 + f * 0.3, -0.2, 'White', seg=20)
    m.cyl(0.45, 0.06, 0, 1.31, -0.2, 'White', seg=20); m.cyl(0.25, 0.12, 0, 1.37, -0.2, 'GlassBlueLit', seg=16)
    m.box(0.7, 0.04, 0.3, 0, 0.42, 0.28, 'White')                                     # 현관 캐노피
    for sx in (-0.3, -0.1, 0.1, 0.3): m.cyl(0.025, 0.36, sx, 0.06, 0.4, 'White', seg=10)
    for q in range(3): m.box(0.8 - q * 0.06, 0.025, 0.1, 0, 0.06 + q * 0.025, 0.5 - q * 0.05, 'Granite')
    m.box(0.62, 0.07, 0.015, 0, 0.82, 0.235, 'Sign_White')
    m.cyl(0.18, 0.05, 0, 0.06, 0.78, 'Granite', seg=16); m.cyl(0.15, 0.01, 0, 0.11, 0.78, 'Water', seg=16); m.cyl(0.015, 0.14, 0, 0.11, 0.78, 'Ice', seg=6)
    m.cyl(0.008, 1.6, 0, 1.43, -0.2, 'Steel', seg=4) if False else m.cyl(0.008, 0.45, 0, 1.49, -0.2, 'Steel', seg=4)
    m.box(0.16, 0.1, 0.004, 0.08, 1.82, -0.2, 'Flag'); m.cyl(0.02, 0.004, 0.08, 1.87, -0.198, 'Sign_Red', seg=8)
    for (x, z) in [(-0.85, 0.85), (0.85, 0.85), (-0.85, 0.5), (0.85, 0.5)]: m.tree(x, z, 0.55, 'round', y=0.06)
    for (x, z) in [(-0.5, 0.62), (0.5, 0.62)]: m.box(0.3, 0.06, 0.12, x, 0.06, z, 'Hedge')

# ---------------------------------------------------------------- 7. 행정복지센터
@hero('community')
def community3(m):
    m.lot('Asphalt'); m.box(1.96, 0.004, 0.75, 0, 0.06, 0.6, 'Paving')
    m.box(1.15, 0.9, 0.85, -0.2, 0.06, -0.45, 'Beige'); m.windows(1.15, 0.85, 0.06, 3, 0.3, -0.2, -0.45, bw=0.22, lit=0.45, glass='GlassBlue')
    m.box(0.5, 0.9, 0.87, -0.35, 0.06, -0.45, 'GlassBlue'); [m.box(0.51, 0.02, 0.88, -0.35, 0.36 + f * 0.3, -0.45, 'White') for f in range(2)]
    for q in range(5): m.box(0.015, 0.9, 0.88, -0.6 + q * 0.125, 0.06, -0.45, 'White')
    m.box(0.3, 1.02, 0.88, 0.47, 0.06, -0.45, 'Orange'); m.windows(0.3, 0.88, 0.06, 3, 0.3, 0.47, -0.45, bw=0.18, lit=0.4, glass='GlassBlue', sides=(1, 0, 0, 1))
    m.box(1.2, 0.05, 0.9, -0.2, 0.96, -0.45, 'White')
    m.box(0.55, 0.035, 0.28, -0.35, 0.36, 0.1, 'White'); [m.cyl(0.015, 0.3, -0.35 + s * 0.25, 0.06, 0.22, 'White', seg=6) for s in (-1, 1)]
    m.box(0.5, 0.06, 0.012, -0.35, 0.42, 0.24, 'Sign_Blue')
    for i in range(5):
        x = -0.75 + i * 0.32; m.box(0.012, 0.004, 0.36, x - 0.16, 0.062, 0.68, 'White')
        if i % 2 == 0: m.car(x, 0.68, math.pi / 2, None, 0.06)
    m.box(0.012, 0.004, 0.36, 0.85, 0.062, 0.68, 'White')
    for (x, z) in [(0.85, -0.85), (-0.88, -0.88), (0.85, 0.2), (-0.88, 0.25)]: m.tree(x, z, 0.5, 'round', y=0.06)
    m.box(0.2, 0.08, 0.2, 0.85, 0.06, -0.3, 'Hedge')

# ---------------------------------------------------------------- 8. 우체국 (일반 편지봉투 표시)
def envelope(m, x, y, z, s=1.0, bg='PostRed'):
    m.box(0.24 * s, 0.16 * s, 0.012, x, y, z, bg); m.box(0.17 * s, 0.1 * s, 0.014, x, y + 0.03 * s, z, 'White')
    m.prism([(-0.085 * s, 0.13 * s), (0.085 * s, 0.13 * s), (0, 0.075 * s)], 0.016, 0.016, x, y, z, bg)
@hero('post')
def post3(m):
    m.lot('Asphalt'); m.box(1.96, 0.004, 0.6, 0, 0.06, 0.66, 'Paving')
    m.box(1.3, 0.7, 0.9, -0.15, 0.06, -0.4, 'White'); m.windows(1.3, 0.9, 0.38, 1, 0.32, -0.15, -0.4, bw=0.22, lit=0.45, glass='GlassBlue')
    m.box(1.31, 0.06, 0.91, -0.15, 0.37, -0.4, 'PostRed'); m.box(1.34, 0.05, 0.94, -0.15, 0.76, -0.4, 'Concrete')
    m.box(0.32, 0.82, 0.92, 0.48, 0.06, -0.4, 'PostRed'); m.quad(0.48, 0.4, 0.061, 0, 1, 0.2, 0.6, 'GlassBlue')
    m.quad(-0.35, 0.2, 0.051, 0, 1, 0.7, 0.26, 'GlassLit'); m.box(0.76, 0.03, 0.2, -0.35, 0.34, 0.12, 'White')
    m.box(0.62, 0.14, 0.02, -0.4, 0.55, 0.06, 'White'); envelope(m, -0.62, 0.51, 0.075, 0.8); m.box(0.3, 0.05, 0.012, -0.32, 0.56, 0.072, 'PostRed')
    envelope(m, 0.48, 0.62, 0.065, 0.9, 'White')
    m.box(0.08, 0.16, 0.07, 0.15, 0.06, 0.42, 'PostRed'); m.box(0.09, 0.02, 0.08, 0.15, 0.22, 0.42, 'PostRed'); m.box(0.05, 0.008, 0.002, 0.15, 0.18, 0.457, 'Black')
    m.box(0.4, 0.18, 0.2, 0.6, 0.06, 0.62, 'White'); m.box(0.14, 0.15, 0.2, 0.84, 0.06, 0.62, 'PostRed'); m.box(0.4, 0.04, 0.21, 0.6, 0.2, 0.62, 'PostRed'); m.box(0.1, 0.07, 0.19, 0.85, 0.15, 0.62, 'Glass')
    for x in (0.52, 0.8): m.hcyl(0.035, 0.22, x, 0.095, 0.62, 'Tire', axis='z')
    for (x, z) in [(-0.88, -0.88), (0.88, -0.88), (-0.88, 0.75), (-0.6, 0.85)]: m.tree(x, z, 0.5, 'round', y=0.06)
    for q in range(3): m.box(0.012, 0.004, 0.3, -0.2 + q * 0.25, 0.062, 0.68, 'White')

# ---------------------------------------------------------------- 9. 어린이집
@hero('daycare')
def daycare3(m):
    m.lot('Lawn'); m.box(1.2, 0.006, 0.55, 0.25, 0.06, 0.55, 'PavingRed')
    m.box(1.2, 0.55, 0.7, -0.15, 0.06, -0.45, 'PeachWall'); m.windows(1.2, 0.7, 0.06, 2, 0.26, -0.15, -0.45, bw=0.24, lit=0.4, glass='GlassBlue', frame='White')
    m.gable(0.7, 1.2, 0.3, -0.15, 0.61, -0.45, 'RoofYellow', ry=math.pi / 2, over=0.06)
    m.box(0.45, 0.7, 0.3, -0.15, 0.06, -0.05, 'PeachWall'); m.gable(0.45, 0.38, 0.22, -0.15, 0.76, -0.03, 'RoofYellow', ry=0, over=0.04)
    m.cyl(0.08, 0.02, -0.15, 0.6, 0.1, 'White', seg=16) if False else m.hcyl(0.08, 0.02, -0.15, 0.52, 0.1, 'White', seg=16, axis='z'); m.hcyl(0.065, 0.022, -0.15, 0.52, 0.104, 'GlassBlue', seg=16, axis='z')
    m.box(0.18, 0.28, 0.02, -0.15, 0.06, 0.105, 'GlassLit'); m.box(0.34, 0.03, 0.16, -0.15, 0.34, 0.18, 'Sign_Yellow')
    m.box(0.3, 0.07, 0.012, -0.15, 0.44, 0.112, 'Sign_White')
    for i, c in enumerate(['Red', 'Yellow', 'Green', 'Blue']): m.box(0.06, 0.06, 0.004, -0.6 + i * 0.07, 0.48, -0.098, c)
    # 놀이터
    m.box(0.14, 0.32, 0.14, 0.5, 0.06, 0.4, 'Blue'); m.box(0.16, 0.03, 0.16, 0.5, 0.38, 0.4, 'Red')
    for q in range(8): m.box(0.1, 0.02, 0.06, 0.5, 0.36 - q * 0.04, 0.48 + q * 0.04, 'Yellow')
    for x in (0.12, 0.32): m.beam((x, 0.06, 0.7), (x, 0.36, 0.62), 0.02, 'Red'); m.beam((x, 0.06, 0.54), (x, 0.36, 0.62), 0.02, 'Red')
    m.beam((0.1, 0.36, 0.62), (0.34, 0.36, 0.62), 0.02, 'Red')
    for x in (0.17, 0.27): m.box(0.004, 0.2, 0.004, x, 0.16, 0.62, 'MetalDark'); m.box(0.06, 0.012, 0.04, x, 0.15, 0.62, 'Yellow')
    m.box(0.3, 0.03, 0.3, 0.75, 0.06, 0.75, 'Wood'); m.box(0.26, 0.01, 0.26, 0.75, 0.08, 0.75, 'Sand')
    for i in range(22):  # 울타리
        x = -0.95 + i * 0.09; m.box(0.025, 0.14, 0.02, x, 0.06, 0.95, 'White')
    m.box(1.95, 0.02, 0.02, 0, 0.15, 0.95, 'White')
    for (x, z) in [(-0.85, 0.5), (-0.85, -0.85), (0.85, -0.6), (0.85, 0.2)]: m.tree(x, z, 0.55, 'round', y=0.06)

# ---------------------------------------------------------------- 10. 초등학교
@hero('school')
def school3(m):
    m.lot('Lawn')
    m.box(1.3, 0.008, 0.7, 0, 0.06, 0.45, 'Track'); m.box(1.0, 0.009, 0.42, 0, 0.06, 0.45, 'Pitch')
    for sx in (-1, 1): m.cyl(0.35, 0.008, sx * 0.5, 0.06, 0.45, 'Track', seg=16)
    m.box(0.012, 0.004, 0.42, 0, 0.07, 0.45, 'White'); m.cyl(0.08, 0.004, 0, 0.07, 0.45, 'White', seg=14); m.cyl(0.07, 0.005, 0, 0.07, 0.45, 'Pitch', seg=14)
    for sx in (-1, 1): m.box(0.012, 0.09, 0.14, sx * 0.48, 0.06, 0.45, 'White')
    for sx in (-1, 1):
        m.box(0.72, 0.9, 0.48, sx * 0.55, 0.06, -0.55, 'Brick'); m.windows(0.72, 0.48, 0.06, 3, 0.3, sx * 0.55, -0.55, bw=0.16, lit=0.45, glass='GlassBlue', frame='White')
        m.box(0.74, 0.05, 0.5, sx * 0.55, 0.96, -0.55, 'White')
        for f in range(1, 3): m.box(0.73, 0.02, 0.49, sx * 0.55, 0.06 + f * 0.3, -0.55, 'White')
    m.box(0.42, 1.05, 0.55, 0, 0.06, -0.52, 'Beige'); m.box(0.26, 0.85, 0.02, 0, 0.1, -0.24, 'GlassBlue')
    for q in range(3): m.box(0.27, 0.015, 0.025, 0, 0.36 + q * 0.27, -0.235, 'White')
    m.box(0.44, 0.05, 0.57, 0, 1.11, -0.52, 'White')
    m.box(0.22, 0.4, 0.22, 0, 1.16, -0.52, 'Brick'); m.hcyl(0.07, 0.015, 0, 1.38, -0.405, 'Clock', seg=16, axis='z'); m.hcyl(0.075, 0.01, 0, 1.38, -0.408, 'IronDark', seg=16, axis='z')
    m.box(0.008, 0.05, 0.004, 0, 1.39, -0.395, 'Black'); m.box(0.035, 0.008, 0.004, 0.015, 1.38, -0.395, 'Black')
    m.gable(0.28, 0.28, 0.16, 0, 1.56, -0.52, 'Roof_Red', ry=0, over=0.03)
    m.box(0.3, 0.03, 0.14, 0, 0.36, -0.18, 'White'); [m.cyl(0.012, 0.3, s * 0.12, 0.06, -0.13, 'White', seg=6) for s in (-1, 1)]
    m.box(0.36, 0.06, 0.01, 0, 0.98, -0.243, 'Sign_White')
    m.cyl(0.006, 0.5, 0.85, 0.06, -0.05, 'Steel', seg=4); m.box(0.12, 0.07, 0.004, 0.91, 0.5, -0.05, 'Flag')
    for (x, z) in [(-0.92, 0.9), (0.92, 0.9), (-0.92, 0.0), (0.92, -0.1)]: m.tree(x, z, 0.42, 'round', y=0.06)
    for sx in (-1, 1): m.box(0.06, 0.22, 0.06, sx * 0.2, 0.06, 0.96, 'Brick'); m.box(0.08, 0.03, 0.08, sx * 0.2, 0.28, 0.96, 'White')
    for (x, z) in [(-0.92, -0.1), (0.92, 0.2)]: m.tree(x, z, 0.45, 'pine', y=0.06)
'''
'''
