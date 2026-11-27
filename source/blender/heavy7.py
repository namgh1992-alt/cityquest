# ============ 버스·트럭 3차: 곡면 차체 + 정면 디테일 (Blender 불리언 휠아치, 미터 단위) ============
_lib.PALETTE.update({'TruckRed': (0xc8302a, 0.3, 0.35), 'TruckBlue': (0x2b5fae, 0.3, 0.35), 'TruckYellow': (0xf2b822, 0.3, 0.3),
                     'BusBlue': (0x2f6fd6, 0.3, 0.35), 'BusGreen': (0x2fa36b, 0.3, 0.35), 'BusWhite': (0xf3f4f6, 0.3, 0.3),
                     'TankSteel': (0xcfd5dc, 0.22, 0.9), 'DrumWhite': (0xeef0f2, 0.4, 0.2), 'LEDAmber': (0xffb020, 0.3, 0.1),
                     'Bumper': (0x4a4f57, 0.6, 0.2)})

def y2a(keys, x, y, pt, pb):
    """단면에서 높이 y 가 되는 각도(도)"""
    hw, yb, yt = _interp(keys, x); cy, hh = (yb + yt) / 2, (yt - yb) / 2
    u = max(-0.999, min(0.999, (y - cy) / hh)); p = pt if u >= 0 else pb
    return math.degrees(math.asin(math.copysign(abs(u) ** (p / 2), u)))
def side_rect(M, keys, pt, pb, x0, x1, y0, y1, mat, off=0.012, sd=1, n=4):
    ring_patch(M, keys, pt, pb, x0, x1, y2a(keys, (x0 + x1) / 2, y0, pt, pb), y2a(keys, (x0 + x1) / 2, y1, pt, pb), mat, off=off, n=n, m=2, sd=sd)
def fface(M, keys, pt, pb, pts, mat, out=0.01, front=True):
    end_slab(M, keys, pt, pb, pts, mat, out=out, t=0.004, front=front)
def fcirc(M, keys, pt, pb, y, z, r, mat, out, front=True, seg=14):
    end_slab(M, keys, pt, pb, [(y + math.sin(2 * math.pi * k / seg) * r, z + math.cos(2 * math.pi * k / seg) * r) for k in range(seg)], mat, out=out, t=0.004, front=front)

def big_wheel(M, x, z, sd, R=0.5, W=0.3, rim='RimSilver', dual=False):
    wheel_hi(M, x, z, sd, R=R, Rr=R * 0.62, W=W, rim=rim, cal='GunMetal', spokes=8 if not dual else 10, double=False, well=False)
    M.hcyl(R * 0.2, W + 0.06, x, R, z, 'Chrome', seg=10)                                     # 허브 캡
    for k in range(8):
        a = 2 * math.pi * k / 8; M.hcyl(0.022, W + 0.08, x + math.cos(a) * R * 0.28, R + math.sin(a) * R * 0.28, z, 'Chrome', seg=6)
    if dual: M.hcyl(R, W, x, R, z - sd * (W + 0.02), 'Tire', seg=20)

def big_mirror(M, x, y, z, sd, h=0.42, col='TrimBlack'):
    M.beam((x, y + 0.1, z), (x - 0.05, y + 0.1, z + sd * 0.32), 0.05, 'GunMetal'); M.beam((x, y - 0.2, z), (x - 0.05, y - 0.05, z + sd * 0.32), 0.04, 'GunMetal')
    M.box(0.12, h, 0.2, x - 0.07, y - 0.25, z + sd * 0.4, col); M.box(0.02, h - 0.04, 0.17, x - 0.135, y - 0.23, z + sd * 0.4, 'CarGlass')
    M.box(0.1, 0.16, 0.16, x - 0.07, y - 0.48, z + sd * 0.4, col)                               # 광각 보조거울

