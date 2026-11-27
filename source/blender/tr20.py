# ============ 교통시설 10종 + 고속도로·트램 모듈: 사용자 JSON(vertices/faces/color) 폴리곤 기반 ============
# runs after lm20.py (uses _LM, _orient, _S, LMCOL helpers)
_lib.PALETTE.update({'LM_Blue': (0x397ca7, 0.5, 0.3), 'Rail_Bed': (0x4b5665, 0.9, 0)})
TRCOL = dict(LMCOL); TRCOL.update({'#397ca7': 'LM_Blue', '#4b5665': 'Asphalt', '#73a85e': 'Leaf', '#379ecb': 'Water_Pool', '#e5b74f': 'Barrier_Y'})
def _trmat(p, rr):
    n, c = p['name'], p['color']
    if n == 'car body': return rr.choice(CAR_MATS)
    if n == 'tire': return 'Tire'
    if n == 'trunk': return 'Trunk'
    if n == 'crown': return 'Leaf'
    if n == 'container': return {'#397ca7': 'CraneBlue', '#73a85e': 'Green', '#c8473f': 'Red_Accent', '#e5b74f': 'Yellow'}.get(c, 'Container')
    if n in ('rail bed',): return 'Rail_Bed'
    if n in ('track', 'cable', 'overhead wire'): return 'Steel' if n == 'track' else 'MetalDark'
    m = TRCOL.get(c, 'LM_Concrete')
    if m == 'GlassBlue' and rr.random() < 0.35: m = 'GlassBlueLit'
    return m

def tr_emit(m, aid, s, off=(0, 0, 0), y0=0.06, keep=None, drop=None, quarter=0, xclip=None, xs=0.0):
    rr = random.Random(hash(aid) & 0xffff)
    c4, s4 = [(1, 0), (0, 1), (-1, 0), (0, -1)][quarter % 4]
    for p in _LM[aid]['parts']:
        n = p['name']
        if n == 'base' or (keep and not keep(n)) or (drop and drop(n)): continue
        V0 = p['vertices']
        if xclip is not None:
            cx = sum(v[0] for v in V0) / len(V0) + xs
            if abs(cx) > xclip + 0.01: continue
        V = []
        for v in V0:
            x = v[0] + xs
            if xclip is not None: x = max(-xclip, min(xclip, x))
            x, y, z = (x - off[0]) * s, y0 + (v[1] - off[1]) * s, (v[2] - off[2]) * s
            V.append((x * c4 + z * s4, y, -x * s4 + z * c4))   # quarter turn: +z -> -x when quarter=1
        F = _orient(V0, [list(f) for f in p['faces']])
        m._add(V, F, _trmat(p, rr))

def _fit(aid, half):
    b = _LM[aid]['bounds']; return half / max(abs(b['min'][0]), b['max'][0], abs(b['min'][2]), b['max'][2])

def tr_simple(aid, tiles, lot, extra=None, quarter=0):
    def fn(m):
        half = 0.98 if tiles == 1 else 1.98
        s = _fit(aid, half - 0.01)
        m.box(2 * half, 0.06, 2 * half, 0, 0, 0, lot)
        tr_emit(m, aid, s, quarter=quarter)
        if extra: extra(_S(m, s), m, s)
        if quarter: rotate_model(m, 0)
    return fn

# ---------- 세부 장식 ----------
def x_bus(S, m, s):
    S.cyl(0.06, 3.2, 3.6, 0, 1.2, 'Steel', seg=6); S.box(0.9, 0.9, 0.06, 3.6, 2.7, 1.2, 'Sign_Blue'); S.box(0.5, 0.25, 0.07, 3.6, 3.0, 1.2, 'White')
    S.cyl(0.25, 0.9, -3.5, 0, 1.1, 'MetalDark', seg=8)
    for x in (-2.5, 2.5): S.sphere(0.45, x, 0.3, -1.4, 'Hedge', seg=8, rings=5, sy=0.7)
    for x in (-3, 0, 3): S.tree(x, -3.2, 3.0)
    m.box(1.96, 0.02, 0.36, 0, 0.06, 0.8, 'Concrete'); m.box(1.96, 0.04, 0.04, 0, 0.06, 0.97, 'Curb')
