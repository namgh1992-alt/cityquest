# ============ 슈퍼카·스포츠카 정밀 모델 (매끈한 단면 로프트 차체) — 브랜드 로고·이름 없음 ============
# 실제 치수(m)로 만들고 게임 크기로 줄여요. +x = 앞, z = 폭, y = 위
_lib.PALETTE.update({'CarbonBlk': (0x1a1b1f, 0.35, 0.3), 'GunMetal': (0x3d4148, 0.3, 0.8), 'RimSilver': (0xc9ced6, 0.22, 0.95),
                     'TailRed': (0xff2a1a, 0.3, 0.1), 'HeadLED': (0xf6fbff, 0.15, 0.2), 'GlassDark': (0x1d2530, 0.05, 0.6)})

class _M:
    """meter-space helpers scaled to game units"""
    def __init__(self, m, s): self.m, self.s = m, s
    def P(self, x, y, z): return (x * self.s, y * self.s, z * self.s)
    def box(self, w, h, d, x, y, z, mat, ry=0): s = self.s; self.m.box(w * s, h * s, d * s, x * s, y * s, z * s, mat, ry)
    def beam(self, a, b, t, mat): self.m.beam(self.P(*a), self.P(*b), t * self.s, mat)
    def hcyl(self, r, L, x, y, z, mat, seg=12, axis='z'): s = self.s; self.m.hcyl(r * s, L * s, x * s, y * s, z * s, mat, seg=seg, axis=axis)
    def poly(self, pts, mat, both=True):            # flat polygon from 3D points (m)
        V = [self.P(*p) for p in pts]; f = tuple(range(len(V)))
        self.m._add(V, [f, tuple(reversed(f))] if both else [f], mat)
    def slab(self, pts, nrm, t, mat):                # extruded polygon: pts on a surface, pushed out along nrm by t
        n = len(pts); A = [self.P(*p) for p in pts]; B = [self.P(p[0] + nrm[0] * t, p[1] + nrm[1] * t, p[2] + nrm[2] * t) for p in pts]
        F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        F = [tuple(reversed(f)) for f in F]
        self.m._add(A + B, F + [tuple(reversed(f)) for f in F], mat)

def _interp(keys, x):
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a[0] <= x <= b[0] or a[0] >= x >= b[0]:
            t = 0 if b[0] == a[0] else (x - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t) * 0.35 + t * 0.65
            return [a[k] + (b[k] - a[k]) * t for k in range(1, len(a))]
    return list(keys[0][1:]) if abs(x - keys[0][0]) < abs(x - keys[-1][0]) else list(keys[-1][1:])