# ---------------------------------------------------------------- 버스
def bus_body(m, paint='BusBlue', Lg=1.3, coach=False):
    L, W = 11.0, 2.5; H = 3.45 if coach else 3.15; s = Lg / L; M = _M(m, s); hw = W / 2; xf, xr = L / 2, -L / 2
    pt, pb = 9.0, 9.0
    body = [(xr, hw * 0.94, 0.38, H - 0.1), (xr + 0.18, hw, 0.33, H - 0.02), (xr + 0.6, hw, 0.32, H), (xf - 0.6, hw, 0.3, H),
            (xf - 0.22, hw, 0.3, H - 0.02), (xf - 0.06, hw * 0.97, 0.32, H - 0.07), (xf, hw * 0.9, 0.36, H - 0.14)]
    R = 0.5; wf, wr = xf - 2.45, xr + 3.05
    loft_cut(M, body, paint, xr, xf, 40, 36, pt, pb, [(wf, R, R + 0.07, hw - 0.5), (wr, R, R + 0.07, hw - 0.5)])
    for sd in (-1, 1):
        big_wheel(M, wf, sd * (hw - 0.2), sd, R, 0.3)
        big_wheel(M, wr, sd * (hw - 0.2), sd, R, 0.3, dual=True)
    # 앞: 큰 곡면 앞유리(가운데 기둥) + 검은 테 + 행선지 LED + 와이퍼
    fface(M, body, pt, pb, [(1.0, -1.12), (1.0, 1.12), (H - 0.32, 1.1), (H - 0.32, -1.1)], 'CarbonBlk', out=0.006)
    for sd in (-1, 1): fface(M, body, pt, pb, [(1.06, sd * 0.03), (1.06, sd * 1.07), (H - 0.38, sd * 1.05), (H - 0.38, sd * 0.03)], 'CarGlass', out=0.012)
    fface(M, body, pt, pb, [(H - 0.3, -0.95), (H - 0.3, 0.95), (H - 0.08, 0.95), (H - 0.08, -0.95)], 'CarbonBlk', out=0.012)
    fface(M, body, pt, pb, [(H - 0.25, -0.86), (H - 0.25, 0.86), (H - 0.13, 0.86), (H - 0.13, -0.86)], 'LEDAmber', out=0.018)
    for sd in (-1, 1):
        y = 1.1; x = endX(body, y, sd * 0.4, pt, pb) + 0.03
        M.beam((x, y, sd * 0.05), (x, y + 0.5, sd * 0.75), 0.03, 'CarbonBlk')
    # 앞 아래: 헤드램프 묶음(하우징 + 렌즈 2 + LED 라인) · 방향지시등 · 범퍼 · 그릴 · 번호판
    for sd in (-1, 1):
        fface(M, body, pt, pb, [(0.5, sd * 0.68), (0.5, sd * 1.12), (0.86, sd * 1.12), (0.86, sd * 0.72)], 'LampHouse', out=0.012)
        for k, zz in enumerate((0.8, 0.98)):
            fcirc(M, body, pt, pb, 0.68, sd * zz, 0.075, 'ChromeDark', 0.02); fcirc(M, body, pt, pb, 0.68, sd * zz, 0.05, 'HeadLED', 0.026)
        fface(M, body, pt, pb, [(0.53, sd * 0.72), (0.53, sd * 1.1), (0.56, sd * 1.1), (0.56, sd * 0.72)], 'DRL', out=0.024)
        fface(M, body, pt, pb, [(0.8, sd * 0.74), (0.8, sd * 0.86), (0.84, sd * 0.86), (0.84, sd * 0.74)], 'Amber', out=0.024)
    fface(M, body, pt, pb, [(0.3, -1.15), (0.3, 1.15), (0.48, 1.15), (0.48, -1.15)], 'Bumper', out=0.03)
    fface(M, body, pt, pb, [(0.55, -0.5), (0.55, 0.5), (0.85, 0.5), (0.85, -0.5)], 'CarbonBlk', out=0.012)
    for k in range(4): fface(M, body, pt, pb, [(0.59 + k * 0.065, -0.48), (0.59 + k * 0.065, 0.48), (0.61 + k * 0.065, 0.48), (0.61 + k * 0.065, -0.48)], 'ChromeDark', out=0.02)
    fface(M, body, pt, pb, [(0.33, -0.26), (0.33, 0.26), (0.45, 0.26), (0.45, -0.26)], 'Plate', out=0.036)
    # 옆 창 띠 + 기둥 · 문(오른쪽 = +z) · 미러
    for sd in (-1, 1):
        x0 = xr + 0.5; x1 = xf - 0.25
        side_rect(M, body, pt, pb, x0, x1, 1.05, H - 0.35, 'CarbonBlk', off=0.008, sd=sd, n=20)
        side_rect(M, body, pt, pb, x0 + 0.05, x1 - 0.05, 1.12, H - 0.42, 'CarGlass', off=0.014, sd=sd, n=20)
        nwin = 7
        for k in range(1, nwin):
            xx = x0 + (x1 - x0) * k / nwin; side_rect(M, body, pt, pb, xx - 0.05, xx + 0.05, 1.1, H - 0.4, paint if coach else 'CarbonBlk', off=0.018, sd=sd, n=1)
        side_rect(M, body, pt, pb, xr + 0.4, xf - 0.4, 0.62, 0.72, 'BusWhite' if not coach else 'BusBlue', off=0.008, sd=sd, n=16)
        # 토끼귀 미러: 지붕 앞 모서리에서 앞·아래로 뻗은 팔 + 매달린 거울
        M.beam((xf - 0.15, H - 0.12, sd * hw * 0.92), (xf + 0.35, H - 0.2, sd * (hw + 0.12)), 0.05, 'CarbonBlk')
        M.beam((xf + 0.35, H - 0.2, sd * (hw + 0.12)), (xf + 0.38, H - 0.45, sd * (hw + 0.12)), 0.04, 'CarbonBlk')
        M.box(0.1, 0.5, 0.24, xf + 0.38, H - 0.98, sd * (hw + 0.12), 'CarbonBlk'); M.box(0.02, 0.44, 0.2, xf + 0.32, H - 0.95, sd * (hw + 0.12), 'CarGlass')
    for xd in (xf - 1.25, -0.3):   # 앞문·중문(유리 문)
        side_rect(M, body, pt, pb, xd - 0.55, xd + 0.55, 0.36, H - 0.42, 'CarbonBlk', off=0.02, sd=1, n=4)
        side_rect(M, body, pt, pb, xd - 0.5, xd - 0.03, 0.42, H - 0.48, 'CarGlass', off=0.026, sd=1, n=2)
        side_rect(M, body, pt, pb, xd + 0.03, xd + 0.5, 0.42, H - 0.48, 'CarGlass', off=0.026, sd=1, n=2)
    # 지붕 에어컨·뒤
    M.box(2.4, 0.22, 1.6, -0.8, H + 0.1, 0, 'BusWhite'); M.box(2.2, 0.04, 1.3, -0.8, H + 0.22, 0, 'GunMetal')
    if not coach:
        M.box(1.4, 0.18, 1.2, -3.6, H + 0.08, 0, 'BusWhite')
    for sd in (-1, 1):
        fface(M, body, pt, pb, [(0.6, sd * 0.8), (0.6, sd * 1.1), (1.4, sd * 1.1), (1.4, sd * 0.8)], 'TailRed', out=0.012, front=False)
        fface(M, body, pt, pb, [(0.9, sd * 0.84), (0.9, sd * 1.06), (0.96, sd * 1.06), (0.96, sd * 0.84)], 'Amber', out=0.02, front=False)
    fface(M, body, pt, pb, [(1.7, -0.9), (1.7, 0.9), (H - 0.4, 0.9), (H - 0.4, -0.9)], 'CarGlass' if coach else 'CarbonBlk', out=0.01, front=False)
    fface(M, body, pt, pb, [(0.3, -1.15), (0.3, 1.15), (0.5, 1.15), (0.5, -1.15)], 'Bumper', out=0.03, front=False)
    if coach:
        fface(M, body, pt, pb, [(1.45, -1.1), (1.45, 1.1), (1.6, 1.1), (1.6, -1.1)], 'BusBlue', out=0.008)
    return M

