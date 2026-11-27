# ============ 교통시설 10종 (사용자 캐릭터 시트 기반, 세부 모델) ============
# executed inside models.py after gallery24.py.  three.js coords, front = +z (road side)
import lib as _lib
_lib.PALETTE.update({
    'RoofSilver': (0xd9dee3, 0.45, 0.35), 'CraneBlue': (0x2f62b8, 0.5, 0.35), 'BikeBlue': (0x2a7fd4, 0.4, 0.3), 'Orange_Trim': (0xd9893a, 0.55, 0.1),
    'Hull_Navy': (0x24364f, 0.6, 0.2), 'Barrier_Y': (0xf2c230, 0.6, 0), 'SignGreen': (0x1f7a4d, 0.6, 0), 'Pier': (0xb9bec6, 0.85, 0),
})

def vault(m, W, D, h, x, y, z, mat='RoofSilver', n=14, t=0.035, axis='x', ribs=None, ribmat='MetalDark', wave=None):
    """curved slab: profile across W (along `axis`), extruded D. y = y + h*(1-(u/(W/2))^2) (or wave(u) if given)."""
    prof = []
    for i in range(n + 1):
        u = -W / 2 + W * i / n
        yy = wave(u) if wave else h * (1 - (2 * u / W) ** 2)
        prof.append((u, yy))
    V = []; F = []
    def P(u, yy, w):
        return (x + u, y + yy, z + w) if axis == 'x' else (x + w, y + yy, z + u)
    for (u, yy) in prof:
        for w in (-D / 2, D / 2): V.append(P(u, yy, w)); V.append(P(u, yy - t, w))
    flip = axis != 'x'
    def q(a, b, c, d): F.append((d, c, b, a) if flip else (a, b, c, d))
    for i in range(n):
        a = i * 4; b = (i + 1) * 4
        q(a + 2, b + 2, b + 0, a + 0)       # top
        q(a + 1, b + 1, b + 3, a + 3)       # bottom
        q(a + 0, b + 0, b + 1, a + 1)       # front edge (w=-D/2)
        q(a + 3, b + 3, b + 2, a + 2)       # back edge
    q(0, 1, 3, 2); e = n * 4; q(e + 2, e + 3, e + 1, e + 0)
    m._add(V, F, mat)
    if ribs:
        for i in range(ribs + 1):
            w = -D / 2 + D * i / ribs
            for k in range(n):
                (u0, y0), (u1, y1) = prof[k], prof[k + 1]
                m.beam(P(u0, y0 + 0.004, w), P(u1, y1 + 0.004, w), 0.022, ribmat)

def glasswall(m, w, h, x, y, z, ry=0, nx=4, ny=2, mat='GlassBlue', frame='MetalDark', t=0.02):
    m.box(w, h, t, x, y, z, mat, ry)
    c, s = math.cos(ry), math.sin(ry)
    for i in range(nx + 1):
        u = -w / 2 + w * i / nx; m.box(0.018, h, t + 0.012, x + u * c, y, z - u * s, frame, ry)
    for j in range(ny + 1):
        m.box(w, 0.018, t + 0.012, x, y + h * j / ny - (0.018 if j == ny else 0), z, frame, ry)

def bike(m, x, z, ry=0, y=0.06, col='BikeBlue', s=1.0):
    c, sn = math.cos(ry), math.sin(ry)
    def P(u, v=0): return (x + u * c, y + v, z - u * sn)
    r = 0.055 * s
    for u in (-0.08 * s, 0.08 * s):
        px, _, pz = P(u); m.hcyl(r, 0.012, px, y + r, pz, 'Tire', seg=8, axis='x' if abs(sn) > 0.7 else 'z')
    a, b, cc, d = P(-0.08 * s, r), P(0.0, r), P(0.06 * s, r + 0.07 * s), P(-0.04 * s, r + 0.07 * s)
    for (p0, p1) in [(a, b), (b, cc), (cc, P(0.08 * s, r)), (d, b), (a, d), (d, cc)]: m.beam(p0, p1, 0.012 * s, col)
    sx_, sy_, sz_ = P(-0.04 * s, r + 0.08 * s); m.box(0.04 * s, 0.01, 0.02, sx_, sy_, sz_, 'Black', ry)
    m.box(0.012, 0.01, 0.07 * s, P(0.06 * s, 0)[0], y + r + 0.085 * s, P(0.06 * s, 0)[2], 'Black', ry)
    m.box(0.05 * s, 0.03 * s, 0.04 * s, P(0.1 * s, 0)[0], y + r + 0.05 * s, P(0.1 * s, 0)[2], col, ry)

def bus3d(m, x, z, ry=0, y=0.06, col='Sign_Green', L=1.0):
    c, s = math.cos(ry), math.sin(ry)
    m.box(L, 0.2, 0.3, x, y + 0.05, z, col, ry); m.box(L - 0.04, 0.1, 0.31, x, y + 0.16, z, 'Glass', ry); m.box(L, 0.03, 0.3, x, y + 0.26, z, 'White', ry)
    for u in (-L * 0.32, L * 0.32):
        for w in (-0.15, 0.15): m.hcyl(0.055, 0.04, x + u * c + w * s, y + 0.055, z - u * s + w * c, 'Tire', seg=10, axis='x' if abs(s) > 0.7 else 'z')

def lamp2(m, x, z, h=0.9, ry=0, y=0.06, arm=0.18):
    c, s = math.cos(ry), math.sin(ry)
    m.cyl(0.016, h, x, y, z, 'MetalDark', seg=6)
    m.box(arm, 0.014, 0.016, x + arm / 2 * c, y + h, z - arm / 2 * s, 'MetalDark', ry)
    m.box(0.07, 0.02, 0.04, x + arm * c, y + h - 0.02, z - arm * s, 'Lamp', ry)

