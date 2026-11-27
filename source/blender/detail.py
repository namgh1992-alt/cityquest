# ===================== DETAIL LAYER: facades, balconies, lot dressing, remodels, new facilities =====================
# executed inside models.py after real.py (shares its globals)
import lib as _lib
_lib.PALETTE.update({'Bronze': (0x7a5a3a, 0.4, 0.7), 'GlassRail': (0x9fb4c2, 0.1, 0.6), 'Pitch': (0x4f8f3a, 0.95, 0), 'Seat': (0x2f6db2, 0.6, 0),
                     'Hull2': (0xe9ecef, 0.4, 0.1), 'HullRed': (0x9e2a2b, 0.5, 0.1), 'Deck': (0x8a6a4a, 0.8, 0), 'Rust': (0x8a4a2a, 0.8, 0.3)})

WALL = ('Plaster', 'Brick', 'Stone', 'Concrete', 'White', 'BrickTan')
def _zone_of(name):
    for z in ('res', 'com', 'ind'):
        if name.startswith(z) and len(name) >= 5 and name[3].isdigit(): return z, int(name[3])
    return None, 0
PUBS = ('cityhall', 'community', 'post', 'daycare', 'school', 'middle', 'univ', 'library', 'museum', 'arts', 'hospital', 'clinic', 'police', 'fire', 'senior', 'gym', 'pool', 'market', 'recycle', 'safety', 'foodmarket')

def facade_detail(m):
    """plinth at the foot of walls, cornice at the top, balconies on mid/high-rise housing."""
    z, lv = _zone_of(m.name)
    if not (z or m.name.startswith(PUBS)): return
    walls = [b for b in list(m.boxes) if abs(b[6]) < 1e-6 and b[4] >= 0.45 and b[3] >= 0.4 and b[5] >= 0.4 and b[7].startswith(WALL) and b[1] < 0.2]
    for (x, y, zz, w, h, d, ry, mt) in walls[:3]:
        m.box(w + 0.025, 0.075, d + 0.025, x, y, zz, 'Granite' if not mt.startswith('Brick') else 'ConcreteDark')
        if h < 2.5: m.box(w + 0.045, 0.035, d + 0.045, x, y + h - 0.035, zz, 'White' if not mt.startswith('White') else 'Concrete')
    if z == 'res' and lv >= 3 and walls:
        x, y, zz, w, h, d, ry, mt = max(walls, key=lambda b: b[3] * b[4] * b[5])
        floors = int((h - 0.3) / 0.3)
        for f in range(1, floors):
            fy = y + f * 0.3 + 0.02
            if fy > y + h - 0.25: break
            for k, bx in enumerate([x - w / 2 + 0.22 + q * 0.5 for q in range(max(1, int((w - 0.2) / 0.5)))]):
                if (f + k) % 2 and m.r.random() < 0.4: continue
                if bx + 0.18 > x + w / 2: continue
                m.box(0.36, 0.025, 0.13, bx, fy, zz + d / 2 + 0.065, 'Concrete')
                m.box(0.36, 0.11, 0.012, bx, fy + 0.025, zz + d / 2 + 0.125, 'GlassRail')
                m.box(0.012, 0.11, 0.13, bx - 0.174, fy + 0.025, zz + d / 2 + 0.065, 'MetalDark'); m.box(0.012, 0.11, 0.13, bx + 0.174, fy + 0.025, zz + d / 2 + 0.065, 'MetalDark')
                if m.r.random() < 0.35: m.sphere(0.03, bx + m.r.uniform(-0.12, 0.12), fy + 0.06, zz + d / 2 + 0.07, m.r.choice(['Leaf', 'Blossom', 'Red']), seg=5, rings=3)