@hero('veh_bus')
def veh_bus7(m): bus_body(m, 'BusBlue', 1.3)
@hero('v_bus')
def v_bus7(m): bus_body(m, 'BusWhite', 1.3, coach=True)

# ---------------------------------------------------------------- 캡오버 트럭 공통
def truck_cab(M, xf, cab_col, W=2.5, H=3.05, Lc=2.25, R=0.52, grille='Chrome', deflector=True):
    """앞이 평평한 캡오버 캐빈: 곡면 몸체 + 큰 앞유리 + 그릴 + 범퍼 헤드램프 + 선바이저 + 스포일러"""
    hw = W / 2; xr = xf - Lc; pt, pb = 7.0, 9.0
    cab = [(xr, hw * 0.98, 0.95, H - 0.08), (xr + 0.1, hw, 0.92, H), (xf - 0.35, hw, 0.5, H), (xf - 0.12, hw * 0.99, 0.48, H - 0.04), (xf, hw * 0.95, 0.5, H - 0.14)]
    wf = xf - 1.05
    loft_cut(M, cab, cab_col, xr, xf, 24, 32, pt, pb, [(wf, R, R + 0.08, hw - 0.55)])
    for sd in (-1, 1): big_wheel(M, wf, sd * (hw - 0.2), sd, R, 0.32)
    # 앞유리(2분할 아님, 큰 한 장) + 검은 테 + 와이퍼 + 선바이저
    fface(M, cab, pt, pb, [(1.78, -1.15), (1.78, 1.15), (H - 0.22, 1.12), (H - 0.22, -1.12)], 'CarbonBlk', out=0.006)
    fface(M, cab, pt, pb, [(1.84, -1.1), (1.84, 1.1), (H - 0.28, 1.07), (H - 0.28, -1.07)], 'CarGlass', out=0.012)
    for sd in (-1, 1):
        x = endX(cab, 1.9, sd * 0.4, pt, pb) + 0.03; M.beam((x, 1.88, sd * 0.08), (x, 2.3, sd * 0.85), 0.03, 'CarbonBlk')
    M.box(0.35, 0.05, W * 0.92, xf - 0.02, H - 0.16, 0, cab_col)                                   # 선바이저
    for k in range(5): M.box(0.08, 0.05, 0.08, xf + 0.08, H - 0.12, -0.6 + k * 0.3, 'LEDAmber')   # 지붕 마커등
    if deflector: M.slab([(xr + 0.3, H, -hw * 0.9), (xr + 0.3, H, hw * 0.9), (xr + 0.2, H + 0.55, hw * 0.85), (xr + 0.2, H + 0.55, -hw * 0.85)], (-1, 0, 0), 0.4, cab_col)   # 에어 디플렉터
    # 그릴: 검은 바탕 + 가로 크롬 살 5 + 가운데 엠블럼 자리(무늬 없음)
    fface(M, cab, pt, pb, [(0.98, -0.82), (0.98, 0.82), (1.66, 0.88), (1.66, -0.88)], 'CarbonBlk', out=0.01)
    for k in range(5):
        y = 1.05 + k * 0.12; fface(M, cab, pt, pb, [(y, -0.84 - k * 0.01), (y, 0.84 + k * 0.01), (y + 0.035, 0.84 + k * 0.01), (y + 0.035, -0.84 - k * 0.01)], grille, out=0.022)
    fface(M, cab, pt, pb, [(1.66, -0.95), (1.66, 0.95), (1.72, 0.95), (1.72, -0.95)], 'Chrome', out=0.018)
    fface(M, cab, pt, pb, [(1.28, -0.12), (1.28, 0.12), (1.4, 0.12), (1.4, -0.12)], 'ChromeDark', out=0.03)
    # 범퍼: 회색 블록 + 헤드램프 묶음(하우징·렌즈 2·LED 눈썹) + 안개등 + 계단 + 견인고리
    M.box(0.4, 0.42, W * 1.0, xf - 0.08, 0.42, 0, 'Bumper')
    for sd in (-1, 1):
        x = xf + 0.13
        M.box(0.02, 0.24, 0.5, x, 0.6, sd * 0.92, 'LampHouse')
        for zz in (0.8, 1.02): M.hcyl(0.07, 0.03, x + 0.005, 0.72, sd * zz, 'ChromeDark', seg=12, axis='x'); M.hcyl(0.05, 0.035, x + 0.008, 0.72, sd * zz, 'HeadLED', seg=12, axis='x')
        M.box(0.024, 0.025, 0.48, x + 0.004, 0.82, sd * 0.92, 'DRL'); M.box(0.024, 0.05, 0.14, x + 0.004, 0.64, sd * 1.12, 'Amber')
        M.hcyl(0.045, 0.03, x + 0.005, 0.5, sd * 0.62, 'HeadLED', seg=10, axis='x')
        M.box(0.3, 0.05, 0.4, xf - 0.4, 0.3, sd * 0.95, 'GunMetal')                                # 발판
        M.box(0.06, 0.05, 0.06, x + 0.02, 0.38, sd * 0.35, 'TruckRed')                           # 견인고리
    M.box(0.03, 0.1, 0.46, xf + 0.14, 0.42, 0, 'Plate')
    # 문 · 창 · 손잡이 · 계단 · 미러
    for sd in (-1, 1):
        side_rect(M, cab, pt, pb, xf - 1.55, xf - 0.4, 1.85, H - 0.3, 'CarbonBlk', off=0.008, sd=sd, n=4)
        side_rect(M, cab, pt, pb, xf - 1.5, xf - 0.45, 1.9, H - 0.35, 'CarGlass', off=0.014, sd=sd, n=4)
        ring_line(M, cab, pt, pb, [(xf - 1.6, y2a(cab, xf - 1.6, 1.0, pt, pb)), (xf - 1.6, y2a(cab, xf - 1.6, H - 0.25, pt, pb))], 0.012, 'WellBlack', off=0.004, n=4, sd=sd)
        side_rect(M, cab, pt, pb, xf - 1.45, xf - 1.25, 1.62, 1.68, 'Chrome', off=0.016, sd=sd, n=1)
        side_rect(M, cab, pt, pb, xf - 1.75, xf - 1.6, 1.0, 2.6, 'CarbonBlk', off=0.008, sd=sd, n=1)     # 손잡이 레일 자리
        big_mirror(M, xf - 0.25, H - 0.45, sd * hw, sd, 0.55, 'TrimBlack')
    return cab, xr