def shrub(m, x, z, r=0.07, y=0.06): m.sphere(r, x, y + r * 0.6, z, 'Hedge', seg=8, rings=5, sy=0.8)

def rotate_model(m, quarter):
    """rotate the whole built model by quarter*90deg about the vertical axis (three: +z -> -x for quarter=1)."""
    for k in range(quarter % 4):
        m.v = [(by, -bx, bz) for (bx, by, bz) in m.v]

# ---------------------------------------------------------------- 버스정류장
@hero('bus')
def bus_stop3(m):
    m.lot('Paving'); m.box(1.96, 0.02, 0.5, 0, 0.06, 0.73, 'Concrete'); m.box(1.96, 0.05, 0.04, 0, 0.06, 0.97, 'Curb')
    z0 = 0.62
    m.box(1.3, 0.035, 0.46, 0, 0.08, z0, 'Concrete')
    glasswall(m, 1.2, 0.5, 0, 0.115, z0 - 0.2, nx=5, ny=1)
    for sx in (-1, 1): glasswall(m, 0.36, 0.5, sx * 0.6, 0.115, z0 - 0.02, ry=math.pi / 2, nx=1, ny=1)
    for sx in (-0.62, 0.62):
        for sz in (-0.21, 0.17): m.box(0.035, 0.56, 0.035, sx, 0.115, z0 + sz, 'MetalDark')
    vault(m, 0.52, 1.42, 0.06, 0, 0.675, z0 - 0.02, 'RoofSilver', n=8, t=0.03, axis='z')
    vault(m, 0.4, 1.3, 0.05, 0, 0.69, z0 - 0.02, 'GlassBlue', n=8, t=0.012, axis='z')
    m.box(0.62, 0.03, 0.13, 0, 0.21, z0 - 0.1, 'Wood_Warm'); m.box(0.62, 0.09, 0.02, 0, 0.24, z0 - 0.16, 'Wood_Warm')
    for sx in (-0.27, 0.27): m.box(0.02, 0.1, 0.1, sx, 0.115, z0 - 0.1, 'MetalDark')
    m.box(0.12, 0.6, 0.08, -0.82, 0.08, z0 + 0.05, 'MetalDark'); m.box(0.085, 0.32, 0.084, -0.82, 0.3, z0 + 0.05, 'GlassBlueLit'); m.box(0.09, 0.05, 0.086, -0.82, 0.62, z0 + 0.05, 'Sign_Blue')
    m.cyl(0.012, 0.9, 0.85, 0.08, z0 + 0.25, 'Steel', seg=6); m.box(0.16, 0.16, 0.012, 0.85, 0.86, z0 + 0.25, 'Sign_Blue'); m.box(0.1, 0.06, 0.014, 0.85, 0.89, z0 + 0.25, 'White')
    for (x, z) in [(-0.75, 0.25), (0.75, 0.25)]: shrub(m, x, z, 0.08, 0.08)
    m.box(1.96, 0.012, 0.9, 0, 0.06, -0.42, 'Lawn')
    for (x, z) in [(-0.6, -0.5), (0.1, -0.6), (0.7, -0.45)]: m.tree(x, z, 0.5, 'round', y=0.06)
    m.bench(-0.3, -0.12, 0, 0.06)

