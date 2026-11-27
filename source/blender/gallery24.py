# ============ 24 public facilities imported from the user's 6-view character-sheet meshes ============
# executed inside models.py after hero.py.  JSON axes: x right, y rear, z up, front = -Y  ->  three: (x, z, -y)
import json as _json, random as _rnd
import lib as _lib
_lib.PALETTE.update({
    'Plaster_Panel': (0xe6ebee, 0.8, 0), 'Metal_Frame': (0x8fa1aa, 0.45, 0.6), 'Stone_Cream': (0xf1eadb, 0.85, 0), 'Brick_Campus': (0xa95f50, 0.9, 0),
    'Stone_Beige': (0xe0d1b6, 0.85, 0), 'Roof_Dark': (0x3a4852, 0.75, 0.1), 'Roof_Slate': (0x4f6274, 0.7, 0.15), 'Wood_Warm': (0xb2865a, 0.75, 0),
    'Teal_Panel': (0x3f8f88, 0.55, 0.2), 'Paving_Site': (0xa6aaaf, 0.9, 0), 'Red_Accent': (0xb5443d, 0.55, 0.1), 'Roof_Blue': (0x3f68a3, 0.55, 0.25),
    'Gold_Trim': (0xc29a50, 0.45, 0.6), 'Metal_Dark': (0x31475a, 0.5, 0.5), 'Grass_Site': (0x96b583, 0.95, 0), 'Water_Pool': (0x5fa8c4, 0.05, 0.25),
})
COLMAT = {
    '#e9eef0': 'Plaster_Panel', '#95a8b1': 'Metal_Frame', '#5687a1': 'GlassBlue', '#f4eee1': 'Stone_Cream', '#ae6555': 'Brick_Campus',
    '#e5d7bf': 'Stone_Beige', '#3e4c56': 'Roof_Dark', '#536779': 'Roof_Slate', '#b78b5b': 'Wood_Warm', '#42968f': 'Teal_Panel',
    '#a9adb2': 'Paving_Site', '#6aaac3': 'Water_Pool', '#ba4942': 'Red_Accent', '#416eaa': 'Roof_Blue', '#c69d53': 'Gold_Trim',
    '#87ad75': 'Turf', '#344c60': 'Metal_Dark', '#d3b990': 'Sand', '#8fc5bb': 'Water_Pool', '#a7bc91': 'Grass_Site', '#a8c291': 'Grass_Site', '#a8bc8b': 'Grass_Site',
}
GAL = [  # (game model, json file, tiles, extra trees)
    ('middle', 1, 1, 4), ('univ', 2, 2, 8), ('library', 3, 1, 4), ('museum', 4, 1, 4), ('arts', 5, 1, 4), ('hospital', 6, 2, 8),
    ('clinic', 7, 1, 4), ('safety', 8, 1, 3), ('police', 9, 1, 3), ('fire', 10, 1, 3), ('senior', 11, 1, 5), ('play', 12, 1, 4),
    ('gym', 13, 1, 3), ('pool', 14, 1, 3), ('stadium', 15, 2, 8), ('market', 16, 1, 2), ('recycle', 17, 1, 2), ('sewage', 18, 2, 6),
    ('waterworks', 19, 1, 3), ('solar', 20, 1, 0), ('wind', 21, 1, 3), ('power', 22, 2, 4), ('pump', 23, 1, 0), ('levee', 24, 1, 0),
]
GROUND = -0.25   # top of the sheet's site plinth

