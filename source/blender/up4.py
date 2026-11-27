# ============ 차량·열차 2차 디테일 (자동차 캐릭터시트 반영, 브랜드 로고·이름 없음) ============
# 차량 좌표: +x = 앞, z = 폭, y=0 지면.  car3 를 덮어써서 기존 차종 등록(v_sedan 등)이 새 모양을 쓰게 해요.
_lib.PALETTE.update({'WellBlack': (0x101114, 0.9, 0), 'DRL': (0xeaf6ff, 0.2, 0.1), 'Interior': (0x3a3430, 0.8, 0), 'InteriorTan': (0xd8c3a0, 0.8, 0),
                     'MetroSilver': (0xdfe4ea, 0.3, 0.6), 'MetroBlue': (0x1f6fd1, 0.4, 0.2), 'TramWhite': (0xf3f5f7, 0.35, 0.1), 'TramGreen': (0x2fa56a, 0.4, 0.1)})

def _rim(m, x, z, r, w, sd, rim, cal, n=5):
    """타이어 + 림 + 스포크 + 캘리퍼 + 휠하우스 그림자"""
    m.hcyl(r * 1.16, 0.004, x, r, z + sd * (w / 2 + 0.0005), 'WellBlack', seg=14, axis='z')            # 휠하우스(어두운 원)
    m.hcyl(r, w, x, r, z, 'Tire', seg=16, axis='z')
    m.hcyl(r * 0.7, w + 0.004, x, r, z, rim, seg=14, axis='z')
    m.hcyl(r * 0.5, w + 0.006, x, r, z, 'TrimBlack', seg=12, axis='z')
    fz = z + sd * (w / 2 + 0.004)
    for k in range(n):
        a = k / n * 2 * math.pi + 0.3
        m.beam((x + math.cos(a) * r * 0.12, r + math.sin(a) * r * 0.12, fz), (x + math.cos(a) * r * 0.66, r + math.sin(a) * r * 0.66, fz), r * 0.16, rim)
    m.hcyl(r * 0.13, w + 0.01, x, r, z, 'Chrome', seg=8, axis='z')
    if cal: m.box(r * 0.32, r * 0.5, 0.006, x - r * 0.42, r * 1.05, z + sd * (w / 2 - 0.002), cal)

