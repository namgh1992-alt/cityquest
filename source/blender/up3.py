# ============ 차량 16종 디테일 · 선박 · 어촌 나루 · 레저 9종 장식 ============
# vehicles: +x = front, width along z, ground y=0. 실제 브랜드 로고·이름 없이 차종의 '느낌'만 반영한 일반 디자인.
_lib.PALETTE.update({
    'SportYellow': (0xf2c01e, 0.25, 0.45), 'SportOrange': (0xf08a1c, 0.25, 0.45), 'SportRed': (0xd42a22, 0.25, 0.45), 'CarPearl': (0xf1f2f4, 0.25, 0.4),
    'CarNavy': (0x2c4f8f, 0.3, 0.45), 'CarJet': (0x1c1d22, 0.25, 0.5), 'GlassTint': (0x2a3440, 0.08, 0.5), 'Chrome': (0xd8dde3, 0.15, 0.95),
    'Caliper': (0xf2c230, 0.4, 0.2), 'CaliperRed': (0xc8302a, 0.4, 0.2), 'TrimBlack': (0x22252b, 0.5, 0.2), 'HullNavy2': (0x223a5c, 0.5, 0.2),
    'HullRed2': (0xb7322b, 0.6, 0.1), 'DeckGreen': (0x5b7d5a, 0.8, 0), 'Lifeboat': (0xf07a1e, 0.5, 0), 'KTXBlue': (0x2b5fa8, 0.35, 0.3),
})

def _wheel(m, x, z, r, w, rim='Rim', cal=None, side=1):
    m.hcyl(r, w, x, r, z, 'Tire', seg=14, axis='z')
    m.hcyl(r * 0.66, w + 0.006, x, r, z, rim, seg=10, axis='z')
    for k in range(5):                                       # 휠 스포크
        a = k / 5 * 2 * math.pi; m.box(0.006, r * 1.1, 0.004, x, r - r * 0.55, z + side * (w / 2 + 0.004), 'TrimBlack', 0) if False else None
        m.beam((x, r, z + side * (w / 2 + 0.004)), (x + math.cos(a) * r * 0.6, r + math.sin(a) * r * 0.6, z + side * (w / 2 + 0.004)), 0.008, 'TrimBlack')
    if cal: m.box(0.025, r * 0.5, 0.01, x - r * 0.35, r * 0.9, z + side * (w / 2 - 0.004), cal)

def car3(m, kind='sedan', paint='Paint', L=0.66):
    s = L / 0.66
    P = {   # (lower body profile, cabin glass profile, width, wheel r, wheel x, rim, caliper)
        'sedan':  ([(-.33, .05), (.32, .05), (.33, .09), (.325, .125), (.24, .15), (-.29, .16), (-.33, .135)], [(-.25, .155), (.13, .15), (.03, .255), (-.17, .255)], .30, .062, .21, 'Rim', None),
        'sedan2': ([(-.33, .05), (.32, .05), (.33, .085), (.32, .12), (.22, .145), (-.3, .155), (-.33, .13)], [(-.27, .15), (.13, .145), (.02, .245), (-.2, .25)], .30, .062, .21, 'Rim', None),
        'luxury': ([(-.33, .055), (.325, .055), (.33, .1), (.33, .14), (.25, .165), (-.3, .17), (-.33, .145)], [(-.25, .165), (.14, .16), (.05, .275), (-.18, .275)], .31, .066, .215, 'Chrome', None),
        'sport':  ([(-.33, .04), (.32, .035), (.335, .06), (.2, .11), (-.26, .13), (-.33, .115)], [(-.16, .125), (.14, .105), (.0, .195), (-.12, .195)], .32, .06, .21, 'TrimBlack', 'Caliper'),
        'sport2': ([(-.33, .04), (.32, .04), (.335, .065), (.21, .115), (-.27, .135), (-.33, .12)], [(-.18, .13), (.14, .11), (.0, .205), (-.13, .205)], .32, .06, .21, 'Rim', 'Caliper'),
        'coupe':  ([(-.33, .05), (.32, .05), (.33, .1), (.24, .145), (-.3, .155), (-.33, .125)], [(-.3, .15), (.12, .145), (.02, .245), (-.12, .25)], .30, .062, .2, 'TrimBlack', 'Caliper'),
        'suv':    ([(-.35, .07), (.34, .07), (.35, .12), (.34, .17), (.25, .19), (-.32, .2), (-.35, .17)], [(-.31, .19), (.15, .185), (.08, .31), (-.3, .31)], .32, .075, .22, 'Rim', None),
    }[kind]
    body, cab, W, r, wx, rim, cal = P
    body = [(u * s, v * s) for u, v in body]; cab = [(u * s, v * s) for u, v in cab]; W *= s; r *= s; wx *= s
    glass = 'GlassTint' if kind in ('sport', 'sport2', 'coupe', 'luxury') else 'Glass'
    m.prism(body, W, W * 0.94, 0, 0, 0, paint)
    m.prism(cab, W * 0.9, W * (0.58 if kind in ('sport', 'sport2', 'coupe') else 0.72), 0, 0, 0, glass)
    if kind in ('sport', 'sport2', 'coupe'):
        for sd in (-1, 1):
            for x in (-wx, wx): m.sphere(r * 1.35, x, r * 0.85, sd * (W / 2 - 0.035 * s), paint, seg=12, rings=6, sx=1.25, sy=0.62, sz=0.55)
    top = max(v for _, v in cab); u0 = min(u for u, v in cab if v == top); u1 = max(u for u, v in cab if v == top)
    m.box(u1 - u0 - 0.01, 0.006 * s, W * 0.92 * (0.58 if kind in ('sport', 'sport2', 'coupe') else 0.72), (u0 + u1) / 2, top - 0.002, 0, paint)          # 지붕 패널
    m.box(0.012, (top - cab[0][1]) * 0.9, W * 0.74, (cab[0][0] + u0) / 2 + 0.02 * s, cab[0][1], 0, paint) if kind in ('sedan', 'sedan2', 'luxury', 'suv') else None   # C 필러 느낌
    for sd in (-1, 1):
        m.box((u1 - u0) * 0.04 + 0.008, (top - cab[0][1]) * 0.95, 0.006, (u0 + u1) / 2 + (0.0 if kind != 'suv' else -0.04 * s), cab[0][1], sd * W * 0.4, paint)   # B 필러
        m.box(0.04 * s, 0.022 * s, 0.03 * s, cab[1][0] - 0.03 * s, cab[1][1] + 0.01 * s, sd * (W / 2 + 0.012 * s), paint)          # 사이드미러
        m.box(L * 0.82, 0.006, 0.004, 0, (body[1][1] + 0.05 * s), sd * W / 2 * 0.995, 'TrimBlack')                                   # 도어 라인
        for x in (-wx, wx): _wheel(m, x, sd * (W / 2 - 0.02 * s), r, 0.05 * s, rim, cal, sd)
    fx = max(u for u, v in body); rx = min(u for u, v in body)
    # 앞: 헤드라이트·그릴
    if kind == 'luxury':
        m.box(0.012, 0.06 * s, 0.13 * s, fx + 0.002, 0.075 * s, 0, 'Chrome')
        for q in range(6): m.box(0.014, 0.058 * s, 0.006, fx + 0.004, 0.076 * s, -0.055 * s + q * 0.022 * s, 'TrimBlack')
    elif kind in ('sedan', 'sedan2', 'suv'):
        m.box(0.012, 0.045 * s, 0.15 * s, fx + 0.001, 0.07 * s, 0, 'TrimBlack')
        for q in range(4): m.box(0.013, 0.004, 0.15 * s, fx + 0.002, 0.075 * s + q * 0.01 * s, 0, 'Chrome' if kind != 'sedan2' else 'TrimBlack')
    else:
        m.box(0.012, 0.03 * s, 0.22 * s, fx - 0.005, 0.05 * s, 0, 'TrimBlack')                                                     # 공기흡입구
        for sd in (-1, 1): m.box(0.012, 0.03 * s, 0.05 * s, fx - 0.01, 0.06 * s, sd * 0.12 * s, 'TrimBlack')
    hl_y = 0.105 * s if kind not in ('sport', 'sport2') else 0.085 * s
    for sd in (-1, 1):
        if kind == 'coupe': m.hcyl(0.022 * s, 0.01, fx - 0.05 * s, 0.115 * s, sd * 0.1 * s, 'Lamp', seg=10, axis='x')
        else: m.box(0.03 * s, 0.014 * s, 0.07 * s, fx - 0.008, hl_y, sd * 0.11 * s, 'Lamp', sd * 0.25 if kind in ('sport', 'sport2') else 0)
    if kind == 'sedan2': m.box(0.008, 0.006, W * 0.8, fx - 0.01, 0.118 * s, 0, 'Lamp')                                                 # 일자형 주간등
    # 뒤: 테일램프·배기구·스포일러
    if kind in ('sedan2', 'coupe'): m.box(0.008, 0.012 * s, W * 0.86, rx - 0.001, 0.12 * s, 0, 'LightRed')
    for sd in (-1, 1):
        m.box(0.01, 0.022 * s, 0.07 * s, rx - 0.002, 0.11 * s, sd * 0.11 * s, 'LightRed')
        if kind in ('sport', 'sport2', 'coupe', 'luxury', 'sedan'):
            n = 2 if kind in ('sport2', 'luxury') else 1
            for q in range(n): m.hcyl(0.012 * s, 0.03, rx - 0.008, 0.045 * s, sd * (0.07 + q * 0.03) * s, 'Chrome', seg=8, axis='x')
    m.box(0.012, 0.03 * s, W * 0.8, rx - 0.004, 0.05 * s, 0, 'TrimBlack')                                                         # 디퓨저/범퍼
    if kind == 'sport2': m.box(0.05 * s, 0.006, W * 0.9, rx + 0.03 * s, 0.14 * s, 0, paint); [m.box(0.006, 0.02 * s, 0.006, rx + 0.03 * s, 0.12 * s, sd * 0.1 * s, 'TrimBlack') for sd in (-1, 1)]
    if kind in ('sport', 'sport2'):
        for sd in (-1, 1): m.box(0.07 * s, 0.035 * s, 0.006, -0.06 * s, 0.075 * s, sd * W / 2 * 0.99, 'TrimBlack')                    # 사이드 에어인테이크
        for q in range(3): m.box(0.012, 0.004, W * 0.36, -0.2 * s + q * 0.03 * s, 0.13 * s, 0, 'TrimBlack')                          # 엔진커버 루버
    if kind == 'coupe':
        for q in range(4): m.box(0.008, 0.004, 0.14 * s, -0.26 * s + q * 0.014 * s, 0.152 * s, 0, 'TrimBlack')
    if kind == 'suv':
        for sd in (-1, 1): m.box(0.36 * s, 0.012, 0.012, -0.08 * s, top + 0.012, sd * W * 0.32, 'TrimBlack')                          # 루프랙
        m.box(L * 0.95, 0.02 * s, W * 1.02, 0, 0.06 * s, 0, 'TrimBlack')

