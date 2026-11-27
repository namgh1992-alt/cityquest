# ============ JSON 차량 3종(클래식 머슬 세단 · 대형 SUV · 2도어 스포츠 쿠페) ============
# 받은 JSON(vehicle-mesh-spec)은 차체가 통으로 부푼 로프트라서 그대로 쓰면 유리·바퀴가 묻혀요.
# 그래서 JSON 에서 치수·휠베이스·바퀴 크기·앞/뒷유리 위치(벨트·지붕선)·단면별 폭을 읽어
# 우리 Blender 파이프라인(곡면 로프트 + 불리언 휠아치 + 유리 온실 + 디테일)으로 다시 빚어요. 로고·이름은 넣지 않아요.
import json as _j3

def j3_spec(path):
    d = _j3.load(open(path)); D = d['dimensions']; P = {}
    for p in d['geometry']['parts']:
        xs = [-v[0] for v in p['vertices']]; ys = [v[1] for v in p['vertices']]; zs = [v[2] for v in p['vertices']]
        P.setdefault(p['name'], []).append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    body = [(-v[0], v[1], v[2]) for v in d['geometry']['parts'][0]['vertices']]
    ws = P['front_windscreen_glass'][0]; rg = P['rear_glass'][0]; roof = P['roof_glass_or_panel'][0]
    tire = [t for t in P['tire'] if t[0] > 0][0]
    return dict(L=D['length'], W=D['width'], H=D['height'], wb=D['wheelbase'], belt=min(ws[4], rg[4]), roofH=max(ws[5], rg[5], roof[5]),
                xws=ws[1], roof_f=ws[0], roof_r=rg[1], xrw=rg[0], R=min(0.37, (tire[5] - tire[4]) / 2 * 0.82), body=body)

def j3_prof(S, hood, deck, rear_drop=0.04, kf=0.92, kr=0.95):
    """JSON 차체의 단면별 폭을 그대로 쓰고, 지붕선은 유리 위치로 잡아요"""
    L = S['L']; xf, xr = L / 2, -L / 2; xs = [xr + L * i / 56 for i in range(57)]
    st = {}
    for (x, y, z) in S['body']: k = round(x, 2); st[k] = max(st.get(k, 0), abs(y))
    ks = sorted(st)
    def hwj(x):
        for i in range(len(ks) - 1):
            if ks[i] <= x <= ks[i + 1]: t = (x - ks[i]) / (ks[i + 1] - ks[i]); return st[ks[i]] + (st[ks[i + 1]] - st[ks[i]]) * t
        return st[ks[0]] if x < ks[0] else st[ks[-1]]
    belt, H = S['belt'], S['roofH']; xws, xrw, rf, rr = S['xws'], S['xrw'], S['roof_f'], S['roof_r']
    top = []
    for x in xs:
        if x >= xws: t = hood + (belt - hood) * _ss(xf, xws, x) - 0.1 * _ss(xf - 0.22, xf, x)
        elif x >= rf: t = belt + (H - belt) * _ss(xws, rf, x)
        elif x >= rr: t = H - 0.015 * _ss(rf, rr, x)
        elif x >= xrw: t = (H - 0.015) + (deck - H + 0.015) * _ss(rr, xrw, x)
        else: t = deck - rear_drop * _ss(xrw, xr, x)
        top.append(t)
    hw = [min(S['W'] / 2, hwj(x)) for x in xs]
    P = Prof(xs, _gauss(top, 1.0), _gauss(hw, 1.5), belt, 0.0, xws, xrw, [S['wb'] / 2, -S['wb'] / 2], S['R'])
    return tighten(P, kf, kr)