def car3(m, kind='sedan', paint='Paint', L=0.66):
    s = L / 0.66
    sport = kind in ('sport', 'sport2'); coupe = kind == 'coupe'; lux = kind == 'luxury'; suv = kind == 'suv'
    P = {   # 하부 차체 옆모습(u,v), 캐빈(유리) 옆모습, 폭, 바퀴 반지름, 바퀴 x, 림, 캘리퍼, 스포크 수
        'sedan':  ([(-.33, .045), (.315, .045), (.33, .075), (.33, .108), (.29, .125), (.2, .142), (-.24, .152), (-.31, .145), (-.335, .118)],
                   [(-.24, .15), (.15, .142), (.06, .235), (-.07, .245), (-.17, .235)], .30, .062, .205, 'Rim', None, 5),
        'sedan2': ([(-.33, .045), (.32, .045), (.335, .075), (.325, .11), (.21, .138), (-.25, .15), (-.335, .125)],
                   [(-.27, .147), (.15, .138), (.06, .232), (-.06, .24), (-.2, .222)], .30, .062, .21, 'Rim', None, 10),
        'luxury': ([(-.36, .05), (.345, .05), (.36, .085), (.36, .135), (.32, .152), (.22, .16), (-.27, .17), (-.35, .16), (-.365, .13)],
                   [(-.27, .168), (.15, .16), (.07, .268), (-.08, .275), (-.2, .262)], .31, .067, .225, 'Chrome', None, 10),
        'sport':  ([(-.33, .038), (.315, .03), (.345, .055), (.3, .075), (.14, .105), (-.2, .13), (-.32, .125), (-.335, .1)],
                   [(-.17, .128), (.13, .1), (-.02, .19), (-.1, .19)], .33, .062, .21, 'TrimBlack', 'Caliper', 5),
        'sport2': ([(-.33, .04), (.32, .035), (.345, .06), (.3, .08), (.15, .108), (-.22, .13), (-.32, .13), (-.335, .105)],
                   [(-.19, .128), (.13, .103), (-.01, .195), (-.11, .195)], .33, .062, .21, 'Rim', 'CaliperRed', 5),
        'coupe':  ([(-.33, .045), (.315, .045), (.33, .085), (.29, .11), (.19, .135), (-.2, .15), (-.31, .135), (-.335, .1)],
                   [(-.29, .14), (.13, .13), (.03, .228), (-.08, .235)], .31, .062, .2, 'TrimBlack', 'Caliper', 10),
        'suv':    ([(-.35, .07), (.335, .07), (.35, .11), (.35, .16), (.3, .178), (.2, .19), (-.31, .2), (-.35, .19)],
                   [(-.32, .196), (.17, .188), (.09, .3), (-.3, .305)], .32, .075, .225, 'Rim', None, 6),
    }[kind]
    body, cab, W, r, wx, rim, cal, nsp = P
    body = [(u * s, v * s) for u, v in body]; cab = [(u * s, v * s) for u, v in cab]; W *= s; r *= s; wx *= s
    taper = 0.86 if sport or coupe else 0.92
    glass = 'GlassTint' if sport or coupe or lux else 'Glass'
    # 차체: 아래(수직 옆면) + 어깨선 위(안쪽으로 기울어진 면)
    lowtop = max(v for _, v in body) * 0.72
    low = [(u, min(v, lowtop)) for u, v in body]
    m.prism(low, W, W, 0, 0, 0, paint)
    m.prism(body, W * 0.995, W * taper, 0, 0, 0, paint)
    # 캐빈 유리 + 지붕 + 필러
    cw = 0.62 if sport or coupe else 0.74
    m.prism(cab, W * taper * 0.97, W * cw, 0, 0, 0, glass)
    top = max(v for _, v in cab); tops = [u for u, v in cab if v >= top - 0.012 * s]; u0, u1 = min(tops), max(tops)
    m.box(u1 - u0 + 0.004, 0.008 * s, W * cw * 0.98, (u0 + u1) / 2, top - 0.003, 0, paint)
    for sd in (-1, 1):
        zb, zt = sd * W * taper * 0.485, sd * W * cw * 0.49
        a0 = cab[1]; a1 = [p for p in cab if p[1] >= top - 0.012 * s][0] if False else (u1, top)
        m.beam((a0[0] - 0.004, a0[1] + 0.004, zb * 0.99), (u1, top - 0.004, zt * 0.99), 0.008 * s, 'TrimBlack')   # A 필러
        c0 = cab[0]
        if not sport:
            bx = (u0 + u1) / 2 - (0.02 * s if suv else 0)
            m.beam((bx, cab[0][1], zb), (bx, top, zt), 0.014 * s, 'TrimBlack')                          # B 필러
            if suv or lux: m.beam(((c0[0] + u0) / 2 + 0.03 * s, c0[1], zb), ((c0[0] + u0) / 2 + 0.03 * s, top - 0.01 * s, zt), 0.01 * s, 'TrimBlack')
        if lux or kind == 'sedan':                                                                   # 창틀 크롬
            m.beam((cab[0][0] + 0.01 * s, cab[0][1] + 0.002, zb * 1.003), (cab[1][0] - 0.01 * s, cab[1][1] + 0.002, zb * 1.003), 0.005 * s, 'Chrome')
        # 사이드미러
        mx = cab[1][0] - 0.02 * s
        m.box(0.03 * s, 0.022 * s, 0.035 * s, mx, cab[1][1] + 0.012 * s, sd * (W / 2 + 0.014 * s), paint if not sport else 'TrimBlack')
        m.box(0.012 * s, 0.008 * s, 0.03 * s, mx, cab[1][1] + 0.004 * s, sd * (W / 2 + 0.004 * s), 'TrimBlack')
        # 도어 라인·손잡이·캐릭터 라인
        y_belt = cab[0][1] - 0.008 * s
        m.box(L * 0.8, 0.004, 0.003, -0.02 * s, (body[1][1] + lowtop) * 0.5 + 0.01 * s, sd * W / 2 * 1.002, 'TrimBlack' if not lux else 'Chrome')
        for dx in ((0.05, -0.12) if not (sport or coupe) else (0.0,)):
            m.box(0.003, y_belt - lowtop * 0.4, 0.003, dx * s, lowtop * 0.4, sd * W / 2 * 1.003, 'TrimBlack')
            m.box(0.022 * s, 0.006 * s, 0.004, dx * s - 0.03 * s, y_belt - 0.022 * s, sd * W / 2 * 1.004, 'Chrome' if lux else 'TrimBlack')
        m.box(L * 0.72, 0.012 * s, 0.004, -0.01 * s, 0.04 * s, sd * W / 2 * 1.003, 'TrimBlack')         # 사이드 스커트
        for x in (-wx, wx): _rim(m, x, sd * (W / 2 - 0.022 * s), r, 0.05 * s, sd, rim, cal, nsp)
    fx = max(u for u, v in body); rx = min(u for u, v in body)
    yfront = [v for u, v in body if u >= fx - 0.02 * s]; hl_y = (max(yfront) + min(yfront)) / 2 + 0.008 * s
    # ---- 앞모습
    if lux:   # 높고 곧은 크롬 그릴
        m.box(0.012, 0.075 * s, 0.13 * s, fx + 0.002, 0.07 * s, 0, 'Chrome')
        for q in range(7): m.box(0.014, 0.068 * s, 0.006, fx + 0.004, 0.073 * s, -0.06 * s + q * 0.02 * s, 'TrimBlack')
        for sd in (-1, 1): m.box(0.012, 0.024 * s, 0.075 * s, fx - 0.004, 0.118 * s, sd * 0.11 * s, 'Lamp'); m.box(0.01, 0.006, 0.07 * s, fx - 0.002, 0.104 * s, sd * 0.11 * s, 'DRL')
    elif kind == 'sedan':  # 가로 날개형 그릴 + 큰 헤드램프
        m.box(0.012, 0.052 * s, 0.17 * s, fx + 0.001, 0.068 * s, 0, 'TrimBlack')
        for q in range(2): m.box(0.014, 0.004, 0.17 * s, fx + 0.003, 0.08 * s + q * 0.02 * s, 0, 'Chrome')
        for sd in (-1, 1): m.box(0.02, 0.026 * s, 0.07 * s, fx - 0.012, hl_y, sd * 0.11 * s, 'Lamp', sd * 0.15); m.box(0.012, 0.004, 0.06 * s, fx - 0.004, hl_y - 0.012 * s, sd * 0.11 * s, 'DRL')
    elif kind == 'sedan2':  # 큰 육각 그릴 + 가로 일자 주간등
        m.prism([(-0.004, 0.035 * s), (0.004, 0.035 * s), (0.004, 0.1 * s), (-0.004, 0.1 * s)], 0.2 * s, 0.17 * s, fx, 0, 0, 'TrimBlack')
        for q in range(4): m.box(0.012, 0.003, 0.18 * s, fx + 0.006, 0.048 * s + q * 0.014 * s, 0, 'MetalDark')
        m.box(0.008, 0.006, W * 0.84, fx - 0.012, hl_y + 0.004 * s, 0, 'DRL')
        for sd in (-1, 1): m.box(0.018, 0.016 * s, 0.06 * s, fx - 0.014, hl_y - 0.008 * s, sd * 0.115 * s, 'Lamp')
    elif suv:
        m.box(0.014, 0.06 * s, 0.18 * s, fx + 0.001, 0.09 * s, 0, 'TrimBlack')
        for q in range(4): m.box(0.016, 0.003, 0.18 * s, fx + 0.003, 0.1 * s + q * 0.012 * s, 0, 'Chrome')
        for sd in (-1, 1): m.box(0.02, 0.022 * s, 0.075 * s, fx - 0.01, hl_y + 0.012 * s, sd * 0.11 * s, 'Lamp')
        m.box(0.014, 0.02 * s, W * 0.7, fx + 0.002, 0.075 * s, 0, 'Concrete')                    # 스키드플레이트
    elif coupe:  # 둥근 헤드램프 + 아래 공기흡입구 3개
        for sd in (-1, 1):
            m.hcyl(0.026 * s, 0.03, fx - 0.035 * s, hl_y + 0.012 * s, sd * 0.105 * s, 'Chrome', seg=12, axis='x')
            m.hcyl(0.02 * s, 0.034, fx - 0.034 * s, hl_y + 0.012 * s, sd * 0.105 * s, 'Lamp', seg=12, axis='x')
        for q in (-1, 0, 1): m.box(0.012, 0.022 * s, 0.07 * s if q == 0 else 0.05 * s, fx + 0.001, 0.05 * s, q * 0.1 * s, 'TrimBlack')
    else:      # 슈퍼카: Y자 헤드램프 · 큰 흡입구 · 스플리터
        for sd in (-1, 1):
            m.beam((fx - 0.05 * s, hl_y + 0.004 * s, sd * 0.1 * s), (fx - 0.012, hl_y - 0.004 * s, sd * 0.13 * s), 0.012 * s, 'Lamp')
            m.beam((fx - 0.05 * s, hl_y + 0.004 * s, sd * 0.1 * s), (fx - 0.03 * s, hl_y - 0.014 * s, sd * 0.085 * s), 0.008 * s, 'DRL')
            m.box(0.012, 0.03 * s, 0.07 * s, fx - 0.002, 0.045 * s, sd * 0.1 * s, 'TrimBlack')
        m.box(0.012, 0.018 * s, 0.09 * s, fx + 0.002, 0.04 * s, 0, 'TrimBlack')
        m.box(0.03 * s, 0.006, W * 0.92, fx - 0.01 * s, 0.022 * s, 0, 'TrimBlack')               # 프론트 스플리터
    # ---- 뒷모습
    ryb = [v for u, v in body if u <= rx + 0.03 * s]; tl_y = max(ryb) - 0.018 * s
    if kind in ('sedan2', 'coupe'):
        m.box(0.008, 0.012 * s, W * 0.88, rx - 0.002, tl_y, 0, 'LightRed')                          # 일자형 테일램프
    if kind == 'sport2':   # 원형 쌍 테일램프
        for sd in (-1, 1):
            for q in (0.075, 0.12):
                m.hcyl(0.016 * s, 0.012, rx - 0.004, tl_y - 0.004 * s, sd * q * s, 'TrimBlack', seg=12, axis='x'); m.hcyl(0.011 * s, 0.014, rx - 0.004, tl_y - 0.004 * s, sd * q * s, 'LightRed', seg=12, axis='x')
    elif kind == 'sport':  # Y자 테일램프 + 엔진룸 루버
        for sd in (-1, 1): m.beam((rx - 0.002, tl_y, sd * 0.07 * s), (rx - 0.002, tl_y - 0.012 * s, sd * 0.14 * s), 0.01 * s, 'LightRed')
        for q in range(4): m.box(0.012, 0.004, W * 0.4, rx + 0.04 * s + q * 0.022 * s, max(ryb) + 0.002, 0, 'TrimBlack')
    else:
        for sd in (-1, 1): m.box(0.012, 0.022 * s, 0.075 * s, rx - 0.002, tl_y, sd * 0.11 * s, 'LightRed', sd * -0.1)
    m.box(0.016, 0.035 * s, W * 0.86, rx - 0.004, 0.045 * s, 0, 'TrimBlack')                        # 리어 범퍼/디퓨저
    if sport or coupe:
        for q in range(5): m.box(0.03 * s, 0.022 * s, 0.004, rx + 0.004, 0.035 * s, -0.08 * s + q * 0.04 * s, 'TrimBlack')
    ex = 2 if kind in ('sport2', 'luxury') else (1 if kind != 'sedan2' else 0)
    for sd in (-1, 1):
        for q in range(ex): m.hcyl(0.012 * s, 0.03, rx - 0.008, 0.048 * s, sd * (0.075 + q * 0.03) * s, 'Chrome', seg=10, axis='x')
    if kind == 'sport':
        m.prism([(-0.02, 0), (0.02, 0), (0.015, 0.012), (-0.015, 0.012)], 0.05 * s, 0.03 * s, rx - 0.004, 0.035 * s, 0, 'Chrome')   # 육각 배기
    if kind == 'sport2':
        m.box(0.05 * s, 0.006, W * 0.9, rx + 0.03 * s, max(ryb) + 0.018 * s, 0, paint)                           # 리어 스포일러
        for sd in (-1, 1): m.box(0.008, 0.02 * s, 0.006, rx + 0.03 * s, max(ryb), sd * 0.1 * s, 'TrimBlack')
    if sport:
        for sd in (-1, 1): m.prism([(-0.05 * s, 0.05 * s), (0.04 * s, 0.05 * s), (0.02 * s, 0.1 * s)], 0.006, 0.006, -0.08 * s, 0, sd * W / 2 * 0.995, 'TrimBlack')   # 사이드 흡입구
    if suv:
        for sd in (-1, 1): m.box(0.38 * s, 0.01, 0.012, -0.06 * s, top + 0.008, sd * W * 0.3, 'TrimBlack')
        m.box(L * 0.96, 0.025 * s, W * 1.03, 0, 0.065 * s, 0, 'TrimBlack')
    if lux or kind == 'sedan':
        m.box(0.02, 0.004, 0.02, fx - 0.03 * s, max(yfront) + 0.004, 0, 'Chrome')                        # 보닛 장식(무늬 없는 작은 크롬)
    # 실내(유리 너머로 보이는 시트)
    for q in (0.0, -0.11):
        m.box(0.05 * s, 0.05 * s, W * 0.6, q * s, lowtop, 0, 'InteriorTan' if lux else 'Interior')

