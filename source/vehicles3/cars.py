# =====================================================================================
#  3종 차량 서피스 설계 데이터 + 패널/부품 생성
#  전개도(6방향)와 치수표를 기준으로 키프레임을 잡았어요. 브랜드 엠블럼·글자는 만들지 않아요(자리만 매끈하게).
# =====================================================================================
import math, numpy as np
from engine import Car, Track, lin, lathe, box, orient, smooth01

def bump(t):  # 0..1..0 부드러운 언덕
    t = min(1, max(0, t)); return math.sin(math.pi * t) ** 2

# ------------------------------------------------------------------ Porsche 911 Carrera (992)
def disp_911(car, x, s, z, y):
    dy = dz = 0.0
    # 뒤 펜더 볼륨: 어깨~옆면을 바깥으로 부풀림 (도어 뒤에서 시작해 바퀴 위가 가장 큼)
    w = bump((x + 0.55) / -1.55) if -2.1 < x < -0.55 else 0.0
    dz += 0.03 * w * bump((s - 0.28) / 0.56)
    # 앞 펜더: 헤드램프 뒤로 둥글게 솟는 아치
    return dy, dz

P911 = dict(
    name='porsche_911_carrera_992', title='2도어 스포츠 쿠페 (911 Carrera 992 기준)', L=4.519, W=1.852, H=1.297, WB=2.450, track=(1.584, 1.561),
    wheels=[1.28, -1.17], R=0.345, arch=0.392, cap_bulge=0.035, paint='#b9bec4',
    #            x       hw    yb    ys    yte   ytc   tum   rr    low
    sections=[(2.2595, 0.62, 0.37, 0.50, 0.555, 0.55, 0.03, 0.10, 0.99),
              (2.20, 0.745, 0.27, 0.56, 0.645, 0.63, 0.04, 0.12, 0.99),
              (2.05, 0.835, 0.20, 0.62, 0.76, 0.69, 0.05, 0.14, 0.99),
              (1.80, 0.882, 0.17, 0.66, 0.83, 0.745, 0.06, 0.16, 0.985),
              (1.45, 0.895, 0.16, 0.68, 0.87, 0.775, 0.06, 0.17, 0.985),
              (1.15, 0.89, 0.16, 0.69, 0.87, 0.805, 0.07, 0.17, 0.985),
              (0.90, 0.872, 0.16, 0.70, 0.865, 0.835, 0.08, 0.15, 0.985),
              (0.40, 0.852, 0.16, 0.72, 0.862, 0.86, 0.10, 0.12, 0.98),
              (-0.20, 0.858, 0.16, 0.74, 0.88, 0.88, 0.10, 0.12, 0.98),
              (-0.65, 0.90, 0.165, 0.76, 0.915, 0.93, 0.08, 0.14, 0.985),
              (-1.05, 0.926, 0.17, 0.77, 0.945, 1.00, 0.06, 0.17, 0.985),
              (-1.35, 0.926, 0.18, 0.77, 0.95, 1.035, 0.06, 0.17, 0.985),
              (-1.60, 0.92, 0.20, 0.76, 0.945, 1.005, 0.06, 0.16, 0.985),
              (-1.88, 0.895, 0.23, 0.74, 0.92, 0.955, 0.07, 0.14, 0.985),
              (-2.10, 0.845, 0.28, 0.70, 0.865, 0.885, 0.06, 0.12, 0.99),
              (-2.2595, 0.75, 0.34, 0.62, 0.77, 0.78, 0.05, 0.10, 0.99)],
    #      x      roof   wr    rc
    cab=[(0.90, 0.86, 0.80, 0.10), (0.60, 1.02, 0.70, 0.12), (0.30, 1.165, 0.64, 0.12), (0.05, 1.25, 0.615, 0.12), (-0.30, 1.297, 0.60, 0.12),
         (-0.60, 1.275, 0.585, 0.12), (-0.90, 1.19, 0.56, 0.12), (-1.15, 1.095, 0.55, 0.11), (-1.32, 1.04, 0.56, 0.10)],
    X_CAB1=0.90, X_CAB0=-1.32, X_RF=0.08, X_RR=-0.58, X_FB=1.93, X_A=0.80, X_B=None, X_D=-0.66, X_RB=-1.98, X_HOOD0=0.98,
    S_T=0.80, S_SKIRT=0.21, S_UNDER=0.08, S_A0=0.95, S_A1=1.05, S_RG0=1.05,
    glass=dict(front=0.84, rear=-1.00, b_pillar=-0.43, b_w=0.035, top=lambda x: 0.95 if x > -0.30 else 0.95 - 0.9 * smooth01(-0.30, -1.0, x)),
    disp=disp_911)

# ------------------------------------------------------------------ Volvo XC90 (current)
def disp_xc90(car, x, s, z, y):
    dy = dz = 0.0
    # 보닛 좌우 볼륨: 펜더 쪽으로 도톰한 두 줄 능선
    if 1.2 < x < 2.45: dy += 0.014 * bump((x - 1.2) / 1.4) ** 0.5 * bump((s - 0.80) / 0.13)
    # 어깨 캐릭터 라인(앞에서 뒤까지 수평)
    dz += 0.006 * bump((s - 0.58) / 0.10)
    return dy, dz

XC90 = dict(
    name='volvo_xc90', title='대형 SUV (XC90 현행형 기준)', L=4.953, W=1.931, H=1.776, WB=2.984, track=(1.682, 1.677),
    wheels=[1.537, -1.447], R=0.372, arch=0.418, cap_bulge=0.03, paint='#9aa3ab',
    sections=[(2.4765, 0.84, 0.40, 0.940, 1.020, 1.020, 0.02, 0.07, 0.99),
              (2.43, 0.905, 0.33, 0.986, 1.076, 1.076, 0.02, 0.08, 0.99),
              (2.30, 0.942, 0.28, 1.041, 1.131, 1.121, 0.03, 0.09, 0.99),
              (2.00, 0.958, 0.26, 1.108, 1.198, 1.178, 0.03, 0.10, 0.985),
              (1.50, 0.962, 0.25, 1.120, 1.210, 1.190, 0.03, 0.10, 0.985),
              (1.15, 0.962, 0.25, 1.130, 1.220, 1.210, 0.03, 0.10, 0.985),
              (0.00, 0.955, 0.25, 1.150, 1.230, 1.230, 0.035, 0.09, 0.98),
              (-1.40, 0.962, 0.25, 1.170, 1.250, 1.250, 0.035, 0.09, 0.985),
              (-2.00, 0.955, 0.27, 1.170, 1.250, 1.250, 0.035, 0.09, 0.985),
              (-2.35, 0.93, 0.33, 1.150, 1.240, 1.240, 0.03, 0.08, 0.99),
              (-2.4765, 0.86, 0.40, 1.110, 1.200, 1.200, 0.02, 0.07, 0.99)],
    cab=[(1.15, 1.22, 0.90, 0.08), (0.85, 1.45, 0.85, 0.08), (0.55, 1.62, 0.81, 0.08), (0.25, 1.705, 0.80, 0.08), (-0.50, 1.72, 0.80, 0.08),
         (-1.50, 1.72, 0.80, 0.08), (-1.95, 1.70, 0.80, 0.08), (-2.18, 1.58, 0.80, 0.08), (-2.32, 1.42, 0.82, 0.07), (-2.40, 1.25, 0.85, 0.06)],
    X_CAB1=1.15, X_CAB0=-2.40, X_RF=0.25, X_RR=-1.98, X_FB=2.05, X_A=1.06, X_B=0.02, X_D=-1.10, X_RB=-2.13, X_HOOD0=1.22,
    S_T=0.80, S_SKIRT=0.24, S_UNDER=0.08, S_A0=0.95, S_A1=1.05, S_RG0=1.05,
    glass=dict(front=1.02, rear=-2.02, b_pillar=-0.02, b_w=0.05, c_pillar=-1.17, c_w=0.06, top=lambda x: 0.95),
    disp=disp_xc90, cladding=True)

