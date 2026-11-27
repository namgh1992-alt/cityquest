# Blender model-building library (coordinates written in three.js space: x right, y up, z front)
import bpy, math, random

MATS = {}
PALETTE = {
    # name: (rgb hex, roughness, metallic)
    'Glass': (0x2b4058, 0.08, 0.6), 'GlassLit': (0x2b4058, 0.08, 0.6),
    'GlassBlue': (0x5d8fc4, 0.06, 0.7), 'GlassBlueLit': (0x5d8fc4, 0.06, 0.7),
    'GlassTeal': (0x4fa3a5, 0.06, 0.7), 'GlassTealLit': (0x4fa3a5, 0.06, 0.7),
    'GlassSilver': (0x9fb2c4, 0.05, 0.85), 'GlassSilverLit': (0x9fb2c4, 0.05, 0.85),
    'GlassGold': (0xc9a45c, 0.08, 0.85), 'GlassGoldLit': (0xc9a45c, 0.08, 0.85),
    'Concrete': (0xbfc3c8, 0.9, 0), 'ConcreteDark': (0x7d838b, 0.9, 0), 'White': (0xf1f1ee, 0.7, 0),
    'Brick': (0xa9573f, 0.9, 0), 'BrickDark': (0x6e3b2e, 0.9, 0), 'BrickTan': (0xc99a6b, 0.9, 0),
    'Plaster_Cream': (0xf4e8d0, 0.85, 0), 'Plaster_White': (0xf3f2ee, 0.85, 0), 'Plaster_Blue': (0xd5e2ef, 0.85, 0),
    'Plaster_Pink': (0xf2d9d6, 0.85, 0), 'Plaster_Green': (0xdbe8d2, 0.85, 0), 'Plaster_Yellow': (0xf6e7b0, 0.85, 0),
    'Plaster_Gray': (0xc9ccd1, 0.85, 0), 'Stone': (0xd8cfbd, 0.8, 0), 'Granite': (0x8e8a86, 0.6, 0.1),
    'Roof_Red': (0xb44a36, 0.75, 0), 'Roof_Blue': (0x3f5f86, 0.75, 0), 'Roof_Green': (0x4f7550, 0.75, 0),
    'Roof_Brown': (0x7a4f36, 0.75, 0), 'Roof_Slate': (0x4b5059, 0.7, 0), 'Giwa': (0x3d4148, 0.6, 0.1),
    'Wood': (0xa87547, 0.8, 0), 'WoodDark': (0x5e3d27, 0.8, 0), 'Dancheong': (0x2f8f6f, 0.7, 0), 'DancheongRed': (0xa8322d, 0.7, 0),
    'Metal': (0xa6adb5, 0.35, 0.8), 'MetalDark': (0x40454c, 0.4, 0.7), 'Steel': (0x7f8a96, 0.3, 0.9),
    'Asphalt': (0x3b4048, 0.95, 0), 'Paving': (0xd6d0c2, 0.85, 0), 'PavingRed': (0xb9775f, 0.85, 0), 'Gravel': (0xa59e90, 1, 0),
    'Grass': (0x86c063, 0.95, 0), 'Lawn': (0x95cf72, 0.95, 0), 'Hedge': (0x4c9443, 0.9, 0), 'Leaf': (0x4f9a3f, 0.85, 0),
    'LeafDark': (0x2f7344, 0.85, 0), 'LeafLight': (0x79b94c, 0.85, 0), 'Blossom': (0xf5a9c6, 0.85, 0), 'Autumn': (0xe39a35, 0.85, 0),
    'Trunk': (0x6f4b30, 0.9, 0), 'Sand': (0xe2cf98, 1, 0), 'Water': (0x3f97d6, 0.05, 0.2), 'Soil': (0x7a5a3a, 1, 0),
    'Red': (0xd94b3f, 0.6, 0), 'Blue': (0x3a78f2, 0.6, 0), 'Yellow': (0xf3c13a, 0.6, 0), 'Green': (0x2fb36b, 0.6, 0),
    'Orange': (0xf08a3c, 0.6, 0), 'Purple': (0x8a5cf6, 0.6, 0), 'Black': (0x22252b, 0.6, 0), 'Rubber': (0x3fae8a, 0.9, 0),
    'Sign_Red': (0xff5a47, 0.5, 0), 'Sign_Blue': (0x2f7bff, 0.5, 0), 'Sign_Green': (0x1fbf6a, 0.5, 0), 'Sign_Yellow': (0xffc531, 0.5, 0),
    'Sign_White': (0xffffff, 0.5, 0), 'Lamp': (0xfff4d0, 0.3, 0), 'LightRed': (0xff3030, 0.3, 0), 'LightBlue': (0x3070ff, 0.3, 0),
    'Rail': (0x8a8f96, 0.3, 0.9), 'Sleeper': (0x6b5a4a, 0.9, 0), 'Track': (0xc8643f, 0.9, 0), 'Field': (0x58ad4f, 0.95, 0),
    'Solar': (0x1d3b75, 0.15, 0.7), 'Paint': (0xffffff, 0.3, 0.4), 'Container': (0xc0392b, 0.6, 0.3), 'ContainerRib': (0x9b2d22, 0.6, 0.3), 'Canvas': (0xf4f1e8, 0.8, 0), 'Copper': (0x5aa58e, 0.5, 0.4), 'Snow': (0xf6f8fb, 0.6, 0), 'Ice': (0xbfe3f2, 0.1, 0.1), 'Turf': (0x6fbf4a, 0.95, 0), 'Bunker': (0xe9d9a6, 1, 0), 'Hull': (0xf4f4f0, 0.4, 0.1), 'Buoy': (0xff8a2a, 0.5, 0), 'Vinyl': (0xe8f1f2, 0.2, 0.1),
}