def x_busterm(S, m, s):
    for i, x in enumerate((-6.6, -1.6, 3.4)):
        bus3d(m, x * s + 0.1, 8.0 * s, ry=math.pi / 2 - 0.45, col=['Sign_Green', 'Sign_Blue', 'Red_Accent'][i], L=0.95)
    for (x, z) in [(-12, -9.5), (12, -9.5), (-12, 2), (12, 2)]: S.tree(x, z, 3.4)
    for x in (-12, 12): lamp2(m, x * s, 7 * s, 1.0, ry=math.pi if x > 0 else 0)
    S.box(8, 0.6, 0.15, 0, 6.1, 4.6, 'Sign_Blue'); S.box(5.5, 0.35, 0.17, 0, 6.2, 4.61, 'White')
def x_subway(S, m, s):
    S.box(3.2, 0.7, 0.15, 0, 5.7, 5.3, 'Sign_Blue'); S.cyl(0.32, 0.06, -1.2, 5.85, 5.4, 'White', seg=12)
    for x in (-4.2, 4.2): S.box(1.2, 0.8, 1.2, x, 0, 5.6, 'StoneDark'); S.sphere(0.7, x, 0.9, 5.6, 'Hedge', seg=8, rings=5, sy=0.8)
    for x in (-4.6, 4.6): lamp2(m, x * s, 6.2 * s, 0.8, ry=0 if x < 0 else math.pi)
def x_station(S, m, s):
    for x in (-12.5, -6, 6, 12.5): S.tree(x, 9.0, 3.2)
    for x in (-9, 9): lamp2(m, x * s, 9.2 * s, 0.7)
    S.cyl(0.08, 6, -3.5, 0, 9.2, 'Steel', seg=6); S.box(1.4, 0.9, 0.05, -2.8, 5.0, 9.2, 'Flag')
    for k in range(3): S.box(6, 0.18 * (k + 1), 0.6, 0, 0, 10.2 - k * 0.6, 'LM_Stone')
    for x in (-10, -4, 4, 10):                            # 지붕창 (도머)
        S.box(1.2, 1.2, 1.0, x, 7.0, 6.2, 'LM_White'); S.box(0.7, 0.7, 0.05, x, 7.2, 6.72, 'GlassBlue')
    S.box(30, 0.5, 3.0, 0, 0, -8.0, 'Concrete'); S.box(30, 0.05, 0.25, 0, 0.5, -9.3, 'Barrier_Y')   # 승강장 (철로 쪽)
def x_bike(S, m, s):
    for x in (-4.5, 0, 4.5): S.tree(x, -3.4 if x else -3.7, 3.0)
    m.bench(0.75, 0.75, 0, 0.06); m.box(1.96, 0.02, 0.4, 0, 0.06, 0.78, 'Concrete')
def x_bikepark(S, m, s):
    for (x, z) in [(-5.8, -3.2), (5.8, -3.2), (-5.8, 3.2), (5.8, 3.2)]: S.box(1.2, 0.6, 1.2, x, 0, z, 'StoneDark'); S.sphere(0.75, x, 0.7, z, 'Hedge', seg=8, rings=5, sy=0.8)
    S.box(2.5, 0.45, 0.1, 0, 3.4, 3.05, 'Sign_Blue')
def x_parklot(S, m, s):
    for (w, d, x, z) in [(23, 0.8, 0, -7.6), (0.8, 16, -11.1, 0), (0.8, 16, 11.1, 0), (9, 0.8, -6.9, 7.6), (9, 0.8, 6.9, 7.6)]: S.box(w, 0.35, d, x, 0, z, 'Hedge')
    rr = random.Random(11)
    for row, z in enumerate((-4.6, 4.6)):
        for i in range(10):
            if rr.random() < 0.55: car_body(m, 0.42 / s * s, rr.choice(['sedan', 'hatch', 'suv']), rr.choice(CAR_MATS), (-9 + i * 2.0) * s, z * s, math.pi / 2 if row else -math.pi / 2, 0.065)
    for (x, z, r) in [(-11, 7.5, 0), (11, 7.5, math.pi), (-11, -7.5, 0), (11, -7.5, math.pi)]: lamp2(m, x * s, z * s, 1.0, r)
    S.box(1.6, 1.8, 1.4, 2.4, 0, 7.0, 'Barrier_Y'); S.box(1.2, 0.6, 0.08, 2.4, 1.0, 7.72, 'GlassBlue'); S.box(1.8, 0.2, 1.6, 2.4, 1.8, 7.0, 'MetalDark')
    S.box(1.8, 1.8, 0.1, -3.0, 1.6, 7.6, 'Sign_Blue'); S.box(1.0, 1.0, 0.12, -3.0, 2.0, 7.6, 'White'); S.cyl(0.07, 1.6, -3.0, 0, 7.55, 'Steel', seg=6)