# --- 승용차 (게임 교통에 쓰임) ---
for _n, _k, _p, _L in [('v_sedan', 'sedan', 'Paint', 0.66), ('v_sedan2', 'sedan2', 'Paint', 0.66), ('v_lux', 'luxury', 'CarJet', 0.74), ('v_sport', 'sport', 'SportYellow', 0.64),
                       ('v_sport_o', 'sport', 'SportOrange', 0.64), ('v_sport2', 'sport2', 'SportRed', 0.64), ('v_coupe', 'coupe', 'CarPearl', 0.62), ('v_suv', 'suv', 'Paint', 0.7)]:
    def _mkc(k=_k, p=_p, L=_L, n=_n):
        def fn(m): car3(m, k, p, L)
        fn.__name__ = 'car3_' + n; HERO.add(n); model(n)(fn)
    _mkc()
@hero('v_taxi')
def v_taxi3(m): car3(m, 'sedan', 'Orange'); m.box(0.1, 0.045, 0.08, -0.04, 0.27, 0, 'Sign_Yellow')
@hero('v_police')
def v_police3(m): car3(m, 'sedan', 'White'); m.box(0.67, 0.03, 0.302, 0, 0.1, 0, 'Sign_Blue'); m.box(0.06, 0.03, 0.09, -0.04, 0.265, 0.05, 'LightRed'); m.box(0.06, 0.03, 0.09, -0.04, 0.265, -0.05, 'LightBlue')
@hero('v_pickup')
def v_pickup3(m):
    s = 1.12; W = 0.33
    m.prism([(-.37, .07), (.36, .07), (.37, .13), (.36, .18), (.24, .2), (-.37, .2)], W, W * .96, 0, 0, 0, 'Paint')
    m.prism([(-.06, .2), (.16, .2), (.1, .31), (-.04, .31)], W * .9, W * .78, 0, 0, 0, 'Glass'); m.box(0.15, 0.012, W * .78, 0.03, 0.305, 0, 'Paint')
    m.box(0.3, 0.012, W * .9, -0.21, 0.2, 0, 'TrimBlack')                                                                     # 적재함
    for sd in (-1, 1):
        m.box(0.31, 0.06, 0.012, -0.21, 0.2, sd * W * .46, 'Paint'); m.box(0.025, 0.02, 0.03, 0.12, 0.27, sd * (W / 2 + .012), 'Paint')
        for x in (-0.24, 0.24): _wheel(m, x, sd * (W / 2 - 0.02), 0.078, 0.06, 'Rim', None, sd)
    m.box(0.012, 0.06, W * .96, -0.37, 0.2, 0, 'Paint'); m.box(0.014, 0.06, 0.18, 0.372, 0.12, 0, 'TrimBlack')
    for q in range(3): m.box(0.015, 0.004, 0.18, 0.374, 0.1 + q * 0.018, 0, 'Chrome')
    for sd in (-1, 1): m.box(0.012, 0.02, 0.07, 0.37, 0.165, sd * 0.11, 'Lamp'); m.box(0.01, 0.03, 0.04, -0.372, 0.17, sd * 0.13, 'LightRed')
    m.box(0.76, 0.03, W * 1.04, 0, 0.07, 0, 'TrimBlack')