def gal_model(m, idx, tiles, ntree):
    d = _json.load(open(f'/home/claude/gal/j{idx:02d}.json'))
    P = d['parts']; site = [p for p in P if p['name'].startswith('site')]
    rest = [p for p in P if not p['name'].startswith('site')]
    xs = [v[0] for p in P for v in p['vertices']]; ys = [v[1] for p in P for v in p['vertices']]
    half = 0.98 if tiles == 1 else 1.98
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    s = (half - 0.02) / max(max(xs) - cx, max(ys) - cy)
    sc = site[0]['faces'][0]['color'] if site else '#a9adb2'
    m.box(2 * half, 0.06, 2 * half, 0, 0, 0, COLMAT.get(sc, 'Paving_Site'))
    rr = _rnd.Random(idx * 7919)
    occ = set(); G = 0.25
    if idx == 21: rest = [p for p in rest if not p['name'].startswith('rotor')]   # 날개는 게임에서 회전시켜요
    for p in rest:
        fl = -1 if idx in (23, 24) else 1   # 강이 뒤쪽(+Y)에 있는 취수장·제방은 돌려서 강이 앞(+z, 게임의 물 쪽)으로 오게
        V = [(fl * (v[0] - cx) * s, 0.06 + (v[2] - GROUND) * s, -fl * (v[1] - cy) * s) for v in p['vertices']]
        byc = {}
        for f in p['faces']: byc.setdefault(f['color'], []).append(f['indices'])
        lit = 'window' in p['name'] or 'glass' in p['name'] or 'glazing' in p['name'] or 'curtain' in p['name']
        for col, F in byc.items():
            mat = COLMAT.get(col, 'Plaster_Panel')
            if mat == 'GlassBlue' and (lit or rr.random() < 0.5) and rr.random() < 0.45: mat = 'GlassBlueLit'
            if mat == 'Roof_Blue' and idx == 20: mat = 'Solar'
            m._add(V, F, mat)
        hy = max(v[1] for v in V) - min(v[1] for v in V)
        if hy > 0.04 or max(v[1] for v in V) > 0.12:      # anything standing up blocks tree spots
            x0, x1 = min(v[0] for v in V), max(v[0] for v in V); z0, z1 = min(v[2] for v in V), max(v[2] for v in V)
            for gx in range(int((x0 - 0.12) // G), int((x1 + 0.12) // G) + 1):
                for gz in range(int((z0 - 0.12) // G), int((z1 + 0.12) // G) + 1): occ.add((gx, gz))
        elif p['faces'][0]['color'] in ('#87ad75', '#6aaac3', '#8fc5bb', '#416eaa'):   # pitches / water / panels: keep clear too
            x0, x1 = min(v[0] for v in V), max(v[0] for v in V); z0, z1 = min(v[2] for v in V), max(v[2] for v in V)
            for gx in range(int(x0 // G), int(x1 // G) + 1):
                for gz in range(int(z0 // G), int(z1 // G) + 1): occ.add((gx, gz))
    # a few street trees in the free margin of the lot (front first)
    spots = []
    lim = half - 0.16
    for gx in range(int(-lim // G), int(lim // G) + 1):
        for gz in range(int(-lim // G), int(lim // G) + 1):
            x, z = gx * G + G / 2, gz * G + G / 2
            if abs(x) > lim or abs(z) > lim or (gx, gz) in occ: continue
            edge = max(abs(x), abs(z)) / half
            if edge < 0.6: continue
            spots.append((-(z > 0) - edge + rr.random() * 0.3, x, z))
    spots.sort(); placed = []
    for _, x, z in spots:
        if len(placed) >= ntree: break
        if any(abs(x - a) < 0.42 and abs(z - b) < 0.42 for a, b in placed): continue
        if abs(x) < 0.25 and z > 0: continue          # keep the main entrance open
        placed.append((x, z)); m.tree(x, z, rr.uniform(0.42, 0.55) * (1.25 if tiles == 2 else 1), rr.choice(['round', 'round', 'pine']), y=0.06)

def _mk(name, idx, tiles, ntree):
    def fn(m): gal_model(m, idx, tiles, ntree)
    fn.__name__ = 'gal_' + name
    HERO.add(name); model(name)(fn)
for _n, _i, _t, _k in GAL: _mk(_n, _i, _t, _k)
