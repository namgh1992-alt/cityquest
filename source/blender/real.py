# ===================== REALISM LAYER (CS2-like look) =====================
# executed inside models.py before the build loop (shares its globals)
import lib as _lib

# ---- 1) realistic, muted palette ----
_REAL = {
    'Grass': (0x7a9a4e, 0.95, 0), 'Lawn': (0x84a457, 0.95, 0), 'Hedge': (0x46703a, 0.9, 0), 'Field': (0x7d9b4a, 0.95, 0), 'Turf': (0x7fa95a, 0.95, 0),
    'Leaf': (0x4f7a38, 0.85, 0), 'LeafDark': (0x34573a, 0.85, 0), 'LeafLight': (0x6c9242, 0.85, 0), 'Conifer': (0x2f4b33, 0.85, 0), 'Blossom': (0xeab3c6, 0.85, 0),
    'Trunk': (0x5a4130, 0.9, 0), 'Asphalt': (0x48494c, 0.95, 0), 'Paving': (0xc4bfb5, 0.85, 0), 'PavingRed': (0xa77461, 0.85, 0), 'Gravel': (0x9c968b, 1, 0),
    'Concrete': (0xbdbab3, 0.9, 0), 'ConcreteDark': (0x7c7c7a, 0.9, 0), 'White': (0xeceae4, 0.7, 0),
    'Plaster_Cream': (0xe6d9c0, 0.85, 0), 'Plaster_White': (0xebe8e1, 0.85, 0), 'Plaster_Blue': (0xc4d3df, 0.85, 0), 'Plaster_Pink': (0xe0c3bb, 0.85, 0),
    'Plaster_Green': (0xc6d6bd, 0.85, 0), 'Plaster_Yellow': (0xe6d6a2, 0.85, 0), 'Plaster_Gray': (0xbfc0c2, 0.85, 0), 'Stone': (0xcdc4b1, 0.8, 0),
    'Brick': (0x9b5641, 0.9, 0), 'BrickDark': (0x6a3a2d, 0.9, 0), 'BrickTan': (0xbf966c, 0.9, 0), 'Granite': (0x8a8783, 0.6, 0.05),
    'Roof_Red': (0x9a4636, 0.75, 0), 'Roof_Blue': (0x3b526e, 0.75, 0), 'Roof_Green': (0x4b6649, 0.75, 0), 'Roof_Brown': (0x6b4a36, 0.75, 0), 'Roof_Slate': (0x46494f, 0.7, 0),
    'Glass': (0x2c3c4c, 0.05, 0.85), 'GlassLit': (0x2c3c4c, 0.05, 0.85), 'GlassBlue': (0x47698a, 0.05, 0.85), 'GlassBlueLit': (0x47698a, 0.05, 0.85),
    'GlassTeal': (0x3f7f82, 0.05, 0.85), 'GlassTealLit': (0x3f7f82, 0.05, 0.85), 'GlassSilver': (0x8a9aa8, 0.05, 0.9), 'GlassSilverLit': (0x8a9aa8, 0.05, 0.9),
    'Water': (0x2f6f9c, 0.05, 0.2), 'Sand': (0xd9c79a, 1, 0), 'Soil': (0x6f5640, 1, 0),
    'WinFrame': (0x4a4d52, 0.55, 0.3), 'Curb': (0xb3b0a8, 0.85, 0), 'Tire': (0x1c1d20, 0.8, 0), 'Rim': (0xa9aeb4, 0.3, 0.9),
    'CarWhite': (0xe9e9e6, 0.3, 0.3), 'CarSilver': (0xa8adb3, 0.3, 0.7), 'CarBlack': (0x1f2226, 0.3, 0.5), 'CarGray': (0x6d7176, 0.3, 0.6),
    'CarRed': (0x9e2a2b, 0.3, 0.5), 'CarBlue': (0x2d4f7c, 0.3, 0.5), 'CarBeige': (0xb9a98c, 0.35, 0.4), 'Scaffold': (0xc8731f, 0.6, 0.2), 'Net': (0xd9d6cd, 0.9, 0),
}
for k, v in _REAL.items(): _lib.PALETTE[k] = v
CAR_MATS = ['CarWhite', 'CarWhite', 'CarSilver', 'CarBlack', 'CarGray', 'CarGray', 'CarRed', 'CarBlue', 'CarBeige']