@hero('v_bus')
def v_bus3(m):  # 고속·관광버스 느낌의 대형버스
    L, W, H = 1.12, 0.36, 0.48
    m.prism([(-L / 2, .05), (L / 2 - .02, .05), (L / 2, .1), (L / 2 - .01, H - .02), (L / 2 - .06, H), (-L / 2 + .02, H), (-L / 2, H - .03)], W, W * .97, 0, 0, 0, 'White')
    for sd in (-1, 1):
        m.box(L * .9, 0.15, 0.004, -0.02, 0.27, sd * (W / 2 + .001), 'GlassTint')
        for q in range(8): m.box(0.012, 0.15, 0.006, -L / 2 + 0.1 + q * 0.13, 0.27, sd * (W / 2 + .002), 'White')
        m.beam((-L / 2 + .05, .12, sd * (W / 2 + .003)), (L / 2 - .1, .22, sd * (W / 2 + .003)), 0.035, 'KTXBlue')                       # 측면 스우시
        m.box(0.6, 0.02, 0.004, -0.1, 0.1, sd * (W / 2 + .003), 'Sign_Blue')
        m.box(0.05, 0.004, 0.06, L / 2 - 0.02, 0.36, sd * (W / 2 + 0.04), 'TrimBlack'); m.box(0.012, 0.05, 0.012, L / 2 - 0.02, 0.34, sd * (W / 2 + 0.06), 'TrimBlack')   # 미러
        for x in (-0.36, -0.22, 0.34): _wheel(m, x, sd * (W / 2 - 0.02), 0.07, 0.05, 'Chrome', None, sd)
        m.box(0.012, 0.03, 0.08, L / 2 + .002, 0.1, sd * 0.12, 'Lamp'); m.box(0.012, 0.06, 0.05, -L / 2 - .002, 0.22, sd * 0.14, 'LightRed')
    m.box(0.01, 0.22, W * .9, L / 2 + .002, 0.2, 0, 'GlassTint'); m.box(0.012, 0.035, W * .7, L / 2 + .003, 0.43, 0, 'Sign_Yellow')
    m.box(0.012, 0.12, W * .7, -L / 2 - .002, 0.3, 0, 'GlassTint'); m.box(0.3, 0.05, 0.24, -0.2, H, 0, 'Concrete')
@hero('v_truck')
def v_truck3(m):  # 운송용 탑차
    W = 0.36
    m.box(0.28, 0.36, W, 0.46, 0.09, 0, 'White'); m.box(0.012, 0.16, W * .9, 0.601, 0.26, 0, 'GlassTint')
    m.box(0.014, 0.08, W * .6, 0.602, 0.12, 0, 'TrimBlack'); [m.box(0.015, 0.004, W * .6, 0.603, 0.13 + q * 0.02, 0, 'Chrome') for q in range(3)]
    m.box(0.26, 0.05, W + .01, 0.46, 0.43, 0, 'KTXBlue')
    m.box(0.82, 0.46, 0.37, -0.14, 0.11, 0, 'CarPearl'); m.box(0.82, 0.03, 0.375, -0.14, 0.15, 0, 'Sign_Blue')
    for q in range(9): m.box(0.008, 0.44, 0.378, -0.52 + q * 0.095, 0.12, 0, 'Concrete')
    m.box(0.012, 0.42, 0.34, -0.555, 0.13, 0, 'Concrete'); m.box(0.014, 0.42, 0.006, -0.556, 0.13, 0, 'TrimBlack')
    for sd in (-1, 1):
        m.box(0.012, 0.07, 0.04, 0.58, 0.32, sd * (W / 2 + 0.03), 'TrimBlack'); m.box(0.012, 0.03, 0.07, 0.602, 0.11, sd * 0.12, 'Lamp')
        m.box(0.6, 0.04, 0.012, -0.15, 0.07, sd * (W / 2 - 0.005), 'Steel')
        for x in (0.45, -0.2, -0.38): _wheel(m, x, sd * (W / 2 - 0.02), 0.08, 0.06, 'Chrome', None, sd)
@hero('v_tanker')
def v_tanker3(m):
    W = 0.36
    m.box(0.28, 0.34, W, 0.62, 0.09, 0, 'White'); m.box(0.012, 0.15, W * .9, 0.761, 0.25, 0, 'GlassTint'); m.box(0.26, 0.04, W + .01, 0.62, 0.41, 0, 'Red_Accent')
    m.box(0.014, 0.07, W * .6, 0.762, 0.12, 0, 'TrimBlack')
    m.box(1.0, 0.06, 0.3, -0.12, 0.09, 0, 'MetalDark')
    m.hcyl(0.17, 0.92, -0.13, 0.32, 0, 'Chrome', seg=16); m.hcyl(0.172, 0.06, -0.13, 0.32, 0, 'Red_Accent', seg=16)
    for x in (-0.55, 0.29): m.sphere(0.17, x, 0.32, 0, 'Chrome', seg=12, rings=6, sx=0.35)
    m.box(0.92, 0.03, 0.012, -0.13, 0.33, 0.172, 'Red_Accent'); m.box(0.92, 0.03, 0.012, -0.13, 0.33, -0.172, 'Red_Accent')
    m.box(0.8, 0.012, 0.08, -0.13, 0.49, 0, 'Steel'); [m.cyl(0.03, 0.03, x, 0.49, 0, 'MetalDark', seg=8) for x in (-0.4, -0.13, 0.14)]
    for sd in (-1, 1):
        m.box(0.012, 0.03, 0.07, 0.762, 0.11, sd * 0.12, 'Lamp')
        for x in (0.62, 0.05, -0.3, -0.45): _wheel(m, x, sd * (W / 2 - 0.02), 0.08, 0.06, 'Chrome', None, sd)

@hero('v_train')
def v_train3(m):  # 고속열차 선두차 (+x)
    L, W = 1.7, 0.42
    m.prism([(-L / 2, .1), (L / 2 - .4, .1), (L / 2, .14), (L / 2 - .05, .22), (L / 2 - .4, .44), (-L / 2, .46)], W, W * .9, 0, 0, 0, 'CarPearl')
    m.prism([(L / 2 - .38, .36), (L / 2 - .2, .29), (L / 2 - .32, .4)], W * .7, W * .6, 0, 0, 0, 'GlassTint')                       # 운전석 창
    for sd in (-1, 1):
        m.beam((-L / 2, .2, sd * (W / 2 + .002)), (L / 2 - .1, .18, sd * (W / 2 - .03)), 0.05, 'KTXBlue')
        m.box(1.0, 0.07, 0.004, -0.3, 0.33, sd * (W / 2 - .01), 'GlassTint')
        for q in range(7): m.box(0.012, 0.07, 0.006, -0.78 + q * 0.16, 0.33, sd * (W / 2 - .005), 'CarPearl')
        m.box(0.03, 0.02, 0.06, L / 2 - 0.08, 0.17, sd * 0.1, 'Lamp')
    for x in (-0.6, -0.4, 0.3, 0.5): m.hcyl(0.06, W * .9, x, 0.08, 0, 'TrimBlack', seg=10, axis='z')
    m.box(L * .95, 0.05, W * .85, -0.02, 0.06, 0, 'TrimBlack'); m.box(0.4, 0.03, 0.12, -0.4, 0.46, 0, 'MetalDark')