def hexrgb(h):
    return ((h >> 16 & 255) / 255) ** 2.2, ((h >> 8 & 255) / 255) ** 2.2, ((h & 255) / 255) ** 2.2

def mat(name):
    if name in MATS: return MATS[name]
    c, r, m = PALETTE[name]
    M = bpy.data.materials.new(name)
    M.use_nodes = True
    b = M.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*hexrgb(c), 1)
    b.inputs['Roughness'].default_value = r
    b.inputs['Metallic'].default_value = m
    M.diffuse_color = (*hexrgb(c), 1)
    MATS[name] = M
    return M


def B(p):  # three -> blender coords
    return (p[0], -p[2], p[1])


class Model:
    def __init__(self, name, seed=1):
        self.name = name
        self.v = []; self.f = []; self.fm = []; self.fs = []
        self.mats = []
        self.r = random.Random(seed)
        self.boxes = []; self.roofs = []

    def mi(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)

    def _add(self, verts, faces, m, smooth=False, ry=0, origin=(0, 0, 0)):
        base = len(self.v)
        c, s = math.cos(ry), math.sin(ry)
        ox, oy, oz = origin
        for (x, y, z) in verts:
            # rotate about Y (three)
            xr = x * c + z * s; zr = -x * s + z * c
            self.v.append(B((xr + ox, y + oy, zr + oz)))
        k = self.mi(m)
        for f in faces:
            self.f.append([base + i for i in f]); self.fm.append(k); self.fs.append(smooth)

    # ---------- primitives (y = bottom) ----------
    def box(self, w, h, d, x=0, y=0, z=0, m='Concrete', ry=0):
        hw, hd = w / 2, d / 2
        V = [(-hw, 0, -hd), (hw, 0, -hd), (hw, 0, hd), (-hw, 0, hd), (-hw, h, -hd), (hw, h, -hd), (hw, h, hd), (-hw, h, hd)]
        F = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        # faces wound CCW from outside in three-space (y up): bottom faces down etc.
        F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        F = [tuple(reversed(f)) for f in F]
        self._add(V, F, m, False, ry, (x, y, z))
        self.boxes.append((x, y, z, w, h, d, ry, m))
        return self

    def quad(self, cx, cy, cz, nx, nz, w, h, m):
        # vertical rectangle facing (nx,0,nz)
        rx, rz = nz, -nx  # right = up x n
        V = [(cx - rx * w / 2, cy - h / 2, cz - rz * w / 2), (cx + rx * w / 2, cy - h / 2, cz + rz * w / 2),
             (cx + rx * w / 2, cy + h / 2, cz + rz * w / 2), (cx - rx * w / 2, cy + h / 2, cz - rz * w / 2)]
        self._add(V, [(0, 1, 2, 3)], m)

    def hquad(self, cx, cy, cz, w, d, m):
        V = [(cx - w / 2, cy, cz + d / 2), (cx + w / 2, cy, cz + d / 2), (cx + w / 2, cy, cz - d / 2), (cx - w / 2, cy, cz - d / 2)]
        self._add(V, [(0, 1, 2, 3)], m)

    def cyl(self, r, h, x=0, y=0, z=0, m='Metal', seg=16, r2=None, caps=True, ry=0, sx=1, sz=1):
        r2 = r if r2 is None else r2
        V = []; F = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            V.append((math.cos(a) * r * sx, 0, math.sin(a) * r * sz)); V.append((math.cos(a) * r2 * sx, h, math.sin(a) * r2 * sz))
        for i in range(seg):
            j = (i + 1) % seg
            F.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
        self._add(V, F, m, True, ry, (x, y, z))
        if caps:
            Vt = [(math.cos(2 * math.pi * i / seg) * r2 * sx, h, math.sin(2 * math.pi * i / seg) * r2 * sz) for i in range(seg)]
            self._add(Vt, [tuple(reversed(range(seg)))], m, False, ry, (x, y, z))
            if y > 0.001:
                Vb = [(math.cos(2 * math.pi * i / seg) * r * sx, 0, math.sin(2 * math.pi * i / seg) * r * sz) for i in range(seg)]
                self._add(Vb, [tuple(range(seg))], m, False, ry, (x, y, z))
        return self

    def hcyl(self, r, length, x, y, z, m='Metal', seg=12, axis='x'):
        # horizontal cylinder centred at (x,y,z)
        V = []; F = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            cy, cz = math.cos(a) * r, math.sin(a) * r
            if axis == 'x': V += [(-length / 2, cy, cz), (length / 2, cy, cz)]
            else: V += [(cz, cy, -length / 2), (cz, cy, length / 2)]
        for i in range(seg):
            j = (i + 1) % seg
            F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
        self._add(V, F, m, True, 0, (x, y, z))
        e1 = [2 * i for i in range(seg)]; e2 = [2 * i + 1 for i in range(seg)]
        self._add(V, [tuple(e1), tuple(reversed(e2))], m, False, 0, (x, y, z))

    def cone(self, r, h, x=0, y=0, z=0, m='Roof_Red', seg=4, ry=0, smooth=False):
        self.roofs.append((x, y, z, r))
        V = [(math.cos(2 * math.pi * i / seg + (math.pi / 4 if seg == 4 else 0)) * r, 0, math.sin(2 * math.pi * i / seg + (math.pi / 4 if seg == 4 else 0)) * r) for i in range(seg)] + [(0, h, 0)]
        F = [(i, seg, (i + 1) % seg) for i in range(seg)] + [tuple(range(seg))]
        self._add(V, F, m, smooth, ry, (x, y, z))
        return self

    def sphere(self, r, x=0, y=0, z=0, m='Leaf', seg=10, rings=6, sy=1, half=False, smooth=True, sx=1, sz=1):
        if r > 0.15: self.roofs.append((x, y - r, z, r))
        V = []; F = []
        rr = rings
        top = math.pi / 2 if half else math.pi
        V.append((0, r * sy, 0))
        for k in range(1, rr):
            phi = top * k / rr
            for i in range(seg):
                a = 2 * math.pi * i / seg
                V.append((math.sin(phi) * math.cos(a) * r * sx, math.cos(phi) * r * sy, math.sin(phi) * math.sin(a) * r * sz))
        if half:
            for i in range(seg):
                a = 2 * math.pi * i / seg
                V.append((math.cos(a) * r * sx, 0, math.sin(a) * r * sz))
            last = rr
        else:
            V.append((0, -r * sy, 0)); last = rr - 1
        for i in range(seg):
            F.append((0, 1 + (i + 1) % seg, 1 + i))
        rows = rr if half else rr - 1
        for k in range(rows - 1):
            for i in range(seg):
                a = 1 + k * seg + i; b = 1 + k * seg + (i + 1) % seg
                c = 1 + (k + 1) * seg + (i + 1) % seg; d = 1 + (k + 1) * seg + i
                F.append((a, b, c, d))
        if half:
            F.append(tuple(1 + (rows - 1) * seg + i for i in range(seg)))
        else:
            s = len(V) - 1
            for i in range(seg):
                F.append((s, 1 + (rows - 1) * seg + i, 1 + (rows - 1) * seg + (i + 1) % seg))
        self._add(V, F, m, smooth, 0, (x, y, z))
        return self

    def gable(self, w, d, h, x=0, y=0, z=0, m='Roof_Red', ry=0, over=0.08):
        self.roofs.append((x, y, z, max(w, d) / 2 + over))
        # roof prism: ridge along z, width along x, eaves overhang
        w2 = w / 2 + over; d2 = d / 2 + over; t = 0.05
        V = [(-w2, 0, -d2), (w2, 0, -d2), (0, h, -d2), (-w2, 0, d2), (w2, 0, d2), (0, h, d2),
             (-w2, -t, -d2), (w2, -t, -d2), (-w2, -t, d2), (w2, -t, d2)]
        F = [(0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (6, 7, 9, 8), (0, 1, 7, 6), (3, 8, 9, 4), (0, 6, 8, 3), (1, 4, 9, 7)]
        self._add(V, F, m, False, ry, (x, y, z))
        return self

    def hip(self, w, d, h, x=0, y=0, z=0, m='Giwa', ry=0, over=0.1, curve=0.0):
        self.roofs.append((x, y, z, max(w, d) / 2 + over))
        w2 = w / 2 + over; d2 = d / 2 + over; rl = max(0.0, (d - w) / 2) if d > w else max(0.0, (w - d) / 2)
        if w >= d:
            V = [(-w2, curve, -d2), (w2, curve, -d2), (w2, curve, d2), (-w2, curve, d2), (-rl, h, 0), (rl, h, 0)]
            F = [(0, 4, 5, 1), (1, 5, 2), (2, 5, 4, 3), (3, 4, 0), (3, 0, 1, 2)]
            F = [(0, 1, 5, 4)[::-1], (1, 2, 5)[::-1], (2, 3, 4, 5)[::-1], (3, 0, 4)[::-1], (0, 3, 2, 1)[::-1]]
        else:
            V = [(-w2, curve, -d2), (w2, curve, -d2), (w2, curve, d2), (-w2, curve, d2), (0, h, -rl), (0, h, rl)]
            F = [(0, 1, 4)[::-1], (1, 2, 5, 4)[::-1], (2, 3, 5)[::-1], (3, 0, 4, 5)[::-1], (0, 3, 2, 1)[::-1]]
        self._add(V, F, m, False, ry, (x, y, z))
        return self

    # ---------- composites ----------
    def windows(self, w, d, y0, floors, fh, x=0, z=0, bw=0.36, style='punched', lit=0.4, glass='Glass', frame='White', sides=(1, 1, 1, 1), pane=(0.55, 0.55), sill=True):
        """add window panes on the faces of a box w x d starting at y0 (three space)."""
        litname = glass + 'Lit'
        faces = [(0, 1, w, d / 2), (0, -1, w, -d / 2), (1, 0, d, w / 2), (-1, 0, d, -w / 2)]  # (nx,nz,len,offset)
        for si, (nx, nz, L, off) in enumerate(faces):
            if not sides[si]: continue
            bays = max(1, int(round(L / bw)))
            step = L / bays
            for fl in range(floors):
                cy = y0 + fl * fh + fh * 0.52
                for b in range(bays):
                    t = -L / 2 + step * (b + 0.5)
                    if nz != 0: cx, cz = x + t, z + off + nz * 0.012
                    else: cx, cz = x + off + nx * 0.012, z + t
                    g = litname if self.r.random() < lit else glass
                    if style == 'ribbon':
                        pass
                    else:
                        self.quad(cx, cy, cz, nx, nz, step * pane[0], fh * pane[1], g)
                        if sill and style == 'punched':
                            if nz != 0: self.box(step * pane[0] + 0.04, 0.025, 0.05, cx, cy - fh * pane[1] / 2 - 0.025, cz, frame)
                            else: self.box(0.05, 0.025, step * pane[0] + 0.04, cx, cy - fh * pane[1] / 2 - 0.025, cz, frame)
                if style == 'ribbon':
                    if nz != 0: self.quad(x, cy, z + off + nz * 0.012, nx, nz, L * 0.94, fh * pane[1], litname if self.r.random() < lit else glass)
                    else: self.quad(x + off + nx * 0.012, cy, z, nx, nz, L * 0.94, fh * pane[1], litname if self.r.random() < lit else glass)

    def curtain(self, w, d, y0, floors, fh, x=0, z=0, glass='GlassBlue', mull='Metal', bw=0.3, lit=0.35):
        """glass curtain wall tower body with mullions and floor lines."""
        self.box(w - 0.02, floors * fh, d - 0.02, x, y0, z, 'ConcreteDark')
        litname = glass + 'Lit'
        for (nx, nz, L, off) in [(0, 1, w, d / 2), (0, -1, w, -d / 2), (1, 0, d, w / 2), (-1, 0, d, -w / 2)]:
            bays = max(1, int(round(L / bw))); step = L / bays
            for fl in range(floors):
                cy = y0 + fl * fh + fh / 2
                for b in range(bays):
                    t = -L / 2 + step * (b + 0.5)
                    g = litname if self.r.random() < lit else glass
                    if nz != 0: self.quad(x + t, cy, z + off, nx, nz, step * 0.94, fh * 0.9, g)
                    else: self.quad(x + off, cy, z + t, nx, nz, step * 0.94, fh * 0.9, g)
            # vertical mullions (fins)
            for b in range(bays + 1):
                t = -L / 2 + step * b
                if nz != 0: self.box(0.02, floors * fh, 0.035, x + t, y0, z + off + nz * 0.012, mull)
                else: self.box(0.035, floors * fh, 0.02, x + off + nx * 0.012, y0, z + t, mull)
        for fl in range(0, floors + 1):
            self.box(w + 0.03, 0.025, d + 0.03, x, y0 + fl * fh - 0.012, z, mull)

    def tree(self, x, z, s=1.0, kind='round', y=0):
        h = 0.45 * s
        self.cyl(0.05 * s, h, x, y, z, 'Trunk', seg=6)
        if kind == 'pine':
            for k, (rr, hh, yy) in enumerate([(0.42, 0.7, 0.2), (0.33, 0.6, 0.55), (0.22, 0.5, 0.9)]):
                self.cone(rr * s, hh * s, x, y + h * 0.6 + yy * s, z, 'LeafDark', seg=8)
        elif kind == 'blossom':
            self.sphere(0.4 * s, x, y + h + 0.25 * s, z, 'Blossom', seg=8, rings=5, smooth=False)
            self.sphere(0.28 * s, x + 0.2 * s, y + h + 0.1 * s, z + 0.1 * s, 'Blossom', seg=7, rings=4, smooth=False)
        elif kind == 'columnar':
            self.sphere(0.25 * s, x, y + h + 0.45 * s, z, 'Leaf', seg=8, rings=6, sy=2.2, smooth=False)
        else:
            m = self.r.choice(['Leaf', 'LeafLight', 'Leaf', 'LeafDark'])
            self.sphere(0.4 * s, x, y + h + 0.28 * s, z, m, seg=8, rings=5, smooth=False)
            self.sphere(0.27 * s, x + 0.2 * s, y + h + 0.12 * s, z - 0.12 * s, m, seg=7, rings=4, smooth=False)
            self.sphere(0.25 * s, x - 0.2 * s, y + h + 0.15 * s, z + 0.1 * s, m, seg=7, rings=4, smooth=False)

    def car(self, x, z, ry=0, m=None, y=0):
        m = m or self.r.choice(['Red', 'Blue', 'White', 'Black', 'Yellow', 'Metal'])
        c, s = math.cos(ry), math.sin(ry)
        self.box(0.6, 0.14, 0.3, x, y + 0.06, z, m, ry)
        self.box(0.34, 0.12, 0.27, x - 0.04 * c, y + 0.2, z + 0.04 * s, 'Glass', ry)
        self.box(0.3, 0.02, 0.27, x - 0.04 * c, y + 0.32, z + 0.04 * s, m, ry)

    def bench(self, x, z, ry=0, y=0):
        self.box(0.36, 0.03, 0.12, x, y + 0.1, z, 'Wood', ry)
        c, s = math.cos(ry), math.sin(ry)
        self.box(0.36, 0.1, 0.02, x - 0.06 * s, y + 0.13, z - 0.06 * c, 'Wood', ry)
        self.box(0.02, 0.1, 0.1, x + 0.15 * c, y, z - 0.15 * s, 'MetalDark', ry)
        self.box(0.02, 0.1, 0.1, x - 0.15 * c, y, z + 0.15 * s, 'MetalDark', ry)

    def lamp(self, x, z, h=1.0, y=0):
        self.cyl(0.02, h, x, y, z, 'MetalDark', seg=6)
        self.sphere(0.06, x, y + h + 0.03, z, 'Lamp', seg=8, rings=4)

    def lot(self, m='Lawn', zone=None, h=0.06):
        self.box(1.96, h, 1.96, 0, 0, 0, m)
        if zone:
            zm = {'res': 'Hedge', 'com': 'Concrete', 'ind': 'Gravel'}[zone]

    def sign(self, text_w, x, y, z, m='Sign_Red', ry=0, h=0.16):
        self.box(text_w, h, 0.04, x, y, z, m, ry)

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        for i, p in enumerate(me.polygons):
            p.material_index = self.fm[i]
            p.use_smooth = self.fs[i]
        for m in self.mats: me.materials.append(mat(m))
        me.update(calc_edges=True)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob
