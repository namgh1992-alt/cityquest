# ============ 랜드마크 8종: 사용자 JSON(vertices/faces/color) 폴리곤 → 게임 모델 + 세부 장식 + 회전/애니메이션 부품 ============
# JSON: right-handed, X right, Y up, Z front; faces = polygon vertex indices; base part = ground slab (-0.5..0)
import json as _json
import lib as _lib
_LM = {a['id']: a for a in _json.load(open('/mnt/user-data/uploads/33eacc2c-city_transport_landmarks_20.json'))['assets']}
_lib.PALETTE.update({
    'LM_Stone': (0xc9c3b5, 0.9, 0), 'LM_StoneDark': (0xa39d90, 0.9, 0), 'LM_Red': (0xc8473f, 0.6, 0), 'LM_Tile': (0x39495a, 0.7, 0.1), 'LM_White': (0xf1f3f2, 0.5, 0.1),
    'LM_Steel': (0x637789, 0.45, 0.6), 'LM_Gold': (0xe5b74f, 0.35, 0.7), 'LM_Wood': (0xb98249, 0.75, 0), 'LM_Rock': (0x9f9b92, 0.95, 0), 'LM_Lime1': (0xc4b8a3, 0.95, 0),
    'LM_Lime2': (0xb5ac9a, 0.95, 0), 'LM_Lime3': (0xd5cbb7, 0.95, 0), 'LM_Concrete': (0xd5dbe0, 0.8, 0), 'LM_Flower_P': (0xe66d91, 0.8, 0), 'LM_Flower_Y': (0xf8cc52, 0.8, 0),
    'LM_Flower_V': (0xc48ae0, 0.8, 0), 'Fountain_Jet': (0x91e7fa, 0.1, 0.1), 'Fountain_LED': (0x397ca7, 0.3, 0.2), 'Fountain_Water': (0x379ecb, 0.05, 0.2), 'Banner_Red': (0xb3302b, 0.7, 0),
})
LMCOL = {'#c9c3b5': 'LM_Stone', '#65b4d1': 'GlassBlue', '#c8473f': 'LM_Red', '#39495a': 'LM_Tile', '#e5b74f': 'LM_Gold', '#f1f3f2': 'LM_White', '#637789': 'LM_Steel',
         '#d5dbe0': 'LM_Concrete', '#a1c77c': 'Lawn', '#9f9b92': 'LM_Rock', '#b98249': 'LM_Wood', '#8de0f6': 'Fountain_Jet', '#91e7fa': 'Fountain_Jet', '#379ecb': 'Fountain_Water',
         '#397ca7': 'Fountain_LED', '#73a85e': 'Leaf', '#e66d91': 'LM_Flower_P', '#f8cc52': 'LM_Flower_Y', '#c48ae0': 'LM_Flower_V', '#c4b8a3': 'LM_Lime1', '#b5ac9a': 'LM_Lime2', '#d5cbb7': 'LM_Lime3'}
# (json id, game model, tiles, max height in game units)
LMAP = [('old_gate', 'lm_gate', 1, 1.6), ('pagoda', 'lm_pagoda', 1, 2.2), ('lighthouse', 'lm_lighthouse', 1, 2.6), ('ferris_wheel', 'lm_wheel', 2, 3.8),
        ('summit_observatory', 'lm_observ', 1, 1.5), ('music_fountain', 'lm_fountain', 2, 1.6), ('windmill_hill', 'lm_windmill', 1, 1.4), ('limestone_cave', 'lm_cave', 1, 1.0)]
LMSCALE = {}