@hero('v_car')
def v_car3(m):  # 고속열차 객차
    L, W = 1.7, 0.42
    m.box(L, 0.36, W, 0, 0.1, 0, 'CarPearl'); m.prism([(-L / 2, .46), (L / 2, .46), (L / 2 - .02, .49), (-L / 2 + .02, .49)], W * .9, W * .7, 0, 0, 0, 'CarPearl')
    for sd in (-1, 1):
        m.box(L * .9, 0.07, 0.004, 0, 0.33, sd * (W / 2 + .001), 'GlassTint'); m.box(L, 0.04, 0.004, 0, 0.2, sd * (W / 2 + .002), 'KTXBlue')
        for q in range(9): m.box(0.012, 0.07, 0.006, -0.72 + q * 0.18, 0.33, sd * (W / 2 + .002), 'CarPearl')
        for x in (-0.7, 0.7): m.box(0.06, 0.24, 0.006, x, 0.12, sd * (W / 2 + .002), 'MetalDark')
    for x in (-0.6, -0.4, 0.4, 0.6): m.hcyl(0.06, W * .9, x, 0.08, 0, 'TrimBlack', seg=10, axis='z')
    m.box(L * .95, 0.05, W * .85, 0, 0.06, 0, 'TrimBlack')

# ---------------------------------------------------------------- 선박 (게임 단위, 수면 y=-0.16, +x = 뱃머리)
WL = -0.16
def ship_hull(m, L, W, x, z, top, draft, upper='HullNavy2', lower='HullRed2', ry=0):
    pr = [(-L / 2, WL - draft), (L / 2 - 0.25 * W, WL - draft), (L / 2 + 0.05, WL + 0.02), (L / 2 + 0.12, top), (-L / 2, top)]
    m.prism(pr, W * 0.92, W, x, 0, z, upper, ry)
    m.prism([(-L / 2 + .01, WL - draft - .002), (L / 2 - 0.25 * W, WL - draft - .002), (L / 2 + 0.05, WL + 0.02), (L / 2 + .07, WL + .03), (-L / 2 + .01, WL + .03)], W * 0.93, W * 1.005, x, 0, z, lower, ry)
    m.box(L - 0.02, 0.012, W * 1.01, x - 0.01, WL + 0.03, z, 'White', ry)                                                         # 흘수선
def container_ship(m, x, z, L=3.4, W=0.62, rr=None):
    rr = rr or random.Random(3); top = 0.12
    ship_hull(m, L, W, x, z, top, 0.22)
    m.box(L - 0.1, 0.02, W * .96, x, top - 0.01, z, 'DeckGreen')
    cols = ['Container', 'CraneBlue', 'Green', 'Orange', 'Red_Accent', 'Yellow', 'Teal_Panel', 'White']
    nb = int((L - 0.9) / 0.32)
    for i in range(nb):
        bx = x - L / 2 + 0.75 + i * 0.32
        for row in range(3):
            for k in range(1 + (i + row) % 3):
                m.box(0.3, 0.1, 0.19, bx, top + 0.01 + k * 0.1, z - 0.2 + row * 0.2, rr.choice(cols))
        m.box(0.012, 0.3, W * .95, bx + 0.16, top, z, 'MetalDark')                                                                 # 래싱 브리지
    sx = x - L / 2 + 0.28                                                                                                     # 선교(뒤쪽)
    for k, (w, h) in enumerate([(0.36, 0.14), (0.3, 0.12), (0.26, 0.12), (0.22, 0.1)]):
        y0 = top + sum(hh for _, hh in [(0.36, 0.14), (0.3, 0.12), (0.26, 0.12), (0.22, 0.1)][:k])
        m.box(w, h, W * (0.9 - k * 0.05), sx, y0, z, 'White'); m.box(w + 0.004, 0.03, W * (0.9 - k * 0.05) + 0.004, sx, y0 + h * 0.5, z, 'GlassTint')
    m.box(0.12, 0.03, W * 1.2, sx + 0.04, top + 0.46, z, 'White')                                                             # 브리지 윙
    m.cyl(0.05, 0.18, sx - 0.12, top + 0.4, z, 'White', seg=10); m.cyl(0.052, 0.05, sx - 0.12, top + 0.52, z, 'Red_Accent', seg=10)
    m.cyl(0.008, 0.25, sx + 0.06, top + 0.48, z, 'Steel', seg=4); m.box(0.08, 0.008, 0.008, sx + 0.06, top + 0.68, z, 'Steel')
    for sd in (-1, 1): m.box(0.12, 0.04, 0.05, sx - 0.05, top + 0.18, z + sd * (W / 2 + 0.02), 'Lifeboat')
    m.cyl(0.006, 0.18, x + L / 2 - 0.1, top, z, 'Steel', seg=4)
def tanker_ship(m, x, z, L=3.4, W=0.62):
    top = 0.1; ship_hull(m, L, W, x, z, top, 0.24, 'HullNavy2', 'HullRed2')
    m.box(L - 0.1, 0.02, W * .95, x, top - 0.01, z, 'HullRed2')
    m.box(L - 0.8, 0.03, 0.05, x + 0.2, top + 0.01, z, 'Steel'); [m.box(0.03, 0.05, 0.05, x - 0.9 + i * 0.25, top + 0.04, z, 'Steel') for i in range(9)]
    for sd in (-1, 1): m.box(L - 0.8, 0.015, 0.015, x + 0.2, top + 0.04, z + sd * 0.12, 'Barrier_Y')
    m.box(0.04, 0.2, 0.04, x, top, z + 0.15, 'Barrier_Y'); m.beam((x, top + 0.2, z + 0.15), (x + 0.3, top + 0.15, z - 0.1), 0.02, 'Barrier_Y')
    sx = x - L / 2 + 0.28
    for k, (w, h) in enumerate([(0.36, 0.13), (0.3, 0.12), (0.24, 0.1)]):
        y0 = top + [0, 0.13, 0.25][k]; m.box(w, h, W * (0.9 - k * 0.06), sx, y0, z, 'White'); m.box(w + 0.004, 0.028, W * (0.9 - k * 0.06) + 0.004, sx, y0 + h * 0.5, z, 'GlassTint')
    m.cyl(0.05, 0.16, sx - 0.12, top + 0.35, z, 'White', seg=10); m.cyl(0.052, 0.05, sx - 0.12, top + 0.45, z, 'Red_Accent', seg=10)
    for sd in (-1, 1): m.box(0.12, 0.04, 0.05, sx - 0.05, top + 0.15, z + sd * (W / 2 + 0.02), 'Lifeboat')
def ferry_ship2(m, fx=0.2, fz=1.0, L=2.9, W=0.6):
    top = 0.18; ship_hull(m, L, W, fx, fz, top, 0.2, 'White', 'HullNavy2')
    m.box(L - 0.02, 0.025, W * 1.01, fx - 0.01, WL + 0.08, fz, 'Red_Accent')
    for k, (w, h, sh) in enumerate([(2.4, 0.16, -0.15), (1.9, 0.14, -0.2), (1.2, 0.13, -0.15), (0.5, 0.12, 0.25)]):
        y0 = top + [0, 0.16, 0.3, 0.43][k]; wz = W * (0.92 - k * 0.1)
        m.box(w, h, wz, fx + sh, y0, fz, 'White'); m.box(w * 0.96, h * 0.45, wz + 0.006, fx + sh, y0 + h * 0.3, fz, 'GlassTint' if k < 3 else 'GlassBlue')
        for q in range(int(w / 0.12)): m.box(0.01, h * 0.45, wz + 0.01, fx + sh - w / 2 + 0.06 + q * 0.12, y0 + h * 0.3, fz, 'White')
        m.box(w + 0.02, 0.012, wz + 0.03, fx + sh, y0 + h, fz, 'Concrete')
    for sd in (-1, 1):
        for q in range(4): m.box(0.13, 0.05, 0.06, fx - 0.9 + q * 0.38, top + 0.17, fz + sd * (W * 0.46 + 0.03), 'Lifeboat')
    m.prism([(-0.08, 0), (0.08, 0), (0.06, 0.18), (-0.1, 0.2)], 0.12, 0.1, fx - 0.55, top + 0.43, fz, 'White')
    m.box(0.2, 0.05, 0.125, fx - 0.56, top + 0.58, fz, 'KTXBlue')
    m.cyl(0.006, 0.22, fx + 0.3, top + 0.55, fz, 'Steel', seg=4)
