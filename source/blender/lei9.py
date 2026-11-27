# ============ 레저·관광 9종: 사용자 3D 참조 JSON(원시 도형 + mesh) → 게임 모델 + 회전 부품 ============
# uses _prim / _fix_winding from land14.py
_LEI = {m['id']: m for m in _json.load(open('/home/claude/lei/lei.json'))['models']}
_lib.PALETTE.update({'Plaster_Wood': (0xcf9b66, 0.8, 0), 'Turf_Light': (0xb3db5f, 0.95, 0), 'Snow2': (0xf2f7fb, 0.6, 0)})
LECOL = {'#b47d45': 'Wood_Warm', '#344454': 'LM_Tile', '#79b9d3': 'GlassBlue', '#438b48': 'Leaf', '#e75540': 'Red_Accent', '#f4bf36': 'Barrier_Y', '#f0e2c7': 'Stone_Cream',
         '#287bb5': 'Roof_Blue', '#36aaca': 'Water_Pool', '#d9ccb1': 'Paving_Sand', '#eac28b': 'Sand', '#316d4d': 'LeafDark', '#3c8154': 'LeafDark', '#4c9560': 'LeafDark',
         '#a6aaa7': 'Paving', '#279b8a': 'Teal_Panel', '#83b64e': 'Lawn', '#b8b8ae': 'Granite', '#a5e5f0': 'Fountain_Jet', '#f5f4ec': 'LM_White', '#c79663': 'Plaster_Wood',
         '#d6a16b': 'Plaster_Wood', '#9ed34f': 'Turf', '#b8df60': 'Turf_Light', '#e9f3fa': 'Snow2', '#f1f7fb': 'Snow2', '#ee8337': 'Orange', '#777f83': 'Asphalt', '#95c85a': 'Lawn'}
def _lemat(p):
    n = p['name']
    if '줄기' in n: return 'Trunk'
    if '보행로' in n: return 'Paving_Sand' if p['color'] != '#a6aaa7' else 'Paving'
    return LECOL.get(p['color'], 'LM_Concrete')
LEMAP = [('equestrian', 'le_horse', 2), ('golf', 'le_golf', 3), ('ski', 'le_ski', 3), ('camp', 'le_camp', 2), ('waterpark', 'le_water', 2),
         ('amusement', 'le_theme', 3), ('marina', 'le_marina', 2), ('paragliding', 'le_para', 1), ('container_market', 'le_market', 2)]
LESCALE = {}
LE_ANIM_PART = {'amusement': lambda n: n in ('관람차 림', '관람차 스포크', '관람차 객실') or (n.startswith('회전목마') and n != '회전목마 플랫폼')}

def _le_part_verts(p, lite=False):
    if p['type'] == 'mesh':
        V = [tuple(v) for v in p['vertices']]; F = [tuple(f) for f in p['faces']]
        c = [sum(v[i] for v in V) / len(V) for i in range(3)]
        F2 = []
        for f in F:   # outward from mesh centroid
            a, b, cc = V[f[0]], V[f[1]], V[f[2]]
            u = [b[i] - a[i] for i in range(3)]; w = [cc[i] - a[i] for i in range(3)]
            nrm = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
            fc = [sum(V[k][i] for k in f) / len(f) for i in range(3)]
            F2.append(f if sum(nrm[i] * (fc[i] - c[i]) for i in range(3)) >= 0 else tuple(reversed(f)))
        return V, F2
    V, F = _prim(p, lite)
    if not V: return V, F
    if p['type'] == 'torus':
        F = _fix_winding([(0, 0, 0)] + V, [tuple(i + 1 for i in f) for f in F]); F = [tuple(i - 1 for i in f) for f in F]
    else: F = _fix_winding(V, F)
    return V, F

def _le_xform(p, V, s, flip, origin=(0, 0, 0), y0=0.06):
    rx, ry, rz = p.get('rotationX', 0), p.get('rotationY', 0), p.get('rotationZ', 0)
    px, py, pz = p['position']; out = []
    for (x, y, z) in V:
        if rx: y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
        if ry: x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
        if rz: x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
        X, Y, Z = x + px - origin[0], y + py - origin[1], z + pz - origin[2]
        if flip: X, Z = -X, -Z
        out.append((X * s, y0 + Y * s, Z * s))
    return out