# ---- 2) bevelled edges on big boxes (applied by exporter) ----
_orig_box = Model.box
def _box(self, w, h, d, x=0, y=0, z=0, m='Concrete', ry=0):
    base = len(self.v)
    r = _orig_box(self, w, h, d, x, y, z, m, ry)
    if min(w, d) >= 0.22 and h >= 0.18 and not m.startswith(('Glass', 'Water', 'Grass', 'Lawn', 'Field', 'Turf', 'Asphalt', 'Paving', 'Gravel', 'Soil', 'Sand')):
        if not hasattr(self, 'bev'): self.bev = []
        self.bev.append((base, base + 8))
    return r
Model.box = _box
_orig_finish = Model.finish
def _finish(self):
    ob = _orig_finish(self)
    bev = getattr(self, 'bev', [])
    if bev:
        me = ob.data
        try:
            at = me.attributes.get('bevel_weight_edge') or me.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
            vals = [0.0] * len(me.edges); ranges = bev
            for e in me.edges:
                a, b = e.vertices
                for (s, t) in ranges:
                    if s <= a < t and s <= b < t: vals[e.index] = 1.0; break
            at.data.foreach_set('value', vals)
            md = ob.modifiers.new('bev', 'BEVEL'); md.limit_method = 'WEIGHT'; md.width = 0.012; md.segments = 1; md.use_clamp_overlap = True
        except Exception as ex:
            print('bevel skip', self.name, ex)
    return ob
Model.finish = _finish

# ---- 3) framed windows (dark frame reveal + glass + mullion) ----
def _windows(self, w, d, y0, floors, fh, x=0, z=0, bw=0.36, style='punched', lit=0.4, glass='Glass', frame='White', sides=(1, 1, 1, 1), pane=(0.55, 0.55), sill=True):
    litname = glass + 'Lit'
    faces = [(0, 1, w, d / 2), (0, -1, w, -d / 2), (1, 0, d, w / 2), (-1, 0, d, -w / 2)]
    for si, (nx, nz, L, off) in enumerate(faces):
        if not sides[si]: continue
        bays = max(1, int(round(L / bw))); step = L / bays
        for fl in range(floors):
            cy = y0 + fl * fh + fh * 0.52
            if style == 'ribbon':
                g = litname if self.r.random() < lit else glass
                ph = fh * pane[1]
                if nz != 0:
                    self.quad(x, cy, z + off + nz * 0.008, nx, nz, L * 0.95, ph + 0.03, 'WinFrame'); self.quad(x, cy, z + off + nz * 0.012, nx, nz, L * 0.94, ph, g)
                    for b in range(bays + 1): self.quad(x - L * 0.47 + L * 0.94 * b / bays, cy, z + off + nz * 0.014, nx, nz, 0.018, ph, 'WinFrame')
                else:
                    self.quad(x + off + nx * 0.008, cy, z, nx, nz, L * 0.95, ph + 0.03, 'WinFrame'); self.quad(x + off + nx * 0.012, cy, z, nx, nz, L * 0.94, ph, g)
                    for b in range(bays + 1): self.quad(x + off + nx * 0.014, cy, z - L * 0.47 + L * 0.94 * b / bays, nx, nz, 0.018, ph, 'WinFrame')
                continue
            for b in range(bays):
                t = -L / 2 + step * (b + 0.5)
                if nz != 0: cx, cz = x + t, z + off
                else: cx, cz = x + off, z + t
                pw, ph = step * pane[0], fh * pane[1]
                g = litname if self.r.random() < lit else glass
                o1, o2, o3 = 0.007, 0.011, 0.013
                if nz != 0:
                    self.quad(cx, cy, cz + nz * o1, nx, nz, pw + 0.03, ph + 0.03, 'WinFrame'); self.quad(cx, cy, cz + nz * o2, nx, nz, pw, ph, g)
                    if pw > 0.14: self.quad(cx, cy, cz + nz * o3, nx, nz, 0.014, ph, 'WinFrame')
                    if ph > 0.16: self.quad(cx, cy + ph * 0.18, cz + nz * o3, nx, nz, pw, 0.012, 'WinFrame')
                else:
                    self.quad(cx + nx * o1, cy, cz, nx, nz, pw + 0.03, ph + 0.03, 'WinFrame'); self.quad(cx + nx * o2, cy, cz, nx, nz, pw, ph, g)
                    if pw > 0.14: self.quad(cx + nx * o3, cy, cz, nx, nz, 0.014, ph, 'WinFrame')
                    if ph > 0.16: self.quad(cx + nx * o3, cy + ph * 0.18, cz, nx, nz, pw, 0.012, 'WinFrame')
                if sill:
                    if nz != 0: self.box(pw + 0.05, 0.022, 0.045, cx, cy - ph / 2 - 0.03, cz, frame)
                    else: self.box(0.045, 0.022, pw + 0.05, cx, cy - ph / 2 - 0.03, cz, frame)