def _orient(V, F):
    """outward winding relative to the part centroid (parts are convex pieces); thin/flat parts keep both sides."""
    c = [sum(v[i] for v in V) / len(V) for i in range(3)]
    ext = [max(v[i] for v in V) - min(v[i] for v in V) for i in range(3)]
    flat = min(ext) < 0.02 * max(ext) + 1e-6
    out = []
    for f in F:
        if len(f) < 3: continue
        a, b, cc = V[f[0]], V[f[1]], V[f[2]]
        u = [b[i] - a[i] for i in range(3)]; w = [cc[i] - a[i] for i in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        fc = [sum(V[k][i] for k in f) / len(f) for i in range(3)]
        d = sum(n[i] * (fc[i] - c[i]) for i in range(3))
        if flat: out.append(tuple(f)); out.append(tuple(reversed(f)))
        else: out.append(tuple(f) if d >= 0 else tuple(reversed(f)))
    return out

class _S:
    """draw helpers in JSON meters, converted to game units (scale s, ground at y=0.06)."""
    def __init__(self, m, s): self.m, self.s = m, s
    def P(self, x, y, z): return (x * self.s, 0.06 + y * self.s, z * self.s)
    def box(self, w, h, d, x, y, z, mat, ry=0): s = self.s; self.m.box(w * s, h * s, d * s, x * s, 0.06 + y * s, z * s, mat, ry)
    def cyl(self, r, h, x, y, z, mat, seg=10, r2=None): s = self.s; self.m.cyl(r * s, h * s, x * s, 0.06 + y * s, z * s, mat, seg=seg, r2=(r2 * s if r2 is not None else None))
    def cone(self, r, h, x, y, z, mat, seg=8): s = self.s; self.m.cone(r * s, h * s, x * s, 0.06 + y * s, z * s, mat, seg=seg)
    def sphere(self, r, x, y, z, mat, seg=8, rings=5, sy=1): s = self.s; self.m.sphere(r * s, x * s, 0.06 + y * s, z * s, mat, seg=seg, rings=rings, sy=sy, smooth=False)
    def beam(self, a, b, t, mat): self.m.beam(self.P(*a), self.P(*b), t * self.s, mat)
    def tree(self, x, z, h, kind='round', y=0): self.m.tree(x * self.s, z * self.s, h * self.s, kind, y=0.06 + y * self.s)

def _parts(aid, keep=None, drop=None):
    for p in _LM[aid]['parts']:
        n = p['name']
        if n == 'base': continue
        if keep and not keep(n): continue
        if drop and drop(n): continue
        yield p

def _emit(m, p, s, off=(0, 0, 0), mat=None, y0=0.06):
    V = [((v[0] - off[0]) * s, y0 + (v[1] - off[1]) * s, (v[2] - off[2]) * s) for v in p['vertices']]
    F = _orient(p['vertices'], [list(f) for f in p['faces']])
    mm = mat or LMCOL.get(p['color'], 'LM_Stone')
    if mm == 'GlassBlue' and (hash(p['name']) % 3 == 0): mm = 'GlassBlueLit'
    m._add(V, F, mm)

def _bb(aid, pref):
    P = [v for p in _LM[aid]['parts'] if p['name'].startswith(pref) for v in p['vertices']]
    return [min(v[i] for v in P) for i in range(3)], [max(v[i] for v in P) for i in range(3)]

def _scale(aid, tiles, hmax):
    b = _LM[aid]['bounds']; half = max(abs(b['min'][0]), b['max'][0], abs(b['min'][2]), b['max'][2])
    s = min((0.97 if tiles == 1 else 1.96) / half, hmax / b['max'][1]); LMSCALE[aid] = s; return s

ANIM_PARTS = {'ferris_wheel': lambda n: n in ('rim', 'spoke', 'hub') or n.startswith('gondola'), 'windmill_hill': lambda n: n in ('rotor hub', 'blade spar', 'blade sail'),
              'music_fountain': lambda n: n == 'water jet'}

def lm_static(m, aid, tiles, hmax):
    s = _scale(aid, tiles, hmax); S = _S(m, s)
    half = 0.98 if tiles == 1 else 1.98
    base = _LM[aid]['parts'][0]
    m.box(2 * half, 0.06, 2 * half, 0, 0, 0, LMCOL.get(base['color'], 'Paving'))
    drop = ANIM_PARTS.get(aid)
    for p in _parts(aid, drop=drop): _emit(m, p, s)
    DETAIL[aid](S, m)

# ------------------------------------------------ 세부 장식 (JSON 좌표계, m 단위)
def d_gate(S, m):
    (x0, y0, z0), (x1, y1, z1) = _bb('old_gate', 'upper wall')
    for sx in (-1, 1):                                   # 붉은 깃발 + 문양
        S.box(1.3, 3.2, 0.08, sx * 4.6, 2.2, z1 + 0.06, 'Banner_Red'); S.box(0.7, 0.7, 0.1, sx * 4.6, 4.1, z1 + 0.07, 'LM_Gold')
        S.box(1.5, 0.12, 0.12, sx * 4.6, 5.45, z1 + 0.1, 'LM_Wood')
    S.box(1.6, 1.2, 0.15, 0, y0 - 1.0, z1 + 0.05, 'LM_Tile'); S.box(1.1, 0.8, 0.17, 0, y0 - 0.8, z1 + 0.06, 'LM_Gold')   # 현판
    for pref in ('timber pavilion', 'upper pavilion'):   # 단청 띠
        (a0, b0, c0), (a1, b1, c1) = _bb('old_gate', pref)
        S.box(a1 - a0 + 0.1, 0.35, c1 - c0 + 0.1, (a0 + a1) / 2, b1 - 0.45, (c0 + c1) / 2, 'Dancheong')
        S.box(a1 - a0 + 0.12, 0.12, c1 - c0 + 0.12, (a0 + a1) / 2, b1 - 0.1, (c0 + c1) / 2, 'DanBlue')
        n = max(3, int((a1 - a0) / 1.2))
        for i in range(n + 1):
            x = a0 + 0.15 + (a1 - a0 - 0.3) * i / n
            for z in (c0 - 0.02, c1 + 0.02): S.cyl(0.16, b1 - b0 - 0.5, x, b0, z, 'RedPillar', seg=8)
    for pref in ('lower tiled roof', 'upper tiled roof'):  # 용마루 끝 장식
        (a0, b0, c0), (a1, b1, c1) = _bb('old_gate', pref)
        S.box(a1 - a0 - 1.0, 0.35, 0.5, (a0 + a1) / 2, b1 - 0.1, (c0 + c1) / 2, 'LM_Tile')
        for sx in (a0 + 0.5, a1 - 0.5): S.cone(0.25, 0.9, sx, b1 - 0.1, (c0 + c1) / 2, 'LM_Gold', seg=6)
    for q in range(1, 6):                                # 돌 줄눈
        S.box(x1 - x0 + 0.02, 0.06, 0.04, (x0 + x1) / 2, q * (y0 / 6), z1 + 0.02, 'LM_StoneDark')
    for sx in (-1, 1):                                   # 측면 계단
        for k in range(8): S.box(1.4, 0.55 * (k + 1), 0.7, sx * 7.6, 0, z0 + 0.4 + k * 0.7, 'LM_Stone')
def d_pagoda(S, m):
    (x0, y0, z0), (x1, y1, z1) = _bb('pagoda', 'upper plinth')
    for k in range(4): S.box(2.4, 0.35 * (k + 1), 0.6, 0, 0, z1 + 1.8 - k * 0.6, 'LM_Stone')   # 앞 계단
    for i in range(9):                                   # 돌난간
        for side in range(4):
            a = side * math.pi / 2; u = x0 + (x1 - x0) * i / 8
            px, pz = (u, z1) if side == 0 else (u, z0) if side == 1 else (x0, u) if side == 2 else (x1, u)
            if side == 0 and abs(u) < 1.4: continue
            S.box(0.25, 1.0, 0.25, px, y1, pz, 'LM_StoneDark')
    for (a, b) in [((x0, z1), (-1.4, z1)), ((1.4, z1), (x1, z1)), ((x0, z0), (x1, z0)), ((x0, z0), (x0, z1)), ((x1, z0), (x1, z1))]:
        S.beam((a[0], y1 + 0.9, a[1]), (b[0], y1 + 0.9, b[1]), 0.16, 'LM_StoneDark')
    for p in _LM['pagoda']['parts']:                     # 옥개석 모서리 풍경(작은 종)
        if p['name'] != 'eave slab': continue
        xs = [v[0] for v in p['vertices']]; ys = [v[1] for v in p['vertices']]; zs = [v[2] for v in p['vertices']]
        for (x, z) in [(min(xs), min(zs)), (max(xs), min(zs)), (min(xs), max(zs)), (max(xs), max(zs))]:
            S.cone(0.14, 0.32, x * 0.97, min(ys) - 0.35, z * 0.97, 'LM_Gold', seg=6)
    for (x, z) in [(-3.9, 3.9), (3.9, 3.9), (-3.9, -3.9), (3.9, -3.9)]: S.tree(x, z, 3.2, 'pine')
def d_lighthouse(S, m):
    for k, y in enumerate((5.0, 9.0, 13.0)):             # 창문(아치)
        r = 2.55 - y * 0.06
        S.box(0.6, 0.9, 0.1, 0, y, r, 'LM_Tile'); S.cyl(0.3, 0.1, 0, y + 0.9, r, 'LM_Tile', seg=8)
        S.box(0.7, 0.1, 0.18, 0, y - 0.05, r + 0.02, 'LM_White')
    (a0, b0, c0), (a1, b1, c1) = _bb('lighthouse', 'entry door')
    S.box(a1 - a0 + 0.4, 0.25, 0.3, (a0 + a1) / 2, b1, c1, 'LM_White')
    for k in range(4): S.box(2.2, 0.25 * (k + 1), 0.45, 0, 0, c1 + 1.5 - k * 0.45, 'LM_Stone')   # 계단
    S.sphere(0.55, 0, 17.4, 0, 'Lamp', seg=10, rings=6)  # 등불
    S.cone(0.35, 0.7, 0, 19.95, 0, 'LM_Red', seg=8); S.sphere(0.18, 0, 20.65, 0, 'LM_Gold')
    for (x, z) in [(-3.6, 3.4), (3.6, 3.2)]: S.box(0.9, 0.5, 0.9, x, 0, z, 'LM_Rock')
def d_wheel(S, m):
    (a0, b0, c0), (a1, b1, c1) = _bb('ferris_wheel', 'terminal')
    for x in (-8, -4, 4, 8): S.box(1.6, 0.45, 0.6, x, 0, c1 + 1.6, 'LM_Wood'); S.box(1.6, 0.6, 0.12, x, 0.45, c1 + 1.35, 'LM_Wood')
    for x in (-12.5, 12.5): S.cyl(0.08, 4.2, x, 0, 6.5, 'LM_Steel', seg=6); S.box(0.6, 1.6, 0.05, x + 0.35, 2.4, 6.5, 'Banner_Red')
    for x in (-11.5, 11.5): S.tree(x, -6, 3.5); S.tree(x, 3.5, 3.2)
    S.box(3.0, 2.2, 2.0, 9.5, 0, -5.5, 'LM_White'); S.box(2.0, 0.8, 0.1, 9.5, 1.2, -4.45, 'GlassBlueLit'); S.box(3.3, 0.25, 2.3, 9.5, 2.2, -5.5, 'LM_Red')   # 매표소
def d_observ(S, m):
    for (x, z) in [(-5.8, 4.5), (5.6, 4.8), (-6, -5), (6, -4.6), (0, -6.4), (-3.5, 6.2), (3.6, 6.0)]: S.tree(x, z, 3.0, 'round')
    (a0, b0, c0), (a1, b1, c1) = _bb('summit_observatory', 'roof')
    S.cyl(0.08, 1.8, 0, b1, 0, 'LM_Steel', seg=6); S.sphere(0.25, 0, b1 + 1.8, 0, 'LM_Red')
    (a0, b0, c0), (a1, b1, c1) = _bb('summit_observatory', 'octagonal deck')
    for i in range(8):                                    # 유리 난간
        a = i / 8 * 2 * math.pi + math.pi / 8; r = (a1 - a0) / 2 - 0.15
        S.box(2.0, 0.9, 0.06, math.cos(a) * r, b1, math.sin(a) * r, 'GlassRail', -a + math.pi / 2)
def d_fountain(S, m):
    for i in range(12):                                   # 바닥 조명 링
        a = i / 12 * 2 * math.pi; S.box(0.5, 0.06, 0.5, math.cos(a) * 6.4, 0.32, math.sin(a) * 6.4, 'LightBlue')
    for a in (0.6, 2.0, 3.6, 5.2):                        # 벤치
        S.box(2.2, 0.45, 0.7, math.cos(a) * 8.2, 0, math.sin(a) * 8.2, 'LM_Wood', -a + math.pi / 2)
    for (x, z) in [(-8.5, -8.5), (8.5, -8.5), (-8.5, 8.5), (8.5, 8.5)]:
        S.cyl(0.1, 4.5, x, 0, z, 'LM_Steel', seg=6); S.box(0.5, 0.35, 0.5, x, 4.5, z, 'Lamp'); S.box(0.06, 1.8, 0.7, x + 0.3, 2.4, z, 'LM_Flower_V')
    for x in (-7.2, 7.2): S.box(0.9, 2.2, 0.9, x, 0, -7.2, 'LM_Tile'); S.cyl(0.3, 0.05, x, 1.4, -6.74, 'LM_Steel', seg=10)   # 스피커
def d_windmill(S, m):
    (a0, b0, c0), (a1, b1, c1) = _bb('windmill_hill', 'windmill masonry')
    yb = b0 + (b1 - b0) * 0.45; r = (a1 - a0) / 2 + 0.7
    S.cyl(r, 0.18, 0, yb, 0, 'LM_Wood', seg=16)           # 회랑(발코니)
    for i in range(16):
        a = i / 16 * 2 * math.pi; S.box(0.08, 0.8, 0.08, math.cos(a) * (r - 0.05), yb, math.sin(a) * (r - 0.05), 'LM_Wood')
    for k, y in enumerate((b0 + 1.5, yb + 1.2)):          # 창문
        for a in (0.0, 1.6, -1.6):
            rr = (a1 - a0) / 2 * (1 - 0.08 * k) + 0.02
            S.box(0.6, 0.8, 0.08, math.sin(a) * rr, y, math.cos(a) * rr, 'LM_Tile', a)
    for i in range(18):                                   # 울타리
        a = i / 18 * 2 * math.pi; S.box(0.12, 0.8, 0.12, math.cos(a) * 9.0, 0, math.sin(a) * 9.0, 'LM_Wood')
def d_cave(S, m):
    for (x, y, z, h) in [(-3.0, 6.3, -2.0, 1.4), (2.6, 6.1, -3.2, 1.1), (-0.8, 6.6, -4.5, 1.6), (4.4, 5.0, 0.4, 0.9), (-4.6, 5.0, 0.8, 1.0), (1.0, 6.5, 1.2, 1.2)]:   # 종유석 추가
        S.m.cyl(0.012, h * S.s, x * S.s, 0.06 + (y - h) * S.s, z * S.s, 'LM_Lime3', seg=7, r2=0.3 * S.s)
    for (x, z, h) in [(-2.4, -3.5, 1.2), (3.2, -2.2, 0.9), (-4.5, -1.4, 0.7), (1.6, -5.2, 1.4), (5.0, -4.2, 0.8)]:          # 석순 추가
        S.cone(0.35, h, x, 0, z, 'LM_Lime1', seg=7)
    for (x, z) in [(-1.5, -2.5), (2.0, -4.0), (-3.0, -5.0)]: S.sphere(0.25, x, 0.4, z, 'Lamp', seg=6, rings=4)   # 동굴 조명
    S.box(2.6, 1.3, 0.15, 6.0, 0.4, 7.2, 'LM_Wood'); S.box(2.2, 0.9, 0.17, 6.0, 0.6, 7.21, 'Sign_Green'); S.cyl(0.08, 0.5, 5.0, 0, 7.2, 'LM_Wood'); S.cyl(0.08, 0.5, 7.0, 0, 7.2, 'LM_Wood')
    (a0, b0, c0), (a1, b1, c1) = _bb('limestone_cave', 'walkway')
    for z in range(int(c0), int(c1) + 1, 2):              # 데크 난간
        for x in (a0, a1): S.box(0.1, 1.0, 0.1, x, b1, z, 'LM_Wood')
    S.beam((a0, b1 + 1.0, c0), (a0, b1 + 1.0, c1), 0.08, 'LM_Wood'); S.beam((a1, b1 + 1.0, c0), (a1, b1 + 1.0, c1), 0.08, 'LM_Wood')
    for (x, z) in [(-9, 6), (9, 6.5), (-9.5, -2), (9.5, -1)]: S.box(1.6, 1.0, 1.3, x, 0, z, 'LM_Rock')
DETAIL = {'old_gate': d_gate, 'pagoda': d_pagoda, 'lighthouse': d_lighthouse, 'ferris_wheel': d_wheel, 'summit_observatory': d_observ,
          'music_fountain': d_fountain, 'windmill_hill': d_windmill, 'limestone_cave': d_cave}

# ------------------------------------------------ 회전/애니메이션 부품 (원점 = 회전 중심, 게임 단위)
def wheel_rot(m):
    s = LMSCALE['ferris_wheel']
    for p in _parts('ferris_wheel', keep=lambda n: n in ('rim', 'spoke', 'hub')): _emit(m, p, s, off=(0, 15, 0), y0=0)
    for i in range(20):                                   # 림 LED
        a = i / 20 * 2 * math.pi; R = 11.45 * s
        m.box(0.05, 0.05, 0.05, math.cos(a) * R, math.sin(a) * R, 1.02 * s, 'Lamp')
def wheel_gon(m):
    s = LMSCALE['ferris_wheel']; g = [p for p in _LM['ferris_wheel']['parts'] if p['name'].startswith('gondola')]
    first = [g[0], g[20], g[40]] if len(g) >= 60 else g[:3]
    gl = [p for p in g if p['name'] == 'gondola glass'][0]; c = [sum(v[i] for v in gl['vertices']) / len(gl['vertices']) for i in range(3)]
    for nm in ('gondola glass', 'gondola roof', 'gondola floor'):
        p = [q for q in g if q['name'] == nm][0]; _emit(m, p, s, off=c, y0=0)
    m.cyl(0.012, 0.08, 0, 0.6 * s, 0, 'LM_Steel', seg=5)
def windmill_rot(m):
    s = LMSCALE['windmill_hill']
    for p in _parts('windmill_hill', keep=lambda n: n in ('rotor hub', 'blade spar', 'blade sail')): _emit(m, p, s, off=(0, 6.8, 2.15), y0=0)
    for k in range(4):                                    # 날개 격자 살
        a = k * math.pi / 2 + math.pi / 4
        for q in range(1, 6):
            r = (0.9 + q * 0.75) * s; c, sn = math.cos(a), math.sin(a)
            m.beam((c * r - sn * 0.06, sn * r + c * 0.06, 0.02), (c * r + sn * 0.75 * s, sn * r - c * 0.75 * s, 0.02), 0.012, 'LM_Wood')
def fountain_jet(m):
    m.cyl(1.0, 1.0, 0, 0, 0, 'Fountain_Jet', seg=8, r2=0.55)
    m.sphere(0.6, 0, 1.0, 0, 'Fountain_Jet', seg=8, rings=4, sy=0.08, smooth=True)

def _mk20(aid, name, tiles, hmax):
    def fn(m): lm_static(m, aid, tiles, hmax)
    fn.__name__ = 'lm20_' + name; HERO.add(name); model(name)(fn)
for _a, _n, _t, _h in LMAP: _mk20(_a, _n, _t, _h)
for _n, _f in (('lm_wheel_rot', wheel_rot), ('lm_wheel_gon', wheel_gon), ('lm_windmill_rot', windmill_rot), ('lm_fjet', fountain_jet)):
    HERO.add(_n); model(_n)(_f)

# 게임에 넘길 애니메이션 배치 정보 (게임 단위, 모델 원점 기준)
def lm20_anim_info():
    sw, sm, sf = LMSCALE['ferris_wheel'], LMSCALE['windmill_hill'], LMSCALE['music_fountain']
    gl = [p for p in _LM['ferris_wheel']['parts'] if p['name'] == 'gondola glass']
    gs = [[sum(v[i] for v in p['vertices']) / len(p['vertices']) for i in range(3)] for p in gl]
    jets = []
    for p in _LM['music_fountain']['parts']:
        if p['name'] != 'water jet': continue
        V = p['vertices']; n = len(V) // 2; lo, hi = V[:n], V[n:]
        c0 = [sum(v[i] for v in lo) / n for i in range(3)]; c1 = [sum(v[i] for v in hi) / n for i in range(3)]
        r = (max(v[0] for v in lo) - min(v[0] for v in lo)) / 2
        jets.append([round(c0[0] * sf, 4), round(0.06 + c0[1] * sf, 4), round(c0[2] * sf, 4), round(c1[0] * sf, 4), round(0.06 + c1[1] * sf, 4), round(c1[2] * sf, 4), round(r * sf, 4)])
    return {'wheel': {'hub': [0, round(0.06 + 15 * sw, 4), 0], 'R': round(sum(math.hypot(g[0], g[1] - 15) for g in gs) / len(gs) * sw, 4), 'n': len(gs), 'gy': round((sum(g[1] for g in gs) / len(gs) - 15) * 0, 4)},
            'windmill': {'hub': [0, round(0.06 + 6.8 * sm, 4), round(2.15 * sm, 4)]}, 'jets': jets}