def detail_charger(C):     # 클래식 머슬카: 앞 전체를 덮는 검은 그릴(둥근 램프 4개) · 크롬 범퍼 · 가로로 긴 후미등 · 듀얼 머플러
    M = C.M
    C.face([(0.5, -0.97), (0.5, 0.97), (0.97, 0.97), (0.97, -0.97)], 'Chrome', out=0.006, t=0.01, bulge=0.004)
    C.face([(0.53, -0.93), (0.53, 0.93), (0.94, 0.93), (0.94, -0.93)], 'CarbonBlk', out=0.012, t=0.01)
    for k in range(6):
        u = 0.57 + k * 0.065; C.face([(u, -0.9), (u, 0.9), (u + 0.016, 0.9), (u + 0.016, -0.9)], 'GunMetal', out=0.018, t=0.006)
    C.face([(0.53, -0.012), (0.53, 0.012), (0.94, 0.012), (0.94, -0.012)], 'Chrome', out=0.02, t=0.006)
    for sd in (-1, 1):
        for zc in (0.42, 0.7):
            C.circ(0.74, sd * zc, 0.075, 'Chrome', 0.024); C.circ(0.74, sd * zc, 0.058, 'HeadLED', 0.03); C.circ(0.74, sd * zc, 0.02, 'DRL', 0.036)
    C.face([(0.24, -0.99), (0.24, 0.99), (0.36, 0.99), (0.36, -0.99)], 'Chrome', out=0.03, t=0.03, bulge=0.01)
    C.face([(0.12, -0.6), (0.12, 0.6), (0.22, 0.6), (0.22, -0.6)], 'CarbonBlk', out=0.01, t=0.01)
    for sd in (-1, 1): hood_line(M, C.body, C.pt, [(C.P.xws + 0.15, sd * 0.4), (C.xf - 0.2, sd * 0.36)], 0.016, C.paint, lift=0.004, n=6)
    hood_patch(M, C.body, C.pt, C.P.xws + 0.35, C.P.xws + 0.95, (-0.16, -0.16), (0.16, 0.16), 'CarbonBlk', lift=0.006, n=4, m=4)
    for k in range(4): hood_line(M, C.body, C.pt, [(C.P.xws + 0.4 + k * 0.15, -0.13), (C.P.xws + 0.4 + k * 0.15, 0.13)], 0.012, 'GunMetal', lift=0.012, n=2)
    C.face([(0.62, -0.95), (0.62, 0.95), (0.86, 0.95), (0.86, -0.95)], 'Chrome', out=0.006, t=0.01, front=False)
    C.face([(0.65, -0.92), (0.65, 0.92), (0.83, 0.92), (0.83, -0.92)], 'TailRed', out=0.012, t=0.01, front=False, bulge=0.006)
    for k in range(7):
        z = -0.84 + k * 0.28; C.face([(0.66, z - 0.006), (0.66, z + 0.006), (0.82, z + 0.006), (0.82, z - 0.006)], 'Chrome', out=0.018, t=0.004, front=False)
    C.face([(0.26, -0.99), (0.26, 0.99), (0.37, 0.99), (0.37, -0.99)], 'Chrome', out=0.03, t=0.03, front=False, bulge=0.01)
    rear_common(C, plate_u=0.5, diff='CarbonBlk', tips=[(-0.6, 'round'), (0.6, 'round')])