# ------------------------------------------------------------------ Dodge Charger 1969 (B-body)
def disp_charger(car, x, s, z, y):
    dy = dz = 0.0
    # 문짝의 두 오목한 '스캘럽'(1968-70 B-body 특징): 앞문 아래쪽이 안으로 들어가요
    for (xc, w) in ((0.40, 0.36), (-0.08, 0.32)):
        t = (x - (xc - w)) / (2 * w)
        if 0 < t < 1: dz -= 0.009 * min(1, 3 * bump(t)) * bump((s - 0.27) / 0.18)
    # 뒤 펜더 '코크병' 볼륨: 뒷바퀴 위 어깨가 바깥·위로
    if -2.2 < x < -0.5: dz += 0.012 * bump((x + 0.5) / -1.7) * bump((s - 0.45) / 0.35)
    return dy, dz

CHARGER = dict(
    name='dodge_charger_1969', title='클래식 머슬 세단 (1969 Charger B-body 기준)', L=5.082, W=1.894, H=1.346, WB=2.794, track=(1.562, 1.570),
    wheels=[1.55, -1.244], R=0.338, arch=0.39, cap_bulge=0.012, paint='#2559b8',
    sections=[(2.541, 0.87, 0.34, 0.74, 0.83, 0.83, 0.01, 0.05, 0.995),
              (2.50, 0.93, 0.30, 0.78, 0.87, 0.87, 0.015, 0.06, 0.995),
              (2.35, 0.945, 0.24, 0.81, 0.89, 0.885, 0.02, 0.07, 0.99),
              (1.90, 0.947, 0.20, 0.84, 0.91, 0.90, 0.02, 0.07, 0.99),
              (1.20, 0.945, 0.18, 0.86, 0.93, 0.92, 0.025, 0.07, 0.99),
              (0.70, 0.938, 0.18, 0.87, 0.94, 0.945, 0.03, 0.07, 0.985),
              (0.00, 0.925, 0.17, 0.88, 0.95, 0.96, 0.03, 0.07, 0.98),
              (-0.70, 0.935, 0.17, 0.90, 0.97, 0.98, 0.03, 0.07, 0.98),
              (-1.20, 0.947, 0.18, 0.92, 0.985, 0.99, 0.03, 0.08, 0.985),
              (-1.80, 0.945, 0.21, 0.93, 0.99, 0.99, 0.03, 0.08, 0.99),
              (-2.35, 0.935, 0.28, 0.92, 0.98, 0.98, 0.02, 0.07, 0.99),
              (-2.541, 0.90, 0.34, 0.88, 0.95, 0.95, 0.015, 0.06, 0.995)],
    cab=[(0.74, 0.94, 0.85, 0.08), (0.56, 1.10, 0.76, 0.09), (0.42, 1.25, 0.70, 0.09), (0.28, 1.32, 0.68, 0.09), (-0.10, 1.346, 0.68, 0.09),
         (-0.62, 1.31, 0.68, 0.09), (-0.95, 1.205, 0.70, 0.09), (-1.25, 1.09, 0.74, 0.08), (-1.58, 0.995, 0.80, 0.06)],
    X_CAB1=0.74, X_CAB0=-1.58, X_RF=0.28, X_RR=-0.62, X_FB=2.30, X_A=0.78, X_B=None, X_D=-0.47, X_RB=-2.30, X_HOOD0=0.82,
    S_T=0.80, S_SKIRT=0.20, S_UNDER=0.08, S_A0=0.95, S_A1=1.05, S_RG0=1.52,
    glass=dict(front=0.66, rear=-0.74, b_pillar=-0.06, b_w=0.012, b_mat='chrome', top=lambda x: 0.95 if x > -0.45 else 0.95 - 0.55 * smooth01(-0.45, -0.74, x)),
    disp=disp_charger, chrome_trim=True)

CARS = {'p911': P911, 'xc90': XC90, 'charger': CHARGER}