# ---------------------------------------------------------------- 열차
def bogie(m, x, W, r=0.055):
    m.box(0.3, 0.04, W * 0.9, x, 0.05, 0, 'TrimBlack')
    for sd in (-1, 1):
        m.box(0.3, 0.035, 0.02, x, 0.045, sd * W * 0.43, 'MetalDark')
        for dx in (-0.09, 0.09): m.hcyl(r, 0.02, x + dx, r, sd * W * 0.4, 'MetalDark', seg=10, axis='z'); m.hcyl(r * 0.5, 0.024, x + dx, r, sd * W * 0.4, 'Steel', seg=8, axis='z')
def window_band(m, x0, x1, y, h, W, n, frame, glass='GlassTint'):
    for sd in (-1, 1):
        m.box(x1 - x0, h, 0.004, (x0 + x1) / 2, y, sd * (W / 2 + 0.001), glass)
        for q in range(n + 1): m.box(0.012, h, 0.006, x0 + (x1 - x0) * q / n, y, sd * (W / 2 + 0.002), frame)

@hero('v_train')
def v_train4(m):  # 고속열차 선두차 (+x): 긴 유선형 코
    L, W = 1.7, 0.42
    nose = [(-L / 2, .1), (L / 2 - .55, .1), (L / 2 - .2, .11), (L / 2 - .03, .15), (L / 2, .19), (L / 2 - .08, .25), (L / 2 - .3, .36), (L / 2 - .55, .44), (-L / 2, .46)]
    m.prism(nose, W, W * 0.86, 0, 0, 0, 'CarPearl')
    m.prism([(L / 2 - .5, .37), (L / 2 - .27, .33), (L / 2 - .2, .29), (L / 2 - .33, .385), (L / 2 - .5, .43)], W * 0.8, W * 0.55, 0, 0, 0, 'GlassTint')   # 운전석 창
    for sd in (-1, 1):
        m.beam((-L / 2, .17, sd * (W / 2 + .002)), (L / 2 - .45, .17, sd * (W / 2 + .001)), 0.05, 'KTXBlue')
        m.beam((L / 2 - .45, .17, sd * (W / 2 + .001)), (L / 2 - .05, .16, sd * (W * 0.3)), 0.045, 'KTXBlue')
        m.beam((-L / 2, .215, sd * (W / 2 + .003)), (L / 2 - .5, .215, sd * (W / 2 + .002)), 0.01, 'Red_Accent')
        m.box(0.06, 0.2, 0.004, -0.62, 0.17, sd * (W / 2 + .002), 'MetalDark'); m.box(0.056, 0.012, 0.006, -0.62, 0.3, sd * (W / 2 + .003), 'Barrier_Y')
        m.box(0.024, 0.016, 0.05, L / 2 - 0.04, 0.165, sd * 0.11, 'Lamp')
    window_band(m, -0.8, 0.25, 0.3, 0.075, W * 0.98, 8, 'CarPearl')
    bogie(m, -0.6, W); bogie(m, 0.45, W)
    m.box(L * 0.95, 0.04, W * 0.8, -0.02, 0.07, 0, 'TrimBlack')
    m.box(0.26, 0.03, 0.12, -0.45, 0.46, 0, 'MetalDark')                                             # 팬터그래프
    m.beam((-0.5, 0.49, 0), (-0.38, 0.6, 0), 0.012, 'Steel'); m.beam((-0.38, 0.6, 0), (-0.3, 0.52, 0), 0.012, 'Steel'); m.box(0.02, 0.008, 0.16, -0.38, 0.6, 0, 'Steel')
    m.box(0.04, 0.3, W * 0.8, -L / 2 - 0.01, 0.13, 0, 'TrimBlack')                                   # 연결막