def detail_xc90(C):        # 대형 SUV: 세로 크롬 살 그릴 · 'T'자 LED 헤드램프 · 세로로 긴 후미등
    C.face([(0.46, -0.5), (0.46, 0.5), (0.86, 0.52), (0.86, -0.52)], 'Chrome', out=0.006, t=0.012, bulge=0.006)
    C.face([(0.49, -0.47), (0.49, 0.47), (0.83, 0.49), (0.83, -0.49)], 'CarbonBlk', out=0.012, t=0.01)
    for k in range(13):
        z = -0.44 + k * 0.0733; C.face([(0.5, z - 0.008), (0.5, z + 0.008), (0.82, z + 0.008), (0.82, z - 0.008)], 'Chrome', out=0.02, t=0.006)
    C.face([(0.64, -0.06), (0.64, 0.06), (0.7, 0.06), (0.7, -0.06)], 'ChromeDark', out=0.026, t=0.006)
    for sd in (-1, 1):
        head_std(C, sd, L=0.3, a_in=(40, 22), a_out=(56, 52), face_z=0.56, face_u=(0.7, 0.93), lens=2, drl='none')
        C.face([(0.8, sd * 0.62), (0.8, sd * 0.94), (0.825, sd * 0.94), (0.825, sd * 0.62)], 'DRL', out=0.04, t=0.004)
        C.face([(0.72, sd * 0.77), (0.72, sd * 0.79), (0.825, sd * 0.79), (0.825, sd * 0.77)], 'DRL', out=0.04, t=0.004)
        C.face([(0.14, sd * 0.6), (0.14, sd * 0.9), (0.36, sd * 0.9), (0.36, sd * 0.6)], 'CarbonBlk', out=0.008, t=0.01)
        C.face([(0.24, sd * 0.62), (0.24, sd * 0.88), (0.26, sd * 0.88), (0.26, sd * 0.62)], 'Chrome', out=0.016, t=0.006)
        C.face([(0.5, sd * 0.8), (0.5, sd * 0.97), (0.96, sd * 0.97), (0.96, sd * 0.8)], 'TailRed', out=0.01, t=0.01, front=False, bulge=0.006)
        C.face([(0.86, sd * 0.62), (0.86, sd * 0.97), (0.96, sd * 0.97), (0.96, sd * 0.62)], 'TailRed', out=0.012, t=0.01, front=False)
        C.face([(0.55, sd * 0.86), (0.55, sd * 0.88), (0.92, sd * 0.88), (0.92, sd * 0.86)], 'LightRed', out=0.02, t=0.004, front=False)
    C.face([(0.1, -0.7), (0.1, 0.7), (0.3, 0.7), (0.3, -0.7)], 'ChromeDark', out=0.01, t=0.012)
    rear_common(C, plate_u=0.56, diff='ChromeDark', tips=[(-0.55, 'sq'), (0.55, 'sq')])

def detail_911c(C):        # 2도어 스포츠 쿠페: 둥근 헤드램프(4점 LED) · 앞 흡입구 3개 · 뒤 가로 라이트바 · 엔진 루버
    M = C.M
    for sd in (-1, 1):
        xl = C.xf - 0.32; zl = sd * 0.68
        for r, mat, lf in ((0.13, 'Chrome', 0.008), (0.112, 'LampHouse', 0.014), (0.075, 'ChromeDark', 0.02), (0.045, 'HeadLED', 0.026)):
            hood_disc(M, C.body, C.pt, xl, zl, r, mat, lf, seg=18)
        for k in range(4):
            a = k * math.pi / 2 + 0.78; hw = _interp(C.body, xl)[0]
            px, py, pz = hood_pt(C.body, C.pt, xl + math.cos(a) * 0.088, zl + math.sin(a) * 0.088 / hw, 0.03); M.box(0.026, 0.01, 0.026, px, py, pz, 'DRL')
        C.face([(0.14, sd * 0.52), (0.14, sd * 0.86), (0.44, sd * 0.84), (0.44, sd * 0.54)], 'CarbonBlk', out=0.008, t=0.01)
        for k in range(3): C.face([(0.2 + k * 0.08, sd * 0.54), (0.2 + k * 0.08, sd * 0.84), (0.215 + k * 0.08, sd * 0.84), (0.215 + k * 0.08, sd * 0.54)], 'GunMetal', out=0.016, t=0.006)
        C.face([(0.47, sd * 0.56), (0.47, sd * 0.82), (0.5, sd * 0.82), (0.5, sd * 0.56)], 'DRL', out=0.016, t=0.004)
    C.face([(0.14, -0.4), (0.14, 0.4), (0.4, 0.38), (0.4, -0.38)], 'CarbonBlk', out=0.008, t=0.01)
    C.face([(0.03, -0.75), (0.03, 0.75), (0.08, 0.75), (0.08, -0.75)], 'CarbonBlk', out=0.014, t=0.012)
    for sd in (-1, 1): hood_line(M, C.body, C.pt, [(C.P.xws + 0.15, sd * 0.22), (C.xf - 0.15, sd * 0.16)], 0.012, C.paint, lift=0.004, n=6)
    for k in range(10):
        x = C.xr + 0.22 + k * 0.034; y, _ = surfY(C.body, x, 0, C.pt); M.box(0.014, 0.012, 0.6, x, y + 0.006, 0, 'CarbonBlk')
    C.face([(0.8, -0.95), (0.8, 0.95), (0.85, 0.95), (0.85, -0.95)], 'TailRed', out=0.014, t=0.008, front=False, bulge=0.004)
    for sd in (-1, 1): C.face([(0.74, sd * 0.7), (0.74, sd * 0.96), (0.86, sd * 0.96), (0.86, sd * 0.7)], 'TailRed', out=0.012, t=0.01, front=False)
    rear_common(C, plate_u=0.52, tips=[(-0.42, 'round'), (0.42, 'round')])