def fishing_boat(m, x, z, L=0.7, ry=0, col='HullRed2', cabin='White'):
    W = L * 0.34; c, s = math.cos(ry), math.sin(ry)
    def P(u, w): return (x + u * c + w * s, z - u * s + w * c)
    m.prism([(-L / 2, WL - 0.07), (L / 2 - 0.1, WL - 0.07), (L / 2 + 0.03, WL + 0.07), (-L / 2, WL + 0.06)], W * 0.8, W, x, 0, z, col, ry)
    m.prism([(-L / 2 + .01, WL - .072), (L / 2 - .1, WL - .072), (L / 2 - .02, WL + .0), (-L / 2 + .01, WL + .0)], W * .81, W * .9, x, 0, z, 'HullNavy2', ry)
    px, pz = P(-L * 0.08, 0); m.box(L * 0.82, 0.008, W * 0.9, x, WL + 0.05, z, 'Wood', ry)
    px, pz = P(-L * 0.12, 0); m.box(L * 0.26, 0.11, W * 0.7, px, WL + 0.055, pz, cabin, ry); m.box(L * 0.265, 0.035, W * 0.71, px, WL + 0.12, pz, 'GlassTint', ry)
    m.box(L * 0.3, 0.012, W * 0.78, px, WL + 0.165, pz, 'KTXBlue', ry)
    qx, qz = P(L * 0.05, 0); m.cyl(0.006, 0.28, qx, WL + 0.05, qz, 'Wood', seg=4); m.beam((qx, WL + 0.3, qz), P(L * 0.38, 0) + (0,) and (P(L * 0.38, 0)[0], WL + 0.08, P(L * 0.38, 0)[1]), 0.006, 'MetalDark')
    for k in range(3): fx_, fz_ = P(-L * 0.4 + k * 0.04, 0); m.sphere(0.018, fx_, WL + 0.08, fz_ + 0.03 * (k - 1), ['Barrier_Y', 'Lifeboat', 'Red_Accent'][k], seg=6, rings=4)
    fx_, fz_ = P(L * 0.25, W * 0.25); m.box(0.08, 0.04, 0.06, fx_, WL + 0.05, fz_, 'CraneBlue', ry)

# ---------------------------------------------------------------- 어촌 나루 (1칸, 물 쪽 +z → 배는 옆 물 칸 위에)
@hero('fishery')
def fishery3(m):
    m.box(1.98, 0.04, 1.98, 0, 0, 0, 'Sand'); m.box(1.98, 0.02, 0.9, 0, 0.04, -0.5, 'Paving_Sand')
    m.box(1.98, 0.3, 0.12, 0, -0.26, 0.93, 'StoneDark')                                                                       # 물가 석축
    m.box(0.34, 0.04, 1.6, 0.3, 0.06, 1.1, 'Wood_Warm')                                                                       # 나무 잔교 (물 위로)
    for z in (0.5, 0.9, 1.3, 1.75):
        for x in (0.15, 0.45): m.cyl(0.025, 0.42, x, -0.36, z, 'WoodDark', seg=6)
    for i in range(10): m.box(0.34, 0.004, 0.012, 0.3, 0.1, 0.35 + i * 0.15, 'WoodDark')
    for z in (1.0, 1.6): m.cyl(0.02, 0.05, 0.45, 0.1, z, 'MetalDark', seg=6)
    fishing_boat(m, -0.15, 1.45, 0.78, math.pi / 2, 'HullRed2', 'White')
    fishing_boat(m, 0.75, 1.5, 0.7, math.pi / 2 + 0.1, 'CraneBlue', 'White')
    fishing_boat(m, -0.65, 1.2, 0.6, math.pi / 2 - 0.15, 'DeckGreen', 'CarPearl')
    # 위판장(어시장 지붕) + 창고
    m.box(0.9, 0.02, 0.6, -0.45, 0.04, -0.35, 'Concrete')
    for (x, z) in [(-0.85, -0.6), (-0.05, -0.6), (-0.85, -0.1), (-0.05, -0.1)]: m.box(0.03, 0.36, 0.03, x, 0.06, z, 'MetalDark')
    m.gable(0.95, 0.65, 0.12, -0.45, 0.42, -0.35, 'Roof_Blue', ry=0, over=0.02)
    for i in range(6): m.box(0.12, 0.06, 0.09, -0.75 + (i % 3) * 0.15, 0.06 + (i // 3) * 0.06, -0.45 + (i // 3) * 0.12, ['CraneBlue', 'Red_Accent', 'White'][i % 3])
    m.box(0.55, 0.38, 0.4, 0.55, 0.04, -0.62, 'Plaster_Panel'); m.gable(0.6, 0.45, 0.14, 0.55, 0.42, -0.62, 'Roof_Red', ry=math.pi / 2, over=0.02)
    m.box(0.22, 0.24, 0.01, 0.55, 0.04, -0.415, 'MetalDark'); m.box(0.42, 0.08, 0.012, 0.55, 0.32, -0.41, 'Sign_Blue')
    for x in (0.75, 0.88): m.sphere(0.04, x, 0.08, -0.25, ['Barrier_Y', 'Lifeboat'][x > 0.8], seg=6, rings=4)
    m.box(0.3, 0.015, 0.25, -0.2, 0.06, 0.35, 'MetalDark'); [m.box(0.012, 0.1, 0.25, -0.33 + q * 0.065, 0.06, 0.35, 'Wood') for q in range(5)]   # 그물 건조대
    for i in range(4): m.box(0.012, 0.1, 0.012, -0.85 + i * 0.07, 0.07, 0.55, 'Wood');
    m.box(0.24, 0.006, 0.006, -0.75, 0.16, 0.55, 'MetalDark')
    for (x, z) in [(-0.9, -0.92), (0.92, -0.2)]: m.tree(x, z, 0.5, 'pine', y=0.04)
    lamp2(m, 0.55, 0.85, 0.6)

@hero('vl_boat')
def vl_boat3(m): fishing_boat(m, 0, 0, 0.9, 0, 'HullRed2', 'White')

# ---------------------------------------------------------------- 레저 9종 세부 장식 (JSON m 좌표)
class _SL(_S):
    def __init__(self, m, s, flip=False): super().__init__(m, s); self.f = -1 if flip else 1
    def P(self, x, y, z): return (self.f * x * self.s, 0.06 + y * self.s, self.f * z * self.s)
    def box(self, w, h, d, x, y, z, mat, ry=0): super().box(w, h, d, self.f * x, y, self.f * z, mat, ry)
    def cyl(self, r, h, x, y, z, mat, seg=10, r2=None): super().cyl(r, h, self.f * x, y, self.f * z, mat, seg, r2)
    def cone(self, r, h, x, y, z, mat, seg=8): super().cone(r, h, self.f * x, y, self.f * z, mat, seg)
    def sphere(self, r, x, y, z, mat, seg=8, rings=5, sy=1): super().sphere(r, self.f * x, y, self.f * z, mat, seg, rings, sy)
    def tree(self, x, z, h, kind='round', y=0): super().tree(self.f * x, self.f * z, h, kind, y)
def _lbb(lid, name):
    B = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]
    for p in _LEI[lid]['parts']:
        if p['name'] != name: continue
        if p['type'] == 'mesh': pts = [(v[0] + p['position'][0], v[1] + p['position'][1], v[2] + p['position'][2]) for v in p['vertices']]
        else: pts = [tuple(p['position'][i] + sg * p['size'][i] / 2 for i in range(3)) for sg in (-1, 1)]
        for q in pts:
            for i in range(3): B[i] = min(B[i], q[i]); B[i + 3] = max(B[i + 3], q[i])
    return B
def horse(S, x, z, ry=0, col='Wood_Warm'):
    c, s = math.cos(ry), math.sin(ry)
    def Q(u, w): return (x + u * c + w * s, z - u * s + w * c)
    S.sphere(0.55, x, 1.25, z, col, seg=8, rings=5, sy=0.7) if False else None
    bx, bz = Q(0, 0); S.box(1.7, 0.7, 0.55, bx, 0.95, bz, col, ry)
    for (u, w) in [(0.65, 0.2), (0.65, -0.2), (-0.65, 0.2), (-0.65, -0.2)]: lx, lz = Q(u, w); S.box(0.16, 1.0, 0.16, lx, 0, lz, col)
    nx, nz = Q(0.85, 0); S.beam((bx + (nx - bx) * 0.6, 1.4, bz + (nz - bz) * 0.6), (nx + c * 0.25, 2.15, nz - s * 0.25), 0.32, col)
    hx, hz = Q(1.35, 0); S.box(0.6, 0.3, 0.3, hx, 1.95, hz, col, ry)
    mx, mz = Q(0.9, 0); S.beam((mx, 1.6, mz), (mx + c * 0.35, 2.3, mz - s * 0.35), 0.12, 'TrimBlack')
    tx, tz = Q(-0.95, 0); S.beam((tx, 1.5, tz), (tx - c * 0.25, 0.8, tz + s * 0.25), 0.12, 'TrimBlack')
def palm(S, x, z, h=4.0, y=0):
    S.beam((x, y, z), (x + 0.3, y + h, z), 0.28, 'Trunk')
    for k in range(6):
        a = k / 6 * 2 * math.pi; S.beam((x + 0.3, y + h, z), (x + 0.3 + math.cos(a) * 1.8, y + h - 0.7, z + math.sin(a) * 1.8), 0.25, 'Leaf')
def umbrella(S, x, z, col, y=0, r=1.0):
    S.cyl(0.05, 2.0, x, y, z, 'LM_White', seg=5); S.cone(r, 0.5, x, y + 1.8, z, col, seg=8)
def string_lights(S, a, b, n=8, sag=0.4):
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * math.sin(math.pi * t), a[2] + (b[2] - a[2]) * t) for t in [i / n for i in range(n + 1)]]
    for i in range(n): S.beam(pts[i], pts[i + 1], 0.04, 'TrimBlack'); S.sphere(0.13, pts[i][0], pts[i][1] - 0.15, pts[i][2], 'Lamp', seg=5, rings=3)