def le_model(m, lid, tiles):
    D = _LEI[lid]; fw, fd = D['footprint']; half = tiles - 0.02
    s = half / (max(fw, fd) / 2); LESCALE[lid] = s
    flip = lid == 'marina'                                 # 바다(-z)를 게임의 물 쪽(+z)으로
    P = D['parts']; base = P[0]
    if lid == 'marina':   # 땅 쪽(−z) 절반만 바닥판 — 물 쪽은 실제 물 타일이 보이게
        m.box(2 * (tiles - 0.01), 0.06, tiles - 0.01, 0, 0, -(tiles - 0.01) / 2, _lemat(base)); m.box(2 * (tiles - 0.01), 0.4, 0.16, 0, -0.34, -0.08, 'Concrete')
    else: m.box(2 * (tiles - 0.01), 0.06, 2 * (tiles - 0.01), 0, 0, 0, _lemat(base))
    drop = LE_ANIM_PART.get(lid)
    for p in P[1:]:
        if drop and drop(p['name']): continue
        if lid == 'marina' and p['name'] == '바다': continue          # 실제 물 타일이 보이게
        V, F = _le_part_verts(p, lite=True)
        if not V: continue
        W = _le_xform(p, V, s, flip)
        if lid == 'marina' and -p['position'][2] * s > 0.02:          # 물 위 부두·요트는 수면(y=-0.16) 높이로
            W = [(x, y - 0.17, z) for (x, y, z) in W]
        m._add(W, F, _lemat(p), smooth=(p['type'] == 'ellipsoid'))
    if 'LEDETAIL' in globals() and lid in LEDETAIL: LEDETAIL[lid](_SL(m, s, flip), m, s)

# 놀이공원 회전 부품: 관람차(림·스포크·객실), 회전목마(지붕·축·기둥) — 원점 = 회전 중심
def theme_wheel(m):
    s = LESCALE['amusement']; hub = (9, 7.6, -12)
    for p in _LEI['amusement']['parts']:
        if p['name'] in ('관람차 림', '관람차 스포크', '관람차 객실'):
            V, F = _le_part_verts(p); m._add(_le_xform(p, V, s, False, origin=hub, y0=0), F, _lemat(p))
def theme_carousel(m):
    s = LESCALE['amusement']; c = (9, 0.6, 1)
    for p in _LEI['amusement']['parts']:
        if p['name'].startswith('회전목마') and p['name'] != '회전목마 플랫폼' and p['position'][0] > 0:
            V, F = _le_part_verts(p); m._add(_le_xform(p, V, s, False, origin=c, y0=0), F, _lemat(p))
    for i in range(6):                                     # 목마
        a = i / 6 * 2 * math.pi + 0.5; r = 2.2 * s
        m.box(0.7 * s, 0.5 * s, 0.25 * s, math.cos(a) * r, 0.9 * s, math.sin(a) * r, ['LM_White', 'Barrier_Y', 'Red_Accent'][i % 3], -a + math.pi / 2)
        m.box(0.2 * s, 0.4 * s, 0.2 * s, math.cos(a) * r + math.cos(a - math.pi / 2) * 0.3 * s, 1.3 * s, math.sin(a) * r + math.sin(a - math.pi / 2) * 0.3 * s, 'LM_White')

for _lid, _name, _t in LEMAP:
    def _mkle(lid=_lid, name=_name, t=_t):
        def fn(m): le_model(m, lid, t)
        fn.__name__ = 'lei_' + name; HERO.add(name); model(name)(fn)
    _mkle()
for _n, _f in (('le_theme_wheel', theme_wheel), ('le_theme_carousel', theme_carousel)): HERO.add(_n); model(_n)(_f)

def lei_anim_info():
    s = LESCALE['amusement']
    return {'wheel': [round(9 * s, 4), round(0.06 + 7.6 * s, 4), round(-12 * s, 4)], 'car': [[round(x * s, 4), round(0.06 + 0.6 * s, 4), round(1 * s, 4)] for x in (-9, 9)]}