# ---------------------------------------------------------------- 버스터미널 (2x2)
@hero('busterm')
def busterm3(m):
    m.box(3.96, 0.06, 3.96, 0, 0, 0, 'Asphalt')
    m.box(3.96, 0.012, 1.7, 0, 0.06, -1.1, 'Paving')
    # main hall
    W, D, H, zc = 3.0, 1.3, 0.85, -1.15
    glasswall(m, W, H, 0, 0.06, zc + D / 2, nx=12, ny=3)
    glasswall(m, W, H, 0, 0.06, zc - D / 2, nx=12, ny=3)
    for sx in (-1, 1):
        m.box(0.36, H, D, sx * (W / 2 - 0.18), 0.06, zc, 'Stone_Cream')
        glasswall(m, D * 0.6, H * 0.7, sx * (W / 2 + 0.002), 0.12, zc, ry=math.pi / 2, nx=3, ny=2)
    m.box(W - 0.72, H, D - 0.04, 0, 0.06, zc, 'GlassBlueLit')
    wave = lambda u: 0.16 * (1 - (2 * u / (W + 0.6)) ** 2) + 0.06 * math.cos(u * 2.2) ** 2
    vault(m, W + 0.6, D + 0.7, 0, 0, 0.06 + H, zc + 0.1, 'RoofSilver', n=24, t=0.05, wave=wave)
    vault(m, W * 0.55, 0.36, 0, 0, 0.06 + H + 0.02, zc - 0.05, 'GlassBlue', n=16, t=0.02, wave=lambda u: wave(u) + 0.015, ribs=4)
    for sx in (-1, 1):   # V-shaped columns at the front
        bx = sx * 1.05
        m.beam((bx, 0.06, zc + D / 2 + 0.3), (bx - 0.28, 0.06 + H + 0.12, zc + D / 2 + 0.3), 0.05, 'White')
        m.beam((bx, 0.06, zc + D / 2 + 0.3), (bx + 0.28, 0.06 + H + 0.12, zc + D / 2 + 0.3), 0.05, 'White')
        m.box(0.12, 0.04, 0.12, bx, 0.06, zc + D / 2 + 0.3, 'Concrete')
    m.box(1.0, 0.04, 0.32, 0, 0.36, zc + D / 2 + 0.16, 'White'); m.box(0.9, 0.06, 0.02, 0, 0.42, zc + D / 2 + 0.31, 'Sign_Blue')
    for sx in (-0.3, 0, 0.3): m.box(0.18, 0.3, 0.02, sx, 0.06, zc + D / 2 + 0.012, 'GlassBlueLit')
    for (x, z) in [(-1.75, -0.35), (1.75, -0.35), (-1.75, -1.85), (1.75, -1.85)]: m.box(0.3, 0.1, 0.3, x, 0.06, z, 'Hedge'); m.tree(x, z, 0.5, 'round', y=0.16)
    # bus bays (sawtooth islands) + buses
    for i in range(5):
        x = -1.6 + i * 0.8
        m.prism([(-0.35, 0.0), (0.35, 0.0), (0.35, 0.03), (-0.35, 0.03)], 0.14, 0.14, x + 0.05, 0.06, 0.55, 'Concrete', -0.5)
        m.box(0.03, 0.26, 0.03, x + 0.3, 0.09, 0.4, 'MetalDark'); m.box(0.26, 0.02, 0.12, x + 0.2, 0.35, 0.45, 'RoofSilver', -0.5)
        for q in range(2): m.box(0.012, 0.004, 0.62, x - 0.05 + q * 0.5, 0.062, 1.2, 'White')
        if i % 2 == 0: bus3d(m, x + 0.25, 1.1, ry=math.pi / 2 - 0.5 + 0.5, col=['Sign_Green', 'Sign_Blue', 'Red_Accent'][i // 2], L=0.95)
    m.box(3.96, 0.004, 0.1, 0, 0.062, 1.75, 'Barrier_Y')
    for x in (-1.85, 1.85): lamp2(m, x, 0.3, 1.0, ry=math.pi if x > 0 else 0)

# ---------------------------------------------------------------- 지하철역 출입구
@hero('subway')
def subway3(m):
    m.lot('Paving')
    W, D = 1.3, 1.25; zc = -0.1
    m.box(W + 0.3, 0.3, D, 0, 0.06, zc, 'Granite')
    for sx in (-1, 1): m.box(0.18, 0.42, D, sx * (W / 2 + 0.06), 0.06, zc, 'Concrete'); m.box(0.2, 0.03, D + 0.02, sx * (W / 2 + 0.06), 0.48, zc, 'StoneDark')
    vault(m, W, D, 0.48, 0, 0.36, zc, 'GlassBlue', n=16, t=0.02, axis='x', ribs=6, ribmat='Metal_Frame')
    for q in range(1, 4):   # longitudinal ribs
        u = -W / 2 + W * q / 4; yy = 0.36 + 0.48 * (1 - (2 * u / W) ** 2)
        m.box(0.022, 0.022, D, u, yy, zc, 'Metal_Frame')
    # front arch portal
    for k in range(16):
        a0, a1 = math.pi * k / 16, math.pi * (k + 1) / 16
        p0 = (math.cos(a0) * W / 2, 0.36 + math.sin(a0) * 0.48 * 1.0, zc + D / 2 + 0.03); p1 = (math.cos(a1) * W / 2, 0.36 + math.sin(a1) * 0.48, zc + D / 2 + 0.03)
        m.beam(p0, p1, 0.07, 'Stone_Cream')
    m.box(W - 0.08, 0.3, 0.02, 0, 0.36, zc + D / 2 + 0.02, 'GlassBlue')
    # stairs going down at front
    for q in range(6): m.box(0.62, 0.04, 0.09, 0, 0.3 - q * 0.04, zc + D / 2 - 0.05 - q * 0.09, 'Concrete')
    m.box(0.66, 0.3, 0.02, 0, 0.06, zc + D / 2 + 0.03, 'Black')
    for sx in (-1, 1): m.box(0.02, 0.12, 0.55, sx * 0.34, 0.36, zc + D / 2 - 0.27, 'GlassRail'); m.box(0.025, 0.02, 0.56, sx * 0.34, 0.48, zc + D / 2 - 0.27, 'Steel')
    m.box(0.5, 0.1, 0.03, 0, 0.98, zc + D / 2 + 0.06, 'Sign_Blue'); m.cyl(0.05, 0.01, -0.18, 1.03, zc + D / 2 + 0.078, 'White', seg=12)
    for sx in (-1, 1): m.box(0.36, 0.16, 0.3, sx * 0.72, 0.06, 0.75, 'StoneDark'); shrub(m, sx * 0.72, 0.75, 0.13, 0.22)
    m.box(0.25, 0.25, 0.18, 0.7, 0.36, zc - 0.4, 'Metal_Frame'); [m.box(0.26, 0.015, 0.19, 0.7, 0.4 + q * 0.05, zc - 0.4, 'MetalDark') for q in range(4)]
    for x in (-0.85, 0.85): lamp2(m, x, 0.9, 0.85, ry=0 if x < 0 else math.pi)

# ---------------------------------------------------------------- 기차역 (입구는 -x, 승강장은 +x 쪽)
def mansard(m, w, d, h, x, y, z, mat='Roof_Slate'):
    m.hip(w, d, h, x, y, z, mat, over=0.03)
@hero('station')
def station3(m):
    m.lot('Paving'); m.box(1.96, 0.01, 0.5, 0, 0.06, 0.72, 'Granite')
    # wings
    for sx in (-1, 1):
        cx = sx * 0.55
        m.box(0.7, 0.42, 0.62, cx, 0.06, 0.05, 'Stone_Cream'); m.box(0.72, 0.04, 0.64, cx, 0.06, 0.05, 'StoneDark')
        m.box(0.72, 0.03, 0.64, cx, 0.47, 0.05, 'White')
        mansard(m, 0.74, 0.66, 0.2, cx, 0.5, 0.05)
        for q in range(4):
            wx = cx - 0.24 + q * 0.16
            m.box(0.075, 0.2, 0.012, wx, 0.15, 0.365, 'GlassBlue'); m.hcyl(0.0375, 0.012, wx, 0.35, 0.365, 'GlassBlue', seg=10, axis='z')
            m.box(0.095, 0.02, 0.016, wx, 0.13, 0.367, 'White')
            m.box(0.06, 0.07, 0.06, wx, 0.55, 0.27, 'White'); m.gable(0.07, 0.07, 0.04, wx, 0.62, 0.27, 'Roof_Dark', ry=0, over=0.01)
        for q in range(5): m.box(0.03, 0.42, 0.02, cx - 0.33 + q * 0.165, 0.06, 0.368, 'White')
    # central pavilion
    m.box(0.56, 0.62, 0.74, 0, 0.06, 0.1, 'Stone_Cream'); m.box(0.58, 0.03, 0.76, 0, 0.68, 0.1, 'White')
    m.box(0.36, 0.3, 0.012, 0, 0.12, 0.475, 'GlassBlueLit')
    for k in range(12):
        a0, a1 = math.pi * k / 12, math.pi * (k + 1) / 12
        m.beam((math.cos(a0) * 0.18, 0.42 + math.sin(a0) * 0.16, 0.478), (math.cos(a1) * 0.18, 0.42 + math.sin(a1) * 0.16, 0.478), 0.03, 'White')
    m.hcyl(0.17, 0.008, 0, 0.42, 0.474, 'GlassBlue', seg=16, axis='z')
    for q in range(5): m.box(0.008, 0.3, 0.014, -0.12 + q * 0.06, 0.12, 0.48, 'White')
    m.box(0.5, 0.03, 0.18, 0, 0.42, 0.56, 'MetalDark'); [m.cyl(0.012, 0.36, s * 0.22, 0.06, 0.63, 'MetalDark', seg=6) for s in (-1, 1)]
    for sx in (-0.26, 0.26): m.box(0.06, 0.62, 0.06, sx, 0.06, 0.47, 'White')
    m.box(0.36, 0.2, 0.36, 0, 0.71, 0.1, 'Stone_Cream'); m.hcyl(0.065, 0.012, 0, 0.81, 0.285, 'Clock', seg=16, axis='z'); m.hcyl(0.07, 0.008, 0, 0.81, 0.282, 'Gold_Trim', seg=16, axis='z')
    m.sphere(0.19, 0, 0.91, 0.1, 'Roof_Slate', seg=16, rings=8, half=True, smooth=True); m.cyl(0.02, 0.12, 0, 1.08, 0.1, 'Gold_Trim', seg=6, r2=0.005)
    for sx in (-1, 1): m.box(0.07, 0.24, 0.07, sx * 0.22, 0.71, 0.27, 'Stone_Cream'); m.cyl(0.03, 0.06, sx * 0.22, 0.95, 0.27, 'Gold_Trim', seg=6, r2=0.0)
    # glass platform shed behind (−z → becomes +x after rotation, toward the rails)
    vault(m, 1.7, 0.72, 0.32, 0, 0.42, -0.62, 'GlassBlue', n=16, t=0.02, axis='x', ribs=5, ribmat='Metal_Frame')
    for sx in (-0.85, -0.3, 0.3, 0.85): m.box(0.03, 0.38, 0.03, sx, 0.06, -0.62 + 0.33, 'MetalDark'); m.box(0.03, 0.38, 0.03, sx, 0.06, -0.62 - 0.33, 'MetalDark')
    m.box(1.8, 0.08, 0.5, 0, 0.06, -0.72, 'Concrete'); m.box(1.8, 0.012, 0.04, 0, 0.14, -0.95, 'Barrier_Y')
    for x in (-0.5, 0.0, 0.5): m.bench(x, -0.62, math.pi, 0.14)
    for (x, z) in [(-0.85, 0.82), (0.85, 0.82)]: m.tree(x, z, 0.45, 'round', y=0.06)
    for x in (-0.45, 0.45): lamp2(m, x, 0.85, 0.7)
    rotate_model(m, 1)

# ---------------------------------------------------------------- 공영 자전거 대여소
@hero('bike')
def bike3(m):
    m.lot('Paving'); m.box(1.96, 0.01, 0.5, 0, 0.06, 0.72, 'Concrete')
    m.box(1.5, 0.02, 0.6, 0.05, 0.06, 0.25, 'PavingRed')
    for x in (-0.6, 0.7): m.box(0.07, 0.7, 0.18, x, 0.08, 0.02, 'MetalDark')
    m.box(1.62, 0.05, 0.62, 0.05, 0.78, 0.2, 'Metal_Frame'); m.box(1.5, 0.02, 0.5, 0.05, 0.83, 0.2, 'GlassBlue')
    for q in range(6): m.box(0.012, 0.025, 0.52, -0.65 + q * 0.28, 0.835, 0.2, 'MetalDark')
    m.box(0.22, 0.62, 0.16, -0.82, 0.08, 0.3, 'MetalDark'); m.box(0.16, 0.2, 0.012, -0.82, 0.42, 0.385, 'GlassBlueLit'); m.box(0.16, 0.05, 0.012, -0.82, 0.64, 0.385, 'BikeBlue')
    m.box(0.06, 0.04, 0.012, -0.82, 0.3, 0.385, 'Black')
    for i in range(6):
        x = -0.48 + i * 0.22
        m.box(0.04, 0.16, 0.05, x, 0.08, 0.02, 'Metal_Frame'); m.box(0.03, 0.03, 0.012, x, 0.2, 0.05, 'LightBlue')
        bike(m, x, 0.22, ry=-math.pi / 2, y=0.08, s=1.4)
    m.box(1.96, 0.012, 0.7, 0, 0.06, -0.6, 'Lawn')
    for (x, z) in [(-0.7, -0.6), (0.0, -0.7), (0.7, -0.55)]: m.tree(x, z, 0.5, 'round', y=0.06)
    m.box(0.4, 0.05, 0.12, 0.75, 0.06, 0.7, 'Wood_Warm')

# ---------------------------------------------------------------- 자전거 보관소
@hero('bikepark')
def bikepark3(m):
    m.lot('Paving')
    W, D, zc = 1.6, 1.15, -0.05
    m.box(W + 0.1, 0.03, D + 0.1, 0, 0.06, zc, 'Concrete')
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(0.06, 0.7, 0.06, sx * W / 2, 0.09, zc + sz * D / 2, 'White')
    for sz in (-1, 1): glasswall(m, W, 0.56, 0, 0.09, zc + sz * D / 2, nx=6, ny=2)
    for sx in (-1, 1): glasswall(m, D, 0.56, sx * W / 2, 0.09, zc, ry=math.pi / 2, nx=4, ny=2)
    m.box(0.36, 0.5, 0.025, 0, 0.09, zc + D / 2 + 0.005, 'Black')
    vault(m, W + 0.24, D + 0.24, 0.22, 0, 0.78, zc, 'GlassBlue', n=16, t=0.02, axis='x', ribs=5, ribmat='RoofSilver')
    for sx in (-1, 1): m.box(0.06, 0.06, D + 0.26, sx * (W / 2 + 0.1), 0.75, zc, 'RoofSilver')
    for sz in (-1, 1): vault(m, W + 0.26, 0.04, 0.22, 0, 0.775, zc + sz * (D / 2 + 0.12), 'Orange_Trim', n=16, t=0.05, axis='x')
    for row in (-0.25, 0.25):
        for i in range(7): bike(m, -0.6 + i * 0.2, zc + row, ry=-math.pi / 2, y=0.09, col=['BikeBlue', 'Red', 'Black', 'Green'][i % 4], s=1.3)
    for (x, z) in [(-0.85, -0.78), (0.85, -0.78), (-0.85, 0.72), (0.85, 0.72)]: m.box(0.2, 0.1, 0.2, x, 0.06, z, 'StoneDark'); shrub(m, x, z, 0.12, 0.16)

# ---------------------------------------------------------------- 여객선 터미널 (2x2, 물은 +z)
@hero('port_ferry')
def port_ferry3(m):
    m.box(3.96, 0.06, 1.98, 0, 0, -0.99, 'Paving'); m.box(3.96, 0.4, 0.16, 0, -0.34, -0.08, 'Concrete'); m.box(3.96, 0.03, 0.18, 0, 0.06, -0.09, 'Granite')   # 안벽: 땅(−z)과 물(+z) 경계 z=0
    W, D, H, zc = 2.6, 1.1, 0.62, -0.95
    glasswall(m, W, H, 0, 0.06, zc + D / 2, nx=10, ny=2); glasswall(m, W, H, 0, 0.06, zc - D / 2, nx=10, ny=2)
    for sx in (-1, 1): glasswall(m, D, H, sx * W / 2, 0.06, zc, ry=math.pi / 2, nx=4, ny=2)
    m.box(W - 0.04, H, D - 0.04, 0, 0.06, zc, 'GlassBlueLit')
    for i in range(7): m.box(0.05, H, 0.05, -W / 2 + 0.02 + i * (W - 0.04) / 6, 0.06, zc + D / 2 + 0.25, 'White')
    wave = lambda u: 0.34 * math.exp(-((u - 0.75) / 0.6) ** 2) + 0.34 * math.exp(-((u + 0.75) / 0.6) ** 2) + 0.05
    vault(m, W + 0.7, D + 0.8, 0, 0, 0.06 + H, zc + 0.1, 'White', n=30, t=0.05, wave=wave)
    vault(m, 0.5, D + 0.6, 0, 0, 0.06 + H + 0.01, zc + 0.1, 'GlassBlue', n=8, t=0.02, wave=lambda u: wave(u) + 0.02)
    m.box(1.2, 0.04, 0.35, 0, 0.36, zc + D / 2 + 0.17, 'White'); m.box(1.0, 0.07, 0.02, 0, 0.41, zc + D / 2 + 0.35, 'Sign_Blue')
    for sx in (-0.3, 0, 0.3): m.box(0.2, 0.3, 0.02, sx, 0.06, zc + D / 2 + 0.012, 'GlassLit')
    # gangway to ferry
    m.beam((1.35, 0.32, -0.15), (1.35, 0.2, 0.62), 0.2, 'Metal_Frame'); m.beam((1.35, 0.42, -0.15), (1.35, 0.3, 0.62), 0.2, 'GlassRail')
    m.box(0.3, 0.32, 0.3, 1.35, 0.06, -0.35, 'White'); m.box(0.32, 0.04, 0.32, 1.35, 0.38, -0.35, 'RoofSilver')
    # ferry (floating in +z water)
    fx, fz = 0.2, 1.0   # 물 위에 떠 있는 여객선: 수면(y=-0.16) 아래로 선체가 잠겨요
    m.prism([(-1.4, -0.34), (1.1, -0.34), (1.5, 0.0), (1.45, 0.2), (-1.45, 0.2)], 0.5, 0.62, fx, 0, fz, 'White')
    m.prism([(-1.4, -0.34), (1.1, -0.34), (1.5, 0.0), (1.47, -0.1), (-1.43, -0.1)], 0.505, 0.6, fx, 0, fz, 'Hull_Navy')
    m.box(2.9, 0.02, 0.62, fx, -0.165, fz, 'Red_Accent')
    m.box(1.8, 0.22, 0.46, fx - 0.25, 0.2, fz, 'White'); m.box(1.82, 0.06, 0.47, fx - 0.25, 0.27, fz, 'GlassBlue')
    m.box(1.0, 0.16, 0.38, fx - 0.15, 0.42, fz, 'White'); m.box(1.02, 0.05, 0.39, fx - 0.15, 0.48, fz, 'GlassBlue')
    m.box(0.3, 0.12, 0.3, fx + 0.25, 0.58, fz, 'White'); m.box(0.31, 0.04, 0.31, fx + 0.25, 0.63, fz, 'GlassBlue'); m.cyl(0.06, 0.18, fx - 0.5, 0.58, fz, 'Red_Accent', seg=10)
    for (x, z) in [(-1.8, -1.85), (1.8, -1.85), (-1.8, -0.35), (1.8, -0.6)]: m.tree(x, z, 0.55, 'round', y=0.06)
    for x in (-1.6, -0.6, 0.6): lamp2(m, x, -0.3, 0.8)
    for x in (-1.9, -1.2, 0.6, 1.9): m.cyl(0.03, 0.05, x, 0.09, -0.06, 'MetalDark', seg=8)
    for x in (-1.5, -0.4, 0.8): m.hcyl(0.05, 0.06, x, -0.12, 0.02, 'Tire', seg=10, axis='z')   # 방충재

# ---------------------------------------------------------------- 화물 항구 (2x2, 물은 +z)
def gantry(m, x, zq, h=1.7):
    for sx in (-0.22, 0.22):
        for sz in (-0.5, 0.35):
            m.box(0.06, h, 0.06, x + sx, 0.06, zq + sz, 'CraneBlue')
        m.beam((x + sx, 0.06 + h * 0.45, zq - 0.5), (x + sx, 0.06 + h * 0.45, zq + 0.35), 0.05, 'CraneBlue')
        m.beam((x + sx, 0.06, zq - 0.5), (x + sx, 0.06 + h * 0.45, zq + 0.35), 0.03, 'CraneBlue')
        m.box(0.12, 0.06, 0.95, x + sx, 0.06, zq - 0.07, 'MetalDark')
    m.box(0.5, 0.08, 2.5, x, 0.06 + h, zq + 0.55, 'CraneBlue')       # boom reaching over the water
    m.box(0.5, 0.06, 0.08, x, 0.06 + h * 0.45, zq - 0.5, 'CraneBlue'); m.box(0.5, 0.06, 0.08, x, 0.06 + h * 0.45, zq + 0.35, 'CraneBlue')
    for sz in (-0.5, 0.35): m.beam((x - 0.22, 0.06 + h, zq + sz), (x, 0.06 + h + 0.35, zq - 0.1), 0.025, 'CraneBlue'); m.beam((x + 0.22, 0.06 + h, zq + sz), (x, 0.06 + h + 0.35, zq - 0.1), 0.025, 'CraneBlue')
    m.beam((x, 0.06 + h + 0.35, zq - 0.1), (x, 0.06 + h + 0.08, zq + 1.7), 0.02, 'MetalDark')
    m.box(0.22, 0.14, 0.22, x, 0.06 + h - 0.14, zq + 1.35, 'Barrier_Y'); m.box(0.16, 0.1, 0.16, x, 0.06 + h - 0.05, zq - 0.62, 'White')
    m.box(0.01, 0.4, 0.01, x - 0.04, 0.06 + h - 0.5, zq + 1.35, 'MetalDark'); m.box(0.01, 0.4, 0.01, x + 0.04, 0.06 + h - 0.5, zq + 1.35, 'MetalDark')
    m.box(0.36, 0.12, 0.16, x, 0.06 + h - 0.62, zq + 1.35, 'Container')
@hero('port_cargo')
def port_cargo3(m):
    m.box(3.96, 0.06, 1.98, 0, 0, -0.99, 'Asphalt'); m.box(3.96, 0.4, 0.16, 0, -0.34, -0.08, 'Concrete'); m.box(3.96, 0.02, 0.2, 0, 0.06, -0.1, 'Concrete')
    for i in range(10): m.box(0.012, 0.004, 1.2, -1.8 + i * 0.4, 0.062, -1.3, 'White')
    for x in (-1.6, -0.6, 0.4, 1.4): m.hcyl(0.05, 0.06, x, -0.12, 0.02, 'Tire', seg=10, axis='z')
    cols = ['Container', 'CraneBlue', 'Green', 'Orange', 'Red_Accent', 'Yellow', 'Teal_Panel']
    for i in range(6):
        for j in range(4):
            for k in range(1 + (i * 5 + j * 3) % 4):
                m.box(0.5, 0.14, 0.2, -1.55 + i * 0.56, 0.06 + k * 0.142, -1.75 + j * 0.22, m.r.choice(cols))
    for x in (-1.1, 0.5): gantry(m, x, -0.5)
    for x in (-1.9, -0.4, 1.1): m.cyl(0.03, 0.06, x, 0.08, -0.06, 'MetalDark', seg=8)
    # control tower + office
    tx, tz = 1.55, -1.5
    m.box(0.7, 0.36, 0.5, tx, 0.06, tz, 'Plaster_Panel'); glasswall(m, 0.66, 0.12, tx, 0.2, tz + 0.252, nx=6, ny=1)
    m.box(0.22, 0.6, 0.22, tx + 0.15, 0.42, tz - 0.05, 'Plaster_Panel'); m.box(0.3, 0.12, 0.3, tx + 0.15, 1.02, tz - 0.05, 'GlassBlueLit'); m.box(0.34, 0.03, 0.34, tx + 0.15, 1.14, tz - 0.05, 'MetalDark')
    m.cyl(0.006, 0.25, tx + 0.15, 1.17, tz - 0.05, 'Steel', seg=4); m.box(0.18, 0.03, 0.02, tx + 0.15, 1.3, tz - 0.05, 'LightRed')
    # trucks
    for (x, z) in [(-0.6, -0.95), (0.9, -0.85)]:
        m.box(0.16, 0.16, 0.2, x + 0.3, 0.06, z, 'Red_Accent'); m.box(0.5, 0.15, 0.2, x - 0.05, 0.1, z, m.r.choice(cols)); m.box(0.6, 0.03, 0.18, x, 0.07, z, 'MetalDark')
    # cargo ship at berth
    fx, fz = 0.0, 0.85   # 물 위에 떠 있는 화물선 (수면 y=-0.16)
    m.prism([(-1.7, -0.38), (1.5, -0.38), (1.85, 0.12), (-1.8, 0.12)], 0.56, 0.66, fx, 0, fz, 'HullRed')
    m.prism([(-1.7, -0.38), (1.5, -0.38), (1.85, 0.12), (1.83, 0.06), (-1.79, 0.06)], 0.565, 0.66, fx, 0, fz, 'Hull_Navy')
    m.box(3.3, 0.02, 0.6, fx, 0.12, fz, 'Deck')
    for i in range(9):
        for k in range(2):
            m.box(0.3, 0.12, 0.52, fx - 1.2 + i * 0.3, 0.14 + k * 0.12, fz, m.r.choice(cols))
    m.box(0.3, 0.42, 0.5, fx - 1.6, 0.14, fz, 'White'); m.box(0.32, 0.06, 0.52, fx - 1.6, 0.44, fz, 'GlassBlue'); m.cyl(0.05, 0.2, fx - 1.65, 0.56, fz, 'Red_Accent', seg=8)

# ---------------------------------------------------------------- 공영 주차장 (2x2)
@hero('parklot')
def parklot3(m):
    m.box(3.96, 0.06, 3.96, 0, 0, 0, 'Lawn')
    m.box(3.4, 0.012, 3.3, 0, 0.06, -0.1, 'Asphalt')
    for row, zr in enumerate((-1.25, -0.35, 0.55)):
        for i in range(9):
            x = -1.6 + i * 0.4
            m.box(0.018, 0.004, 0.62, x, 0.073, zr, 'White')
            if (i * 3 + row * 5) % 4 != 0 and i < 8: m.car(x + 0.2, zr + (0.03 if row != 1 else 0), math.pi / 2 if row != 1 else -math.pi / 2, None, 0.072)
        m.box(0.018, 0.004, 0.62, 1.6, 0.073, zr, 'White')
    for zr in (0.1, -0.8):
        for i in range(6): m.box(0.18, 0.004, 0.04, -1.3 + i * 0.5, 0.073, zr, 'White')
    m.prism([(-0.06, 0), (0.06, 0), (0, 0.12)], 0.006, 0.006, 1.2, 0.072, 0.1, 'White')
    # hedge border + fence
    for (w, d, x, z) in [(3.8, 0.14, 0, -1.85), (0.14, 3.6, -1.85, -0.05), (0.14, 3.6, 1.85, -0.05), (1.4, 0.14, -1.15, 1.75), (1.4, 0.14, 1.15, 1.75)]:
        m.box(w, 0.12, d, x, 0.06, z, 'Hedge')
    for (x0, z0, x1, z1) in [(-1.75, -1.75, 1.75, -1.75), (-1.75, -1.75, -1.75, 1.65), (1.75, -1.75, 1.75, 1.65)]:
        L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0)
        m.box(L, 0.02, 0.02, (x0 + x1) / 2, 0.22, (z0 + z1) / 2, 'Metal_Frame', -a)
        for q in range(int(L / 0.3) + 1): f = q / max(1, int(L / 0.3)); m.box(0.02, 0.18, 0.02, x0 + (x1 - x0) * f, 0.06, z0 + (z1 - z0) * f, 'Metal_Frame')
    # entrance with barrier + booth
    m.box(0.7, 0.012, 0.6, 0, 0.06, 1.55, 'Asphalt')
    for sx in (-1, 1): m.box(0.06, 0.06, 0.5, sx * 0.08, 0.072, 1.5, 'Barrier_Y')
    m.box(0.24, 0.3, 0.22, 0.48, 0.06, 1.45, 'Barrier_Y'); m.box(0.2, 0.1, 0.02, 0.48, 0.22, 1.565, 'GlassBlue'); m.box(0.28, 0.03, 0.26, 0.48, 0.36, 1.45, 'MetalDark')
    for sx in (-1, 1):
        m.box(0.06, 0.14, 0.06, sx * 0.3, 0.072, 1.62, 'Barrier_Y'); m.box(0.4, 0.025, 0.025, sx * 0.3 - sx * 0.2, 0.2, 1.62, 'Red_Accent')
    m.box(0.3, 0.3, 0.02, -0.5, 0.36, 1.68, 'Sign_Blue'); m.box(0.16, 0.16, 0.022, -0.5, 0.43, 1.68, 'White'); m.cyl(0.012, 0.36, -0.5, 0.06, 1.66, 'Steel', seg=5)
    for (x, z) in [(-1.75, 1.75), (1.75, 1.75), (-1.75, -1.75), (1.75, -1.75), (-1.75, 0.0), (1.75, 0.0)]: m.tree(x, z, 0.55, 'round', y=0.06)
    for (x, z, r) in [(-1.7, 0.9, 0), (1.7, 0.9, math.pi), (-1.7, -0.9, 0), (1.7, -0.9, math.pi), (0, -1.7, math.pi / 2)]: lamp2(m, x, z, 1.0, r)

# ---------------------------------------------------------------- 주차 타워
@hero('parking')
def parking3(m):
    m.lot('Paving')
    W, D, zc, fl, fh = 1.45, 1.4, -0.12, 4, 0.25
    def sc(x, z, ry, y): car_body(m, 0.4, m.r.choice(['sedan', 'hatch', 'suv']), m.r.choice(CAR_MATS), x, z, ry, y)
    for f in range(fl + 1):
        y = 0.06 + f * fh
        m.box(W, 0.045, D, -0.12, y, zc, 'Concrete')
        if f > 0:
            m.box(W + 0.02, 0.07, 0.02, -0.12, y - 0.025, zc + D / 2, 'Plaster_Panel'); m.box(W + 0.02, 0.07, 0.02, -0.12, y - 0.025, zc - D / 2, 'Plaster_Panel')
            m.box(0.02, 0.07, D, -0.12 - W / 2, y - 0.025, zc, 'Plaster_Panel'); m.box(0.02, 0.07, D, -0.12 + W / 2, y - 0.025, zc, 'Plaster_Panel')
        if f < fl:
            for i in range(5):
                for sz in (-1, 1): m.box(0.05, fh, 0.05, -0.12 - W / 2 + 0.05 + i * (W - 0.1) / 4, y, zc + sz * (D / 2 - 0.05), 'Concrete')
            m.box(W - 0.1, fh - 0.06, 0.04, -0.12, y + 0.045, zc, 'StoneDark')
            if f > 0:
                for i in range(4):
                    if (i + f) % 3: sc(-0.62 + i * 0.3, zc + 0.38, math.pi / 2, y + 0.045)
                    if (i + f * 2) % 3 != 1: sc(-0.55 + i * 0.3, zc - 0.38, -math.pi / 2, y + 0.045)
    yr = 0.06 + fl * fh + 0.045
    for i in range(7): m.box(0.015, 0.004, 0.5, -0.7 + i * 0.2, yr, zc + 0.35, 'White'); m.box(0.015, 0.004, 0.5, -0.7 + i * 0.2, yr, zc - 0.35, 'White')
    m.box(W + 0.02, 0.1, 0.03, -0.12, yr, zc + D / 2, 'Plaster_Panel'); m.box(W + 0.02, 0.1, 0.03, -0.12, yr, zc - D / 2, 'Plaster_Panel')
    sc(-0.4, zc - 0.35, -math.pi / 2, yr); sc(0.2, zc + 0.35, math.pi / 2, yr); sc(-0.2, zc + 0.35, math.pi / 2, yr)
    for sx in (-1, 1): lamp2(m, -0.12 + sx * 0.6, zc, 0.35, 0, yr, 0.1)
    # glass stair/elevator tower
    m.box(0.36, fl * fh + 0.35, 0.36, 0.78, 0.06, zc + 0.45, 'Plaster_Panel')
    m.box(0.2, fl * fh + 0.2, 0.012, 0.78, 0.1, zc + 0.632, 'GlassBlueLit')
    for q in range(fl + 1): m.box(0.22, 0.015, 0.016, 0.78, 0.1 + q * fh, zc + 0.635, 'Metal_Frame')
    m.box(0.38, 0.05, 0.38, 0.78, 0.06 + fl * fh + 0.35, zc + 0.45, 'MetalDark'); m.box(0.3, 0.08, 0.012, 0.78, fl * fh + 0.25, zc + 0.64, 'Sign_Blue')
    # entry/exit lanes with barriers
    for x in (-0.55, 0.2):
        m.box(0.36, 0.2, 0.02, x, 0.06, zc + D / 2 + 0.005, 'Black')
        m.box(0.04, 0.12, 0.04, x - 0.2, 0.06, zc + D / 2 + 0.12, 'Barrier_Y'); m.box(0.34, 0.02, 0.02, x - 0.03, 0.17, zc + D / 2 + 0.12, 'Red_Accent')
        m.box(0.012, 0.004, 0.3, x, 0.062, zc + D / 2 + 0.25, 'White')
    m.box(0.6, 0.08, 0.02, -0.17, 0.3, zc + D / 2 + 0.02, 'Sign_Blue')
    for (x, z) in [(-0.92, 0.75), (0.92, 0.85), (-0.92, -0.85)]: m.tree(x, z, 0.4, 'round', y=0.06)
    for (x, z) in [(-0.92, 0.2), (0.4, 0.82)]: m.box(0.12, 0.08, 0.4, x, 0.06, z, 'Hedge')