_BUMP = {}
def _ss(a, b, t):
    t = min(1.0, max(0.0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def surfY0(keys, x, zf, p):
    hw, yb, yt = _interp(keys, x); cy, hh = (yb + yt) / 2, (yt - yb) / 2
    return cy + hh * max(0.0, 1 - abs(zf) ** p) ** (1 / p), hw
def bumpY(keys, x, zf):
    """앞 펜더 볼륨: 보닛 가운데(0)에서 바퀴 위 크라운까지 부드럽게 솟는 높이"""
    b = _BUMP.get(id(keys))
    if not b: return 0.0
    xc, B, wb, wf = b[:4]; dx = x - xc; w = wf if dx > 0 else wb
    if abs(dx) >= w: return 0.0
    y = B * math.cos(math.pi * dx / (2 * w)) ** 2 * _ss(0.42, 0.84, abs(zf))
    # 헤드램프 눈썹 굴곡: 램프 안쪽 가장자리를 따라 살짝 솟은 능선 + 바깥쪽 완만한 볼
    for (ax, az, bx, bz, h, sg) in b[4]:
        vx, vz = bx - ax, bz - az; L2 = vx * vx + vz * vz
        t = max(0.0, min(1.0, ((x - ax) * vx + (abs(zf) - az) * vz) / L2))
        d2 = (x - ax - vx * t) ** 2 + ((abs(zf) - az - vz * t) * 0.9) ** 2
        fade = 1 - _ss(0.82, 1.0, t)
        y += h * math.exp(-d2 / (2 * sg * sg)) * fade * _ss(0.42, 0.6, abs(zf))
    return y
def surfY(keys, x, zf, p):
    y, hw = surfY0(keys, x, zf, p); return y + bumpY(keys, x, zf), hw
def front_fender(M, keys, p, paint, xc, R1=0.47, wb=0.7, wf=0.92, crown=0.015, ridges=(), wy=0.35):
    """앞바퀴 위 펜더를 보닛과 한 면으로 이어 붙임 (차체 위에 덮는 매끈한 곡면 + 바깥 옆벽)"""
    y0, _ = surfY0(keys, xc, 0.86, p)
    _BUMP[id(keys)] = (xc, max(0.0, wy + R1 + crown - y0), wb, wf, ridges)
    nx, nz = 52, 26; xs = [xc - wb + (wb + wf) * i / nx for i in range(nx + 1)]
    for sd in (-1, 1):
        V = []; F = []
        for x in xs:
            hw = _interp(keys, x)[0]
            for j in range(nz + 1):
                zf = 0.4 + 0.6 * j / nz
                y, _ = surfY(keys, x, zf, p); V.append(M.P(x, y + 0.002, sd * zf * hw))
        for i in range(nx):
            for j in range(nz):
                a = i * (nz + 1) + j; q = (a, a + 1, a + nz + 2, a + nz + 1); F += [q, tuple(reversed(q))]
        # 바깥 옆벽: 크라운 끝에서 휠 아치(또는 차체 옆면)까지
        base = len(V)
        for x in xs:
            hw, yb, yt = _interp(keys, x); cy = (yb + yt) / 2
            dx = x - xc; ya = wy + math.sqrt(R1 * R1 - dx * dx) if abs(dx) < R1 else 0
            yt_, _ = surfY(keys, x, 1.0, p)
            V.append(M.P(x, yt_ + 0.002, sd * hw)); V.append(M.P(x, min(yt_, max(cy, ya)), sd * hw))
        for i in range(nx):
            a = base + i * 2; q = (a, a + 2, a + 3, a + 1); F += [q, tuple(reversed(q))]
        M.m._add(V, F, paint, True)
def hood_slab(M, keys, p, pts, mat, lift=0.006, t=0.012):
    """pts: (x, zfrac) on the top surface → thin slab following the body"""
    P3 = []
    for (x, zf) in pts:
        y, hw = surfY(keys, x, zf, p); P3.append((x, y + lift, zf * hw))
    M.slab(P3, (0, 1, 0), t, mat)
def loft(M, keys, mat, x0, x1, nx=26, nr=22, pt=2.6, pb=5.0, clamp_top=None, scale=(1, 1), smooth=True, dy=0.0):
    """keys: [(x, halfwidth, ybottom, ytop)] sorted by x. Super-ellipse rings; clamp_top: keep only y >= ytop - clamp_top (roof cap)."""
    rings = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        hw, yb, yt = _interp(keys, x); hw *= scale[0]
        cy, hh = (yb + yt) / 2 + dy, (yt - yb) / 2 * scale[1]; R = []
        for k in range(nr):
            a = 2 * math.pi * k / nr; c, s = math.cos(a), math.sin(a); p = pt if s > 0 else pb
            z = hw * math.copysign(abs(c) ** (2 / p), c); y = cy + hh * math.copysign(abs(s) ** (2 / p), s)
            if clamp_top is not None: y = max(y, yt - clamp_top)
            R.append((x, y, z))
        rings.append((R, (x, cy)))
    V = []; F = []
    for R, _ in rings: V.extend(R)
    for i in range(nx):
        cx = (rings[i][1][0] + rings[i + 1][1][0]) / 2; cyv = (rings[i][1][1] + rings[i + 1][1][1]) / 2
        for k in range(nr):
            a, b, c, d = i * nr + k, i * nr + (k + 1) % nr, (i + 1) * nr + (k + 1) % nr, (i + 1) * nr + k
            q = (a, b, c, d); pa, pb_, pc = V[a], V[b], V[c]
            u = [pb_[j] - pa[j] for j in range(3)]; w = [pc[j] - pa[j] for j in range(3)]
            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            fc = [sum(V[t][j] for t in q) / 4 for j in range(3)]
            if n[1] * (fc[1] - cyv) + n[2] * fc[2] < 0: q = tuple(reversed(q))
            F.append(q)
    for end, sign in ((0, -1), (nx, 1)):                      # end caps
        f = tuple(end * nr + k for k in range(nr)); F.append(f if sign > 0 else tuple(reversed(f)))
        ux = V[end * nr][0]; F[-1] = f if (sign * (1 if x1 > x0 else -1)) > 0 else tuple(reversed(f))
    M.m._add([M.P(*v) for v in V], F, mat, smooth)

def fenders(M, paint, spec):
    """wheel-arch flares: a ring of panels hugging each wheel top (x, outer half-width, top height)"""
    for (xc, hw, yt) in spec:
        for sd in (-1, 1):
            n = 12; R0, R1 = 0.4, 0.47
            V = []; F = []
            for k in range(n + 1):
                a = math.pi * (0.02 + 0.96 * k / n); c, s_ = math.cos(a), math.sin(a)
                for (rr, zz) in ((R0, hw * 0.93), (R1, hw * 0.93), (R1, hw * 0.8), (R0, hw * 0.98)):
                    V.append((xc + c * rr, 0.35 + s_ * rr, sd * zz))
            for k in range(n):
                b, c2 = k * 4, (k + 1) * 4
                for j in range(4):
                    q = (b + j, b + (j + 1) % 4, c2 + (j + 1) % 4, c2 + j); F.append(q); F.append(tuple(reversed(q)))
            M.m._add([M.P(*v) for v in V], F, paint, True)
            # 아치 안쪽 검은 라이너
            for k in range(n):
                a0, a1 = math.pi * (0.02 + 0.96 * k / n), math.pi * (0.02 + 0.96 * (k + 1) / n)
                M.poly([(xc + math.cos(a0) * R0, 0.35 + math.sin(a0) * R0, sd * hw * 0.98), (xc + math.cos(a1) * R0, 0.35 + math.sin(a1) * R0, sd * hw * 0.98),
                        (xc + math.cos(a1) * R0, 0.35 + math.sin(a1) * R0, sd * (0.55 if xc < 0 else 0.72)), (xc + math.cos(a0) * R0, 0.35 + math.sin(a0) * R0, sd * (0.55 if xc < 0 else 0.72))], 'WellBlack')

def frontX(keys, y, z, pt, pb):
    """가장 앞쪽 차체 표면의 x (주어진 높이 y, 폭 z에서)"""
    x = keys[-1][0]
    while x > 1.2:
        hw, yb, yt = _interp(keys, x); cy, hh = (yb + yt) / 2, (yt - yb) / 2
        if abs(z) <= hw and yb <= y <= yt:
            p = pt if y >= cy else pb
            if (abs(z) / hw) ** p + (abs(y - cy) / hh) ** p <= 1: return x
        x -= 0.005
    return x
def face_slab(M, keys, pt, pb, pts, mat, out=0.01, t=0.015):
    """앞면(수직 쪽)에 붙는 판: pts = (y, z)"""
    P3 = [(frontX(keys, y, z, pt, pb) + out, y, z) for (y, z) in pts]
    M.slab(P3, (1, 0, 0), t, mat)
def hood_pt(keys, p, x, zf, lift):
    y, hw = surfY(keys, x, zf, p); return (x, y + lift, zf * hw)
def hood_line(M, keys, p, pts, t, mat, lift=0.016, n=4):
    """보닛 표면을 따라 가는 선(LED·주름): pts = (x, zfrac)"""
    for i in range(len(pts) - 1):
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        for k in range(n):
            a, b = k / n, (k + 1) / n
            M.beam(hood_pt(keys, p, x0 + (x1 - x0) * a, z0 + (z1 - z0) * a, lift), hood_pt(keys, p, x0 + (x1 - x0) * b, z0 + (z1 - z0) * b, lift), t, mat)
def honeycomb(M, keys, pt, pb, y0, y1, z0, z1, step=0.045, mat='GunMetal'):
    j = 0; y = y0 + step / 2
    while y < y1:
        z = z0 + (step / 2 if j % 2 else 0) + step / 2
        while z < z1:
            x = frontX(keys, y, z, pt, pb) + 0.012
            M.box(0.01, step * 0.42, step * 0.42, x, y - step * 0.21, z, mat); z += step
        y += step * 0.87; j += 1

def hood_patch(M, keys, p, x0, x1, zin, zout, mat, lift=0.006, n=8, m=4):
    """보닛 곡면에 딱 붙는 얇은 패치: x0→x1 구간, zin/zout = 시작·끝 (zf0, zf1) 선형 보간"""
    V = []
    for i in range(n + 1):
        t = i / n; x = x0 + (x1 - x0) * t
        a = zin[0] + (zin[1] - zin[0]) * t; b = zout[0] + (zout[1] - zout[0]) * t
        for j in range(m + 1):
            V.append(M.P(*hood_pt(keys, p, x, a + (b - a) * j / m, lift)))
    F = []
    for i in range(n):
        for j in range(m):
            q = (i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j)
            F += [q, tuple(reversed(q))]
    M.m._add(V, F, mat)
def lamp_dot(M, keys, p, x, zf, r, lift=0.012):
    px, py, pz = hood_pt(keys, p, x, zf, lift)
    M.hcyl(r * 1.35, 0.008, px, py - 0.004, pz, 'Chrome', seg=14, axis='y')
    M.hcyl(r, 0.012, px, py - 0.004, pz, 'HeadLED', seg=14, axis='y')

def front_super(M, body, paint):
    pt, pb = 4.2, 8
    # 보닛: 앞으로 모이는 두 줄 얇은 캐릭터 라인 + 가운데 오목 패널 + 프렁크 라인
    for sd in (-1, 1):
        hood_line(M, body, pt, [(1.0, sd * 0.36), (1.6, sd * 0.3), (2.16, sd * 0.2)], 0.012, paint, lift=0.006, n=8)
    hood_patch(M, body, pt, 1.25, 2.12, (-0.22, -0.13), (0.22, 0.13), 'CarbonBlk', lift=0.003, n=8, m=4)
    hood_patch(M, body, pt, 1.27, 2.1, (-0.2, -0.115), (0.2, 0.115), paint, lift=0.005, n=8, m=4)
    for sd in (-1, 1):
        # 헤드램프: 곡면을 따라 감싸는 날렵한 검은 유리 + 얇은 Y자 LED + 프로젝터 2개
        z0, z1 = (0.5, 0.86) if sd > 0 else (-0.86, -0.5)
        hood_patch(M, body, pt, 1.86, 2.27, (sd * 0.56, sd * 0.68), (sd * 0.8, sd * 0.93), 'GlassDark', lift=0.009, n=10, m=5)
        hood_line(M, body, pt, [(1.88, sd * 0.6), (2.04, sd * 0.68), (2.22, sd * 0.76)], 0.012, 'HeadLED', lift=0.01, n=5)
        hood_line(M, body, pt, [(2.04, sd * 0.68), (2.06, sd * 0.86)], 0.011, 'HeadLED', lift=0.01, n=4)
        hood_line(M, body, pt, [(2.05, sd * 0.77), (2.2, sd * 0.88)], 0.01, 'HeadLED', lift=0.01, n=4)
        lamp_dot(M, body, pt, 1.96, sd * 0.74, 0.022); lamp_dot(M, body, pt, 2.13, sd * 0.82, 0.02)
        # 옆 흡입구(코너 안쪽) + 가로 살 2개
        face_slab(M, body, pt, pb, [(0.17, sd * 0.38), (0.17, sd * 0.68), (0.32, sd * 0.64), (0.35, sd * 0.42)], 'CarbonBlk', out=0.003, t=0.01)
        for q in (0.22, 0.28): face_slab(M, body, pt, pb, [(q, sd * 0.4), (q, sd * 0.66), (q + 0.012, sd * 0.66), (q + 0.012, sd * 0.4)], 'GunMetal', out=0.012, t=0.01)
    # 가운데 흡입구 + 가로 살 + 스플리터
    face_slab(M, body, pt, pb, [(0.17, -0.3), (0.17, 0.3), (0.28, 0.26), (0.28, -0.26)], 'CarbonBlk', out=0.003, t=0.01)
    for q in (0.2, 0.24): face_slab(M, body, pt, pb, [(q, -0.27), (q, 0.27), (q + 0.01, 0.27), (q + 0.01, -0.27)], 'GunMetal', out=0.012, t=0.01)
    M.box(0.12, 0.02, 1.6, 2.17, 0.125, 0, 'CarbonBlk')

def front_sport(M, body, paint):
    pt, pb = 3.8, 8
    # 보닛: 가운데 볼록한 파워돔 + 양쪽 열 배출 벤트(살 있는)
    ks = []
    for i in range(9):
        x = 0.95 + i * 0.14; y, hw = surfY(body, x, 0, pt); w = 0.3 * (1 - max(0, (x - 1.7)) / 0.8)
        ks.append((x, max(0.05, w), y - 0.06, y + 0.025 * (1 - abs(x - 1.45) / 0.7)))
    loft(M, ks, paint, ks[0][0], ks[-1][0], nx=16, nr=18, pt=2.2, pb=3)
    for sd in (-1, 1):
        hood_patch(M, body, pt, 1.42, 1.74, (sd * 0.42, sd * 0.4), (sd * 0.64, sd * 0.62), 'CarbonBlk', lift=0.008, n=4, m=3)
        for q in range(5): hood_line(M, body, pt, [(1.46 + q * 0.06, sd * 0.43), (1.47 + q * 0.06, sd * 0.61)], 0.01, paint, lift=0.01, n=2)
    for sd in (-1, 1):
        # 길게 뻗은 헤드램프: 곡면 감싸는 검은 유리 + LED 눈썹 + 프로젝터 3개 + 방향지시등
        hood_patch(M, body, pt, 1.8, 2.27, (sd * 0.58, sd * 0.72), (sd * 0.76, sd * 0.93), 'GlassDark', lift=0.009, n=10, m=5)
        hood_line(M, body, pt, [(1.82, sd * 0.6), (2.0, sd * 0.66), (2.24, sd * 0.75)], 0.012, 'HeadLED', lift=0.01, n=6)
        for (x, z) in ((1.94, 0.69), (2.04, 0.75), (2.14, 0.8)): lamp_dot(M, body, pt, x, sd * z, 0.018)
        hood_line(M, body, pt, [(1.84, sd * 0.73), (2.0, sd * 0.86)], 0.009, 'Orange', lift=0.009, n=3)
        # 범퍼 옆 흡입구 + 가로 날개
        face_slab(M, body, pt, pb, [(0.2, sd * 0.6), (0.2, sd * 0.76), (0.36, sd * 0.74), (0.38, sd * 0.62)], 'CarbonBlk', out=0.003, t=0.01)
        for q in range(2): face_slab(M, body, pt, pb, [(0.25 + q * 0.06, sd * 0.61), (0.25 + q * 0.06, sd * 0.75), (0.262 + q * 0.06, sd * 0.75), (0.262 + q * 0.06, sd * 0.61)], paint, out=0.012, t=0.012)
    # 넓은 가운데 그릴(타원형 입) + 가로 살 + 립
    face_slab(M, body, pt, pb, [(0.2, -0.48), (0.2, 0.48), (0.3, 0.53), (0.38, 0.46), (0.38, -0.46), (0.3, -0.53)], 'CarbonBlk', out=0.003, t=0.01)
    for q in range(3): face_slab(M, body, pt, pb, [(0.24 + q * 0.045, -0.46), (0.24 + q * 0.045, 0.46), (0.25 + q * 0.045, 0.46), (0.25 + q * 0.045, -0.46)], 'GunMetal', out=0.012, t=0.008)
    M.box(0.12, 0.02, 1.6, 2.16, 0.14, 0, 'CarbonBlk')

def wheel_hi(M, x, z, sd, R=0.35, Rr=0.27, W=0.28, rim='RimSilver', cal='Caliper', spokes=5, double=False, well=True):
    s = M.s
    if well: M.hcyl(R + 0.06, 0.006, x, R, z + sd * (W / 2 + 0.006), 'WellBlack', seg=18)          # 휠하우스 그림자
    M.hcyl(R, W, x, R, z, 'Tire', seg=20)
    M.hcyl(R * 0.97, W * 1.04, x, R, z, 'Tire', seg=20)                                  # 사이드월 볼록
    fz = z + sd * (W / 2 + 0.012)
    M.hcyl(Rr, W * 0.9, x, R, z, 'GunMetal', seg=20)                                    # 림 통
    M.hcyl(Rr, 0.01, x, R, fz - sd * 0.024, 'RimSilver' if rim != 'GunMetal' else 'GunMetal', seg=20)   # 림 테두리
    M.hcyl(Rr * 0.86, 0.012, x, R, fz - sd * 0.014, 'CarbonBlk', seg=18)                 # 림 안쪽 어둠
    M.box(0.03, 0.17, 0.06, x - 0.17, R + 0.02, z + sd * (W / 2 - 0.05), cal)            # 캘리퍼
    M.hcyl(0.22, 0.012, x, R, z + sd * (W / 2 - 0.07), 'GunMetal', seg=16)              # 브레이크 디스크
    for k in range(spokes):
        a = 2 * math.pi * k / spokes + 0.25
        for off in ((-0.06, 0.06) if double else (0,)):
            b = a + off
            M.beam((x + math.cos(b) * 0.05, R + math.sin(b) * 0.05, fz), (x + math.cos(b) * Rr * 0.97, R + math.sin(b) * Rr * 0.97, fz - sd * 0.01), 0.045 if double else 0.07, rim)
    M.hcyl(0.055, 0.03, x, R, fz, rim, seg=10); M.hcyl(0.025, 0.035, x, R, fz, 'CarbonBlk', seg=6)
    for k in range(5): a = 2 * math.pi * k / 5; M.hcyl(0.009, 0.034, x + math.cos(a) * 0.035, R + math.sin(a) * 0.035, fz, 'Chrome', seg=5)

# ---------------------------------------------------------------- 쐐기형 슈퍼카 (노랑·주황)
def supercar(m, paint='SportYellow', L=0.64):
    s = L / 4.56; M = _M(m, s)
    body = [(-2.28, 0.84, 0.30, 0.78), (-2.16, 0.95, 0.17, 0.86), (-1.6, 1.0, 0.15, 0.88), (-1.0, 0.99, 0.15, 0.86), (-0.4, 0.93, 0.15, 0.82),
            (0.3, 0.92, 0.15, 0.76), (0.9, 0.95, 0.15, 0.69), (1.35, 0.96, 0.15, 0.63), (1.75, 0.93, 0.14, 0.55), (2.0, 0.88, 0.14, 0.47), (2.15, 0.81, 0.14, 0.42), (2.25, 0.7, 0.16, 0.37), (2.31, 0.5, 0.2, 0.31)]
    loft(M, body, paint, -2.28, 2.31, nx=44, nr=24, pt=4.2, pb=8)
    fenders(M, paint, ((-1.31, 1.0, 0.88), (1.31, 0.97, 0.74)))
    front_fender(M, body, 4.2, paint, 1.31, ridges=((1.8, 0.53, 2.24, 0.64, 0.022, 0.035), (1.95, 0.9, 2.2, 0.97, 0.012, 0.04)))
    cab = [(-2.05, 0.38, 0.8, 0.86), (-1.5, 0.48, 0.8, 0.93), (-0.75, 0.6, 0.78, 1.08), (-0.3, 0.66, 0.74, 1.15), (0.2, 0.69, 0.7, 1.1), (0.7, 0.67, 0.66, 0.92), (1.15, 0.6, 0.62, 0.68)]
    loft(M, cab, 'GlassDark', -0.62, 1.12, nx=16, nr=22, pt=2.2, pb=4)                               # 유리 캐노피
    loft(M, cab, paint, -0.58, 0.46, nx=12, nr=22, pt=2.2, pb=4, clamp_top=0.05, scale=(0.8, 1.0), dy=0.03)   # 지붕 패널
    loft(M, cab, paint, -2.05, -0.6, nx=12, nr=22, pt=2.6, pb=4)                                      # 엔진 커버 경사
    # 엔진룸 육각 루버 (검정 판 + 가로 살)
    for i in range(6):
        x = -0.85 - i * 0.2; hw = _interp(cab, x)[0] * 0.62; y = _interp(cab, x)[2] + 0.006
        M.box(0.12, 0.012, hw * 2, x, y, 0, 'CarbonBlk')
        M.box(0.04, 0.016, hw * 1.9, x - 0.03, y + 0.004, 0, 'GunMetal')
    front_super(M, body, paint)
    # 옆: 큰 삼각 흡입구 · 사이드 스커트 · 미러
    for sd in (-1, 1):
        zz = sd * 0.985
        M.slab([(-0.65, 0.3, zz), (0.05, 0.3, sd * 0.93), (-0.45, 0.72, sd * 0.94), (-0.75, 0.62, zz)], (0, 0, sd), 0.012, 'CarbonBlk')
        for q in range(3): M.box(0.5, 0.012, 0.02, -0.4, 0.38 + q * 0.09, zz + sd * 0.014, 'GunMetal')
        M.box(3.0, 0.08, 0.06, -0.05, 0.14, sd * 0.94, 'CarbonBlk')
        M.beam((0.82, 0.7, sd * 0.7), (0.78, 0.76, sd * 0.86), 0.025, 'CarbonBlk'); M.box(0.12, 0.065, 0.13, 0.76, 0.74, sd * 0.9, paint); M.box(0.015, 0.055, 0.11, 0.7, 0.745, sd * 0.9, 'GlassDark')
    # 뒤: 검정 리어 페이시아 · Y 테일램프 · 육각 배기 · 디퓨저 · 리어윙
    M.slab([(-2.27, 0.3, -0.82), (-2.27, 0.3, 0.82), (-2.24, 0.76, 0.7), (-2.24, 0.76, -0.7)], (-1, 0, 0), 0.02, 'CarbonBlk')
    for sd in (-1, 1):
        M.beam((-2.29, 0.7, sd * 0.3), (-2.29, 0.62, sd * 0.82), 0.045, 'TailRed'); M.beam((-2.29, 0.66, sd * 0.56), (-2.29, 0.54, sd * 0.74), 0.035, 'TailRed')
        M.beam((-2.29, 0.62, sd * 0.82), (-2.0, 0.66, sd * 0.94), 0.035, 'TailRed')
        for q in range(4): M.box(0.02, 0.1, 0.012, -2.3, 0.36, sd * (0.4 + q * 0.12), 'GunMetal')
    M.slab([(-2.31, 0.38, -0.14), (-2.31, 0.38, 0.14), (-2.31, 0.48, 0.2), (-2.31, 0.58, 0.14), (-2.31, 0.58, -0.14), (-2.31, 0.48, -0.2)], (-1, 0, 0), 0.05, 'Chrome')
    M.slab([(-2.36, 0.41, -0.1), (-2.36, 0.41, 0.1), (-2.36, 0.48, 0.15), (-2.36, 0.55, 0.1), (-2.36, 0.55, -0.1), (-2.36, 0.48, -0.15)], (-1, 0, 0), 0.01, 'CarbonBlk')
    for q in range(5): M.box(0.3, 0.12, 0.02, -2.18, 0.14, -0.5 + q * 0.25, 'CarbonBlk')
    M.box(0.4, 0.03, 1.7, -2.06, 0.13, 0, 'CarbonBlk')
    M.box(0.26, 0.03, 1.5, -2.02, 0.92, 0, 'CarbonBlk'); [M.box(0.12, 0.08, 0.03, -2.02, 0.85, sd * 0.45, 'CarbonBlk') for sd in (-1, 1)]
    for sd in (-1, 1):
        for x in (-1.31, 1.31): wheel_hi(M, x, sd * 0.84, sd, R=0.35, Rr=0.27, W=0.3 if x < 0 else 0.26, rim='GunMetal', cal='Caliper', spokes=5, double=True)
    M.box(4.0, 0.04, 1.6, 0, 0.12, 0, 'CarbonBlk')                                                    # 바닥
    M.box(0.6, 0.4, 1.0, -0.15, 0.6, 0, 'Interior')                                                   # 실내

# ---------------------------------------------------------------- 빨간 미드십 스포츠카
def sportscar(m, paint='SportRed', L=0.64):
    s = L / 4.55; M = _M(m, s)
    body = [(-2.27, 0.8, 0.3, 0.84), (-2.15, 0.93, 0.18, 0.92), (-1.6, 0.99, 0.16, 0.95), (-1.0, 0.98, 0.16, 0.9), (-0.4, 0.92, 0.16, 0.84),
            (0.3, 0.91, 0.16, 0.8), (0.9, 0.95, 0.16, 0.76), (1.35, 0.96, 0.16, 0.72), (1.75, 0.93, 0.15, 0.64), (2.0, 0.88, 0.15, 0.56), (2.15, 0.81, 0.16, 0.49), (2.25, 0.7, 0.18, 0.43), (2.31, 0.5, 0.22, 0.36)]
    loft(M, body, paint, -2.27, 2.31, nx=44, nr=24, pt=3.8, pb=8)
    fenders(M, paint, ((-1.32, 1.0, 0.95), (1.33, 0.98, 0.8)))
    front_fender(M, body, 3.8, paint, 1.33, ridges=((1.74, 0.55, 2.25, 0.69, 0.022, 0.035), (1.9, 0.9, 2.2, 0.97, 0.012, 0.04)))
    cab = [(-2.0, 0.5, 0.86, 0.94), (-1.4, 0.56, 0.86, 1.0), (-0.75, 0.64, 0.82, 1.12), (-0.25, 0.68, 0.78, 1.2), (0.25, 0.7, 0.75, 1.16), (0.75, 0.68, 0.72, 0.98), (1.2, 0.6, 0.68, 0.74)]
    loft(M, cab, 'GlassDark', -0.7, 1.17, nx=16, nr=22, pt=2.0, pb=4)
    loft(M, cab, paint, -0.66, 0.48, nx=12, nr=22, pt=2.0, pb=4, clamp_top=0.05, scale=(0.8, 1.0), dy=0.03)
    loft(M, cab, paint, -2.0, -0.68, nx=12, nr=22, pt=2.4, pb=4)
    # 엔진 덮개 유리 + 루버
    for i in range(5):
        x = -0.95 - i * 0.18; hw = _interp(cab, x)[0] * 0.55; y = _interp(cab, x)[2] + 0.006
        M.box(0.1, 0.014, hw * 2, x, y, 0, 'CarbonBlk'); M.box(0.035, 0.018, hw * 1.9, x - 0.03, y + 0.004, 0, paint)
    front_sport(M, body, paint)
    # 옆: 도어 스쿠프 · 로커 · 미러
    for sd in (-1, 1):
        zz = sd * 0.975
        M.slab([(-0.7, 0.5, zz), (-0.25, 0.5, sd * 0.94), (-0.62, 0.74, sd * 0.93)], (0, 0, sd), 0.014, 'CarbonBlk')
        M.box(3.0, 0.07, 0.05, 0.0, 0.16, sd * 0.93, 'CarbonBlk')
        M.beam((0.82, 0.74, sd * 0.7), (0.78, 0.8, sd * 0.86), 0.025, 'CarbonBlk'); M.box(0.12, 0.065, 0.13, 0.76, 0.78, sd * 0.9, paint); M.box(0.015, 0.055, 0.11, 0.7, 0.785, sd * 0.9, 'GlassDark')
    # 뒤: 원형 쌍 테일램프 · 4개 배기 · 디퓨저
    M.slab([(-2.27, 0.32, -0.8), (-2.27, 0.32, 0.8), (-2.26, 0.5, 0.82), (-2.26, 0.5, -0.82)], (-1, 0, 0), 0.02, 'CarbonBlk')
    for sd in (-1, 1):
        for q in (0.5, 0.74):
            M.hcyl(0.085, 0.04, -2.27, 0.7, sd * q, 'CarbonBlk', seg=18, axis='x'); M.hcyl(0.065, 0.05, -2.27, 0.7, sd * q, 'TailRed', seg=18, axis='x')
            M.hcyl(0.03, 0.055, -2.27, 0.7, sd * q, 'CarbonBlk', seg=12, axis='x')
        for q in (0.48, 0.64):
            M.hcyl(0.05, 0.12, -2.3, 0.4, sd * q, 'Chrome', seg=14, axis='x'); M.hcyl(0.036, 0.13, -2.3, 0.4, sd * q, 'CarbonBlk', seg=12, axis='x')
    for q in range(6): M.box(0.34, 0.14, 0.02, -2.15, 0.15, -0.38 + q * 0.15, 'CarbonBlk')
    M.box(0.4, 0.03, 1.6, -2.06, 0.14, 0, 'CarbonBlk')
    for sd in (-1, 1):
        for x in (-1.32, 1.33): wheel_hi(M, x, sd * 0.84, sd, R=0.35, Rr=0.28, W=0.3 if x < 0 else 0.26, rim='RimSilver', cal='Caliper', spokes=5, double=False)
    M.box(4.0, 0.04, 1.6, 0, 0.13, 0, 'CarbonBlk')
    M.box(0.6, 0.4, 1.0, -0.15, 0.62, 0, 'Interior')

for _n, _f, _p in (('v_sport', supercar, 'SportYellow'), ('v_sport_o', supercar, 'SportOrange'), ('v_sport2', sportscar, 'SportRed')):
    def _mks(f=_f, p=_p, n=_n):
        def fn(m): f(m, p)
        fn.__name__ = 'sp5_' + n; HERO.add(n); model(n)(fn)
    _mks()
