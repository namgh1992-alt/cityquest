# ============ 조경 시설 14종: 사용자 3D 참조 JSON(원시 도형) → 게임 모델 ============
# JSON: right-handed, Y up, +Z front, position = center, size = full extents, rotations X then Y then Z (radians)
import json as _json
import lib as _lib
_lib.PALETTE.update({
    'Trunk2': (0x8a6142, 0.9, 0), 'Leaf_Mid': (0x3f7f48, 0.85, 0), 'Leaf_Light2': (0x5f954d, 0.85, 0), 'Leaf_Pine': (0x2f5c42, 0.85, 0),
    'Blossom2': (0xf0a8c2, 0.8, 0), 'Paving_Sand': (0xdcc6a0, 0.9, 0), 'Lawn_Park': (0x5aa155, 0.95, 0), 'Flower_Purple': (0xb889e4, 0.8, 0),
    'Flower_Yellow': (0xeec043, 0.8, 0), 'Metal_Park': (0x3e4f5b, 0.5, 0.5), 'Pond_Water': (0x5fb6d6, 0.05, 0.2),
})
LCOL = {'#a8764c': 'Trunk2', '#40834b': 'Leaf', '#40515d': 'Metal_Park', '#e2cba6': 'Paving_Sand', '#60964e': 'LeafLight', '#f3a9c3': 'Blossom',
        '#5ca457': 'Lawn_Park', '#71c8e5': 'Pond_Water', '#37664b': 'LeafDark', '#c08dea': 'Flower_Purple', '#f7f0e2': 'Stone_Cream', '#c4c9c7': 'Granite',
        '#f0c342': 'Flower_Yellow', '#87b765': 'Lawn', '#f6ecdb': 'Stone_Cream', '#916449': 'Wood_Warm', '#c88c55': 'Wood_Warm', '#e3e8e7': 'Plaster_Panel'}
LAND = {'forest': 'tree', 'park': 'park', 'cherry': 'tree2', 'pine': 'tree3', 'flowers': 'flower', 'fountain': 'plaza', 'pond': 'pond', 'gazebo': 'pavilion',
        'trail': 'walk', 'garden': 'garden', 'sculpture': 'statue', 'dry_fountain': 'splash', 'wetland': 'wetland', 'observatory': 'tower'}
_LD = _json.load(open('/home/claude/land/land.json'))

def _prim(p, lite):
    """unit-space vertex/face lists for one primitive (centered at origin, full size)."""
    sx, sy, sz = [v / 2 for v in p['size']]; ty = p['type']; V = []; F = []
    big = max(p['size']) > 1.2
    if ty == 'box':
        V = [(x * sx, y * sy, z * sz) for y in (-1, 1) for z in (-1, 1) for x in (-1, 1)]
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    elif ty in ('cylinder', 'cone'):
        n = p.get('segments') or (14 if big else 10)
        if lite: n = min(n, 8)
        top = 0.0 if ty == 'cone' else 1.0
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a)
            V.append((c * sx, -sy, s * sz)); V.append((c * sx * top, sy, s * sz * top))
        for i in range(n):
            j = (i + 1) % n; F.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
        F.append(tuple(2 * i for i in range(n))); 
        if ty == 'cylinder': F.append(tuple(2 * i + 1 for i in range(n - 1, -1, -1)))
        else: V.append((0, sy, 0)); k = len(V) - 1; F = [f for f in F[:-1]] + [tuple(2 * i for i in range(n))] if False else F
    elif ty == 'ellipsoid':
        seg, rings = (12, 7) if big and not lite else (8, 5) if not lite else (7, 4)
        V.append((0, -sy, 0))
        for r in range(1, rings):
            ph = -math.pi / 2 + math.pi * r / rings; cy, ry_ = math.sin(ph), math.cos(ph)
            for i in range(seg): a = 2 * math.pi * i / seg; V.append((math.cos(a) * ry_ * sx, cy * sy, math.sin(a) * ry_ * sz))
        V.append((0, sy, 0)); top = len(V) - 1
        for i in range(seg): F.append((0, 1 + i, 1 + (i + 1) % seg))
        for r in range(rings - 2):
            b0 = 1 + r * seg; b1 = b0 + seg
            for i in range(seg): j = (i + 1) % seg; F.append((b0 + i, b1 + i, b1 + j, b0 + j))
        b0 = 1 + (rings - 2) * seg
        for i in range(seg): F.append((b0 + i, top, b0 + (i + 1) % seg))
    elif ty == 'torus':
        R, rt = sx, p.get('tube', 0.1); n, k = 20, 6
        for i in range(n):
            a = 2 * math.pi * i / n
            for j in range(k):
                b = 2 * math.pi * j / k; rr = R + rt * math.cos(b)
                V.append((math.cos(a) * rr, rt * math.sin(b), math.sin(a) * rr))
        for i in range(n):
            for j in range(k):
                a0 = i * k + j; a1 = ((i + 1) % n) * k + j; b1 = ((i + 1) % n) * k + (j + 1) % k; b0 = i * k + (j + 1) % k
                F.append((a0, b0, b1, a1))
    return V, F

def _fix_winding(V, F):
    """make faces point away from the primitive center (all primitives here are convex or tori)."""
    out = []
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        cx = sum(V[i][0] for i in f) / len(f); cy = sum(V[i][1] for i in f) / len(f); cz = sum(V[i][2] for i in f) / len(f)
        out.append(f if n[0] * cx + n[1] * cy + n[2] * cz >= 0 else tuple(reversed(f)))
    return out

def land_model(m, mid, lite):
    D = next(x for x in _LD['models'] if x['id'] == mid)
    P = D['parts']; fw, fd = D['footprint']
    s = 0.97 / (max(fw, fd) / 2)
    base = P[0]
    m.box(1.96, 0.06, 1.96, 0, 0, 0, LCOL.get(base['color'], 'Lawn'))
    for p in P[1:]:
        V, F = _prim(p, lite)
        if not V: continue
        if p['type'] != 'torus': F = _fix_winding(V, F)
        else:
            F = _fix_winding([(0, 0, 0)] + V, [tuple(i + 1 for i in f) for f in F]); F = [tuple(i - 1 for i in f) for f in F]
        rx, ry, rz = p.get('rotationX', 0), p.get('rotationY', 0), p.get('rotationZ', 0)
        px, py, pz = p['position']
        W = []
        for (x, y, z) in V:
            if rx: y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
            if ry: x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
            if rz: x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
            W.append(((x + px) * s, 0.06 + (y + py) * s, (z + pz) * s))
        m._add(W, F, LCOL.get(p['color'], 'Plaster_Panel'), smooth=(p['type'] == 'ellipsoid'))

def _mkl(mid, name):
    lite = True      # 숲 타일은 지도에 많이 깔리므로 가볍게
    def fn(m): land_model(m, mid, lite)
    fn.__name__ = 'land_' + name
    HERO.add(name); model(name)(fn)
for _mid, _name in LAND.items(): _mkl(_mid, _name)