def skylights(S, lid, k=5, col='GlassBlue'):
    b = _lbb(lid, '박공지붕'); cx = (b[0] + b[3]) / 2; L = b[5] - b[2]
    for i in range(k): S.box(0.9, 0.12, 1.1, cx, b[4] - 0.05, b[2] + L * (i + 1) / (k + 1), col)
def ring_trees(S, w, d, n, y=0, kind='round', h=3.0, skip=None):
    n = max(8, int(n * 0.55))
    for i in range(n):
        t = i / n; per = 2 * (w + d); p = t * per
        if p < w: x, z = -w / 2 + p, -d / 2
        elif p < w + d: x, z = w / 2, -d / 2 + (p - w)
        elif p < 2 * w + d: x, z = w / 2 - (p - w - d), d / 2
        else: x, z = -w / 2, d / 2 - (p - 2 * w - d)
        if skip and skip(x, z): continue
        S.tree(x, z, h, kind, y)

def ld_horse(S, m, s):
    skylights(S, 'equestrian', 6)
    for (x, z, r) in [(-8, 10.5, 0.3), (-4, 12.5, 2.4), (5, 11, -0.6), (9, 13, 1.8), (7, -12, 0.8), (-6, -11.5, -0.4)]: horse(S, x, z, r, ['Wood_Warm', 'TrimBlack', 'LM_White', 'Plaster_Wood'][int(abs(x)) % 4])
    for sd in (-1, 1):
        for i in range(5): S.box(1.0, 1.6, 0.08, sd * 10.05, 0.2, -5 + i * 2.4, 'Wood', math.pi / 2)                                   # 마구간 문
    S.cyl(0.8, 0.1, 0, 4.3, 7.05, 'LM_White', seg=12); S.cyl(0.5, 0.12, 0, 4.3, 7.06, 'LM_Gold', seg=12)                               # 박공 원형 장식
    for x in (-3, 3): S.box(2.4, 0.6, 0.8, x, 0, 8.3, 'Hedge')
    ring_trees(S, 25, 33, 26, kind='round', h=3.4, skip=lambda x, z: abs(x) < 2 and z > 0)
def ld_theme(S, m, s):
    b = _lbb('amusement', '성 탑 지붕')
    for x in (-5, 0, 5): S.box(1.0, 2.2, 0.08, x, 5.0, 14.1, 'Banner_Red'); S.box(0.5, 0.5, 0.1, x, 6.4, 14.12, 'LM_Gold')
    S.box(12.5, 0.3, 0.3, 0, 8.0, 14.1, 'LM_Gold'); S.cyl(1.0, 0.12, 0, 8.6, 14.1, 'Roof_Blue', seg=16); S.cyl(0.7, 0.14, 0, 8.6, 14.12, 'LM_Gold', seg=16)
    for i in range(8):                                                                                                           # 광장 별 모자이크
        a = i / 8 * 2 * math.pi; S.beam((0, 0.13, 16), (math.cos(a) * (3.5 if i % 2 == 0 else 1.8), 0.13, 16 + math.sin(a) * (3.5 if i % 2 == 0 else 1.8)), 0.4, 'LM_Gold')
    S.cyl(5.0, 0.03, 0, 0.1, 16, 'Paving_Sand', seg=24); S.cyl(4.6, 0.04, 0, 0.11, 16, 'Sand', seg=24)
    for (x, z) in [(-9, 18), (9, 18), (-9, 11), (9, 11)]:
        S.cyl(0.12, 4.0, x, 0, z, 'LM_Tile', seg=6); S.sphere(0.4, x, 4.1, z, 'Lamp'); S.box(0.06, 1.6, 0.8, x + 0.35, 2.2, z, 'Roof_Blue')
    for (x, sd) in [(-13, 1), (13, -1)]:                                                                                        # 줄무늬 차양 상점
        S.box(5.0, 2.6, 3.0, x, 0, 12, 'Stone_Cream'); S.box(4.0, 1.4, 0.1, x, 0.6, 13.52, 'GlassBlueLit')
        for q in range(8): S.box(0.62, 0.15, 1.4, x - 2.2 + q * 0.62, 2.8, 14.0, 'Roof_Blue' if q % 2 else 'LM_White')
        S.box(5.2, 0.6, 3.2, x, 2.6, 12, 'Roof_Blue')
    for k in range(10):                                                                                                         # 롤러코스터 차량
        S.box(0.9, 0.5, 0.8, -13 + k * 0.95, 4.6 + 0.0, -17.5, 'Red_Accent' if k % 2 else 'Barrier_Y')
    ring_trees(S, 35, 43, 34, h=3.6, skip=lambda x, z: abs(x) < 6 and z > 0)