# =====================================================================================
class Builder:
    def __init__(self, key, hi=True):
        self.key = key; self.spec = CARS[key]; self.car = Car(self.spec); self.parts = []; self.hi = hi
        self.dx = 0.02 if hi else 0.07; self.ns = 1.0 / (64 if hi else 20); self.gap = 0.0025
        self.car.snap = not hi
    def add(self, name, group, mat, V, F, UV=None, parent='body', joints=(), smooth=True):
        if len(F) == 0: return
        V = np.asarray(V, float)
        self.parts.append(dict(id='%s.%03d' % (self.key, len(self.parts)), name=name, group=group, mat=mat, V=V, F=[list(map(int, f)) for f in F],
                               UV=None if UV is None else np.asarray(UV, float), parent=parent, joints=list(joints), smooth=smooth))
    # --- 곡면 그리드
    def xs(self, x0, x1, g0=True, g1=True):
        a, b = min(x0, x1), max(x0, x1)
        if g0: a += self.gap
        if g1: b -= self.gap
        n = max(2, int((b - a) / self.dx) + 1); return np.linspace(a, b, n)
    def ss(self, s0, s1, g0=True, g1=True, span=1.0):
        e = self.gap / 2.4 * span
        a = s0 + (e if g0 else 0); b = s1 - (e if g1 else 0); n = max(2, int((b - a) / (self.ns * span)) + 1); return np.linspace(a, b, n)
    def body_panel(self, name, group, mat, x0, x1, s0, s1, both=False, gx=(True, True), gs=(True, True), joints=(), off=0.0, arch=True):
        sides = (1, -1) if both else (1,)
        Vs, Fs, UVs = [], [], []
        for sd in sides:
            (V, F), UV = self.car.grid(self.car.body_pt, self.xs(x0, x1, *gx), self.ss(s0, s1, *gs), sd, off, arch=arch)
            base = sum(len(v) for v in Vs); Vs.append(V); Fs += [[i + base for i in f] for f in F]; UVs.append(UV)
        self.add(name, group, mat, np.vstack(Vs), Fs, np.vstack(UVs), joints=joints)
    def body_panel_lr(self, base, group, mat, *a, **k):
        for sd, tag in ((1, '_R'), (-1, '_L')):
            (V, F), UV = self.car.grid(self.car.body_pt, self.xs(a[0], a[1], *k.get('gx', (True, True))), self.ss(a[2], a[3], *k.get('gs', (True, True))), sd, k.get('off', 0.0), arch=k.get('arch', True))
            self.add(base + tag, group, mat, V, F, UV, joints=k.get('joints', ()))
    def cab_panel(self, name, group, mat, x0, x1, s0, s1, sides=(1, -1), off=0.0, gx=(True, True), gs=(True, True), shi=None, joints=()):
        Vs, Fs, UVs = [], [], []
        xs = self.xs(x0, x1, *gx); ss = self.ss(s0, s1, *gs, span=2.0)
        for sd in sides:
            if shi is None:
                (V, F), UV = self.car.grid(self.car.cab_pt, xs, ss, sd, off, arch=False)
            else:   # 위쪽 경계가 x 에 따라 달라지는 유리(눈물방울 쿼터 글라스 등)
                rows = [[self.car.cab_pt(x, s0 + (min(s1, shi(x)) - s0) * t, sd, off) for t in np.linspace(0, 1, len(ss))] for x in xs]
                V = np.array(rows).reshape(-1, 3); m = len(ss)
                F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(len(xs) - 1) for j in range(m - 1)]
                V, F = orient(V, F); UV = np.array([[i / (len(xs) - 1), j / (m - 1)] for i in range(len(xs)) for j in range(m)])
            base = sum(len(v) for v in Vs); Vs.append(V); Fs += [[i + base for i in f] for f in F]; UVs.append(UV)
        self.add(name, group, mat, np.vstack(Vs), Fs, np.vstack(UVs), parent='greenhouse', joints=joints)
    def cap(self, name, group, mat, front, u0, u1, v0, v1, off=0.0, nu=None, nv=None, joints=()):
        nu = nu or (40 if self.hi else 12); nv = nv or (24 if self.hi else 8)
        V = np.array([[self.car.cap_pt(front, u, v, off) for v in np.linspace(v0, v1, nv)] for u in np.linspace(u0, u1, nu)]).reshape(-1, 3)
        F = [[i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1] for i in range(nu - 1) for j in range(nv - 1)]
        sg = 1 if front else -1; G = []
        for f in F:
            a, b, c = V[f[0]], V[f[1]], V[f[2]]; n = np.cross(b - a, c - a); G.append(f if n[0] * sg >= 0 else f[::-1])
        UV = np.array([[i / (nu - 1), j / (nv - 1)] for i in range(nu) for j in range(nv)])
        self.add(name, group, mat, V, G, UV, joints=joints)
    def body_disc(self, name, group, mat, xc, sc, r, off, side=1, seg=None, rings=None, dome=0.0, scale_s=1.0):
        seg = seg or (40 if self.hi else 14); rings = rings or (6 if self.hi else 2)
        p0 = self.car.body_pt(xc, sc, side); p1 = self.car.body_pt(xc, sc + 0.01, side); ds = r / (np.linalg.norm(p1 - p0) / 0.01) * scale_s
        V = [self.car.body_pt(xc, sc, side, off + dome)]
        for ri in range(1, rings + 1):
            q = ri / rings
            for k in range(seg):
                a = 2 * math.pi * k / seg; V.append(self.car.body_pt(xc + math.cos(a) * r * q, sc + math.sin(a) * ds * q, side, off + dome * (1 - q * q)))
        F = [[0, 1 + k, 1 + (k + 1) % seg] for k in range(seg)]
        for ri in range(1, rings):
            b0, b1 = 1 + (ri - 1) * seg, 1 + ri * seg
            F += [[b0 + k, b1 + k, b1 + (k + 1) % seg, b0 + (k + 1) % seg] for k in range(seg)]
        V, F = orient(np.array(V), F); self.add(name, group, mat, V, F)
    def body_strip(self, name, group, mat, pts, w, off, side=1, n=None):
        """곡면 위를 따라가는 띠(몰딩·LED 라인): pts=[(x,s)], w=폭(m)"""
        n = n or (10 if self.hi else 3); P = [];
        seq = []
        for i in range(len(pts) - 1):
            (xa, sa), (xb, sb) = pts[i], pts[i + 1]
            for k in range(n): t = k / n; seq.append((xa + (xb - xa) * t, sa + (sb - sa) * t))
        seq.append(pts[-1]); V = []
        for (x, s) in seq:
            p0 = self.car.body_pt(x, s, side); p1 = self.car.body_pt(x, s + 0.01, side); ds = (w / 2) / (np.linalg.norm(p1 - p0) / 0.01)
            V += [self.car.body_pt(x, s - ds, side, off), self.car.body_pt(x, s + ds, side, off), self.car.body_pt(x, s + ds, side, off + w * 0.35), self.car.body_pt(x, s - ds, side, off + w * 0.35)]
        F = []
        for i in range(len(seq) - 1):
            a, b = 4 * i, 4 * (i + 1)
            F += [[a + 0, a + 1, b + 1, b + 0], [a + 1, a + 2, b + 2, b + 1], [a + 2, a + 3, b + 3, b + 2], [a + 3, a + 0, b + 0, b + 3]]
        V, F = orient(np.array(V), F); self.add(name, group, mat, V, F)

    # ---------------------------------------------------------------- 공통 패널
    def build_body(self):
        S = self.spec; c = self.car; xf, xr = c.xf, c.xr; ST, SK, SU = S['S_T'], S['S_SKIRT'], S['S_UNDER']
        # 이음새 아래 어두운 속 껍데기(패널 사이 틈이 검게 보이게)
        hi, self.hi = self.hi, False; dx, self.dx = self.dx, 0.04; ns, self.ns = self.ns, 1 / 32
        sn = c.snap; c.snap = True; Ra0 = c.Ra; c.Ra = Ra0 + 0.03
        self.body_panel('panel_gap_shell', 'body', 'gap', xr + 0.002, xf - 0.002, 0.0, 1.0, both=True, gx=(False, False), gs=(False, False), off=-0.006)
        c.snap = sn; c.Ra = Ra0
        self.hi, self.dx, self.ns = hi, dx, ns
        self.body_panel('underbody', 'chassis', 'under', xr, xf, 0.0, SU, both=True, gs=(False, True))
        clad = 'cladding' if S.get('cladding') else 'paint'
        self.body_panel_lr('side_skirt', 'body', clad, S['X_RB'], S['X_FB'], SU, SK, joints=('door', 'fender', 'underbody'))
        self.body_panel('front_bumper', 'body', 'paint', S['X_FB'], xf, SU, 1.0, both=True, gx=(True, False), gs=(True, False), joints=('hood', 'front_fender'))
        self.cap('front_bumper_fascia', 'body', 'paint', True, -1, 1, 0.0, 1.0, joints=('front_bumper',))
        self.body_panel('hood', 'body', 'paint', S['X_HOOD0'], S['X_FB'], ST, 1.0, both=True, gs=(True, False), joints=('front_fender', 'front_bumper', 'cowl'))
        self.body_panel('cowl_panel', 'body', 'trim_black', S['X_CAB1'] - 0.01, S['X_HOOD0'], ST, 1.0, both=True, gs=(True, False), gx=(False, True))
        self.body_panel_lr('front_fender', 'body', 'paint', S['X_A'], S['X_FB'], SK, ST, joints=('hood', 'front_door', 'front_bumper', 'wheel_arch'))
        if S['X_B'] is not None:
            self.body_panel_lr('front_door', 'body', 'paint', S['X_B'], S['X_A'], SK, ST, joints=('front_fender', 'rear_door', 'side_glass'))
            self.body_panel_lr('rear_door', 'body', 'paint', S['X_D'], S['X_B'], SK, ST, joints=('front_door', 'rear_fender', 'side_glass'))
        else:
            self.body_panel_lr('door', 'body', 'paint', S['X_D'], S['X_A'], SK, ST, joints=('front_fender', 'rear_fender', 'side_glass'))
        # 뒤 펜더(쿼터 패널): 캐빈 아래는 어깨까지, 캐빈 뒤로는 데크 끝까지
        for sd, tag in ((1, '_R'), (-1, '_L')):
            (V1, F1), U1 = c.grid(c.body_pt, self.xs(S['X_CAB0'], S['X_D'], False, True), self.ss(SK, ST), sd)
            (V2, F2), U2 = c.grid(c.body_pt, self.xs(S['X_RB'], S['X_CAB0'], True, False), self.ss(SK, ST), sd)
            self.add('rear_fender' + tag, 'body', 'paint', np.vstack([V1, V2]), F1 + [[i + len(V1) for i in f] for f in F2], np.vstack([U1, U2]),
                     joints=('door', 'trunk_lid', 'rear_bumper', 'c_pillar', 'wheel_arch'))
        lid = 'engine_cover' if self.key == 'p911' else ('tailgate_upper' if self.key == 'xc90' else 'trunk_lid')
        self.body_panel(lid, 'body', 'paint', S['X_RB'], S['X_CAB0'], ST, 1.0, both=True, gs=(True, False), joints=('rear_fender', 'rear_glass'))
        self.body_panel('rear_bumper', 'body', 'paint', xr, S['X_RB'], SU, 1.0, both=True, gx=(False, True), gs=(True, False), joints=('rear_fender', lid))
        self.cap('rear_bumper_fascia', 'body', 'paint', False, -1, 1, 0.0, 1.0, joints=('rear_bumper',))

    def build_greenhouse(self):
        S = self.spec; c = self.car; G = S['glass']; A0, A1 = S['S_A0'], S['S_A1']
        hi, self.hi = self.hi, False; dx, self.dx = self.dx, 0.08
        self.cab_panel('greenhouse_gap_shell', 'glass', 'gap', S['X_CAB0'] + 0.003, S['X_CAB1'] - 0.003, 0.0, 2.0, off=-0.005, gx=(False, False), gs=(False, False))
        self.hi, self.dx = hi, dx
        roofmat = 'paint'
        self.cab_panel('windshield', 'glass', 'glass', S['X_RF'], S['X_CAB1'], A1, 2.0, gs=(True, False), joints=('a_pillar', 'roof', 'cowl'))
        for sd, tag in ((1, '_R'), (-1, '_L')):
            self.cab_panel('a_pillar' + tag, 'body', 'paint' if self.key != 'xc90' else 'trim_black', S['X_RF'] - 0.03, S['X_CAB1'], A0, A1, sides=(sd,), gx=(False, True), joints=('windshield', 'side_glass', 'roof'))
            self.cab_panel('window_frame' + tag, 'trim', 'trim_black' if not S.get('chrome_trim') else 'chrome', S['X_RR'], S['X_RF'] - 0.03, A0, A1, sides=(sd,), gx=(True, False))
        self.cab_panel('roof', 'body', roofmat, S['X_RR'], S['X_RF'], A1, 2.0, gs=(True, False), joints=('windshield', 'rear_glass', 'window_frame'))
        if self.key == 'xc90':   # 파노라마 선루프
            self.cab_panel('sunroof', 'glass', 'glass_dark', -1.45, 0.05, 1.42, 2.0, off=0.004, gs=(False, False))
        # 옆 유리(도어 유리·쿼터 글라스)와 필러
        shi = G['top']; xg0, xg1 = G['rear'], G['front']
        for sd, tag in ((1, '_R'), (-1, '_L')):
            if self.key == 'xc90':
                self.cab_panel('front_door_glass' + tag, 'glass', 'glass', G['b_pillar'] + G['b_w'], xg1, 0.02, A0, sides=(sd,), shi=shi)
                self.cab_panel('rear_door_glass' + tag, 'glass', 'glass', G['c_pillar'] + G['c_w'], G['b_pillar'] - G['b_w'], 0.02, A0, sides=(sd,), shi=shi)
                self.cab_panel('quarter_glass' + tag, 'glass', 'glass', xg0, G['c_pillar'] - G['c_w'], 0.02, A0, sides=(sd,), shi=shi)
                self.cab_panel('b_pillar' + tag, 'body', 'trim_black', G['b_pillar'] - G['b_w'], G['b_pillar'] + G['b_w'], 0.0, A0, sides=(sd,), gx=(False, False))
                self.cab_panel('c_pillar' + tag, 'body', 'trim_black', G['c_pillar'] - G['c_w'], G['c_pillar'] + G['c_w'], 0.0, A0, sides=(sd,), gx=(False, False))
            else:
                self.cab_panel('door_glass' + tag, 'glass', 'glass', G['b_pillar'] + G['b_w'], xg1, 0.02, A0, sides=(sd,), shi=shi)
                self.cab_panel('quarter_glass' + tag, 'glass', 'glass', xg0, G['b_pillar'] - G['b_w'], 0.02, A0, sides=(sd,), shi=shi)
                self.cab_panel('b_pillar' + tag, 'body', G.get('b_mat', 'trim_black'), G['b_pillar'] - G['b_w'], G['b_pillar'] + G['b_w'], 0.0, A0, sides=(sd,), gx=(False, False), off=0.002)
            # 유리 위 경계 너머(필러 띠) + 유리 뒤쪽 C 필러/세일
            xs = self.xs(S['X_CAB0'], xg0, False, False)
            self.cab_panel(('d_pillar' if self.key == 'xc90' else 'c_pillar') + tag, 'body', 'paint', S['X_CAB0'], xg0, 0.0, S['S_RG0'], sides=(sd,), gx=(False, True))
            # 유리 아래 벨트 몰딩
            self.cab_panel('belt_molding' + tag, 'trim', 'chrome' if S.get('chrome_trim') else 'trim_black', xg0, xg1, 0.0, 0.035, sides=(sd,), off=0.004, gs=(False, False))
            # 눈물방울 유리 윗선 위쪽 빈자리(911·차저)를 차체로 채움
            if self.key != 'xc90':
                rows = []
                xs2 = self.xs(xg0, -0.25, False, False)
                for x in xs2: rows.append([c.cab_pt(x, min(A0, shi(x)) + (A0 - min(A0, shi(x))) * t, sd) for t in np.linspace(0, 1, 8)])
                V = np.array(rows).reshape(-1, 3); m = 8
                F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(len(xs2) - 1) for j in range(m - 1)]
                V, F = orient(V, F); self.add('quarter_panel_upper' + tag, 'body', 'paint', V, F, parent='greenhouse')
        self.cab_panel('rear_glass', 'glass', 'glass', S['X_CAB0'] + 0.04, S['X_RR'], S['S_RG0'], 2.0, gs=(True, False), joints=('roof', 'c_pillar'))
        if S['S_RG0'] > 1.2:   # 차저: 세일 패널(지붕에서 데크로 내려오는 두꺼운 C필러 날개)
            self.cab_panel('sail_panel', 'body', 'paint', S['X_CAB0'], S['X_RR'], A1, S['S_RG0'], gs=(True, True), joints=('roof', 'rear_glass', 'trunk_lid'))
        else:
            self.cab_panel('rear_glass_frame', 'trim', 'trim_black', S['X_CAB0'], S['X_RR'], A1 - 0.06, A1, gs=(False, False), off=0.002)

    # ---------------------------------------------------------------- 휠·하부
    def build_wheels(self):
        S = self.spec; c = self.car; R = S['R']; hi = self.hi; seg = 64 if hi else 20
        tw = {'p911': (0.245, 0.30), 'xc90': (0.275, 0.275), 'charger': (0.215, 0.215)}[self.key]
        trk = S['track']
        for wi, xw in enumerate(S['wheels']):
            W = tw[wi]; zc0 = trk[wi] / 2
            for sd, tag in ((1, 'R'), (-1, 'L')):
                pos = ('F' if wi == 0 else 'R') + tag; zc = sd * zc0
                rr = R * (0.72 if self.key != 'charger' else 0.62)   # 림 반경
                # 타이어(옆면 둥근 단면)
                prof = []
                for k in range(13):
                    a = -math.pi / 2 + math.pi * k / 12
                    prof.append((rr + (R - rr) * (0.5 + 0.5 * math.cos(a)) ** 0.6 * 1.0 + 0.0, sd * (W / 2) * math.sin(a)))
                prof = [(rr, -sd * W / 2 * 0.92)] + [(rr + (R - rr) * min(1, 0.15 + 0.85 * math.cos(a) ** 0.35), sd * W / 2 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15 if hi else 7)] + [(rr, sd * W / 2 * 0.92)]
                V, F = lathe(prof, seg, (xw, R, zc)); V, F = orient(V, F); self.add('tire_' + pos, 'wheels', 'rubber', V, F, parent='wheel_' + pos)
                # 림(바깥 립 + 안쪽 배럴)
                prof = [(rr * 0.97, -sd * W * 0.45), (rr, sd * W * 0.36), (rr * 1.03, sd * W * 0.45), (rr * 0.99, sd * W * 0.47), (rr * 0.95, sd * W * 0.44)]
                V, F = lathe(prof, seg, (xw, R, zc)); self.add('rim_' + pos, 'wheels', 'alloy' if self.key != 'charger' else 'chrome', V, F, parent='wheel_' + pos)
                # 브레이크 디스크 + 캘리퍼
                V, F = lathe([(rr * 0.25, 0.0), (rr * 0.82, 0.0), (rr * 0.82, sd * 0.028), (rr * 0.25, sd * 0.028)], seg, (xw, R, zc - sd * 0.02))
                self.add('brake_disc_' + pos, 'wheels', 'metal_dark', V, F, parent='wheel_' + pos)
                cal_a = math.radians(30 if wi == 0 else 150)
                for k in range(3):
                    a = cal_a + (k - 1) * 0.28; V, F = box(xw + math.cos(a) * rr * 0.72, R + math.sin(a) * rr * 0.72, zc + sd * 0.02, 0.07, 0.07, 0.06, rz=a)
                    self.add('brake_caliper_%s_%d' % (pos, k), 'wheels', 'caliper' if self.key != 'charger' else 'metal_dark', V, F, parent='wheel_' + pos, smooth=False)
                # 림 안쪽 배럴(어두운 통) + 스포크(허브→림, 안쪽으로 오목하게 기울어진 입체 바)
                V, F = lathe([(rr * 0.97, sd * W * 0.40), (rr * 0.97, -sd * W * 0.40)], seg, (xw, R, zc)); V, F = orient(V, F, (sd, True))
                self.add('rim_barrel_' + pos, 'wheels', 'metal_dark', V, F, parent='wheel_' + pos)
                face = zc + sd * W * 0.43
                if self.key == 'p911': spokes = [(2 * math.pi * k / 5 + d, 0.034, 0.022) for k in range(5) for d in (-0.15, 0.15)]
                elif self.key == 'xc90': spokes = [(2 * math.pi * k / 10, 0.05, 0.03) for k in range(10)]
                else: spokes = [(2 * math.pi * k / 5, 0.095, 0.06) for k in range(5)]
                for (a, w0, w1) in spokes:
                    ca, sa = math.cos(a), math.sin(a); nx_, ny_ = -sa, ca; P = []
                    for (r, w, dep) in ((rr * 0.22, w0, 0.0), (rr * 0.98, w1, -W * 0.16)):
                        for dw in (-w / 2, w / 2): P.append((xw + ca * r + nx_ * dw, R + sa * r + ny_ * dw, face + sd * dep))
                    P = np.array(P); B = P - np.array([0, 0, sd * 0.032]); V = np.vstack([P, B])
                    F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 2, 6, 4], [1, 5, 7, 3], [0, 4, 5, 1], [2, 3, 7, 6]]
                    V, F = orient(V, F); self.add('wheel_spoke_%s_%.2f' % (pos, a), 'wheels', 'alloy' if self.key != 'charger' else 'chrome', V, F, parent='wheel_' + pos, smooth=False)
                V, F = lathe([(0, sd * W * 0.46), (rr * 0.12, sd * W * 0.455), (rr * 0.2, sd * W * 0.44), (rr * 0.26, sd * W * 0.41), (rr * 0.26, sd * W * 0.3)], seg, (xw, R, zc)); V, F = orient(V, F)
                self.add('wheel_hub_' + pos, 'wheels', 'chrome' if self.key == 'charger' else 'metal_dark', V, F, parent='wheel_' + pos)
                if self.key == 'charger':
                    V, F = lathe([(rr * 0.93, sd * W * 0.45), (rr * 1.0, sd * W * 0.47), (rr * 0.85, sd * W * 0.43)], seg, (xw, R, zc))
                    self.add('trim_ring_' + pos, 'wheels', 'chrome', V, F, parent='wheel_' + pos)
                # 휠하우스 라이너(아치 안쪽 검은 벽) + 서스펜션 암
                Ra = c.Ra; n = 40 if hi else 14; Vl = []; Fl = []
                zin = sd * (zc0 - W / 2 - 0.05)
                for k in range(n + 1):
                    a = math.pi * (0.02 + 0.96 * k / n); x = xw + math.cos(a) * Ra; y = R + math.sin(a) * Ra
                    zo = c.body_pt(x, 0.40, sd)[2] if True else 0
                    Vl += [(x, y, zo * 0.99), (x, y, zin)]
                for k in range(n): Fl.append([2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1])
                Vl, Fl = orient(np.array(Vl), Fl, (sd, True)); self.add('wheel_well_liner_' + pos, 'chassis', 'under', Vl, Fl)
                V, F = box(xw, R + 0.02, zc - sd * 0.25, 0.08, 0.05, 0.36); self.add('suspension_arm_' + pos, 'chassis', 'metal_dark', V, F, smooth=False)
                V, F = box(xw - 0.05, R + 0.18, zc - sd * 0.22, 0.07, 0.34, 0.07); self.add('suspension_strut_' + pos, 'chassis', 'metal_dark', V, F, smooth=False)
        # 하부 구조: 서브프레임·배기관
        for x in S['wheels']:
            V, F = box(x, 0.22, 0, 0.18, 0.08, trk[0] - 0.5); self.add('subframe_%.2f' % x, 'chassis', 'under', V, F, smooth=False)

    # ---------------------------------------------------------------- 램프·그릴·기타 외장
    def mirror(self, x, side, arm_len=0.12, h=0.11, w=0.22, mat='paint', cap='paint'):
        c = self.car; base = c.body_pt(x, self.spec['S_T'] - 0.02, side)
        cx, cy, cz = base[0] - 0.04, base[1] + 0.07, base[2] + side * (arm_len + w / 2)
        n = 18 if self.hi else 8; V = []; F = []
        # 둥근 사각 하우징(앞이 둥글고 뒤가 거울)
        for i in range(n + 1):
            a = math.pi * i / n
            for j in range(n + 1):
                b = 2 * math.pi * j / n
                V.append((cx + 0.05 * math.sin(a) * (1 + 0.6 * max(0, math.cos(b))), cy + h / 2 * math.cos(a), cz + side * (w / 2) * math.sin(a) * math.sin(b)))
        for i in range(n):
            for j in range(n): F.append([i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j])
        V, F = orient(np.array(V), F); self.add('side_mirror_' + ('R' if side > 0 else 'L'), 'exterior', mat, V, F)
        V, F = box(cx - 0.052, cy, cz, 0.006, h * 0.82, w * 0.86); self.add('mirror_glass_' + ('R' if side > 0 else 'L'), 'exterior', 'mirror', V, F, smooth=False)
        V, F = box(base[0] - 0.02, base[1] + 0.035, base[2] + side * arm_len / 2, 0.06, 0.03, arm_len); self.add('mirror_arm_' + ('R' if side > 0 else 'L'), 'exterior', 'trim_black', V, F, smooth=False)

    def handle(self, x, s, side, mat='chrome', w=0.17):
        self.body_strip('door_handle_' + ('R' if side > 0 else 'L') + '_%.2f' % x, 'exterior', mat, [(x - w / 2, s), (x + w / 2, s)], 0.028, 0.004, side, n=4)

    def details(self):
        getattr(self, 'details_' + self.key)()

    # ---- 911
    def details_p911(self):
        c = self.car; S = self.spec
        for sd in (1, -1):
            T = 'R' if sd > 0 else 'L'
            # 펜더 앞 경사면 위 둥근 헤드램프(펜더보다 낮게 앉아 있음): 하우징 → 크롬 링 → 렌즈 → LED 4점
            xc, sc = 1.97, 0.735
            self.body_disc('headlamp_housing_' + T, 'lights', 'trim_black', xc, sc, 0.122, 0.002, sd, dome=0.0)
            self.body_disc('headlamp_reflector_' + T, 'lights', 'chrome', xc, sc, 0.10, 0.005, sd, dome=0.006)
            self.body_disc('headlamp_lens_' + T, 'lights', 'lens', xc, sc, 0.114, 0.008, sd, dome=0.022)
            for k in range(4):
                a = math.pi / 4 + k * math.pi / 2
                self.body_disc('headlamp_led_%s_%d' % (T, k), 'lights', 'led', xc + math.cos(a) * 0.062, sc + math.sin(a) * 0.04, 0.018, 0.02, sd, dome=0.004)
            self.body_disc('headlamp_projector_' + T, 'lights', 'led', xc, sc, 0.034, 0.02, sd, dome=0.008)
            # 범퍼: 3개 흡입구(옆 2 + 가운데) + 방향지시 LED 바
            (V, F), U = self.car.grid(self.car.body_pt, np.linspace(2.06, 2.235, 10), np.linspace(0.20, 0.42, 10), sd, 0.003, arch=False); self.add('front_side_intake_' + T, 'exterior', 'grille', V, F, U)
            for k in range(3):
                (V, F), U = self.car.grid(self.car.body_pt, np.linspace(2.06, 2.235, 8), np.linspace(0.25 + k * 0.06, 0.262 + k * 0.06, 2), sd, 0.008, arch=False); self.add('front_side_intake_slat_%s_%d' % (T, k), 'exterior', 'trim_black', V, F)
            self.body_strip('front_drl_bar_' + T, 'lights', 'led', [(2.12, 0.44), (2.22, 0.36)], 0.016, 0.004, sd)
            # 사이드: 플러시 손잡이 · 미러 · 사이드 스커트 라인
            self.handle(-0.22, 0.56, sd, 'paint', 0.20)
            self.mirror(0.62, sd, 0.08, 0.10, 0.20)
            # 뒤: 펜더 위로 이어진 테일램프 끝
            self.body_strip('taillamp_' + T, 'lights', 'red_lens', [(-2.18, 0.70), (-2.08, 0.74)], 0.045, 0.004, sd)
        self.cap('front_center_intake', 'exterior', 'grille', True, -0.42, 0.42, 0.12, 0.42, off=0.004)
        self.cap('front_center_intake_slats', 'exterior', 'trim_black', True, -0.40, 0.40, 0.18, 0.22, off=0.01)
        # 보닛(프렁크 리드)의 가운데 살짝 들어간 두 줄
        # 뒤: 넓은 라이트 바 + 엔진룸 커버 그릴(세로 루버) + 스포일러 + 배기
        self.cap('rear_light_bar', 'lights', 'red_lens', False, -0.97, 0.97, 0.72, 0.80, off=0.006, nv=4)
        self.cap('rear_light_bar_led', 'lights', 'led_red', False, -0.94, 0.94, 0.755, 0.77, off=0.01, nv=2)
        n = 26 if self.hi else 10
        for k in range(n):
            z = -0.45 + 0.9 * k / (n - 1); x0, x1 = -1.90, -1.45
            V = [];
            for x in (x0, x1):
                p = c.body_pt(x, 1.0, 1); V += [(x, p[1] + 0.004, z - 0.009), (x, p[1] + 0.004, z + 0.009), (x, p[1] + 0.03, z + 0.004), (x, p[1] + 0.03, z - 0.004)]
            F = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [0, 3, 2, 1], [4, 5, 6, 7]]
            V, F = orient(np.array(V), F); self.add('engine_cover_louver_%02d' % k, 'exterior', 'trim_black', V, F, parent='engine_cover', smooth=False)
        self.body_panel('engine_cover_grille_base', 'exterior', 'grille', -1.91, -1.44, 0.93, 1.0, both=True, off=0.002, gs=(False, False))
        self.body_panel('rear_spoiler', 'exterior', 'paint', -2.25, -2.06, 0.86, 1.0, both=True, off=0.018, gs=(False, False))
        self.cap('rear_diffuser', 'exterior', 'trim_black', False, -0.75, 0.75, 0.0, 0.30, off=0.008)
        for sd in (1, -1):
            V, F = lathe([(0.0, 0), (0.045, 0.0), (0.05, -0.06), (0.04, -0.06), (0.035, -0.01)], 24, (0, 0, 0))
            V = np.array([(c.xr - 0.01 + v[2], 0.30 + v[1] * 0.6, sd * 0.36 + v[0]) for v in V]); V, F = orient(V, F)
            self.add('exhaust_tip_' + ('R' if sd > 0 else 'L'), 'exterior', 'metal_dark', V, F)
        self.cap('rear_plate', 'exterior', 'plate', False, -0.27, 0.27, 0.50, 0.62, off=0.006, nv=3)

    # ---- XC90
    def details_xc90(self):
        c = self.car; S = self.spec
        # 세로 크롬 살 그릴(수직 구조) + 크롬 테
        self.cap('grille_frame', 'exterior', 'chrome', True, -0.46, 0.46, 0.40, 0.90, off=0.012)
        self.cap('grille_back', 'exterior', 'grille', True, -0.42, 0.42, 0.43, 0.87, off=0.016)
        n = 15
        for k in range(n):
            u = -0.39 + 0.78 * k / (n - 1); self.cap('grille_vertical_bar_%02d' % k, 'exterior', 'chrome', True, u - 0.008, u + 0.008, 0.44, 0.86, off=0.03, nu=2, nv=6)
        self.cap('grille_badge_blank', 'exterior', 'chrome', True, -0.07, 0.07, 0.61, 0.69, off=0.036, nu=6, nv=4)
        self.cap('lower_intake', 'exterior', 'grille', True, -0.62, 0.62, 0.12, 0.32, off=0.008)
        self.cap('skid_plate', 'exterior', 'chrome_dark', True, -0.55, 0.55, 0.02, 0.10, off=0.014)
        for sd in (1, -1):
            T = 'R' if sd > 0 else 'L'; us = sd
            # 토르의 망치 헤드램프: 가늘고 넓은 하우징 + T자 LED
            u0, u1 = (0.50, 0.97) if sd > 0 else (-0.97, -0.50)
            self.cap('headlamp_housing_' + T, 'lights', 'trim_black', True, u0, u1, 0.74, 0.90, off=0.008)
            self.cap('headlamp_lens_' + T, 'lights', 'lens', True, u0 + 0.01 * sd, u1 - 0.01 * sd, 0.75, 0.89, off=0.016)
            self.cap('headlamp_drl_bar_' + T, 'lights', 'led', True, u0 + 0.02 * sd, u1 - 0.02 * sd, 0.815, 0.83, off=0.024, nv=2)
            um = (u0 + u1) / 2
            self.cap('headlamp_drl_stem_' + T, 'lights', 'led', True, um - 0.012, um + 0.012, 0.76, 0.815, off=0.024, nu=2, nv=3)
            for k in range(2): self.cap('headlamp_projector_%s_%d' % (T, k), 'lights', 'chrome', True, um + (k - 0.5) * 0.18 - 0.04, um + (k - 0.5) * 0.18 + 0.04, 0.77, 0.81, off=0.02, nu=4, nv=3)
            self.body_strip('headlamp_wrap_' + T, 'lights', 'trim_black', [(2.40, 0.70), (2.30, 0.71)], 0.05, 0.004, sd)
            # 휠 아치 클래딩(별도 메시)
            for xw in S['wheels']:
                n = 40 if self.hi else 14; V = []
                for k in range(n + 1):
                    a = math.pi * (0.06 + 0.88 * k / n)
                    for (rad, off) in ((c.Ra + 0.002, 0.012), (c.Ra + 0.065, 0.006)):
                        x = xw + math.cos(a) * rad; y = c.R + math.sin(a) * rad
                        s = side_s(c, x, y); p = c.body_pt(x, s, sd, off); V.append(p)
                F = [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(n)]
                V, F = orient(np.array(V), F); self.add('wheel_arch_cladding_%s_%.1f' % (T, xw), 'body', 'cladding', V, F, joints=('front_fender', 'rear_fender', 'side_skirt'))
            self.handle(0.55, 0.60, sd, 'chrome'); self.handle(-0.62, 0.60, sd, 'chrome')
            self.mirror(0.98, sd, 0.10, 0.13, 0.23)
            # 수직형 테일램프: D필러를 따라 세로로 긴 'ㄱ'자
            u0, u1 = (0.78, 0.985) if sd > 0 else (-0.985, -0.78)
            self.cap('taillamp_vertical_' + T, 'lights', 'red_lens', False, u0, u1, 0.42, 0.98, off=0.01)
            self.cap('taillamp_led_' + T, 'lights', 'led_red', False, u0 + 0.05 * sd, u0 + 0.075 * sd, 0.48, 0.95, off=0.016, nu=2)
            self.body_strip('taillamp_side_' + T, 'lights', 'red_lens', [(-2.44, 0.62), (-2.44, 0.79)], 0.07, 0.004, sd)
            self.cab_panel('taillamp_upper_' + T, 'lights', 'red_lens', -2.40, -2.30, 0.05, 0.85, sides=(sd,), off=0.006, gx=(False, False), gs=(False, False))
            for xr0, xr1 in ((S['X_RR'], S['X_RF'] - 0.05),):   # 루프 레일
                self.cab_panel('roof_rail_' + T, 'exterior', 'chrome_dark', xr0 - 0.1, xr1, 1.18, 1.3, sides=(sd,), off=0.035, gx=(False, False), gs=(False, False))
        self.cap('tailgate_lower', 'body', 'paint', False, -0.78, 0.78, 0.35, 0.95, off=0.003)
        self.cap('tailgate_handle_bar', 'exterior', 'chrome', False, -0.28, 0.28, 0.58, 0.61, off=0.012, nv=2)
        self.cap('rear_plate', 'exterior', 'plate', False, -0.27, 0.27, 0.42, 0.55, off=0.008, nv=3)
        self.cap('rear_bumper_cladding', 'exterior', 'cladding', False, -0.95, 0.95, 0.0, 0.22, off=0.006)
        for sd in (1, -1): self.cap('exhaust_trim_%d' % sd, 'exterior', 'chrome', False, sd * 0.45 - 0.13, sd * 0.45 + 0.13, 0.12, 0.17, off=0.012, nu=4, nv=2)
        self.body_panel_lr('lower_door_cladding', 'body', 'cladding', S['X_RB'] + 0.05, S['X_FB'] - 0.05, S['S_SKIRT'] - 0.005, S['S_SKIRT'] + 0.07, off=0.004, gs=(False, False))

    # ---- Charger 1969
    def details_charger(self):
        c = self.car; S = self.spec
        # 앞: 전체 폭 오목 그릴(숨은 헤드램프 덮개 포함) + 크롬 테 + 분리된 얇은 크롬 범퍼 + 아래 밸런스
        self.cap('grille_surround', 'exterior', 'chrome', True, -0.985, 0.985, 0.42, 0.86, off=0.004)
        self.cap('grille_recess', 'exterior', 'grille', True, -0.95, 0.95, 0.45, 0.83, off=-0.018)
        n = 12
        for k in range(n):
            v = 0.47 + 0.34 * k / (n - 1); self.cap('grille_bar_%02d' % k, 'exterior', 'chrome_dark', True, -0.94, 0.94, v, v + 0.006, off=-0.012, nv=2)
        self.cap('grille_center_divider', 'exterior', 'chrome', True, -0.015, 0.015, 0.45, 0.83, off=-0.004, nu=2)
        for sd in (1, -1):
            T = 'R' if sd > 0 else 'L'
            u0, u1 = (0.40, 0.92) if sd > 0 else (-0.92, -0.40)
            self.cap('hidden_headlamp_door_' + T, 'lights', 'grille', True, u0, u1, 0.50, 0.79, off=-0.010)
            # 덮개 안쪽(정비용 보기): 둥근 램프 2개
            for k, uc in enumerate((0.55, 0.78)):
                self.cap('headlamp_behind_door_%s_%d' % (T, k), 'lights', 'lens', True, sd * uc - 0.06, sd * uc + 0.06, 0.58, 0.72, off=-0.016, nu=6, nv=6)
            # 크롬 몰딩: 휠아치 테 · 로커 몰딩 · 드립레일
            for xw in S['wheels']:
                n = 40 if self.hi else 14; V = []
                for k in range(n + 1):
                    a = math.pi * (0.04 + 0.92 * k / n)
                    for (rad, off) in ((c.Ra + 0.002, 0.006), (c.Ra + 0.022, 0.003)):
                        x = xw + math.cos(a) * rad; y = c.R + math.sin(a) * rad
                        V.append(c.body_pt(x, side_s(c, x, y), sd, off))
                F = [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(n)]
                V, F = orient(np.array(V), F); self.add('wheel_arch_chrome_%s_%.1f' % (T, xw), 'trim', 'chrome', V, F)
            self.body_strip('rocker_molding_' + T, 'trim', 'chrome', [(S['wheels'][1] + c.Ra + 0.04, 0.215), (S['wheels'][0] - c.Ra - 0.04, 0.215)], 0.03, 0.003, sd)
            self.handle(-0.30, 0.66, sd, 'chrome', 0.14)
            self.mirror(0.55, sd, 0.06, 0.07, 0.10, 'chrome')
            if sd < 0: self.body_disc('fuel_cap', 'exterior', 'chrome', -1.85, 0.70, 0.055, 0.004, -1)
            # 뒤: 넓은 테일램프 2쌍 + 크롬 테
            u0, u1 = (0.12, 0.93) if sd > 0 else (-0.93, -0.12)
            self.cap('taillamp_bezel_' + T, 'lights', 'chrome', False, u0, u1, 0.62, 0.84, off=0.004)
            for k in range(2):
                a0 = u0 + (u1 - u0) * (0.04 + 0.5 * k); a1 = u0 + (u1 - u0) * (0.46 + 0.5 * k)
                self.cap('taillamp_lens_%s_%d' % (T, k), 'lights', 'red_lens', False, min(a0, a1), max(a0, a1), 0.65, 0.81, off=0.008)
            self.body_disc('side_marker_front_' + T, 'lights', 'amber', 2.38, 0.55, 0.035, 0.004, sd, scale_s=0.5)
            self.body_disc('side_marker_rear_' + T, 'lights', 'red_lens', -2.38, 0.60, 0.035, 0.004, sd, scale_s=0.5)
        # 분리형 크롬 범퍼(앞·뒤): 끝면을 감싸는 두꺼운 크롬 띠
        self.cap('front_bumper_chrome', 'exterior', 'chrome', True, -1.0, 1.0, 0.30, 0.42, off=0.05)
        self.cap('rear_bumper_chrome', 'exterior', 'chrome', False, -1.0, 1.0, 0.36, 0.50, off=0.05)
        for sd in (1, -1):
            self.body_strip('front_bumper_wrap_%d' % sd, 'exterior', 'chrome', [(2.30, 0.40), (2.46, 0.40)], 0.10, 0.03, sd)
            self.body_strip('rear_bumper_wrap_%d' % sd, 'exterior', 'chrome', [(-2.46, 0.46), (-2.30, 0.46)], 0.10, 0.03, sd)
        self.cap('front_valance', 'exterior', 'paint', True, -0.9, 0.9, 0.10, 0.28, off=0.006)
        self.cap('rear_plate', 'exterior', 'plate', False, -0.24, 0.24, 0.20, 0.32, off=0.008, nv=3)
        # 보닛 위 두 개의 리세스 스쿠프(루버 포함)
        self.body_panel_lr('hood_scoop', 'exterior', 'trim_black', 1.25, 1.75, 0.865, 0.905, off=0.004, gs=(False, False), arch=False)
        for k in range(5):
            x = 1.32 + k * 0.09; self.body_panel_lr('hood_scoop_louver_%d' % k, 'exterior', 'chrome_dark', x, x + 0.03, 0.868, 0.902, off=0.012, gs=(False, False), arch=False)
        # 트렁크 리드 끝 덕테일 립
        self.body_panel('ducktail_lip', 'body', 'paint', -2.36, -2.30, 0.84, 1.0, both=True, off=0.014, gs=(False, False))
        for sd in (1, -1):
            V, F = lathe([(0.0, 0), (0.038, 0.0), (0.042, -0.08), (0.032, -0.08), (0.028, -0.01)], 24, (0, 0, 0))
            V = np.array([(c.xr - 0.02 + v[2], 0.24 + v[1], sd * 0.55 + v[0]) for v in V]); V, F = orient(V, F)
            self.add('exhaust_tip_' + ('R' if sd > 0 else 'L'), 'exterior', 'chrome', V, F)

    def build(self):
        self.build_body(); self.build_greenhouse(); self.build_wheels(); self.details(); return self.parts