Model.windows = _windows

# ---- 4) natural trees ----
def _tree(self, x, z, s=1.0, kind='round', y=0):
    R = self.r
    if kind == 'pine':
        h = 0.32 * s; self.cyl(0.04 * s, h + 0.4 * s, x, y, z, 'Trunk', seg=6)
        tiers = 6
        for k in range(tiers):
            t = k / (tiers - 1); rr = (0.42 - 0.3 * t) * s * R.uniform(0.9, 1.1)
            self.cone(rr, 0.34 * s, x + R.uniform(-0.015, 0.015) * s, y + h + k * 0.17 * s, z + R.uniform(-0.015, 0.015) * s, R.choice(['Conifer', 'Conifer', 'LeafDark']), seg=9, ry=R.uniform(0, 3))
        return
    leaf = {'blossom': ['Blossom', 'Blossom', 'LeafLight'], 'columnar': ['Leaf', 'LeafDark']}.get(kind, ['Leaf', 'LeafDark', 'Leaf', 'LeafLight'])
    h = 0.42 * s; self.cyl(0.045 * s, h + 0.1 * s, x, y, z, 'Trunk', seg=6, r2=0.03 * s)
    for a in range(2): ang = R.uniform(0, 6.28); self.cyl(0.018 * s, 0.22 * s, x + math.cos(ang) * 0.05 * s, y + h * 0.75, z + math.sin(ang) * 0.05 * s, 'Trunk', seg=4)
    if kind == 'columnar':
        for k in range(3): self.sphere((0.22 - k * 0.04) * s, x, y + h + (0.15 + k * 0.28) * s, z, R.choice(leaf), seg=7, rings=5, sy=1.5, smooth=False)
        return
    n = 7
    for k in range(n):
        ang = k / n * 6.28 + R.uniform(-0.3, 0.3); rad = R.uniform(0.12, 0.24) * s
        self.sphere(R.uniform(0.17, 0.25) * s, x + math.cos(ang) * rad, y + h + R.uniform(0.1, 0.4) * s, z + math.sin(ang) * rad, R.choice(leaf), seg=7, rings=5, smooth=False)
    self.sphere(0.28 * s, x, y + h + 0.42 * s, z, R.choice(leaf), seg=8, rings=5, smooth=False)
Model.tree = _tree

# ---- 5) profile-shaped vehicles ----
def _prism(self, pts, wb, wt, x, y, z, m, ry=0):
    """extrude a convex side profile pts[(u,v)] (u along length +x, v up) to width wb at bottom, wt at top."""
    vmin = min(p[1] for p in pts); vmax = max(p[1] for p in pts)
    def wz(v): t = (v - vmin) / max(1e-6, vmax - vmin); return (wb + (wt - wb) * t) / 2
    n = len(pts)
    V = [(u, v, wz(v)) for (u, v) in pts] + [(u, v, -wz(v)) for (u, v) in pts]
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n; F.append((i, n + i, n + j, j))
    self._add(V, F, m, False, ry, (x, y, z))
Model.prism = _prism