def ld_water(S, m, s):
    for (x, z) in [(-15, -18), (-15, -6), (-15, 6), (15, -18), (15, -6), (15, 6), (-15, 17), (15, 17), (-9, 12), (9, 12)]: palm(S, x, z, 4.5)
    cols = ['Red_Accent', 'Barrier_Y', 'Roof_Blue', 'Teal_Panel', 'Orange']
    for i in range(10):
        x = -9 + i * 2; umbrella(S, x, 8.5 + (i % 2) * 0.8, cols[i % 5]); S.box(1.6, 0.3, 0.6, x, 0.2, 7.2, 'LM_White')
    S.box(3.6, 4.2, 3.6, 0, 0.2, -11, 'Teal_Panel'); S.box(3.8, 0.3, 3.8, 0, 4.4, -11, 'Barrier_Y')                                 # 물바가지 놀이탑
    S.cyl(1.1, 1.2, 0, 6.0, -11, 'Barrier_Y', seg=12, r2=1.5); S.cyl(0.1, 1.4, 0, 4.6, -11, 'LM_Steel', seg=6)
    for k in range(6): a = k / 6 * 2 * math.pi; S.beam((math.cos(a) * 1.3, 6.8, -11 + math.sin(a) * 1.3), (math.cos(a) * 2.4, 4.6, -11 + math.sin(a) * 2.4), 0.18, 'Fountain_Jet')
    for (x, z) in [(-1.5, -9.5), (1.5, -9.5)]: S.beam((x, 2.5, z), (x * 2.5, 0.3, z + 3), 0.6, 'Roof_Blue')
    S.box(14, 0.3, 0.8, 0, 3.0, 10.0, 'Roof_Blue')
def ld_golf(S, m, s):
    skylights(S, 'golf', 4)
    for (x, z, r) in [(-10, 4, 0.4), (11, -2, -1.2)]:                                                                           # 골프 카트
        S.box(2.0, 0.6, 1.1, x, 0.4, z, 'LM_White', r); S.box(1.8, 0.1, 1.2, x, 1.9, z, 'LM_White', r)
        for u in (-0.8, 0.8): S.box(0.08, 1.3, 0.08, x + u * math.cos(r), 0.7, z - u * math.sin(r), 'TrimBlack')
        for (u, w) in [(-0.7, 0.55), (0.7, 0.55), (-0.7, -0.55), (0.7, -0.55)]: S.cyl(0.3, 0.3, x + u * math.cos(r) + w * math.sin(r), 0, z - u * math.sin(r) + w * math.cos(r), 'Tire', seg=8)
    S.cyl(2.6, 0.2, 0, 0, 10.5, 'Paving', seg=16); S.cyl(1.6, 0.6, 0, 0, 10.5, 'Hedge', seg=14)                                    # 회전 진입로
    S.box(5, 1.2, 0.6, -11, 0, 13.5, 'Granite'); S.box(1.6, 1.0, 0.3, -11, 0.4, 13.2, 'Fountain_Jet')                              # 연못 폭포
    S.box(1.2, 2.0, 1.2, 6.5, 3.5, -3, 'Granite')                                                                               # 굴뚝
    for x in (-6, 6): S.box(3.0, 0.8, 0.8, x, 0, 7.2, 'Hedge')
    ring_trees(S, 31, 39, 34, h=3.4, skip=lambda x, z: abs(x) < 3 and z > 0)
def ld_camp(S, m, s):
    S.box(0.5, 4.0, 0.5, -2.4, 0, 17, 'Wood_Warm'); S.box(0.5, 4.0, 0.5, 2.4, 0, 17, 'Wood_Warm'); S.box(5.6, 0.7, 0.6, 0, 3.6, 17, 'Wood_Warm')   # 입구 아치
    S.box(3.4, 0.5, 0.12, 0, 3.1, 17.3, 'Sign_Green')
    for x in list(range(-13, -3, 2)) + list(range(4, 14, 2)): S.box(1.9, 0.12, 0.12, x, 0.9, 17.4, 'Wood'); S.box(0.15, 1.1, 0.15, x - 0.95, 0, 17.4, 'Wood')
    for a in range(5): ang = a / 5 * 2 * math.pi + 0.3; S.box(1.6, 0.45, 0.5, math.cos(ang) * 3.4, 0, 7 + math.sin(ang) * 3.4, 'Wood_Warm', -ang + math.pi / 2)
    for (x, z) in [(-11, 3), (-11, 15.5)]:                                                                                      # 피크닉 쉼터
        S.box(4, 0.15, 3, x, 0, z, 'Wood'); [S.box(0.2, 2.6, 0.2, x + u, 0, z + w, 'Wood_Warm') for u in (-1.8, 1.8) for w in (-1.3, 1.3)]
        S.box(4.6, 0.3, 3.6, x, 2.6, z, 'LM_Tile'); S.box(2.4, 0.8, 1.0, x, 0, z, 'Wood_Warm')
    S.box(4.5, 2.6, 3, 10, 0, 15.5, 'Concrete'); S.box(4.7, 0.25, 3.2, 10, 2.6, 15.5, 'LM_Tile')                                    # 화장실·샤워동
    for u in (-1, 1): S.box(1.0, 1.0, 0.1, 10 + u * 1.2, 1.0, 17.05, 'LM_White'); S.box(0.9, 1.9, 0.1, 10 + u * 1.2, 0, 17.05 - 0.02, 'TrimBlack') if False else None
    S.box(0.9, 1.8, 0.08, 9.0, 0, 17.02, 'TrimBlack'); S.box(0.9, 1.8, 0.08, 11.0, 0, 17.02, 'TrimBlack')
    ring_trees(S, 27, 35, 30, h=3.4, skip=lambda x, z: abs(x) < 3.5 and z > 0)