def x_parking(S, m, s):
    rr = random.Random(7)
    for f, y in enumerate((3.0, 6.0, 9.0)):
        for i in range(5):
            if rr.random() < 0.7: car_body(m, 0.42, rr.choice(['sedan', 'hatch', 'suv']), rr.choice(CAR_MATS), (-6 + i * 2.6) * s, -3.6 * s, math.pi / 2, 0.06 + (y + 0.15) * s)
            if rr.random() < 0.6: car_body(m, 0.42, rr.choice(['sedan', 'hatch', 'suv']), rr.choice(CAR_MATS), (-6 + i * 2.6) * s, 3.6 * s, -math.pi / 2, 0.06 + (y + 0.15) * s)
    S.box(5, 0.8, 0.15, -1, 1.0, 8.05, 'Sign_Blue')
    for (x, z) in [(-9, 7.2), (8.8, -7)]: S.tree(x, z, 3.4)

# ---------- 항구 2종: JSON 건물은 땅 쪽(z<0), 물 쪽(z>0)은 실제 물 타일 위 배 ----------
def ferry_ship(m, fx=0.2, fz=1.0):
    m.prism([(-1.4, -0.34), (1.1, -0.34), (1.5, 0.0), (1.45, 0.2), (-1.45, 0.2)], 0.5, 0.62, fx, 0, fz, 'White')
    m.prism([(-1.4, -0.34), (1.1, -0.34), (1.5, 0.0), (1.47, -0.1), (-1.43, -0.1)], 0.505, 0.6, fx, 0, fz, 'Hull_Navy')
    m.box(2.9, 0.02, 0.62, fx, -0.165, fz, 'Red_Accent')
    m.box(1.8, 0.22, 0.46, fx - 0.25, 0.2, fz, 'White'); m.box(1.82, 0.06, 0.47, fx - 0.25, 0.27, fz, 'GlassBlue')
    m.box(1.0, 0.16, 0.38, fx - 0.15, 0.42, fz, 'White'); m.box(1.02, 0.05, 0.39, fx - 0.15, 0.48, fz, 'GlassBlue')
    m.box(0.3, 0.12, 0.3, fx + 0.25, 0.58, fz, 'White'); m.box(0.31, 0.04, 0.31, fx + 0.25, 0.63, fz, 'GlassBlue'); m.cyl(0.06, 0.18, fx - 0.5, 0.58, fz, 'Red_Accent', seg=10)
def quay(m, mat='Paving'):
    m.box(3.96, 0.06, 1.98, 0, 0, -0.99, mat); m.box(3.96, 0.4, 0.16, 0, -0.34, -0.08, 'Concrete'); m.box(3.96, 0.03, 0.18, 0, 0.06, -0.09, 'Granite')
    for x in (-1.5, -0.4, 0.8): m.hcyl(0.05, 0.06, x, -0.12, 0.02, 'Tire', seg=10, axis='z')
    for x in (-1.9, -1.2, 0.6, 1.9): m.cyl(0.03, 0.05, x, 0.09, -0.06, 'MetalDark', seg=8)
def tr_ferry(m):
    quay(m)
    b = _LM['ferry_terminal']['bounds']; s = min(1.94 / 12.5, 1.8 / (b['max'][2] - b['min'][2]))
    zc = (b['max'][2] + b['min'][2]) / 2
    tr_emit(m, 'ferry_terminal', s, off=(0, 0, zc + (1.05 / s)))      # 건물 중심을 z≈-1.05 로
    m.beam((1.35, 0.32, -0.15), (1.35, 0.2, 0.62), 0.2, 'Metal_Frame'); m.beam((1.35, 0.42, -0.15), (1.35, 0.3, 0.62), 0.2, 'GlassRail')
    # 크루즈선은 독립 모델(ship_cruise)로 게임에서 따로 띄워요 (용량 절약 + 흔들림 애니메이션)
    for (x, z) in [(-1.8, -1.85), (1.8, -1.85), (-1.8, -0.35), (1.8, -0.35)]: m.tree(x, z, 0.5, 'round', y=0.06)