def car_body(m, L, kind='sedan', paint='Paint', x=0, z=0, ry=0, y=0):
    s = L / 0.64
    W = 0.3 * s * (1.08 if kind in ('suv', 'van') else 1)
    c, sn = math.cos(ry), math.sin(ry)
    def P(u, w): return (x + u * c + w * sn, z - u * sn + w * c)
    hb = {'sedan': 0.15, 'hatch': 0.16, 'suv': 0.19, 'van': 0.34}[kind] * s
    body = [(-L / 2, 0.05 * s), (L / 2 - 0.02 * s, 0.05 * s), (L / 2, 0.08 * s), (L / 2 - 0.01 * s, hb - 0.02 * s), (L / 2 - 0.08 * s, hb), (-L / 2 + 0.03 * s, hb), (-L / 2, hb - 0.03 * s)]
    if kind == 'van': body = [(-L / 2, 0.05 * s), (L / 2, 0.05 * s), (L / 2, 0.16 * s), (L / 2 - 0.1 * s, hb), (-L / 2, hb)]
    m.prism(body, W, W * 0.96, x, y, z, paint, ry)
    if kind != 'van':
        cab = {'sedan': (-0.2, 0.12, 0.13), 'hatch': (-0.25, 0.1, 0.14), 'suv': (-0.3, 0.12, 0.16)}[kind]
        r0, r1, ch = cab[0] * s, cab[1] * s, cab[2] * s
        prof = [(r0 - 0.08 * s, hb), (r1 + 0.12 * s, hb), (r1, hb + ch), (r0, hb + ch)] if kind == 'sedan' else [(r0 - 0.03 * s, hb), (r1 + 0.12 * s, hb), (r1, hb + ch), (r0 - 0.02 * s, hb + ch)]
        m.prism(prof, W * 0.92, W * 0.78, x, y, z, 'Glass', ry)
        m.prism([(r0 - 0.005, hb + ch - 0.012 * s), (r1 + 0.005, hb + ch - 0.012 * s), (r1, hb + ch + 0.01 * s), (r0, hb + ch + 0.01 * s)], W * 0.8, W * 0.78, x, y, z, paint, ry)
    else:
        px, pz = P(L / 2 - 0.05 * s, 0); m.box(0.02, 0.1 * s, W * 0.9, px, y + 0.2 * s, pz, 'Glass', ry)
    for u in (L * 0.31, -L * 0.31):
        for wv in (W / 2, -W / 2):
            px, pz = P(u, wv * 0.98)
            m.hcyl(0.062 * s, 0.05 * s, px, y + 0.062 * s, pz, 'Tire', seg=12, axis='x' if abs(math.sin(ry)) > 0.7 else 'z')
            px2, pz2 = P(u, wv * 1.02); m.hcyl(0.036 * s, 0.012 * s, px2, y + 0.062 * s, pz2, 'Rim', seg=8, axis='x' if abs(math.sin(ry)) > 0.7 else 'z')
    for wv in (W * 0.33, -W * 0.33):
        px, pz = P(L / 2 + 0.002, wv); m.box(0.012, 0.025 * s, 0.06 * s, px, y + 0.1 * s, pz, 'Lamp', ry)
        px, pz = P(-L / 2 - 0.002, wv); m.box(0.012, 0.025 * s, 0.06 * s, px, y + 0.11 * s, pz, 'LightRed', ry)
    for wv in (W / 2 + 0.012, -W / 2 - 0.012):
        px, pz = P(L * 0.12, wv); m.box(0.025, 0.02, 0.02, px, y + hb + 0.01, pz, paint, ry)

def _car(self, x, z, ry=0, m=None, y=0):
    car_body(self, self.r.choice([0.6, 0.62, 0.64, 0.66]), self.r.choice(['sedan', 'sedan', 'hatch', 'suv']), m if m and m.startswith('Car') else self.r.choice(CAR_MATS), x, z, ry, y)
Model.car = _car