@hero('v_car')
def v_car4(m):  # 고속열차 객차
    L, W = 1.7, 0.42
    m.box(L, 0.34, W, 0, 0.1, 0, 'CarPearl')
    m.prism([(-L / 2, .44), (L / 2, .44), (L / 2 - .02, .47), (-L / 2 + .02, .47)], W, W * 0.72, 0, 0, 0, 'CarPearl')
    window_band(m, -0.72, 0.72, 0.3, 0.075, W, 10, 'CarPearl')
    for sd in (-1, 1):
        m.box(L, 0.04, 0.004, 0, 0.17, sd * (W / 2 + .002), 'KTXBlue'); m.box(L, 0.008, 0.005, 0, 0.215, sd * (W / 2 + .003), 'Red_Accent')
        for x in (-0.78, 0.78): m.box(0.06, 0.22, 0.006, x, 0.12, sd * (W / 2 + .002), 'MetalDark')
    bogie(m, -0.6, W); bogie(m, 0.6, W)
    m.box(L * 0.95, 0.04, W * 0.8, 0, 0.07, 0, 'TrimBlack')
    for x in (-L / 2 - 0.01, L / 2 + 0.01): m.box(0.04, 0.3, W * 0.8, x, 0.13, 0, 'TrimBlack')
@hero('veh_tram')
def veh_tram4(m):  # 저상 트램 (+x 앞, 3모듈)
    L, W = 1.5, 0.34
    for i, (x0, x1) in enumerate([(-0.75, -0.27), (-0.25, 0.25), (0.27, 0.75)]):
        cx, lw = (x0 + x1) / 2, x1 - x0
        m.box(lw, 0.3, W, cx, 0.05, 0, 'TramWhite'); m.box(lw * 0.98, 0.03, W * 0.9, cx, 0.35, 0, 'TramWhite')
        window_band(m, x0 + 0.02, x1 - 0.02, 0.16, 0.13, W, 3, 'TramWhite')
        for sd in (-1, 1): m.box(lw, 0.03, 0.004, cx, 0.08, sd * (W / 2 + .002), 'TramGreen'); m.box(0.07, 0.24, 0.006, cx + lw * 0.2, 0.06, sd * (W / 2 + .003), 'GlassBlue')
        if i < 2: m.box(0.02, 0.26, W * 0.85, x1 + 0.01, 0.07, 0, 'TrimBlack')
    m.prism([(0.75, .05), (0.8, .08), (0.8, .3), (0.75, .35)], W, W * 0.9, 0, 0, 0, 'TramWhite'); m.box(0.01, 0.14, W * 0.8, 0.8, 0.17, 0, 'GlassTint')
    m.box(0.012, 0.02, W * 0.7, 0.805, 0.32, 0, 'Sign_Yellow')
    for sd in (-1, 1): m.box(0.012, 0.016, 0.04, 0.8, 0.09, sd * 0.12, 'Lamp')
    m.box(0.25, 0.03, 0.1, 0.0, 0.38, 0, 'MetalDark'); m.beam((-0.05, 0.41, 0), (0.05, 0.52, 0), 0.01, 'Steel'); m.beam((0.05, 0.52, 0), (0.12, 0.45, 0), 0.01, 'Steel')
    for x in (-0.5, 0.5): m.box(0.18, 0.04, W * 0.85, x, 0.03, 0, 'TrimBlack')