def tr_cargo(m):
    quay(m, 'Asphalt')
    s = min(1.94 / 15.5, 1.96 / 19.5)                         # JSON z -12.5..7 (땅) → 게임 -1.98..0
    tr_emit(m, 'cargo_port', s, off=(0, 0, 7.0), drop=lambda n: n in ('water edge', 'quay'))
    # 화물선은 독립 모델(ship_cargo_port)로 분리: 운항하는 배가 이 자리에 정박/출항해요
    cols = ['Container', 'CraneBlue', 'Green', 'Orange', 'Red_Accent', 'Yellow', 'Teal_Panel']; rr = random.Random(5)
    for (x, z) in [(1.2, -1.75), (-0.2, -1.85)]:
        m.box(0.16, 0.16, 0.2, x + 0.3, 0.06, z, 'Red_Accent'); m.box(0.5, 0.15, 0.2, x - 0.05, 0.1, z, rr.choice(cols)); m.box(0.6, 0.03, 0.18, x, 0.07, z, 'MetalDark')

def tr_station(m):
    s = _fit('train_station', 0.97); m.box(1.96, 0.06, 1.96, 0, 0, 0, 'Paving')
    tr_emit(m, 'train_station', s); x_station(_S(m, s), m, s); rotate_model(m, 1)   # 열차홀(뒤쪽)이 +x 철로를 향하게

def ship_cargo_port(m): container_ship(m, 0.0, 0.0, 3.5, 0.66)
HERO.add('ship_cargo_port'); model('ship_cargo_port')(ship_cargo_port)

TRMAP = [('bus', tr_simple('bus_stop', 1, 'Paving', x_bus)), ('busterm', tr_simple('bus_terminal', 2, 'Asphalt', x_busterm)), ('subway', tr_simple('subway', 1, 'Paving', x_subway)),
         ('station', tr_station), ('bike', tr_simple('bike_share', 1, 'Paving', x_bike)), ('bikepark', tr_simple('bike_storage', 1, 'Paving', x_bikepark)),
         ('port_ferry', tr_ferry), ('port_cargo', tr_cargo), ('parklot', tr_simple('parking_lot', 2, 'Asphalt', x_parklot)), ('parking', tr_simple('parking_tower', 1, 'Paving', x_parking))]
for _n, _f in TRMAP:
    def _mk(f=_f, n=_n):
        def fn(m): f(m)
        fn.__name__ = 'tr20_' + n; HERO.add(n); model(n)(fn)
    _mk()

# ---------- 고속도로 모듈 (직선 1칸): 도로판·방호벽·차선·가로등을 JSON에서 가져와 칸 길이(±5m)로 자름 ----------
def hwy_module(m, lamps):
    s = 0.2; off = (0, 5.05, 0)                          # 도로 상판 윗면을 y=0 으로
    tr_emit(m, 'highway', s, off=off, y0=0.0, keep=lambda n: n in ('elevated roadway', 'barrier', 'lane dash', 'median line'), xclip=5.0)
    if lamps:
        tr_emit(m, 'highway', s, off=off, y0=0.0, keep=lambda n: n in ('lamp', 'lamp arm'), xclip=1.5, xs=10.06)
def hwy_mod(m): hwy_module(m, True)
def hwy_mod_n(m): hwy_module(m, False)
# ---------- 트램 모듈: 정류장(승강장+곡면 캐노피+점자블록)과 가선 기둥 ----------
def tram_stop(m):
    s = 1.9 / 24 * 1.6
    tr_emit(m, 'tramway', s, off=(0, 0, -1.8), y0=0.0, keep=lambda n: n in ('platform', 'tactile strip', 'column', 'rear glazing', 'curved canopy', 'bench seat', 'bench back', 'information kiosk', 'display'), xclip=1.9 / s / 2)
def tram_pole(m):
    s = 0.2
    tr_emit(m, 'tramway', s, off=(0, 0, 3.5), y0=0.0, keep=lambda n: n in ('catenary pole', 'catenary arm'), xclip=0.6, xs=10.09)
for _n, _f in (('hwy_mod', hwy_mod), ('hwy_mod_n', hwy_mod_n), ('tram_stop', tram_stop), ('tram_pole', tram_pole)):
    HERO.add(_n); model(_n)(_f)