@model('v_sedan')
def v_sedan2(m): car_body(m, 0.66, 'sedan', 'Paint')
@model('v_hatch')
def v_hatch2(m): car_body(m, 0.56, 'hatch', 'Paint')
@model('v_suv')
def v_suv2(m): car_body(m, 0.7, 'suv', 'Paint'); m.box(0.32, 0.015, 0.015, -0.05, 0.43, 0.12, 'MetalDark'); m.box(0.32, 0.015, 0.015, -0.05, 0.43, -0.12, 'MetalDark')
@model('v_taxi')
def v_taxi2(m): car_body(m, 0.66, 'sedan', 'Orange'); m.box(0.1, 0.045, 0.08, -0.03, 0.315, 0, 'Sign_Yellow')
@model('v_police')
def v_police2(m): car_body(m, 0.66, 'sedan', 'White'); m.box(0.1, 0.03, 0.22, -0.03, 0.31, 0, 'LightBlue'); m.box(0.67, 0.035, 0.305, 0, 0.1, 0, 'Sign_Blue')
@model('v_van')
def v_van2(m): car_body(m, 0.74, 'van', 'Paint'); m.quad(0.0, 0.3, 0.165, 0, 1, 0.38, 0.09, 'Glass'); m.quad(0.0, 0.3, -0.165, 0, -1, 0.38, 0.09, 'Glass')

# ---- 6) tall curved street lamp, parking lot, construction with scaffolding & tower crane ----
@model('st_lamp')
def st_lamp2(m):
    m.cyl(0.035, 0.08, 0, 0, 0, 'Concrete', seg=8); m.cyl(0.02, 1.35, 0, 0.08, 0, 'White', seg=8, r2=0.014)
    for k in range(8): a = k / 8 * math.pi / 2; m.box(0.045, 0.02, 0.02, -math.sin(a) * 0.2 + 0.0, 1.43 + math.cos(a) * 0.0 + math.sin(a) * 0.12 - 0.0, 0, 'White') if False else m.box(0.05, 0.018, 0.018, -(1 - math.cos(a)) * 0.22, 1.43 + math.sin(a) * 0.12, 0, 'White')
    m.box(0.16, 0.03, 0.07, -0.3, 1.52, 0, 'White'); m.box(0.12, 0.012, 0.05, -0.3, 1.508, 0, 'Lamp')
@model('parklot')
def parklot(m):  # 공영 주차장 2x2
    m.box(3.96, 0.06, 3.96, 0, 0, 0, 'Asphalt')
    for (x0, z0, ry) in [(-1.75, 0, 0)]: pass
    # perimeter stalls
    for side in (-1, 1):
        for k in range(13):
            u = -1.62 + k * 0.27
            m.box(0.012, 0.004, 0.42, u, 0.06, side * 1.68, 'White')
            m.box(0.42, 0.004, 0.012, side * 1.68, 0.06, u, 'White')
            if m.r.random() < 0.72 and k < 12: m.car(u + 0.135, side * 1.66, math.pi / 2, None, 0.06)
            if m.r.random() < 0.6 and k < 12 and abs(u) < 1.4: m.car(side * 1.66, u + 0.135, 0, None, 0.06)
    # central islands with trees and inner stalls
    for (cx, cz) in [(-0.6, -0.6), (0.6, -0.6), (-0.6, 0.6), (0.6, 0.6)]:
        m.box(0.55, 0.08, 0.55, cx, 0.06, cz, 'Curb'); m.box(0.5, 0.03, 0.5, cx, 0.12, cz, 'Grass'); m.tree(cx, cz, 0.75, m.r.choice(['round', 'round', 'pine']), y=0.14)
        for k in range(3): u = cz - 0.3 + k * 0.27; m.box(0.36, 0.004, 0.012, cx + (0.45 if cx > 0 else -0.45), 0.06, u, 'White')
        for k in range(2):
            if m.r.random() < 0.7: m.car(cx + (0.45 if cx > 0 else -0.45), cz - 0.17 + k * 0.27, 0, None, 0.06)
    m.box(0.3, 0.004, 0.08, 0, 0.06, 1.95, 'White'); m.box(0.22, 0.5, 0.02, 1.9, 0.06, 1.75, 'Sign_Blue'); m.box(0.12, 0.12, 0.022, 1.9, 0.45, 1.75, 'White')
    m.lamp(-1.9, -1.9, 1.0, 0.06); m.lamp(1.9, -1.9, 1.0, 0.06)