def chassis(M, x0, x1, W=2.5, R=0.52, axles=(), tank=True, guard=True):
    hw = W / 2
    for sd in (-1, 1):
        M.box(x1 - x0, 0.28, 0.12, (x0 + x1) / 2, 0.72, sd * 0.45, 'CarbonBlk')
        if guard:
            M.box(max(0.5, (axles[0] - R - 0.25) - (x0 + 0.8)), 0.05, 0.04, ((axles[0] - R - 0.25) + (x0 + 0.8)) / 2, 0.62, sd * (hw - 0.05), 'GunMetal')
            M.box(max(0.5, (axles[0] - R - 0.25) - (x0 + 0.8)), 0.05, 0.04, ((axles[0] - R - 0.25) + (x0 + 0.8)) / 2, 0.42, sd * (hw - 0.05), 'GunMetal')
        for xa in axles:
            big_wheel(M, xa, sd * (hw - 0.2), sd, R, 0.3, dual=True)
            M.box(R * 2.2, 0.06, 0.32, xa, R * 2 + 0.06, sd * (hw - 0.2), 'CarbonBlk')            # 펜더
            M.box(0.02, 0.4, 0.3, xa - R - 0.15, 0.4, sd * (hw - 0.2), 'CarbonBlk')               # 흙받이
    if tank: M.hcyl(0.28, 0.9, x1 - 0.6, 0.72, -(hw - 0.35), 'Chrome', seg=14, axis='x')
    M.box(0.06, 0.18, W * 0.96, x0 + 0.05, 0.55, 0, 'Bumper')
    for sd in (-1, 1): M.box(0.03, 0.12, 0.3, x0 + 0.02, 0.62, sd * 0.95, 'TailRed'); M.box(0.03, 0.08, 0.12, x0 + 0.02, 0.62, sd * 0.72, 'Amber')