def ld_ski(S, m, s):
    for nm in ('박공지붕',):
        for p in _LEI['ski']['parts']:
            if p['name'] != nm: continue
            V = [(v[0] + p['position'][0], v[1] + p['position'][1] + 0.18, v[2] + p['position'][2]) for v in p['vertices']]
            F = [tuple(f) for f in p['faces']]; m._add([S.P(*v) for v in V], F + [tuple(reversed(f)) for f in F], 'Snow2')                                                  # 지붕 위 눈
    for (x, z) in [(-12, 12), (5, 14)]: S.box(1.4, 3.6, 1.4, x, 5.0, z, 'Granite'); S.box(1.6, 0.3, 1.6, x, 8.6, z, 'Snow2')          # 석재 굴뚝
    S.box(6, 3.2, 4.5, 11, 0.5, 15, 'Wood_Warm'); S.box(6.6, 1.0, 5.1, 11, 3.7, 15, 'LM_Tile'); S.box(6.4, 0.3, 5.0, 11, 4.7, 15, 'Snow2')   # 렌탈하우스
    S.box(3.2, 0.7, 0.12, 11, 2.6, 17.3, 'Red_Accent')
    for i in range(6): S.box(0.12, 0.004, 2.4, -10 + i * 2.5, 0.12, 20, 'LM_White')                                                # 주차선
    S.box(16, 0.05, 3.5, -3.5, 0.06, 20.2, 'Asphalt')
    import random as _r; rr = _r.Random(9)
    for i in range(26):
        x, z = rr.uniform(-15, 15), rr.uniform(-21, 5)
        if -9 < x < 7 and z > -21:
            if rr.random() < 0.7: continue
        hy = 4.5 * (1 - (z + 22) / 44) + 0.5 if z < 8 else 0
        S.cone(1.2, 3.6, x, hy, z, 'LeafDark', seg=7); S.cone(0.8, 1.6, x, hy + 2.2, z, 'Snow2', seg=7)
    for k in range(6):                                                                                                         # 체어리프트 의자
        z = -18 + k * 4; y = 12.6 - 0.25 * (z + 20) * 0.5 - 1.5
        S.box(1.4, 0.15, 0.8, 5, y, z, 'LM_Tile'); S.beam((5, y, z), (5, y + 1.5, z), 0.08, 'LM_Steel')
def ld_para(S, m, s):
    for k in range(9):                                                                                                         # 데크 위 패러글라이더
        a = math.pi * (0.15 + 0.7 * k / 8); S.box(1.0, 0.1, 1.3, math.cos(a) * 3.5, 3.6 + math.sin(a) * 0.7, 2 + 0.2, ['Red_Accent', 'Barrier_Y', 'LM_White'][k % 3], -a + math.pi / 2)
    for x in (-5.5, 5.5): S.box(2.6, 1.6, 0.4, x, 3.0, -2.6, 'Granite')                                                            # 석축
    S.cyl(2.2, 0.3, 9, 4.0, -15, 'Wood_Warm', seg=8); [S.box(0.12, 1.0, 0.12, 9 + math.cos(a) * 2.1, 4.3, -15 + math.sin(a) * 2.1, 'Wood') for a in [i / 8 * 2 * math.pi for i in range(8)]]   # 전망 데크
    for (x, z) in [(-9, 0), (9, 4)]: S.box(1.6, 0.4, 0.5, x, 3.0, z, 'Wood_Warm')
    S.box(2.2, 2.0, 0.1, 6.1, 4.8, -8, 'Concrete')
    ring_trees(S, 29, 37, 28, y=1.0, h=3.2, skip=lambda x, z: abs(x) < 7 and -3 < z < 8)
def ld_market(S, m, s):
    for (x, z) in [(-11.5, -15), (11.5, -15), (-11.5, 15), (11.5, 15), (-11.5, 0), (11.5, 0)]: S.cyl(0.12, 6.5, x, 0, z, 'TrimBlack', seg=6)
    for (a, b) in [((-11.5, 6.4, -15), (11.5, 6.4, -15)), ((-11.5, 6.4, 15), (11.5, 6.4, 15)), ((-11.5, 6.4, -15), (-11.5, 6.4, 0)), ((-11.5, 6.4, 0), (-11.5, 6.4, 15)),
                   ((11.5, 6.4, -15), (11.5, 6.4, 0)), ((11.5, 6.4, 0), (11.5, 6.4, 15)), ((-11.5, 6.4, 0), (11.5, 6.4, 0))]: string_lights(S, a, b, 10, 0.6)
    for p in _LEI['container_market']['parts']:                                                                                 # 판매창구 줄무늬 차양
        if p['name'] != '판매 창구': continue
        x, y, z = p['position']; sx, sy, sz = p['size']; along_x = sx > sz
        for q in range(6):
            if along_x: S.box(sx / 6, 0.12, 1.2, x - sx / 2 + sx / 12 + q * sx / 6, y + sy / 2 + 0.2, z + (0.6 if z > 0 else -0.6), 'Red_Accent' if q % 2 else 'LM_White')
            else: S.box(1.2, 0.12, sz / 6, x + (0.6 if x > 0 else -0.6), y + sy / 2 + 0.2, z - sz / 2 + sz / 12 + q * sz / 6, 'Red_Accent' if q % 2 else 'LM_White')
    for (x, z) in [(-12, -6), (-12, 6), (12, -6), (12, 6), (-4, 15), (4, 15)]: S.box(1.6, 0.7, 0.8, x, 0, z, 'Wood_Warm'); S.sphere(0.6, x, 0.9, z, 'Hedge')
    for x in (-3.2, 3.2): S.box(0.8, 1.6, 0.8, x, 0.9, -12.5, 'TrimBlack')
def ld_marina(S, m, s):
    for (x, z) in [(-13, 4), (-13, 10), (-13, 16), (13, 4), (13, 10), (13, 16), (-8, 12.5), (8, 12.5)]: palm(S, x, z, 4.2)
    S.cyl(2.2, 0.15, 0, 0, 19, 'Paving', seg=16); S.cyl(1.5, 0.4, 0, 0, 19, 'Hedge', seg=14); S.cyl(0.9, 0.2, 0, 0.4, 19, 'LM_White', seg=12)
    S.box(0.15, 0.9, 0.15, 0, 0.6, 19, 'LM_Tile'); S.box(0.8, 0.12, 0.12, 0, 1.3, 19, 'LM_Tile'); S.box(0.9, 0.15, 0.15, 0, 0.6, 19, 'LM_Tile')   # 닻 표식
    rr = random.Random(4)
    for i in range(6): car_body(m, 0.4, rr.choice(['sedan', 'suv', 'hatch']), rr.choice(CAR_MATS), S.f * (-9 + i * 3.6) * s, S.f * 15 * s, math.pi / 2, 0.065)
    for (x, z) in [(-6, -7.4), (-6, -14), (6, -7.4), (6, -14)]:                                                                 # 요트 세부(플라이브리지·난간)
        yy = -0.17 / s
        S.box(2.0, 0.35, 0.9, x - 0.3, 1.35 + yy, z, 'LM_White'); S.box(1.6, 0.25, 0.92, x - 0.3, 1.45 + yy, z, 'GlassTint')
        S.box(4.0, 0.06, 0.05, x, 1.1 + yy, z - 0.85, 'Steel'); S.box(4.0, 0.06, 0.05, x, 1.1 + yy, z + 0.85, 'Steel')
        S.box(4.4, 0.12, 1.85, x, 0.38 + yy, z, 'KTXBlue')
LEDETAIL = {'equestrian': ld_horse, 'amusement': ld_theme, 'waterpark': ld_water, 'golf': ld_golf, 'camp': ld_camp, 'ski': ld_ski,
            'paragliding': ld_para, 'container_market': ld_market, 'marina': ld_marina}