@model('construct')
def construct2(m):  # 재개발 공사장: 철골 + 주황 비계 + 타워크레인
    m.lot('Soil')
    for i in range(10): m.box(0.02, 0.3, 0.2, -0.97, 0.06, -0.9 + i * 0.2, 'Net')
    for i in range(10): m.box(0.2, 0.3, 0.02, -0.9 + i * 0.2, 0.06, 0.97, 'Net')
    W, D, F, FH = 1.4, 1.2, 4, 0.36; cx, cz = -0.05, -0.15
    m.box(W, 0.08, D, cx, 0.06, cz, 'Concrete')
    for f in range(F):
        y = 0.14 + f * FH
        m.box(W, 0.05, D, cx, y + FH - 0.05, cz, 'Concrete' if f < F - 1 else 'ConcreteDark')
        for xi in range(5):
            for zi in range(4): m.box(0.035, FH - 0.05, 0.035, cx - W / 2 + 0.05 + xi * (W - 0.1) / 4, y, cz - D / 2 + 0.05 + zi * (D - 0.1) / 3, 'Steel')
        if f < 2: m.box(W * 0.98, FH - 0.06, D * 0.98, cx, y, cz, 'Plaster_White')
    # scaffolding (orange) around
    for side in (-1, 1):
        for f in range(F + 1):
            y = 0.14 + f * FH
            m.box(W + 0.16, 0.02, 0.02, cx, y, cz + side * (D / 2 + 0.07), 'Scaffold'); m.box(0.02, 0.02, D + 0.16, cx + side * (W / 2 + 0.07), y, cz, 'Scaffold')
        for k in range(8):
            u = -W / 2 - 0.07 + k * (W + 0.14) / 7
            m.box(0.018, F * FH, 0.018, cx + u, 0.14, cz + side * (D / 2 + 0.07), 'Scaffold')
        for k in range(7):
            u = -D / 2 - 0.07 + k * (D + 0.14) / 6
            m.box(0.018, F * FH, 0.018, cx + side * (W / 2 + 0.07), 0.14, cz + u, 'Scaffold')
    # tower crane (lattice)
    tx, tz, TH = 0.8, 0.65, 2.9
    for q in range(int(TH / 0.18)):
        y = 0.06 + q * 0.18
        for (a, b) in [(-1, -1), (1, -1), (1, 1), (-1, 1)]: m.box(0.02, 0.18, 0.02, tx + a * 0.06, y, tz + b * 0.06, 'Yellow')
        m.box(0.14, 0.012, 0.012, tx, y, tz - 0.06, 'Yellow'); m.box(0.012, 0.012, 0.14, tx + 0.06, y, tz, 'Yellow')
    m.box(0.18, 0.14, 0.16, tx, TH, tz, 'Yellow'); m.box(0.1, 0.08, 0.1, tx + 0.12, TH + 0.02, tz, 'Glass')
    for q in range(16): m.box(0.13, 0.02, 0.08, tx - 0.08 - q * 0.13, TH + 0.14, tz, 'Yellow'); m.box(0.13, 0.01, 0.01, tx - 0.08 - q * 0.13, TH + 0.2, tz, 'Yellow')
    for q in range(5): m.box(0.13, 0.02, 0.08, tx + 0.15 + q * 0.13, TH + 0.14, tz, 'Yellow')
    m.box(0.2, 0.16, 0.16, tx + 0.7, TH, tz, 'Concrete'); m.box(0.03, 0.35, 0.03, tx, TH + 0.16, tz, 'Yellow')
    m.box(0.1, 0.06, 0.08, tx - 1.3, TH + 0.08, tz, 'Yellow'); m.box(0.006, 1.3, 0.006, tx - 1.3, TH - 1.25, tz, 'MetalDark'); m.box(0.18, 0.04, 0.12, tx - 1.3, TH - 1.3, tz, 'Wood')
    m.box(0.45, 0.2, 0.25, 0.55, 0.06, 0.75, 'Yellow'); m.box(0.22, 0.14, 0.24, 0.65, 0.26, 0.75, 'Glass')
    for i in range(3): m.box(0.35, 0.06, 0.12, -0.65, 0.06 + i * 0.06, 0.65, 'Steel')
    emit(m, (cx, 0.14 + F * FH + 0.2, cz))
'''
'''