PROPS = {
    'res': ['bush', 'bush', 'bush', 'flowers', 'bin', 'mailbox', 'bikes', 'bush'],
    'com': ['planter', 'bench', 'bin', 'bikes', 'planter', 'kiosk', 'umbrella'],
    'ind': ['pallets', 'barrels', 'dumpster', 'crates', 'pallets', 'forklift'],
    'pub': ['bush', 'bench', 'planter', 'bikes', 'bin', 'bush', 'flag'],
}
def _prop(m, kind, x, z, y):
    R = m.r
    if kind == 'bush': m.sphere(R.uniform(0.06, 0.1), x, y, z, R.choice(['Hedge', 'Leaf', 'LeafDark']), seg=6, rings=4, half=True, smooth=False)
    elif kind == 'flowers':
        for q in range(4): m.sphere(0.025, x + R.uniform(-0.06, 0.06), y + 0.02, z + R.uniform(-0.06, 0.06), R.choice(['Red', 'Yellow', 'Blossom', 'Purple']), seg=5, rings=3)
        m.box(0.16, 0.02, 0.16, x, y, z, 'Soil')
    elif kind == 'bin': m.box(0.05, 0.08, 0.05, x, y, z, R.choice(['Green', 'MetalDark', 'Blue'])); m.box(0.055, 0.01, 0.055, x, y + 0.08, z, 'MetalDark')
    elif kind == 'mailbox': m.cyl(0.006, 0.08, x, y, z, 'MetalDark', seg=4); m.box(0.05, 0.035, 0.03, x, y + 0.08, z, 'Red')
    elif kind == 'bikes':
        m.box(0.2, 0.012, 0.012, x, y + 0.05, z, 'Metal')
        for q in range(3): m.hcyl(0.025, 0.006, x - 0.07 + q * 0.07, y + 0.025, z + 0.03, 'Tire', seg=8, axis='x'); m.hcyl(0.025, 0.006, x - 0.07 + q * 0.07, y + 0.025, z - 0.03, 'Tire', seg=8, axis='x')
    elif kind == 'planter': m.box(0.12, 0.06, 0.12, x, y, z, 'Concrete'); m.sphere(0.07, x, y + 0.06, z, 'Hedge', seg=6, rings=4, half=True, smooth=False)
    elif kind == 'bench': m.bench(x, z, R.choice([0, math.pi / 2]), y)
    elif kind == 'kiosk': m.box(0.12, 0.14, 0.1, x, y, z, 'Sign_Blue'); m.box(0.13, 0.02, 0.11, x, y + 0.14, z, 'White')
    elif kind == 'umbrella': m.cyl(0.006, 0.16, x, y, z, 'White', seg=4); m.cone(0.11, 0.05, x, y + 0.14, z, R.choice(['Sign_Red', 'Sign_Green', 'White']), seg=8); m.box(0.08, 0.04, 0.08, x, y, z, 'Wood')
    elif kind == 'pallets':
        for q in range(R.randint(1, 3)): m.box(0.14, 0.025, 0.12, x, y + q * 0.025, z, 'Wood')
        m.box(0.12, 0.06, 0.1, x, y + 0.075, z, R.choice(['Concrete', 'BrickTan', 'Blue']))
    elif kind == 'barrels':
        for q in range(3): m.cyl(0.025, 0.07, x + (q % 2) * 0.055 - 0.027, y, z + (q // 2) * 0.055 - 0.02, R.choice(['Blue', 'Rust', 'Yellow']), seg=8)
    elif kind == 'dumpster': m.box(0.16, 0.08, 0.09, x, y, z, R.choice(['Green', 'Blue', 'Orange'])); m.box(0.165, 0.012, 0.095, x, y + 0.08, z, 'MetalDark')
    elif kind == 'crates':
        for q in range(R.randint(1, 3)): m.box(0.07, 0.06, 0.07, x + (q % 2) * 0.075, y + (q // 2) * 0.06, z, 'Wood')
    elif kind == 'forklift': m.box(0.1, 0.06, 0.07, x, y + 0.02, z, 'Yellow'); m.box(0.04, 0.06, 0.06, x - 0.02, y + 0.08, z, 'Glass'); m.box(0.01, 0.12, 0.06, x + 0.06, y + 0.02, z, 'MetalDark'); m.box(0.07, 0.006, 0.05, x + 0.1, y + 0.02, z, 'MetalDark')
    elif kind == 'flag': m.cyl(0.006, 0.42, x, y, z, 'Metal', seg=4); m.box(0.12, 0.07, 0.004, x + 0.06, y + 0.33, z, R.choice(['Sign_Blue', 'White', 'Sign_Red']))

def lot_dress(m):
    z, lv = _zone_of(m.name); cat = z or ('pub' if m.name.startswith(PUBS) else None)
    if not cat: return
    lot = [b for b in m.boxes if b[3] >= 1.9 and b[5] >= 1.9 and b[4] <= 0.08 and b[1] <= 0.01]
    if not lot: return
    y = lot[0][1] + lot[0][4]
    occ = [(b[0], b[2], b[3], b[5]) for b in m.boxes if b[1] + b[4] > y + 0.012 and not (b[3] >= 1.9 and b[5] >= 1.9) and b[3] * b[5] > 0.0004]
    occ += [(r[0], r[2], r[3] * 2, r[3] * 2) for r in m.roofs if r[1] < 0.6]   # tree crowns near ground
    def free(px, pz, s=0.16):
        return all(not (abs(px - ox) < (ow + s) / 2 + 0.03 and abs(pz - oz) < (od + s) / 2 + 0.03) for (ox, oz, ow, od) in occ)
    want = {'res': 6, 'com': 5, 'ind': 6, 'pub': 6}[cat]; got = 0; tries = 0
    while got < want and tries < 120:
        tries += 1
        px, pz = m.r.uniform(-0.85, 0.85), m.r.uniform(-0.85, 0.85)
        if not free(px, pz): continue
        kind = m.r.choice(PROPS[cat]); _prop(m, kind, px, pz, y); occ.append((px, pz, 0.18, 0.18)); got += 1

# ---------------- remodels of weak designs ----------------
@model('stadium')
def stadium2(m):  # 축구 경기장 (2x2로 확대 배치됨) — 계단식 관중석 + 지붕 + 잔디 경기장
    m.lot('Paving')
    m.box(1.1, 0.02, 0.7, 0, 0.06, 0, 'Pitch')
    for k in range(5): m.box(0.11, 0.004, 0.7, -0.44 + k * 0.22, 0.08, 0, 'Grass')
    m.box(1.1, 0.004, 0.012, 0, 0.081, 0.345, 'White'); m.box(1.1, 0.004, 0.012, 0, 0.081, -0.345, 'White'); m.box(0.012, 0.004, 0.7, 0, 0.081, 0, 'White')
    m.cyl(0.09, 0.004, 0, 0.081, 0, 'White', seg=20); m.cyl(0.08, 0.005, 0, 0.081, 0, 'Pitch', seg=20)
    for sx in (-1, 1): m.box(0.012, 0.004, 0.3, sx * 0.4, 0.081, 0, 'White'); m.box(0.15, 0.004, 0.012, sx * 0.475, 0.081, 0.15, 'White'); m.box(0.15, 0.004, 0.012, sx * 0.475, 0.081, -0.15, 'White')
    for t in range(4):  # tiers
        o = 0.06 + t * 0.07; h = 0.08 + t * 0.07
        m.box(1.24 + 2 * o, 0.07, 0.07, 0, h, 0.38 + o, 'Seat' if t % 2 else 'Concrete'); m.box(1.24 + 2 * o, 0.07, 0.07, 0, h, -0.38 - o, 'Seat' if t % 2 else 'Concrete')
        m.box(0.07, 0.07, 0.76 + 2 * o, 0.6 + o, h, 0, 'Seat' if t % 2 else 'Concrete'); m.box(0.07, 0.07, 0.76 + 2 * o, -0.6 - o, h, 0, 'Seat' if t % 2 else 'Concrete')
    m.box(1.86, 0.4, 0.04, 0, 0.06, 0.88, 'Concrete'); m.box(1.86, 0.4, 0.04, 0, 0.06, -0.88, 'Concrete'); m.box(0.04, 0.4, 1.8, 0.92, 0.06, 0, 'Concrete'); m.box(0.04, 0.4, 1.8, -0.92, 0.06, 0, 'Concrete')
    for sz in (-1, 1): m.box(1.9, 0.03, 0.34, 0, 0.62, sz * 0.74, 'White'); [m.box(0.03, 0.18, 0.03, -0.85 + q * 0.34, 0.46, sz * 0.88, 'Steel') for q in range(6)]
    for (x, z) in [(-0.9, -0.85), (0.9, -0.85), (-0.9, 0.85), (0.9, 0.85)]: m.cyl(0.015, 0.95, x, 0.06, z, 'Steel', seg=6); m.box(0.14, 0.08, 0.03, x, 1.0, z, 'Lamp')
    m.box(0.5, 0.12, 0.03, 0, 0.5, -0.9, 'Sign_Blue')
@model('splash')
def splash2(m):  # 바닥분수 놀이터
    m.lot('Paving'); m.cyl(0.7, 0.012, 0, 0.06, 0, 'PavingRed', seg=24); m.cyl(0.55, 0.014, 0, 0.06, 0, 'Plaster_Blue', seg=24)
    for k in range(12): a = k / 12 * 6.283; r = 0.35 + (k % 2) * 0.12; m.cyl(0.02, 0.12 + (k % 3) * 0.08, math.cos(a) * r, 0.074, math.sin(a) * r, 'Ice', seg=6, r2=0.006)
    m.cyl(0.03, 0.3, 0, 0.074, 0, 'Ice', seg=6, r2=0.008)
    for (x, z, c) in [(-0.7, 0.75, 'Yellow'), (0.75, -0.7, 'Sign_Red')]: m.cyl(0.012, 0.35, x, 0.06, z, 'White', seg=4); m.cone(0.22, 0.08, x, 0.38, z, c, seg=8)
    for (x, z) in [(-0.8, -0.75), (0.8, 0.75)]: m.tree(x, z, 0.6, 'round', y=0.06)
    m.bench(-0.2, 0.85, 0, 0.06); m.bench(0.3, -0.85, 0, 0.06)
@model('statue')
def statue2(m):  # 위인 동상 광장
    m.lot('Paving'); m.cyl(0.45, 0.04, 0, 0.06, 0, 'Granite', seg=8); m.box(0.32, 0.36, 0.32, 0, 0.1, 0, 'Stone'); m.box(0.36, 0.04, 0.36, 0, 0.46, 0, 'Granite'); m.box(0.2, 0.06, 0.012, 0, 0.25, 0.165, 'Bronze')
    b = 0.5
    m.box(0.05, 0.22, 0.05, -0.035, b, 0, 'Bronze'); m.box(0.05, 0.22, 0.05, 0.035, b, 0, 'Bronze')
    m.prism([(-0.08, 0), (0.08, 0), (0.07, 0.2), (-0.07, 0.2)], 0.08, 0.07, 0, b + 0.2, 0, 'Bronze')
    m.sphere(0.045, 0, b + 0.45, 0, 'Bronze', seg=8, rings=5)
    m.box(0.035, 0.18, 0.035, -0.1, b + 0.22, 0, 'Bronze'); m.box(0.035, 0.035, 0.035, 0.1, b + 0.36, 0, 'Bronze'); m.box(0.035, 0.16, 0.035, 0.12, b + 0.38, 0, 'Bronze')
    for k in range(8): a = k / 8 * 6.283; m.sphere(0.06, math.cos(a) * 0.62, 0.06, math.sin(a) * 0.62, m.r.choice(['Hedge', 'Blossom', 'Leaf']), seg=6, rings=3, half=True, smooth=False)
    m.bench(-0.75, 0.75, math.pi / 4, 0.06); m.bench(0.75, -0.75, math.pi / 4, 0.06); m.lamp(0.8, 0.8, 0.8, 0.06); m.lamp(-0.8, -0.8, 0.8, 0.06)
@model('com5b')
def com5b2(m):  # 쌍둥이 유리 타워
    m.lot('Paving'); m.box(1.8, 0.5, 1.3, 0, 0.06, -0.15, 'Granite'); m.quad(0, 0.3, 0.501, 0, 1, 1.5, 0.35, 'GlassLit')
    for (x, H) in [(-0.45, 5.4), (0.45, 6.0)]:
        m.curtain(0.72, 0.72, 0.56, int(H / 0.3), 0.3, x, -0.15, glass='GlassSilver', mull='White', bw=0.18, lit=0.35)
        m.box(0.6, 0.25, 0.6, x, 0.56 + int(H / 0.3) * 0.3, -0.15, 'White'); m.cyl(0.02, 0.6, x, 0.81 + int(H / 0.3) * 0.3, -0.15, 'Steel', seg=6)
    m.box(0.25, 0.08, 0.6, 0, 3.0, -0.15, 'GlassSilverLit'); m.box(0.27, 0.02, 0.62, 0, 2.98, -0.15, 'White')
@model('sewage')
def sewage2(m):  # 하수 처리장: 원형 침전조·폭기조·관리동
    m.lot('Concrete')
    for (x, z, r) in [(-0.5, -0.45, 0.38), (0.4, -0.5, 0.32), (0.45, 0.35, 0.3)]:
        m.cyl(r, 0.18, x, 0.06, z, 'Concrete', seg=24); m.cyl(r - 0.03, 0.01, x, 0.23, z, 'Water', seg=24); m.box(r * 2, 0.02, 0.04, x, 0.26, z, 'Steel'); m.cyl(0.03, 0.06, x, 0.24, z, 'MetalDark', seg=8)
    m.box(0.7, 0.12, 0.45, -0.45, 0.06, 0.45, 'Concrete'); m.box(0.64, 0.01, 0.39, -0.45, 0.17, 0.45, 'Water')
    for q in range(4): m.box(0.62, 0.006, 0.015, -0.45, 0.185, 0.3 + q * 0.1, 'White')
    m.box(0.35, 0.3, 0.25, 0.75, 0.06, -0.05, 'Plaster_White'); m.windows(0.35, 0.25, 0.06, 1, 0.3, 0.75, -0.05, bw=0.15, lit=0.5)
    m.hcyl(0.03, 1.4, 0, 0.12, 0.0, 'Blue', axis='x'); m.tree(-0.85, -0.85, 0.5)
@model('waterworks')
def waterworks2(m):  # 정수장: 여과지 + 배수지 탱크 + 관리동
    m.lot('Lawn')
    for k in range(4): m.box(0.36, 0.12, 0.5, -0.65 + k * 0.4, 0.06, -0.4, 'Concrete'); m.box(0.32, 0.01, 0.46, -0.65 + k * 0.4, 0.17, -0.4, 'Water'); m.box(0.36, 0.012, 0.03, -0.65 + k * 0.4, 0.19, -0.15, 'Steel')
    m.cyl(0.32, 0.6, 0.55, 0.06, 0.45, 'Plaster_White', seg=24); m.cyl(0.33, 0.05, 0.55, 0.66, 0.45, 'Plaster_Blue', seg=24); m.cone(0.33, 0.12, 0.55, 0.71, 0.45, 'Concrete', seg=24, smooth=True)
    for q in range(6): m.box(0.03, 0.03, 0.03, 0.55 + math.cos(q) * 0.33, 0.1 + q * 0.09, 0.45 + math.sin(q) * 0.33, 'MetalDark')
    m.box(0.55, 0.35, 0.35, -0.4, 0.06, 0.5, 'Plaster_Blue'); m.windows(0.55, 0.35, 0.06, 1, 0.35, -0.4, 0.5, bw=0.18, lit=0.5); m.box(0.4, 0.08, 0.02, -0.4, 0.33, 0.68, 'Sign_Blue')
    m.hcyl(0.035, 1.2, 0.1, 0.12, 0.1, 'Blue', axis='x')

# ---------------- trucks & buses with shaped cabs ----------------
def cab(m, x, w, h, paint, L=0.3):
    m.prism([(x - L / 2, 0.08), (x + L / 2, 0.08), (x + L / 2, 0.24), (x + L / 2 - 0.06, h), (x - L / 2, h)], w, w * 0.94, 0, 0, 0, paint)
    m.box(0.012, (h - 0.25) * 0.8, w * 0.84, x + L / 2 - 0.035, 0.25, 0, 'Glass'); m.quad(x, 0.27, w / 2 + 0.002, 0, 1, L * 0.5, 0.09, 'Glass'); m.quad(x, 0.27, -w / 2 - 0.002, 0, -1, L * 0.5, 0.09, 'Glass')
    m.box(0.03, 0.05, w * 0.7, x + L / 2 + 0.01, 0.1, 0, 'MetalDark')
def wheels2(m, xs, r=0.075, w=0.34):
    for x in xs:
        for s in (-1, 1): m.hcyl(r, 0.06, x, r, s * (w / 2 - 0.02), 'Tire', seg=12, axis='z'); m.hcyl(r * 0.55, 0.014, x, r, s * (w / 2 + 0.012), 'Rim', seg=8, axis='z')
@model('v_truck')
def v_truck2(m):  # 탑차
    cab(m, 0.45, 0.34, 0.4, 'Paint'); m.box(0.78, 0.44, 0.36, -0.14, 0.1, 0, 'White'); m.box(0.78, 0.05, 0.365, -0.14, 0.42, 0, 'Paint')
    m.box(0.012, 0.36, 0.3, -0.535, 0.14, 0, 'Concrete'); wheels2(m, (0.45, -0.1, -0.36)); lights(m, 1.2, 0.14, 0.34)
@model('v_bus')
def v_bus2(m):  # 시내버스
    L = 1.04
    m.prism([(-L / 2, 0.05), (L / 2, 0.05), (L / 2, 0.42), (L / 2 - 0.03, 0.45), (-L / 2, 0.45)], 0.36, 0.35, 0, 0, 0, 'Green')
    m.quad(0.0, 0.31, 0.181, 0, 1, L * 0.9, 0.13, 'GlassLit'); m.quad(0.0, 0.31, -0.181, 0, -1, L * 0.9, 0.13, 'GlassLit'); m.box(0.012, 0.22, 0.3, L / 2 + 0.002, 0.2, 0, 'Glass')
    m.box(L, 0.025, 0.365, 0, 0.2, 0, 'White'); m.box(0.3, 0.06, 0.24, -0.15, 0.45, 0, 'Concrete'); m.box(0.02, 0.05, 0.25, L / 2 + 0.005, 0.38, 0, 'Sign_Yellow')
    for x in (-0.32, 0.34):
        for s in (-1, 1): m.hcyl(0.075, 0.06, x, 0.075, s * 0.16, 'Tire', seg=12, axis='z')
    m.box(0.02, 0.04, 0.07, L / 2 + 0.005, 0.12, 0.12, 'Lamp'); m.box(0.02, 0.04, 0.07, L / 2 + 0.005, 0.12, -0.12, 'Lamp')

# ---------------- new facilities & housing ----------------
@model('port_ferry')
def port_ferry(m):  # 여객선 터미널 (2x2, 물가) — 물 쪽은 +z
    m.box(3.96, 0.06, 2.2, 0, 0, -0.88, 'Paving'); m.box(3.96, 0.25, 0.25, 0, -0.19, 0.3, 'Concrete')
    m.box(2.2, 0.55, 1.0, -0.4, 0.06, -1.1, 'GlassBlue'); m.prism([(-1.15, 0.6), (1.15, 0.6), (1.0, 0.82), (-1.0, 0.82)], 1.1, 0.9, -0.4, 0, -1.1, 'White')
    m.windows(2.2, 1.0, 0.06, 1, 0.55, -0.4, -1.1, bw=0.3, style='ribbon', glass='GlassBlue', lit=0.6, pane=(1, 0.8))
    m.box(1.6, 0.14, 0.04, -0.4, 0.66, -0.58, 'Sign_Blue')
    m.box(0.25, 0.05, 1.6, 1.2, 0.0, 0.9, 'Concrete'); m.box(0.12, 0.12, 0.9, 1.2, 0.28, 0.55, 'GlassBlue'); [m.box(0.04, 0.28, 0.04, 1.2, 0.0, 0.2 + q * 0.3, 'Steel') for q in range(4)]
    # ferry
    m.prism([(-1.4, -0.32), (0.9, -0.32), (1.25, -0.1), (1.3, 0.12), (-1.4, 0.12)], 0.62, 0.66, -0.3, 0, 1.4, 'Hull2')
    m.box(2.6, 0.04, 0.68, -0.35, 0.12, 1.4, 'HullRed'); m.box(1.7, 0.22, 0.52, -0.5, 0.16, 1.4, 'White'); m.windows(1.7, 0.52, 0.16, 1, 0.22, -0.5, 1.4, bw=0.16, lit=0.5, sill=False, glass='GlassBlue')
    m.box(1.0, 0.18, 0.42, -0.4, 0.38, 1.4, 'White'); m.box(0.3, 0.12, 0.3, 0.1, 0.56, 1.4, 'GlassBlue'); m.cyl(0.08, 0.25, -0.9, 0.56, 1.4, 'HullRed', seg=10)
    for q in range(6): m.box(0.06, 0.06, 0.06, -1.5 + q * 0.5, 0.08, 0.3, 'MetalDark')
    for (x, z) in [(-1.7, -1.75), (1.7, -1.75)]: m.tree(x, z, 0.7)
@model('port_cargo')
def port_cargo(m):  # 화물항 (2x2, 물가) — 갠트리 크레인 + 컨테이너 야적장 + 화물선
    m.box(3.96, 0.06, 2.4, 0, 0, -0.78, 'Asphalt'); m.box(3.96, 0.25, 0.25, 0, -0.19, 0.42, 'Concrete')
    cols = ['Container', 'Blue', 'Green', 'Orange', 'White', 'Yellow']
    for i in range(6):
        for j in range(3):
            for k in range(1 + (i * 3 + j) % 3): m.box(0.48, 0.15, 0.2, -1.5 + i * 0.6, 0.06 + k * 0.15, -1.6 + j * 0.42, m.r.choice(cols))
    for x in (-1.0, 0.7):
        for s in (-1, 1): m.box(0.06, 1.3, 0.06, x + s * 0.3, 0.06, 0.1, 'Sign_Red'); m.box(0.06, 1.3, 0.06, x + s * 0.3, 0.06, 0.45, 'Sign_Red')
        m.box(0.7, 0.08, 0.08, x, 1.36, 0.1, 'Sign_Red'); m.box(0.08, 0.08, 1.6, x, 1.36, 0.7, 'Sign_Red'); m.box(0.18, 0.12, 0.18, x, 1.28, 0.9, 'Yellow')
    m.prism([(-1.7, -0.3), (1.4, -0.3), (1.75, 0.0), (1.8, 0.18), (-1.7, 0.18)], 0.8, 0.84, 0, 0, 1.45, 'HullRed'); m.box(3.4, 0.04, 0.84, 0, 0.18, 1.45, 'Rust')
    for i in range(5):
        for k in range(2): m.box(0.48, 0.15, 0.62, -1.2 + i * 0.52, 0.22 + k * 0.15, 1.45, m.r.choice(cols))
    m.box(0.4, 0.5, 0.7, -1.45, 0.22, 1.45, 'White'); m.box(0.42, 0.08, 0.72, -1.45, 0.62, 1.45, 'GlassBlue')
    m.box(0.6, 0.35, 0.5, 1.6, 0.06, -1.6, 'Plaster_White'); m.windows(0.6, 0.5, 0.06, 1, 0.35, 1.6, -1.6, bw=0.18, lit=0.5)
    for q in range(3): m.box(0.62, 0.22, 0.18, 1.5, 0.06, -0.6 + q * 0.3, 'White'); m.box(0.2, 0.18, 0.18, 1.86, 0.06, -0.6 + q * 0.3, 'Sign_Blue')
@model('foodmarket')
def foodmarket(m):  # 컨테이너 푸드마켓
    m.lot('PavingRed')
    cols = ['Container', 'Blue', 'Green', 'Yellow']
    for i, (x, z, ry) in enumerate([(-0.55, -0.6, 0), (0.45, -0.6, 0), (-0.75, 0.2, math.pi / 2), (0.2, -0.15, 0)]):
        m.box(0.7, 0.3, 0.3, x, 0.06, z, cols[i], ry); m.box(0.72, 0.012, 0.32, x, 0.36, z, 'White', ry)
        if ry == 0: m.quad(x, 0.2, z + 0.151, 0, 1, 0.55, 0.16, 'GlassLit'); m.box(0.6, 0.02, 0.15, x, 0.3, z + 0.22, 'Canvas')
    m.box(0.7, 0.3, 0.3, -0.2, 0.36, -0.6, 'Orange'); m.box(0.5, 0.02, 0.3, -0.2, 0.66, -0.6, 'Wood'); [m.box(0.012, 0.1, 0.3, -0.45 + q * 0.5, 0.66, -0.6, 'MetalDark') for q in range(2)]
    for (x, z, c) in [(0.55, 0.45, 'Sign_Red'), (-0.1, 0.7, 'Sign_Yellow')]:
        m.box(0.45, 0.18, 0.2, x, 0.08, z, 'White'); m.box(0.2, 0.15, 0.2, x + 0.25, 0.08, z, c); m.box(0.45, 0.06, 0.2, x, 0.26, z, c); m.quad(x - 0.05, 0.18, z + 0.101, 0, 1, 0.25, 0.08, 'GlassLit')
        m.hcyl(0.04, 0.22, x - 0.12, 0.08, z, 'Tire', axis='z'); m.hcyl(0.04, 0.22, x + 0.2, 0.08, z, 'Tire', axis='z')
    for q in range(4): x, z = -0.2 + (q % 2) * 0.45, 0.15 + (q // 2) * 0.28; m.box(0.12, 0.08, 0.12, x, 0.06, z, 'Wood'); m.cyl(0.006, 0.18, x, 0.14, z, 'White', seg=4); m.cone(0.12, 0.05, x, 0.3, z, m.r.choice(['Sign_Red', 'White', 'Sign_Green']), seg=8)
    for q in range(7): m.sphere(0.018, -0.9 + q * 0.3, 0.55, 0.92, 'Lamp', seg=5, rings=3)
    m.box(1.8, 0.004, 0.004, 0, 0.56, 0.92, 'MetalDark'); m.tree(0.85, -0.2, 0.55)
@model('safety')
def safety(m):  # 통합 안전센터 (소방·경찰·구급)
    m.lot('Concrete')
    m.box(1.3, 0.62, 0.85, -0.25, 0.06, -0.45, 'BrickTan'); m.windows(1.3, 0.85, 0.36, 1, 0.3, -0.25, -0.45, bw=0.25, lit=0.5, sides=(0, 1, 1, 1))
    for k, c in enumerate(['Sign_Red', 'Sign_Red', 'Sign_Blue']): m.box(0.34, 0.3, 0.02, -0.7 + k * 0.42, 0.06, -0.02, 'MetalDark' if k < 2 else 'Glass'); m.box(0.36, 0.05, 0.03, -0.7 + k * 0.42, 0.36, -0.01, c)
    m.box(1.0, 0.12, 0.03, -0.25, 0.48, -0.01, 'White'); m.box(0.12, 0.12, 0.031, -0.25, 0.48, 0.0, 'Sign_Red')
    m.box(0.32, 1.1, 0.32, 0.65, 0.06, -0.6, 'BrickTan'); m.box(0.36, 0.06, 0.36, 0.65, 1.16, -0.6, 'Concrete'); m.box(0.2, 0.15, 0.02, 0.65, 0.9, -0.43, 'Sign_Red')
    m.box(0.62, 0.18, 0.3, -0.62, 0.06, 0.45, 'Sign_Red'); m.box(0.2, 0.16, 0.3, -0.25, 0.06, 0.45, 'Sign_Red'); m.box(0.12, 0.08, 0.28, -0.24, 0.16, 0.45, 'Glass'); m.box(0.5, 0.02, 0.1, -0.68, 0.25, 0.45, 'Steel')
    m.car(0.2, 0.55, 0, 'CarWhite'); m.box(0.08, 0.03, 0.16, 0.18, 0.39, 0.55, 'LightBlue')
    m.box(0.5, 0.25, 0.28, 0.65, 0.06, 0.45, 'White'); m.box(0.5, 0.05, 0.285, 0.65, 0.18, 0.45, 'Sign_Red'); m.box(0.1, 0.03, 0.14, 0.65, 0.31, 0.45, 'LightRed')
    m.cyl(0.006, 0.6, 0.95, 0.06, 0.1, 'Metal', seg=4); m.box(0.14, 0.08, 0.004, 1.02, 0.56, 0.1, 'Sign_Blue')
@model('bikepark')
def bikepark(m):  # 자전거 보관소 (지붕 있는 거치대)
    m.lot('Paving')
    for row in (-0.45, 0.35):
        m.box(1.6, 0.03, 0.55, 0, 0.62, row, 'GlassRail'); [m.cyl(0.02, 0.56, x, 0.06, row - 0.22, 'Steel', seg=6) for x in (-0.75, 0, 0.75)]
        m.box(1.6, 0.02, 0.04, 0, 0.6, row - 0.26, 'Sign_Green')
        for q in range(10):
            x = -0.72 + q * 0.16; c = m.r.choice(['Red', 'Blue', 'MetalDark', 'Green', 'White', 'Yellow'])
            m.hcyl(0.05, 0.008, x, 0.11, row - 0.08, 'Tire', seg=10, axis='x'); m.hcyl(0.05, 0.008, x, 0.11, row + 0.12, 'Tire', seg=10, axis='x')
            m.box(0.008, 0.06, 0.2, x, 0.13, row + 0.02, c); m.box(0.01, 0.01, 0.07, x, 0.22, row - 0.06, 'MetalDark')
    m.box(0.25, 0.4, 0.1, 0.8, 0.06, 0.85, 'Sign_Green'); m.box(0.16, 0.12, 0.02, 0.8, 0.3, 0.9, 'White')
@model('res2e')
def res2e(m):  # 연립 타운하우스 (3세대)
    m.lot('Lawn')
    for k, (col, roof) in enumerate([('BrickTan', 'Roof_Slate'), ('Plaster_White', 'Roof_Slate'), ('Brick', 'Roof_Slate')]):
        x = -0.62 + k * 0.62
        m.box(0.6, 0.95, 0.9, x, 0.06, -0.3, col); m.windows(0.6, 0.9, 0.06, 3, 0.31, x, -0.3, bw=0.28, lit=0.45, sides=(1, 0, 0, 0))
        m.box(0.6, 0.05, 0.92, x, 1.01, -0.3, 'Concrete'); m.box(0.2, 0.35, 0.03, x + 0.12, 0.06, 0.16, 'WoodDark'); m.box(0.26, 0.03, 0.12, x + 0.12, 0.4, 0.2, 'Concrete')
        m.box(0.5, 0.02, 0.4, x, 0.06, 0.55, 'Paving'); m.box(0.6, 0.1, 0.02, x, 0.06, 0.94, 'Hedge')
@model('res3e')
def res3e(m):  # 상가주택형 근린 주거 (1층 가게 + 위층 집)
    m.lot('Paving')
    m.box(1.7, 0.4, 1.1, 0, 0.06, -0.3, 'ConcreteDark'); m.quad(0, 0.25, 0.251, 0, 1, 1.5, 0.3, 'GlassLit')
    for k, c in enumerate(['Sign_Red', 'Sign_Green', 'Sign_Blue']): m.box(0.5, 0.03, 0.16, -0.55 + k * 0.55, 0.42, 0.33, c); m.box(0.45, 0.08, 0.02, -0.55 + k * 0.55, 0.44, 0.26, 'Sign_White')
    m.box(1.6, 1.2, 1.0, 0, 0.46, -0.32, 'Plaster_Cream'); m.windows(1.6, 1.0, 0.46, 4, 0.3, 0, -0.32, bw=0.32, lit=0.45)
    m.box(1.66, 0.06, 1.06, 0, 1.66, -0.32, 'Concrete')