def j3_car(m, name, Lg):
    S = j3_spec('/home/claude/blender/json3/%s.json' % name)
    if name == 'charger':
        P = j3_prof(S, hood=0.86, deck=0.9, rear_drop=0.03); pt, pb, cpt = 6.5, 5.5, 3.4; clear, W, rim, sp, cab = 0.17, 0.25, 'Chrome', 5, 0.9
    elif name == 'xc90':
        P = j3_prof(S, hood=1.18, deck=1.3, rear_drop=0.05, kf=0.95, kr=0.98); pt, pb, cpt = 5.2, 6.0, 3.8; clear, W, rim, sp, cab = 0.25, 0.27, 'RimSilver', 10, 0.92
    else:
        P = j3_prof(S, hood=0.8, deck=0.86, rear_drop=0.06, kf=0.95, kr=0.95); pt, pb, cpt = 4.0, 5.5, 2.8; clear, W, rim, sp, cab = 0.15, 0.26, 'GunMetal', 10, 0.86
    M = _M(m, Lg / P.L)
    body, cabm, rr = build_car(M, P, 'Paint', pt, pb, cpt, 'CarGlass', clear=clear, cab_scale=cab)
    car_wheels(M, P, body, pt, pb, W, rim, 'Caliper' if name != 'xc90' else None, sp, name == 'charger', lip='CarbonBlk' if name == 'xc90' else 'TrimBlack')
    car_side(M, P, body, cabm, pt, pb, cpt, 'Paint', chrome_win=name == 'charger', cpillar='Paint' if name != 'xc90' else None, roof=rr, crease=name != 'charger')
    car_top(M, cabm, cpt, rr, name == 'xc90', True, 'Paint')
    C = Ctx(M, P, body, cabm, pt, pb, cpt, 'Paint', rr); cowl_and_pillars(C, frame='Chrome' if name == 'charger' else 'TrimBlack')
    {'charger': detail_charger, 'xc90': detail_xc90, 'p911': detail_911c}[name](C)
    if name == 'xc90':
        for sd in (-1, 1):
            for x in (rr[0] + 0.05, rr[1] - 0.05):
                _, y, z = cab_geom(cabm, x, 1.42, sd); M.box(0.06, 0.05, 0.05, x, y + 0.02, z, 'CarbonBlk')
            _, y, z = cab_geom(cabm, (rr[0] + rr[1]) / 2, 1.42, sd); M.box(rr[1] - rr[0], 0.03, 0.04, (rr[0] + rr[1]) / 2, y + 0.05, z, 'ChromeDark')
    if name == 'charger':
        for sd in (-1, 1): ring_line(M, body, pt, pb, [(P.wheels[0] - 0.5, -20), (P.wheels[1] + 0.5, -20)], 0.012, 'Chrome', off=0.005, n=8, sd=sd)
    return M

@hero('v_charger')
def v_charger3(m): j3_car(m, 'charger', 0.74)
@hero('v_xc90')
def v_xc90_3(m): j3_car(m, 'xc90', 0.72)
@hero('v_911c')
def v_911c3(m): j3_car(m, 'p911', 0.64)