def side_s(c, x, y):
    """옆면에서 높이 y 가 되는 s (0.1~0.75 사이에서 찾기)"""
    lo, hi = 0.10, 0.75
    for _ in range(30):
        m = (lo + hi) / 2
        if c.body_pt(x, m, 1)[1] < y: lo = m
        else: hi = m
    return (lo + hi) / 2

MATERIALS = {
    'paint': dict(doubleSided=True, type='MeshPhysicalMaterial', color=None, metalness=0.55, roughness=0.28, clearcoat=1.0, clearcoatRoughness=0.06),
    'gap': dict(doubleSided=True, type='MeshStandardMaterial', color='#050608', metalness=0.0, roughness=1.0),
    'under': dict(doubleSided=True, type='MeshStandardMaterial', color='#16181b', metalness=0.2, roughness=0.85),
    'cladding': dict(doubleSided=True, type='MeshStandardMaterial', color='#1c1e21', metalness=0.0, roughness=0.7),
    'trim_black': dict(doubleSided=True, type='MeshStandardMaterial', color='#0c0d0f', metalness=0.0, roughness=0.55),
    'chrome': dict(doubleSided=True, type='MeshStandardMaterial', color='#e3e6ea', metalness=1.0, roughness=0.08),
    'chrome_dark': dict(doubleSided=True, type='MeshStandardMaterial', color='#7d838a', metalness=0.95, roughness=0.2),
    'glass': dict(doubleSided=True, type='MeshPhysicalMaterial', color='#16222c', metalness=0.1, roughness=0.08, transmission=0.0, opacity=0.93, transparent=True),
    'glass_dark': dict(doubleSided=True, type='MeshPhysicalMaterial', color='#0e151c', metalness=0.1, roughness=0.04, opacity=0.92, transparent=True),
    'mirror': dict(doubleSided=True, type='MeshStandardMaterial', color='#c9d4dd', metalness=1.0, roughness=0.02),
    'lens': dict(doubleSided=True, type='MeshPhysicalMaterial', color='#dfe9f2', metalness=0.1, roughness=0.03, opacity=0.55, transparent=True),
    'led': dict(doubleSided=True, type='MeshStandardMaterial', color='#f4fbff', emissive='#cfe9ff', emissiveIntensity=1.2, metalness=0.1, roughness=0.2),
    'led_red': dict(doubleSided=True, type='MeshStandardMaterial', color='#ff3a3a', emissive='#ff1a1a', emissiveIntensity=1.0, metalness=0.1, roughness=0.3),
    'red_lens': dict(doubleSided=True, type='MeshPhysicalMaterial', color='#a10f16', emissive='#3a0306', emissiveIntensity=0.6, metalness=0.2, roughness=0.1),
    'amber': dict(doubleSided=True, type='MeshStandardMaterial', color='#ff9a1a', emissive='#552800', emissiveIntensity=0.5, metalness=0.1, roughness=0.3),
    'grille': dict(doubleSided=True, type='MeshStandardMaterial', color='#0b0c0e', metalness=0.4, roughness=0.55),
    'rubber': dict(doubleSided=True, type='MeshStandardMaterial', color='#17191c', metalness=0.0, roughness=0.92),
    'alloy': dict(doubleSided=True, type='MeshStandardMaterial', color='#9da4ab', metalness=0.92, roughness=0.22),
    'metal_dark': dict(doubleSided=True, type='MeshStandardMaterial', color='#3b4147', metalness=0.9, roughness=0.3),
    'caliper': dict(doubleSided=True, type='MeshStandardMaterial', color='#d8401a', metalness=0.3, roughness=0.4),
    'plate': dict(doubleSided=True, type='MeshStandardMaterial', color='#f2f2ee', metalness=0.0, roughness=0.6),
}
