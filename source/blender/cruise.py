# ============ 크루즈 여객선: 사용자 JSON(vertices/faces/color) → 게임 모델 (뱃머리 +x, 수면 y=-0.16) ============
_CR = _json.load(open('/mnt/user-data/uploads/5844f02d-city_cruise_ship.json'))['assets'][0]
_lib.PALETTE.update({'CR_White': (0xeef2f5, 0.45, 0.05), 'CR_Navy': (0x173c68, 0.5, 0.2), 'CR_Red': (0xc93a3a, 0.5, 0.1), 'CR_Deck': (0xc5a77c, 0.8, 0),
                     'CR_Glass': (0x22668a, 0.08, 0.6), 'CR_Steel': (0xadbcc6, 0.35, 0.7), 'CR_Dark': (0x273e50, 0.5, 0.3), 'CR_Orange': (0xf18a27, 0.45, 0.05),
                     'CR_Pool': (0x37b5d6, 0.05, 0.2), 'CR_Green': (0x5a8a54, 0.9, 0)})
CRCOL = {'#eef2f5': 'CR_White', '#173c68': 'CR_Navy', '#c93a3a': 'CR_Red', '#c5a77c': 'CR_Deck', '#22668a': 'CR_Glass', '#adbcc6': 'CR_Steel',
         '#273e50': 'CR_Dark', '#f18a27': 'CR_Orange', '#37b5d6': 'CR_Pool', '#5a8a54': 'CR_Green'}
def cruise_ship(m, x0=0.0, z0=0.0, length=3.9, wl=-0.16):
    s = length / 304.0; WLY = _CR.get('waterline_y', 8); rr = random.Random(21)
    def T(v): X, Y, Z = v; return (x0 + Z * s, wl + (Y - WLY) * s, z0 - X * s)     # JSON Z(앞) → 게임 +x
    for p in _CR['parts']:
        V = [T(v) for v in p['vertices']]
        F = _orient(p['vertices'], [list(f) for f in p['faces']])
        mat = CRCOL.get(p['color'], 'CR_White')
        if mat == 'CR_Glass' and p['name'] in ('end cabin window', 'bridge side glazing', 'balcony glazing band') and rr.random() < 0.3: mat = 'GlassBlueLit'
        m._add(V, F, mat)
    # 추가 장식: 선미 깃대, 계류줄, 뱃머리 닻 구멍, 갑판 조명 줄
    m.cyl(0.004, 0.12, x0 - 150 * s, wl + 20 * s, z0, 'CR_Steel', seg=4); m.box(0.03, 0.02, 0.003, x0 - 150 * s - 0.015, wl + 20 * s + 0.1, z0, 'CR_Red')
    for sd in (-1, 1):
        m.box(0.02, 0.012, 0.004, x0 + 128 * s, wl + 13 * s, z0 + sd * 8.6 * s, 'CR_Dark')
        for xx in (-120, 115): m.beam((x0 + xx * s, wl + 14 * s, z0 - 13 * s), (x0 + (xx - 12 if xx > 0 else xx + 12) * s, -0.02, z0 - 0.42), 0.006, 'MetalDark') if sd < 0 else None
    for k in range(14): m.sphere(0.006, x0 + (-100 + k * 15) * s, wl + 46 * s, z0 + 21.5 * s, 'Lamp', seg=4, rings=3); m.sphere(0.006, x0 + (-100 + k * 15) * s, wl + 46 * s, z0 - 21.5 * s, 'Lamp', seg=4, rings=3)

@hero('ship_cruise')
def ship_cruise(m): cruise_ship(m, 0, 0, 3.9, 0.0)