def truck_make(m, kind, Lg):
    L = {'box': 8.2, 'tank': 9.0, 'cont': 10.5, 'mix': 8.2, 'fire': 8.2}[kind]; s = Lg / L; M = _M(m, s); xf = L / 2; xr = -L / 2
    col = {'box': 'BusWhite', 'tank': 'TruckRed', 'cont': 'TruckBlue', 'mix': 'TruckYellow', 'fire': 'TruckRed'}[kind]
    cab, xcr = truck_cab(M, xf, col, grille='Chrome' if kind != 'fire' else 'ChromeDark', deflector=kind in ('box', 'tank', 'cont'))
    ax = [xr + 1.6, xr + 2.95] if kind != 'fire' else [xr + 2.0]
    chassis(M, xr + 0.1, xcr, axles=ax, tank=kind != 'fire')
    bx0, bx1 = xr + 0.15, xcr - 0.15
    if kind == 'box':      # 탑차: 판넬 + 세로 리브 + 파란 띠 + 뒷문
        M.box(bx1 - bx0, 2.6, 2.5, (bx0 + bx1) / 2, 1.0, 0, 'BusWhite')
        for k in range(12): M.box(0.04, 2.5, 2.54, bx0 + 0.2 + k * (bx1 - bx0 - 0.4) / 11, 1.05, 0, 'Concrete')
        M.box(bx1 - bx0 + 0.02, 0.18, 2.54, (bx0 + bx1) / 2, 1.2, 0, 'BusBlue')
        M.box(0.03, 2.5, 0.02, bx0 - 0.01, 1.05, 0, 'GunMetal'); M.box(0.04, 0.06, 2.4, bx0 - 0.01, 3.55, 0, 'LEDAmber')
    elif kind == 'tank':   # 탱크로리: 원통 탱크 + 띠 + 맨홀 + 사다리
        M.hcyl(1.05, bx1 - bx0, (bx0 + bx1) / 2, 2.05, 0, 'TankSteel', seg=28, axis='x')
        for t in (0.15, 0.5, 0.85): M.hcyl(1.08, 0.12, bx0 + (bx1 - bx0) * t, 2.05, 0, 'TruckRed', seg=28, axis='x')
        for t in (0.3, 0.7): M.hcyl(0.22, 0.12, bx0 + (bx1 - bx0) * t, 3.12, 0, 'GunMetal', seg=12, axis='y')
        M.box(bx1 - bx0 - 0.4, 0.04, 0.04, (bx0 + bx1) / 2, 3.2, 0.5, 'Chrome'); M.box(bx1 - bx0 - 0.4, 0.04, 0.04, (bx0 + bx1) / 2, 3.2, -0.5, 'Chrome')
        for k in range(6): M.box(0.04, 0.04, 0.5, bx0 + 0.1, 1.2 + k * 0.3, 0, 'Chrome')
    elif kind == 'cont':   # 컨테이너: 골판 + 잠금봉
        M.box(bx1 - bx0, 2.55, 2.45, (bx0 + bx1) / 2, 1.05, 0, 'Container')
        for k in range(26): M.box(0.06, 2.45, 2.49, bx0 + 0.15 + k * (bx1 - bx0 - 0.3) / 25, 1.1, 0, 'ContainerRib')
        for k in range(4): M.box(0.04, 2.4, 0.04, bx0 - 0.03, 1.1, -0.9 + k * 0.6, 'GunMetal')
    elif kind == 'mix':    # 믹서: 기울어진 드럼(줄무늬) + 투입구
        cx = (bx0 + bx1) / 2; n = 10
        for k in range(n):
            t0 = k / n; x = bx0 + 0.3 + (bx1 - bx0 - 0.6) * t0; r = 1.1 * math.sin(math.pi * (0.15 + 0.7 * (t0 + 0.05))) + 0.15
            M.hcyl(r, (bx1 - bx0 - 0.6) / n + 0.02, x + (bx1 - bx0 - 0.6) / n / 2, 2.0 + (x - cx) * -0.12, 0, 'DrumWhite' if k % 3 else 'TruckYellow', seg=24, axis='x')
        M.box(0.6, 0.5, 0.6, bx0 + 0.2, 2.3, 0, 'GunMetal'); M.beam((bx0 + 0.1, 2.0, 0), (bx0 - 0.4, 1.4, 0), 0.25, 'GunMetal')
    elif kind == 'fire':   # 소방차: 장비함 + 사다리 + 경광등
        M.box(bx1 - bx0, 1.9, 2.5, (bx0 + bx1) / 2, 0.75, 0, 'TruckRed')
        for k in range(4):
            for sd in (-1, 1): M.box((bx1 - bx0) / 4 - 0.08, 1.6, 0.02, bx0 + (k + 0.5) * (bx1 - bx0) / 4, 0.9, sd * 1.26, 'ChromeDark')
        M.box(bx1 - bx0, 0.12, 2.5, (bx0 + bx1) / 2, 1.2, 0, 'BusWhite')
        for sd in (-1, 1): M.box(bx1 - bx0 + 1.2, 0.08, 0.08, (bx0 + bx1) / 2 + 0.6, 2.85, sd * 0.45, 'Chrome')
        for k in range(14): M.box(0.05, 0.05, 0.9, bx0 + 0.1 + k * (bx1 - bx0 + 1.0) / 13, 2.85, 0, 'Chrome')
        M.box(0.3, 0.14, 1.6, xf - 0.5, 3.12, 0, 'CarbonBlk')
        for k, mtl in enumerate(('LightRed', 'LightBlue', 'LightRed', 'LightBlue')): M.box(0.26, 0.12, 0.36, xf - 0.5, 3.2, -0.6 + k * 0.4, mtl)
    return M

@hero('v_truck')
def v_truck7(m): truck_make(m, 'box', 1.1)
@hero('v_tanker')
def v_tanker7(m): truck_make(m, 'tank', 1.2)
@hero('v_container')
def v_container7(m): truck_make(m, 'cont', 1.4)
@hero('v_mixer')
def v_mixer7(m): truck_make(m, 'mix', 1.1)
@hero('v_fire')
def v_fire7(m): truck_make(m, 'fire', 1.1)

# ---- 물길을 오가는 배(+x 뱃머리, 수면 y=-0.16)
@hero('ship_cargo_mv')
def ship_cargo_mv(m): container_ship(m, 0, 0, L=3.0, W=0.6, rr=random.Random(7))
@hero('ship_tanker_mv')
def ship_tanker_mv(m): tanker_ship(m, 0, 0, L=3.0, W=0.6)
@hero('ship_ferry_mv')
def ship_ferry_mv(m): ferry_ship2(m, 0, 0)
