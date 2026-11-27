import sys, math, json, random
sys.path.insert(0, '/home/claude/blender')
import bpy
from lib import Model, mat

bpy.ops.wm.read_factory_settings(use_empty=True)
MODELS = {}
EMIT = {}

def model(name, seed=None):
    def deco(fn):
        MODELS[name] = (fn, seed or (abs(hash(name)) % 10000))
        return fn
    return deco

def emit(m, *pts):
    EMIT.setdefault(m.name, []).extend([list(p) for p in pts])

# ====================================================== RESIDENTIAL
@model('res1a')
def res1a(m):
    m.lot('Lawn')
    m.box(1.96, 0.065, 0.42, 0.55, 0, 0.77, 'Paving')  # driveway area
    m.box(1.1, 0.72, 0.85, -0.2, 0.06, -0.2, 'Plaster_White')
    m.box(1.14, 0.08, 0.89, -0.2, 0.06, -0.2, 'Stone')
    m.windows(1.1, 0.85, 0.1, 1, 0.66, -0.2, -0.2, bw=0.32, glass='Glass', lit=0.5)
    m.gable(1.1, 0.85, 0.5, -0.2, 0.78, -0.2, 'Roof_Red', ry=math.pi / 2)
    m.box(0.2, 0.42, 0.03, -0.2, 0.08, 0.235, 'WoodDark')
    m.box(0.5, 0.04, 0.3, -0.2, 0.62, 0.36, 'White'); m.cyl(0.02, 0.56, -0.42, 0.06, 0.48, 'White', seg=6); m.cyl(0.02, 0.56, 0.02, 0.06, 0.48, 'White', seg=6)
    m.box(0.14, 0.45, 0.14, -0.5, 0.95, -0.35, 'Brick')
    m.box(0.55, 0.5, 0.6, 0.6, 0.06, -0.35, 'Plaster_White'); m.box(0.45, 0.36, 0.02, 0.6, 0.06, -0.04, 'Metal'); m.gable(0.55, 0.6, 0.25, 0.6, 0.56, -0.35, 'Roof_Red')
    for i in range(9): m.box(0.03, 0.18, 0.03, -0.95 + i * 0.12, 0.06, 0.93, 'White')
    m.box(1.0, 0.025, 0.03, -0.47, 0.2, 0.93, 'White')
    m.tree(0.75, -0.75, 0.75); m.tree(-0.8, 0.6, 0.6, 'blossom')
    for i in range(6): m.sphere(0.05, -0.85 + i * 0.12, 0.1, 0.45, m.r.choice(['Red', 'Yellow', 'Blossom', 'Purple']), seg=6, rings=3)
    m.car(0.6, 0.55, math.pi / 2)

@model('res1b')
def res1b(m):  # 한옥
    m.lot('Sand')
    # 담장
    for (w, d, x, z) in [(1.9, 0.08, 0, -0.92), (0.08, 1.9, -0.92, 0), (0.08, 1.9, 0.92, 0), (0.7, 0.08, -0.57, 0.92), (0.7, 0.08, 0.57, 0.92)]:
        m.box(w, 0.28, d, x, 0.06, z, 'Stone'); m.box(w + 0.06, 0.05, d + 0.06, x, 0.34, z, 'Giwa')
    m.box(0.36, 0.42, 0.1, 0, 0.06, 0.92, 'Wood'); m.gable(0.42, 0.14, 0.12, 0, 0.48, 0.92, 'Giwa', ry=math.pi / 2)
    m.box(1.3, 0.14, 0.8, 0, 0.06, -0.3, 'Stone')
    m.box(1.2, 0.5, 0.7, 0, 0.2, -0.32, 'Plaster_White')
    for i in range(6): m.box(0.06, 0.5, 0.06, -0.57 + i * 0.228, 0.2, 0.05, 'WoodDark')
    for i in range(5): m.quad(-0.46 + i * 0.228, 0.42, 0.031, 0, 1, 0.16, 0.3, 'Wood' if i % 2 else 'Canvas')
    m.box(1.3, 0.04, 0.84, 0, 0.7, -0.32, 'WoodDark')
    m.hip(1.25, 0.75, 0.42, 0, 0.74, -0.32, 'Giwa', over=0.22)
    m.box(1.0, 0.06, 0.06, 0, 1.15, -0.32, 'Giwa')
    m.box(0.6, 0.12, 0.35, 0.45, 0.06, 0.3, 'Wood')  # 마루
    m.cyl(0.18, 0.12, -0.5, 0.06, 0.45, 'Stone', seg=10)  # 장독
    for (x, z) in [(-0.6, 0.35), (-0.45, 0.32), (-0.55, 0.5)]: m.sphere(0.07, x, 0.13, z, 'BrickDark', seg=8, rings=5, sy=1.2)
    m.tree(0.7, 0.55, 0.65, 'pine')

@model('res2a')
def res2a(m):
    m.lot('Lawn')
    m.box(1.96, 0.065, 0.36, 0.6, 0, 0.8, 'Paving')
    m.box(1.2, 1.3, 0.8, -0.2, 0.06, -0.3, 'Plaster_Cream')
    m.windows(1.2, 0.8, 0.08, 2, 0.6, -0.2, -0.3, bw=0.3, lit=0.45)
    m.box(1.24, 0.05, 0.84, -0.2, 0.68, -0.3, 'White')
    m.gable(1.2, 0.8, 0.55, -0.2, 1.36, -0.3, 'Roof_Slate')
    m.box(0.7, 0.9, 0.7, 0.5, 0.06, -0.25, 'WoodDark')
    m.windows(0.7, 0.7, 0.08, 1, 0.8, 0.5, -0.25, bw=0.3, sides=(1, 0, 1, 0), lit=0.5, pane=(0.75, 0.7))
    m.box(0.76, 0.06, 0.76, 0.5, 0.96, -0.25, 'Concrete')
    m.box(0.6, 0.04, 0.35, -0.2, 0.68, 0.27, 'Concrete'); m.box(0.6, 0.16, 0.015, -0.2, 0.72, 0.44, 'GlassSilver')
    m.box(0.22, 0.45, 0.02, -0.45, 0.06, 0.105, 'WoodDark')
    m.box(1.9, 0.14, 0.08, 0, 0.06, -0.9, 'Hedge'); m.tree(-0.75, 0.6, 0.7); m.tree(-0.35, 0.75, 0.5, 'columnar')
    m.car(0.6, 0.65, math.pi / 2)

@model('res2b')
def res2b(m):  # 타운하우스
    m.lot('Lawn')
    cols = ['Plaster_Blue', 'Plaster_Pink', 'Plaster_Yellow']
    roofs = ['Roof_Slate', 'Roof_Brown', 'Roof_Green']
    for i in range(3):
        x = -0.6 + i * 0.6
        m.box(0.56, 1.25, 0.95, x, 0.06, -0.25, cols[i])
        m.windows(0.56, 0.95, 0.08, 2, 0.58, x, -0.25, bw=0.26, sides=(1, 1, 0, 0), lit=0.45)
        m.gable(0.95, 0.56, 0.4, x, 1.31, -0.25, roofs[i], ry=math.pi / 2, over=0.03)
        m.box(0.2, 0.38, 0.02, x + 0.12, 0.06, 0.235, 'WoodDark')
        m.box(0.3, 0.06, 0.2, x + 0.12, 0.06, 0.33, 'Stone')
        m.box(0.12, 0.25, 0.2, x - 0.12, 1.5, -0.25, 'Brick')
        m.box(0.5, 0.12, 0.06, x, 0.06, 0.85, 'Hedge')
        m.tree(x, 0.62, 0.45, m.r.choice(['round', 'blossom', 'columnar']))

@model('res3a')
def res3a(m):  # 필로티 빌라
    m.lot('Paving')
    w, d = 1.6, 1.25
    for (x, z) in [(-0.75, -0.55), (0.75, -0.55), (-0.75, 0.55), (0.75, 0.55), (0, 0.55), (0, -0.55)]:
        m.box(0.1, 0.5, 0.1, x, 0.06, z - 0.05, 'Concrete')
    m.box(0.5, 0.5, 0.6, -0.5, 0.06, -0.35, 'BrickDark')
    m.car(0.1, 0.2, math.pi / 2); m.car(0.5, 0.15, math.pi / 2, 'White')
    m.box(w, 1.55, d, 0, 0.56, -0.05, 'BrickTan')
    m.windows(w, d, 0.56, 3, 0.5, 0, -0.05, bw=0.3, lit=0.45, glass='Glass')
    for f in range(3):
        m.box(0.6, 0.03, 0.22, -0.4, 0.56 + f * 0.5, 0.67, 'White'); m.box(0.6, 0.16, 0.01, -0.4, 0.59 + f * 0.5, 0.78, 'GlassSilver')
    m.box(w + 0.06, 0.14, d + 0.06, 0, 2.11, -0.05, 'Concrete')
    m.box(0.4, 0.4, 0.4, 0.45, 2.11, -0.3, 'Concrete'); m.cyl(0.14, 0.3, -0.4, 2.25, -0.3, 'Metal', seg=12)
    m.sign(0.3, 0.6, 2.05, 0.6, 'Sign_Blue', h=0.1)
    m.tree(-0.85, 0.85, 0.5)

@model('res3b')
def res3b(m):  # 5층 빌라 + 옥상정원
    m.lot('Lawn')
    m.box(1.5, 2.3, 1.1, 0, 0.06, -0.2, 'Plaster_White')
    m.box(0.32, 2.3, 1.12, -0.6, 0.06, -0.2, 'Brick')
    m.windows(1.5, 1.1, 0.06, 5, 0.46, 0, -0.2, bw=0.32, lit=0.5, sill=False)
    for f in range(1, 5):
        m.box(0.8, 0.03, 0.2, 0.25, 0.06 + f * 0.46, 0.45, 'Concrete'); m.box(0.8, 0.14, 0.01, 0.25, 0.09 + f * 0.46, 0.55, 'MetalDark')
    m.box(1.56, 0.1, 1.16, 0, 2.36, -0.2, 'Concrete')
    m.box(1.3, 0.05, 0.9, 0, 2.46, -0.2, 'Grass')
    for (x, z) in [(-0.45, -0.45), (0.45, -0.45), (0.1, 0.05)]: m.tree(x, z, 0.35, 'round', y=2.5)
    m.box(0.7, 0.06, 0.5, 0.5, 0.06, 0.65, 'Paving'); m.bench(0.4, 0.7); m.tree(-0.75, 0.7, 0.55, 'blossom')

@model('res4a')
def res4a(m):  # 판상형 아파트 12층
    m.lot('Lawn')
    fl, fh = 12, 0.3
    w, d = 1.75, 0.62
    m.box(w, fl * fh, d, 0, 0.06, -0.35, 'Plaster_White')
    m.windows(w, d, 0.06, fl, fh, 0, -0.35, bw=0.29, lit=0.45, sides=(0, 1, 1, 1), sill=False)
    for f in range(fl):
        y = 0.06 + f * fh
        m.box(w - 0.04, 0.03, 0.16, 0, y + 0.02, -0.35 + d / 2 + 0.08, 'White')
        m.quad(0, y + fh * 0.55, -0.35 + d / 2 + 0.003, 0, 1, w * 0.92, fh * 0.6, 'GlassLit' if m.r.random() < 0.4 else 'Glass')
        m.box(w - 0.04, 0.1, 0.012, 0, y + 0.05, -0.35 + d / 2 + 0.155, 'GlassSilver')
    for x in (-0.6, 0, 0.6): m.box(0.03, fl * fh, 0.17, x, 0.06, -0.35 + d / 2 + 0.08, 'White')
    m.box(w + 0.04, 0.12, d + 0.2, 0, 0.06 + fl * fh, -0.3, 'Concrete')
    m.box(0.35, 0.35, 0.35, 0.55, 0.18 + fl * fh, -0.4, 'Concrete'); m.box(0.35, 0.35, 0.35, -0.55, 0.18 + fl * fh, -0.4, 'Concrete')
    m.box(0.02, 0.5, 0.3, -w / 2 - 0.01, 0.06 + fl * fh - 0.7, -0.35, 'Sign_Blue')
    m.box(1.8, 0.065, 0.45, 0, 0, 0.7, 'Asphalt')
    for i in range(4): m.car(-0.65 + i * 0.42, 0.7, math.pi / 2)
    for x in (-0.8, -0.3, 0.3, 0.8): m.tree(x, 0.25, 0.45, 'round')

@model('res4b')
def res4b(m):  # 탑상형 14층
    m.lot('Lawn')
    fl, fh = 14, 0.3
    m.box(1.1, fl * fh, 0.6, 0, 0.06, -0.1, 'Plaster_Cream'); m.box(0.6, fl * fh, 1.1, 0, 0.06, -0.1, 'Plaster_Cream')
    m.windows(1.1, 0.6, 0.06, fl, fh, 0, -0.1, bw=0.27, lit=0.45, sides=(0, 0, 1, 1), sill=False)
    m.windows(0.6, 1.1, 0.06, fl, fh, 0, -0.1, bw=0.27, lit=0.45, sides=(1, 1, 0, 0), sill=False)
    for f in range(1, fl):
        y = 0.06 + f * fh
        m.box(0.5, 0.025, 0.12, 0.3, y, 0.51, 'White'); m.box(0.12, 0.025, 0.5, 0.61, y, 0.15, 'White')
    m.box(0.62, 0.3, 1.12, 0, 0.06 + fl * fh, -0.1, 'Roof_Green'); m.box(1.12, 0.15, 0.62, 0, 0.06 + fl * fh, -0.1, 'Concrete')
    m.box(0.22, 0.5, 0.22, 0, 0.36 + fl * fh, -0.1, 'Concrete')
    m.box(1.1, 0.065, 0.3, -0.35, 0, 0.8, 'Paving'); m.bench(-0.6, 0.8); m.tree(0.75, 0.75, 0.6); m.tree(-0.8, -0.75, 0.55, 'pine'); m.tree(0.8, -0.8, 0.5)
    m.box(0.4, 0.02, 0.4, 0.6, 0.06, 0.5, 'Rubber'); m.box(0.08, 0.3, 0.08, 0.55, 0.08, 0.45, 'Yellow')

@model('res5a')
def res5a(m):  # 초고층 쌍둥이 주상복합
    m.lot('Paving')
    m.box(1.85, 0.5, 1.85, 0, 0.06, 0, 'Stone')
    m.windows(1.85, 1.85, 0.06, 1, 0.5, bw=0.3, style='punched', glass='GlassBlue', lit=0.7, sill=False, pane=(0.85, 0.75))
    m.box(1.9, 0.05, 1.9, 0, 0.56, 0, 'Grass')
    fl, fh = 26, 0.27
    for (x, z) in [(-0.45, -0.4), (0.45, 0.4)]:
        m.curtain(0.72, 0.72, 0.6, fl, fh, x, z, glass='GlassSilver', mull='White', bw=0.18, lit=0.4)
        for f in range(2, fl, 2): m.box(0.78, 0.025, 0.78, x, 0.6 + f * fh, z, 'White')
        top = 0.6 + fl * fh
        m.box(0.6, 0.25, 0.6, x, top, z, 'White'); m.box(0.45, 0.35, 0.45, x, top + 0.25, z, 'GlassSilver')
        m.box(0.5, 0.06, 0.5, x, top + 0.6, z, 'White'); m.cyl(0.015, 0.4, x, top + 0.66, z, 'Metal', seg=5); m.sphere(0.03, x, top + 1.07, z, 'LightRed', seg=6, rings=3)
    m.box(0.25, 0.18, 0.95, 0, 0.6 + 16 * fh, 0, 'GlassSilverLit')  # skybridge
    for (x, z) in [(0.6, -0.6), (-0.6, 0.6)]: m.tree(x, z, 0.45, 'round', y=0.6)
    m.sign(0.8, 0, 0.44, 0.93, 'Sign_White', h=0.08)

@model('res5b')
def res5b(m):  # 스카이라인 고급 타워
    m.lot('Lawn')
    m.box(1.7, 0.08, 1.7, 0, 0.06, 0, 'Paving')
    y = 0.14
    for (w, n) in [(1.3, 10), (1.15, 9), (0.98, 8), (0.8, 6)]:
        fh = 0.27
        m.box(w, n * fh, w, 0, y, 0, 'Plaster_Gray')
        m.windows(w, w, y, n, fh, bw=0.22, lit=0.45, glass='GlassBlue', pane=(0.7, 0.72), sill=False)
        for f in range(0, n, 1): m.box(w + 0.05, 0.02, w + 0.05, 0, y + f * fh, 0, 'White')
        y += n * fh
        m.box(w + 0.08, 0.06, w + 0.08, 0, y, 0, 'White')
        y += 0.06
        if w > 0.85:
            for (x, z) in [(-w / 2 + 0.08, -w / 2 + 0.08), (w / 2 - 0.08, w / 2 - 0.08)]: m.tree(x * 0.95, z * 0.95, 0.22, 'round', y=y)
    m.cone(0.45, 0.8, 0, y, 0, 'GlassBlueLit', seg=4)
    m.cyl(0.02, 0.6, 0, y + 0.7, 0, 'Metal', seg=5)
    m.tree(0.8, 0.8, 0.55); m.tree(-0.8, 0.8, 0.55, 'blossom'); m.tree(-0.8, -0.8, 0.55); m.tree(0.8, -0.8, 0.55, 'columnar')

# ====================================================== COMMERCIAL
@model('com1a')
def com1a(m):  # 편의점
    m.lot('Paving')
    m.box(1.5, 0.75, 1.0, 0, 0.06, -0.3, 'Plaster_White')
    m.quad(0, 0.36, 0.205, 0, 1, 1.3, 0.48, 'GlassLit')
    for x in (-0.65, -0.22, 0.22, 0.65): m.box(0.03, 0.5, 0.03, x, 0.1, 0.21, 'MetalDark')
    m.box(1.55, 0.16, 0.06, 0, 0.66, 0.22, 'Sign_Green'); m.box(1.55, 0.04, 0.06, 0, 0.62, 0.22, 'Sign_Blue')
    m.box(1.4, 0.04, 0.45, 0, 0.6, 0.42, 'White')
    m.box(1.54, 0.05, 1.04, 0, 0.81, -0.3, 'Concrete'); m.box(0.3, 0.16, 0.25, 0.4, 0.86, -0.5, 'Metal')
    for x in (-0.5, 0.4):
        m.cyl(0.13, 0.02, x, 0.25, 0.65, 'White', seg=10); m.cyl(0.015, 0.25, x, 0.06, 0.65, 'Metal', seg=5)
        m.cone(0.3, 0.12, x, 0.62, 0.65, 'Sign_Green', seg=8); m.cyl(0.01, 0.56, x, 0.06, 0.65, 'White', seg=4)
    m.box(0.15, 0.4, 0.1, 0.7, 0.06, 0.4, 'Sign_Blue')
    m.box(0.25, 0.3, 0.2, -0.7, 0.06, 0.8, 'Sign_Red')

@model('com1b')
def com1b(m):  # 카페와 빵집
    m.lot('PavingRed')
    for (x, col, aw) in [(-0.47, 'Plaster_Pink', 'Sign_Red'), (0.47, 'Plaster_Green', 'Sign_Green')]:
        m.box(0.88, 0.95, 1.0, x, 0.06, -0.3, col)
        m.quad(x, 0.35, 0.205, 0, 1, 0.7, 0.45, 'GlassLit')
        m.box(0.03, 0.48, 0.03, x, 0.1, 0.21, 'WoodDark')
        m.windows(0.88, 1.0, 0.62, 1, 0.33, x, -0.3, bw=0.3, sides=(1, 0, 0, 0), lit=0.6)
        for i in range(5): m.box(0.17, 0.03, 0.32, x - 0.36 + i * 0.18, 0.6, 0.35, aw if i % 2 == 0 else 'White', 0)
        m.box(0.92, 0.12, 0.05, x, 0.98, 0.22, 'WoodDark'); m.box(0.5, 0.08, 0.03, x, 0.99, 0.245, 'Sign_Yellow')
        m.box(0.92, 0.04, 1.04, x, 1.01, -0.3, 'Roof_Brown')
    for (x, z) in [(-0.6, 0.68), (-0.2, 0.75), (0.3, 0.7)]:
        m.cyl(0.1, 0.02, x, 0.22, z, 'White', seg=10); m.cyl(0.012, 0.22, x, 0.06, z, 'MetalDark', seg=4)
        m.box(0.06, 0.12, 0.06, x + 0.13, 0.06, z, 'Wood'); m.box(0.06, 0.12, 0.06, x - 0.13, 0.06, z, 'Wood')
    for x in (-0.9, 0.9): m.cyl(0.07, 0.12, x, 0.06, 0.85, 'BrickTan', seg=8); m.sphere(0.1, x, 0.24, 0.85, 'Leaf', seg=7, rings=4)

@model('com2a')
def com2a(m):  # 근린상가 3층 (간판 많은)
    m.lot('Paving')
    fl, fh = 4, 0.42
    m.box(1.6, fl * fh, 1.2, 0, 0.06, -0.25, 'Plaster_Gray')
    m.quad(0, 0.27, 0.355, 0, 1, 1.45, 0.38, 'GlassLit')
    m.windows(1.6, 1.2, 0.06 + fh, fl - 1, fh, 0, -0.25, bw=0.4, style='ribbon', lit=0.6, sides=(1, 0, 1, 1), pane=(1, 0.55))
    signs = ['Sign_Red', 'Sign_Blue', 'Sign_Yellow', 'Sign_Green', 'Sign_White']
    for f in range(1, fl):
        y = 0.06 + f * fh
        m.box(1.62, 0.1, 0.04, 0, y + 0.01, 0.36, m.r.choice(signs))
    m.box(1.62, 0.13, 0.05, 0, 0.46, 0.37, 'Sign_Red')
    m.box(0.12, 1.2, 0.18, 0.82, 0.5, 0.25, 'Sign_White')
    for i in range(5): m.box(0.13, 0.18, 0.19, 0.82, 0.55 + i * 0.23, 0.25, signs[i])
    m.box(1.64, 0.08, 1.24, 0, 0.06 + fl * fh, -0.25, 'Concrete')
    m.box(0.4, 0.25, 0.3, -0.4, 0.14 + fl * fh, -0.4, 'Metal'); m.box(0.3, 0.2, 0.3, 0.3, 0.14 + fl * fh, -0.5, 'Metal')
    m.lamp(-0.85, 0.85, 1.0); m.car(0.2, 0.75, 0, 'White')

@model('com2b')
def com2b(m):  # 상점가 아케이드
    m.lot('Paving')
    m.box(1.8, 0.95, 1.05, 0, 0.06, -0.35, 'BrickTan')
    for i in range(4):
        x = -0.68 + i * 0.45
        m.quad(x, 0.33, 0.176, 0, 1, 0.36, 0.42, 'GlassLit')
        m.box(0.4, 0.12, 0.05, x, 0.6, 0.2, ['Sign_Red', 'Sign_Blue', 'Sign_Green', 'Sign_Yellow'][i])
    m.windows(1.8, 1.05, 0.72, 1, 0.28, 0, -0.35, bw=0.3, sides=(1, 0, 1, 1), lit=0.5)
    m.box(1.84, 0.05, 1.09, 0, 1.01, -0.35, 'Roof_Brown')
    m.box(1.8, 0.04, 0.5, 0, 0.72, 0.42, 'GlassSilver')
    for x in (-0.85, -0.3, 0.3, 0.85): m.cyl(0.025, 0.66, x, 0.06, 0.62, 'MetalDark', seg=6)
    for x in (-0.6, 0.6): m.box(0.3, 0.15, 0.3, x, 0.06, 0.85, 'Granite'); m.tree(x, 0.85, 0.35, 'round', y=0.21)

@model('com3a')
def com3a(m):  # 7층 오피스 (리본창)
    m.lot('Paving')
    fl, fh = 7, 0.34
    m.box(1.5, fl * fh, 1.3, 0, 0.06, -0.15, 'Plaster_White')
    m.windows(1.5, 1.3, 0.06 + fh, fl - 1, fh, 0, -0.15, bw=0.3, style='ribbon', glass='GlassBlue', lit=0.5, pane=(1, 0.6))
    m.quad(0, 0.24, 0.505, 0, 1, 1.3, 0.3, 'GlassBlueLit')
    m.box(0.9, 0.05, 0.45, 0, 0.36, 0.72, 'White'); m.cyl(0.02, 0.3, -0.4, 0.06, 0.9, 'Metal', seg=6); m.cyl(0.02, 0.3, 0.4, 0.06, 0.9, 'Metal', seg=6)
    m.box(1.54, 0.1, 1.34, 0, 0.06 + fl * fh, -0.15, 'Concrete')
    m.box(0.6, 0.35, 0.5, 0.3, 0.16 + fl * fh, -0.3, 'ConcreteDark'); m.sign(0.7, 0, 0.06 + fl * fh - 0.12, 0.53, 'Sign_Blue', h=0.12)
    m.tree(-0.8, 0.8, 0.4, 'columnar'); m.tree(0.8, 0.8, 0.4, 'columnar')

@model('com3b')
def com3b(m):  # 쇼핑몰
    m.lot('Paving')
    m.box(1.85, 1.2, 1.4, 0, 0.06, -0.25, 'Plaster_Gray')
    m.box(1.85, 0.3, 0.04, 0, 0.9, 0.47, 'ConcreteDark')
    m.windows(1.85, 1.4, 0.06, 1, 0.8, 0, -0.25, bw=0.35, glass='Glass', lit=0.8, sides=(1, 0, 1, 1), pane=(0.85, 0.8), sill=False)
    m.cyl(0.4, 1.5, 0, 0.06, 0.25, 'GlassBlueLit', seg=20); m.cyl(0.43, 0.06, 0, 1.56, 0.25, 'White', seg=20)
    m.box(1.0, 0.2, 0.05, -0.2, 1.03, 0.48, 'Sign_Red'); m.box(0.4, 0.2, 0.05, 0.7, 1.03, 0.48, 'Sign_Yellow')
    m.box(1.89, 0.06, 1.44, 0, 1.26, -0.25, 'Concrete')
    for i in range(4): m.car(-0.65 + i * 0.4, -0.5, math.pi / 2, y=1.32)
    for x in (-0.8, 0.8): m.lamp(x, 0.85, 0.9)

@model('com4a')
def com4a(m):  # 14층 유리 오피스
    m.lot('Paving')
    m.box(1.8, 0.55, 1.6, 0, 0.06, -0.1, 'Granite')
    m.quad(0, 0.33, 0.705, 0, 1, 1.6, 0.42, 'GlassLit')
    fl, fh = 14, 0.31
    m.curtain(1.3, 1.15, 0.61, fl, fh, 0, -0.15, glass='GlassBlue', bw=0.22)
    top = 0.61 + fl * fh
    m.box(1.34, 0.1, 1.19, 0, top, -0.15, 'Metal'); m.box(0.7, 0.4, 0.6, 0.15, top + 0.1, -0.25, 'MetalDark')
    m.sign(0.6, 0, top - 0.35, 0.44, 'Sign_White', h=0.12)
    m.tree(-0.8, 0.82, 0.4, 'round'); m.tree(0.8, 0.82, 0.4, 'round')

@model('com4b')
def com4b(m):  # 16층 청록 타워 + 헬리패드
    m.lot('Paving')
    m.box(1.7, 0.45, 1.7, 0, 0.06, 0, 'Stone')
    m.windows(1.7, 1.7, 0.06, 1, 0.45, bw=0.34, glass='Glass', lit=0.7, sill=False, pane=(0.85, 0.8))
    m.curtain(1.25, 1.25, 0.51, 9, 0.3, 0, 0, glass='GlassTeal', bw=0.2)
    m.curtain(1.0, 1.0, 0.51 + 2.7, 8, 0.3, 0.1, 0.1, glass='GlassTeal', bw=0.2)
    top = 0.51 + 2.7 + 2.4
    m.box(1.04, 0.08, 1.04, 0.1, top, 0.1, 'Concrete'); m.cyl(0.38, 0.03, 0.1, top + 0.08, 0.1, 'Black', seg=24); m.box(0.25, 0.01, 0.05, 0.1, top + 0.11, 0.1, 'Yellow')
    m.box(0.05, 0.01, 0.25, 0.0, top + 0.11, 0.1, 'Yellow'); m.box(0.05, 0.01, 0.25, 0.2, top + 0.11, 0.1, 'Yellow')

@model('com5a')
def com5a(m):  # 랜드마크 마천루 (테이퍼 + 첨탑)
    m.lot('Paving')
    m.box(1.9, 0.6, 1.9, 0, 0.06, 0, 'Granite')
    m.windows(1.9, 1.9, 0.06, 1, 0.6, bw=0.4, glass='GlassSilver', lit=0.8, sill=False, pane=(0.9, 0.8))
    y = 0.66; fh = 0.3
    for (w, n) in [(1.35, 9), (1.18, 8), (1.0, 8), (0.82, 7), (0.64, 6)]:
        m.curtain(w, w, y, n, fh, glass='GlassSilver', mull='White', bw=0.17, lit=0.35)
        y += n * fh
        m.box(w + 0.06, 0.08, w + 0.06, 0, y, 0, 'White'); y += 0.08
    m.cone(0.4, 1.1, 0, y, 0, 'GlassSilverLit', seg=8); m.cyl(0.02, 1.2, 0, y + 1.0, 0, 'Steel', seg=6); m.sphere(0.035, 0, y + 2.22, 0, 'LightRed', seg=6, rings=3)
    for (x, z) in [(-0.82, 0.82), (0.82, 0.82)]: m.tree(x, z, 0.35, 'round', y=0.66)

@model('com5b')
def com5b(m):  # 쌍둥이 타워 + 스카이브릿지 + 금빛 왕관
    m.lot('Paving')
    m.box(1.9, 0.5, 1.2, 0, 0.06, 0, 'Stone')
    m.windows(1.9, 1.2, 0.06, 1, 0.5, bw=0.35, glass='GlassGold', lit=0.8, sill=False, pane=(0.85, 0.8))
    fl, fh = 30, 0.28
    for x in (-0.48, 0.48):
        m.cyl(0.42, fl * fh, x, 0.56, 0, 'GlassGold', seg=12, caps=True)
        for f in range(0, fl + 1, 1):
            m.cyl(0.44, 0.02, x, 0.56 + f * fh, 0, 'White', seg=12)
        for f in range(fl):
            for k in range(12):
                a = 2 * math.pi * (k + 0.5) / 12
                if m.r.random() < 0.35: m.quad(x + math.cos(a) * 0.405, 0.56 + f * fh + fh / 2, math.sin(a) * 0.405, math.cos(a), math.sin(a), 0.19, fh * 0.8, 'GlassGoldLit')
        top = 0.56 + fl * fh
        m.cyl(0.34, 0.35, x, top, 0, 'GlassGoldLit', seg=12, r2=0.22); m.cone(0.22, 0.8, x, top + 0.35, 0, 'Steel', seg=12); m.cyl(0.015, 0.8, x, top + 1.1, 0, 'Steel', seg=5)
    m.box(0.6, 0.25, 0.3, 0, 0.56 + 13 * fh, 0, 'GlassGoldLit'); m.box(0.6, 0.06, 0.32, 0, 0.56 + 13 * fh - 0.06, 0, 'White')

# ====================================================== INDUSTRIAL
@model('ind1a')
def ind1a(m):  # 창고 (톱니 지붕)
    m.lot('Gravel')
    m.box(1.75, 0.75, 1.25, 0, 0.06, -0.25, 'Metal')
    for i in range(16): m.box(0.012, 0.75, 0.012, -0.85 + i * 0.113, 0.06, 0.37, 'Steel')
    for i in range(4):
        x = -0.66 + i * 0.44
        m.gable(0.44, 1.25, 0.28, x, 0.81, -0.25, 'White', over=0.0)
        m.quad(x + 0.11, 0.95, -0.25, 1, 0, 1.2, 0.1, 'GlassLit')
    for x in (-0.5, 0.1, 0.65): m.box(0.4, 0.5, 0.02, x, 0.06, 0.38, 'MetalDark'); m.box(0.48, 0.04, 0.2, x, 0.6, 0.48, 'Yellow')
    # truck
    m.box(0.75, 0.32, 0.3, -0.2, 0.12, 0.8, 'White'); m.box(0.25, 0.28, 0.28, 0.32, 0.1, 0.8, 'Blue'); m.box(0.05, 0.12, 0.26, 0.45, 0.24, 0.8, 'Glass')
    for x in (-0.45, -0.1, 0.3): m.hcyl(0.07, 0.32, x, 0.08, 0.8, 'Black', axis='z')
    for i in range(3):
        for j in range(2): m.box(0.18, 0.18, 0.18, 0.7 + j * 0.2, 0.06 + i * 0.18 * (j == 0), 0.85 - 0.05 * j, 'Wood')

@model('ind1b')
def ind1b(m):  # 물류센터 + 컨테이너
    m.lot('Asphalt')
    m.box(1.2, 0.9, 1.6, -0.35, 0.06, 0, 'Plaster_Gray')
    m.box(1.22, 0.12, 1.62, -0.35, 0.96, 0, 'Blue')
    for z in (-0.5, -0.1, 0.3, 0.65): m.box(0.02, 0.45, 0.3, 0.26, 0.06, z, 'MetalDark')
    cols = ['Red', 'Blue', 'Green', 'Orange', 'Yellow', 'White']
    for i in range(3):
        for j in range(2):
            for k in range(1 + (i + j) % 3):
                m.box(0.5, 0.2, 0.2, 0.6 + j * 0.0, 0.06 + k * 0.2, -0.65 + i * 0.25 + j * 0.0, m.r.choice(cols))
    m.box(0.55, 0.22, 0.22, 0.62, 0.06, 0.55, 'Red'); m.box(0.55, 0.22, 0.22, 0.62, 0.28, 0.55, 'Blue')
    m.box(0.04, 0.9, 0.04, 0.88, 0.06, -0.85, 'Yellow'); m.box(0.04, 0.9, 0.04, 0.88, 0.06, 0.85, 'Yellow'); m.box(0.06, 0.06, 1.75, 0.88, 0.96, 0, 'Yellow')
    m.box(0.2, 0.1, 0.25, 0.88, 0.85, 0.2, 'Yellow')

@model('ind2a')
def ind2a(m):  # 소규모 벽돌 공장
    m.lot('Gravel')
    m.box(1.3, 0.95, 1.2, -0.25, 0.06, -0.2, 'Brick')
    m.windows(1.3, 1.2, 0.2, 2, 0.35, -0.25, -0.2, bw=0.26, lit=0.5, frame='Concrete')
    m.gable(1.3, 1.2, 0.35, -0.25, 1.01, -0.2, 'Metal', ry=math.pi / 2)
    m.cyl(0.13, 2.0, 0.65, 0.06, -0.6, 'Brick', seg=12, r2=0.1)
    for k in range(3): m.cyl(0.115, 0.08, 0.65, 1.2 + k * 0.25, -0.6, 'White', seg=12)
    emit(m, (0.65, 2.1, -0.6))
    m.box(0.55, 0.55, 0.55, 0.6, 0.06, 0.15, 'Plaster_Gray'); m.box(0.4, 0.4, 0.02, 0.6, 0.06, 0.43, 'MetalDark')
    m.hcyl(0.04, 0.6, 0.35, 0.8, -0.6, 'Steel'); m.box(0.3, 0.3, 0.3, -0.7, 0.06, 0.65, 'Wood')

@model('ind2b')
def ind2b(m):  # 철강 작업장 + 갠트리 크레인
    m.lot('Concrete')
    m.box(1.0, 1.0, 1.5, -0.4, 0.06, 0, 'Steel')
    m.hip(1.0, 1.5, 0.3, -0.4, 1.06, 0, 'Roof_Blue', over=0.03)
    m.box(0.02, 0.7, 0.6, 0.11, 0.06, 0.3, 'MetalDark')
    for z in (-0.8, 0.8):
        m.box(0.06, 1.1, 0.06, 0.25, 0.06, z, 'Yellow'); m.box(0.06, 1.1, 0.06, 0.9, 0.06, z, 'Yellow')
    m.box(0.1, 0.08, 1.7, 0.25, 1.16, 0, 'Yellow'); m.box(0.1, 0.08, 1.7, 0.9, 1.16, 0, 'Yellow')
    m.box(0.75, 0.1, 0.2, 0.57, 1.24, 0.2, 'Orange'); m.cyl(0.01, 0.5, 0.57, 0.74, 0.2, 'MetalDark', seg=4)
    for i in range(4): m.box(0.6, 0.06, 0.08, 0.6, 0.06 + i * 0.06, -0.4 + (i % 2) * 0.1, 'Steel')
    m.box(0.3, 0.2, 0.3, 0.6, 0.06, 0.55, 'BrickDark')

@model('ind3a')
def ind3a(m):  # 공장 + 줄무늬 굴뚝
    m.lot('Gravel')
    m.box(1.2, 1.1, 1.4, -0.35, 0.06, -0.05, 'Plaster_Gray')
    m.windows(1.2, 1.4, 0.5, 1, 0.45, -0.35, -0.05, bw=0.3, style='ribbon', lit=0.6, pane=(1, 0.4))
    for i in range(3): m.gable(0.4, 1.4, 0.22, -0.75 + i * 0.4, 1.16, -0.05, 'Metal', over=0)
    for (x, z, h) in [(0.5, -0.65, 2.6), (0.8, -0.3, 2.2)]:
        for k in range(int(h / 0.26)):
            m.cyl(0.14 - k * 0.006, 0.26, x, 0.06 + k * 0.26, z, 'Red' if k % 2 else 'White', seg=14, r2=0.14 - (k + 1) * 0.006)
        emit(m, (x, 0.1 + h, z))
    m.cyl(0.28, 0.8, 0.55, 0.06, 0.45, 'Metal', seg=18); m.sphere(0.28, 0.55, 0.86, 0.45, 'Metal', seg=18, rings=5, half=True)
    m.hcyl(0.045, 0.7, 0.2, 0.7, 0.45, 'Steel'); m.hcyl(0.045, 0.8, 0.55, 0.95, 0.0, 'Steel', axis='z')
    m.box(0.02, 0.5, 0.4, 0.26, 0.06, 0.2, 'Yellow')

@model('ind3b')
def ind3b(m):  # 화학 공장 (구형 탱크·파이프)
    m.lot('Concrete')
    for (x, z) in [(-0.5, -0.5), (0.1, -0.5)]:
        m.sphere(0.3, x, 0.55, z, 'White', seg=16, rings=10)
        for a in range(4): m.cyl(0.02, 0.45, x + math.cos(a * 1.57 + 0.78) * 0.22, 0.06, z + math.sin(a * 1.57 + 0.78) * 0.22, 'Steel', seg=5)
    for (x, z) in [(-0.55, 0.35), (-0.15, 0.35)]: m.cyl(0.18, 0.9, x, 0.06, z, 'Metal', seg=14); m.cyl(0.19, 0.04, x, 0.5, z, 'Orange', seg=14)
    m.cyl(0.05, 2.4, 0.7, 0.06, -0.7, 'Steel', seg=8); m.sphere(0.08, 0.7, 2.5, -0.7, 'Orange', seg=8, rings=4)
    emit(m, (0.7, 2.55, -0.7))
    for y in (0.35, 0.7): m.hcyl(0.035, 1.5, 0, y, -0.05, 'Steel'); m.hcyl(0.035, 1.3, 0.55, y + 0.1, 0.2, 'Yellow', axis='z')
    m.box(0.5, 0.5, 0.5, 0.55, 0.06, 0.55, 'Plaster_Gray'); m.windows(0.5, 0.5, 0.06, 1, 0.5, 0.55, 0.55, bw=0.25, lit=0.6)

@model('ind4a')
def ind4a(m):  # 대형 공장 (냉각탑·사일로·컨베이어)
    m.lot('Gravel')
    m.cyl(0.5, 0.6, -0.45, 0.06, -0.4, 'Concrete', seg=24, r2=0.36, caps=False); m.cyl(0.36, 0.7, -0.45, 0.66, -0.4, 'Concrete', seg=24, r2=0.42, caps=False)
    m.cyl(0.35, 0.02, -0.45, 1.3, -0.4, 'ConcreteDark', seg=24)
    emit(m, (-0.45, 1.5, -0.4))
    for i in range(3): m.cyl(0.17, 1.3, 0.25 + i * 0.36, 0.06, -0.55, 'White', seg=14); m.cone(0.17, 0.18, 0.25 + i * 0.36, 1.36, -0.55, 'Metal', seg=14)
    m.box(1.1, 0.06, 0.06, 0.6, 1.5, -0.55, 'Steel')
    m.box(1.0, 0.75, 0.8, 0.35, 0.06, 0.45, 'Steel'); m.hip(1.0, 0.8, 0.2, 0.35, 0.81, 0.45, 'Roof_Blue', over=0.03)
    m.box(0.12, 0.1, 1.0, -0.45, 0.7, 0.35, 'Yellow'); m.cyl(0.02, 0.7, -0.45, 0.06, 0.75, 'Yellow', seg=5)
    m.cyl(0.11, 2.7, -0.85, 0.06, 0.75, 'Red', seg=12, r2=0.08); m.cyl(0.115, 0.12, -0.85, 2.3, 0.75, 'White', seg=12)
    emit(m, (-0.85, 2.85, 0.75))

@model('ind4b')
def ind4b(m):  # 제철소
    m.lot('Concrete')
    m.box(1.7, 1.3, 0.9, 0, 0.06, -0.45, 'BrickDark')
    m.box(1.72, 0.15, 0.92, 0, 1.36, -0.45, 'Metal')
    m.windows(1.7, 0.9, 0.8, 1, 0.4, 0, -0.45, bw=0.3, style='ribbon', lit=0.7, pane=(1, 0.35))
    for i, x in enumerate([-0.65, -0.25, 0.15]):
        h = 2.6 + i * 0.3
        m.cyl(0.12, h, x, 1.36, -0.65, 'ConcreteDark', seg=12, r2=0.09); m.cyl(0.1, 0.1, x, 1.36 + h - 0.3, -0.65, 'Red', seg=12)
        emit(m, (x, 1.4 + h, -0.65))
    m.cyl(0.3, 1.6, 0.6, 0.06, 0.45, 'Steel', seg=16, r2=0.22); m.cone(0.22, 0.3, 0.6, 1.66, 0.45, 'Steel', seg=16)
    m.hcyl(0.06, 1.2, 0.0, 1.1, 0.25, 'Orange'); m.hcyl(0.05, 0.7, 0.6, 1.2, -0.0, 'Orange', axis='z')
    m.box(0.6, 0.35, 0.4, -0.5, 0.06, 0.55, 'Steel'); m.box(0.5, 0.15, 0.3, -0.5, 0.41, 0.55, 'Orange')

@model('ind5a')
def ind5a(m):  # 첨단 연구 캠퍼스
    m.lot('Lawn')
    m.box(1.96, 0.065, 0.35, 0, 0, 0.5, 'Paving')
    m.box(1.3, 0.5, 0.9, -0.2, 0.06, -0.35, 'White'); m.windows(1.3, 0.9, 0.06, 1, 0.5, -0.2, -0.35, bw=0.25, style='ribbon', glass='GlassTeal', lit=0.6, pane=(1, 0.6))
    m.box(1.1, 0.5, 0.8, 0.15, 0.56, -0.25, 'White'); m.windows(1.1, 0.8, 0.56, 1, 0.5, 0.15, -0.25, bw=0.25, style='ribbon', glass='GlassTeal', lit=0.6, pane=(1, 0.6))
    m.box(0.9, 0.5, 0.7, -0.1, 1.06, -0.4, 'White'); m.windows(0.9, 0.7, 1.06, 1, 0.5, -0.1, -0.4, bw=0.25, style='ribbon', glass='GlassTeal', lit=0.6, pane=(1, 0.6))
    for (x, z) in [(-0.35, -0.55), (0.0, -0.55), (0.25, -0.25), (-0.35, -0.25)]:
        m.box(0.3, 0.02, 0.22, x, 1.6, z, 'Solar')
    m.box(0.5, 0.04, 0.4, 0.5, 1.06, -0.05, 'Grass'); m.tree(0.55, -0.05, 0.25, 'round', y=1.1)
    m.cyl(0.25, 0.04, 0.6, 0.06, 0.25, 'Water', seg=16)
    for (x, z) in [(-0.85, 0.85), (0.85, 0.85), (-0.85, 0.15)]: m.tree(x, z, 0.5, m.r.choice(['round', 'columnar']))
    m.sign(0.5, -0.2, 0.3, 0.115, 'Sign_Green', h=0.08)

@model('ind5b')
def ind5b(m):  # 반도체 클린룸
    m.lot('Lawn')
    m.box(1.7, 0.9, 1.1, 0, 0.06, -0.3, 'Plaster_White')
    m.box(1.72, 0.12, 1.12, 0, 0.5, -0.3, 'Sign_Blue')
    m.windows(1.7, 1.1, 0.06, 1, 0.38, 0, -0.3, bw=0.28, style='ribbon', glass='GlassBlue', lit=0.7, sides=(1, 0, 0, 0), pane=(1, 0.6))
    for i in range(5): m.box(0.2, 0.15, 0.3, -0.6 + i * 0.3, 0.96, -0.4, 'Metal')
    for i in range(3): m.cyl(0.1, 0.6, -0.65 + i * 0.25, 0.06, 0.6, 'White', seg=12); m.cyl(0.105, 0.03, -0.65 + i * 0.25, 0.4, 0.6, 'Sign_Blue', seg=12)
    for (x, z) in [(0.3, 0.55), (0.6, 0.55), (0.3, 0.85), (0.6, 0.85)]: m.box(0.26, 0.02, 0.24, x, 0.2, z, 'Solar'); m.box(0.02, 0.14, 0.02, x, 0.06, z, 'Metal')
    m.tree(0.9, 0.9, 0.35, 'columnar'); m.tree(-0.9, 0.9, 0.35, 'columnar')

# ====================================================== PUBLIC
@model('school')
def school(m):
    m.lot('Field')
    m.cyl(0.55, 0.01, 0.35, 0.06, 0.35, 'Track', seg=28, sx=1.0, sz=0.75); m.cyl(0.42, 0.012, 0.35, 0.06, 0.35, 'Field', seg=28, sx=1.0, sz=0.7)
    m.box(1.8, 1.1, 0.55, 0, 0.06, -0.65, 'Plaster_Cream'); m.windows(1.8, 0.55, 0.06, 3, 0.36, 0, -0.65, bw=0.3, style='ribbon', lit=0.5, pane=(1, 0.55))
    m.box(0.55, 1.1, 1.0, -0.62, 0.06, 0.1, 'Plaster_Cream'); m.windows(0.55, 1.0, 0.06, 3, 0.36, -0.62, 0.1, bw=0.3, style='ribbon', lit=0.5, pane=(1, 0.55), sides=(1, 0, 1, 0))
    m.box(1.84, 0.08, 0.59, 0, 1.16, -0.65, 'Roof_Green'); m.box(0.59, 0.08, 1.04, -0.62, 1.16, 0.1, 'Roof_Green')
    m.box(0.35, 0.45, 0.35, 0, 1.16, -0.65, 'Plaster_Cream'); m.cyl(0.12, 0.02, 0, 1.38, -0.46, 'White', seg=16); m.hip(0.35, 0.35, 0.25, 0, 1.61, -0.65, 'Roof_Green', over=0.04)
    m.cyl(0.012, 1.3, 0.85, 0.06, 0.85, 'Metal', seg=5); m.box(0.25, 0.16, 0.01, 0.98, 1.2, 0.85, 'Sign_White')
    for x in (0.0, 0.55): m.box(0.03, 0.4, 0.15, x + 0.35, 0.06, -0.15, 'White')

@model('middle')
def middle(m):  # 중학교 + 체육관
    m.lot('Field')
    m.box(1.8, 1.4, 0.6, 0, 0.06, -0.6, 'Brick'); m.windows(1.8, 0.6, 0.06, 4, 0.34, 0, -0.6, bw=0.28, lit=0.5, frame='Concrete')
    m.box(1.84, 0.08, 0.64, 0, 1.46, -0.6, 'Concrete'); m.box(0.5, 0.25, 0.06, 0, 1.2, -0.29, 'Sign_White')
    m.box(0.9, 0.55, 0.7, 0.4, 0.06, 0.35, 'Plaster_Gray'); m.cyl(0.36, 0.9, 0.4, 0.4, 0.35, 'Roof_Blue', seg=16, sx=1.0, sz=0.9, caps=True)
    m.box(0.6, 0.012, 0.8, -0.55, 0.06, 0.4, 'Track'); m.box(0.03, 0.35, 0.03, -0.55, 0.06, 0.05, 'White'); m.box(0.12, 0.09, 0.02, -0.55, 0.36, 0.06, 'White')

@model('univ')
def univ(m):  # 대학교 본관 (돔 + 열주)
    m.lot('Lawn')
    m.box(0.45, 0.065, 1.96, 0, 0, 0.0, 'Paving')
    m.box(1.7, 0.12, 0.85, 0, 0.06, -0.55, 'Stone'); m.box(1.6, 0.95, 0.75, 0, 0.18, -0.58, 'Stone')
    m.windows(1.6, 0.75, 0.25, 2, 0.4, 0, -0.58, bw=0.24, lit=0.5, frame='Stone', sides=(0, 1, 1, 1))
    for i in range(6): m.cyl(0.045, 0.85, -0.5 + i * 0.2, 0.18, -0.13, 'White', seg=10)
    m.box(1.2, 0.1, 0.25, 0, 1.03, -0.13, 'White'); m.gable(1.2, 0.25, 0.22, 0, 1.13, -0.13, 'Stone', ry=0, over=0.02)
    m.box(1.64, 0.08, 0.79, 0, 1.13, -0.58, 'White')
    m.cyl(0.32, 0.3, 0, 1.21, -0.6, 'Stone', seg=20); m.sphere(0.33, 0, 1.51, -0.6, 'Copper', seg=20, rings=8, half=True); m.cyl(0.03, 0.25, 0, 1.82, -0.6, 'Copper', seg=6)
    for (x, z) in [(-0.6, 0.4), (0.6, 0.4), (-0.6, 0.85), (0.6, 0.85)]: m.tree(x, z, 0.5, 'round')
    m.box(0.3, 0.25, 0.1, 0, 0.06, 0.88, 'Granite'); m.sign(0.25, 0, 0.22, 0.94, 'Sign_White', h=0.06)

@model('library')
def library(m):
    m.lot('Paving')
    m.box(1.5, 0.6, 1.1, 0, 0.06, -0.3, 'GlassLit')
    for i in range(16): m.box(0.035, 0.6, 0.06, -0.74 + i * 0.099, 0.06, 0.26, 'Wood')
    m.box(1.7, 0.08, 1.3, 0, 0.66, -0.3, 'White')
    m.box(1.2, 0.5, 0.9, -0.1, 0.74, -0.35, 'Plaster_White'); m.windows(1.2, 0.9, 0.74, 1, 0.5, -0.1, -0.35, bw=0.2, style='ribbon', lit=0.6, pane=(1, 0.5))
    m.box(1.24, 0.06, 0.94, -0.1, 1.24, -0.35, 'Wood')
    # 책 모양 조형물
    for i, c in enumerate(['Red', 'Blue', 'Yellow', 'Green']): m.box(0.08, 0.45 - i * 0.04, 0.3, 0.55 + i * 0.09, 0.06, 0.6, c)
    m.bench(-0.4, 0.65); m.tree(-0.85, 0.85, 0.5); m.tree(0.1, 0.85, 0.4, 'columnar')

@model('hospital')
def hospital(m):
    m.lot('Paving')
    fl, fh = 6, 0.3
    m.box(1.6, fl * fh, 1.0, 0, 0.06, -0.4, 'Plaster_White'); m.windows(1.6, 1.0, 0.06 + fh, fl - 1, fh, 0, -0.4, bw=0.24, style='ribbon', lit=0.6, glass='GlassBlue', pane=(1, 0.5))
    m.box(1.0, 0.36, 0.6, 0.3, 0.06, 0.35, 'Plaster_White'); m.quad(0.3, 0.22, 0.655, 0, 1, 0.8, 0.26, 'GlassLit')
    m.box(1.1, 0.04, 0.35, 0.3, 0.42, 0.78, 'Sign_Red')
    top = 0.06 + fl * fh
    m.box(1.64, 0.08, 1.04, 0, top, -0.4, 'Concrete')
    m.cyl(0.36, 0.02, 0, top + 0.08, -0.4, 'Black', seg=24); m.box(0.24, 0.01, 0.05, 0, top + 0.105, -0.4, 'White'); m.box(0.05, 0.01, 0.24, -0.1, top + 0.105, -0.4, 'White'); m.box(0.05, 0.01, 0.24, 0.1, top + 0.105, -0.4, 'White')
    m.box(0.36, 0.1, 0.04, 0, top - 0.35, 0.115, 'Sign_Red'); m.box(0.1, 0.36, 0.04, 0, top - 0.48, 0.115, 'Sign_Red')
    m.box(0.55, 0.24, 0.26, -0.55, 0.08, 0.7, 'White'); m.box(0.55, 0.04, 0.27, -0.55, 0.2, 0.7, 'Sign_Red'); m.box(0.1, 0.04, 0.08, -0.55, 0.33, 0.7, 'LightRed')

@model('clinic')
def clinic(m):  # 보건소
    m.lot('Lawn')
    m.box(1.5, 0.8, 0.9, 0, 0.06, -0.3, 'Plaster_White'); m.windows(1.5, 0.9, 0.06, 2, 0.4, 0, -0.3, bw=0.28, lit=0.5)
    m.box(1.54, 0.06, 0.94, 0, 0.86, -0.3, 'Green'); m.box(0.4, 0.12, 0.04, 0, 0.7, 0.17, 'Sign_Green')
    m.box(0.3, 0.08, 0.04, 0.55, 0.65, 0.17, 'Sign_Green'); m.box(0.08, 0.3, 0.04, 0.55, 0.54, 0.17, 'Sign_Green')
    m.box(0.6, 0.04, 0.3, 0, 0.42, 0.3, 'White'); m.tree(-0.8, 0.7, 0.5); m.tree(0.8, 0.7, 0.5, 'blossom'); m.bench(-0.3, 0.75)

@model('police')
def police(m):
    m.lot('Paving')
    m.box(1.5, 1.0, 0.95, 0, 0.06, -0.4, 'Plaster_Blue'); m.windows(1.5, 0.95, 0.06, 3, 0.33, 0, -0.4, bw=0.28, lit=0.5)
    m.box(1.54, 0.1, 0.99, 0, 1.06, -0.4, 'Roof_Blue'); m.box(0.8, 0.14, 0.04, 0, 0.82, 0.09, 'Sign_Blue')
    m.cyl(0.012, 1.4, -0.8, 0.06, 0.2, 'Metal', seg=5); m.box(0.25, 0.15, 0.01, -0.67, 1.3, 0.2, 'Sign_White')
    for x in (-0.2, 0.4):
        m.car(x, 0.55, 0, 'White'); m.box(0.12, 0.04, 0.05, x - 0.04, 0.34, 0.5, 'LightRed'); m.box(0.12, 0.04, 0.05, x - 0.04, 0.34, 0.6, 'LightBlue')

@model('fire')
def fire(m):
    m.lot('Concrete')
    m.box(1.6, 1.05, 1.05, -0.1, 0.06, -0.3, 'Brick'); m.windows(1.6, 1.05, 0.66, 1, 0.4, -0.1, -0.3, bw=0.28, lit=0.5, frame='Concrete')
    for x in (-0.6, -0.1, 0.4): m.box(0.42, 0.55, 0.02, x, 0.06, 0.235, 'Red'); m.box(0.34, 0.45, 0.02, x, 0.1, 0.24, 'GlassLit')
    m.box(1.64, 0.08, 1.09, -0.1, 1.11, -0.3, 'ConcreteDark'); m.box(0.7, 0.14, 0.04, -0.1, 0.68, 0.24, 'Sign_Red')
    m.box(0.36, 2.0, 0.36, 0.82, 0.06, -0.65, 'Brick'); m.box(0.42, 0.1, 0.42, 0.82, 2.06, -0.65, 'ConcreteDark')
    for x in (-0.6, -0.1):
        m.box(0.3, 0.26, 0.85, x, 0.12, 0.6, 'Red'); m.box(0.28, 0.12, 0.25, x, 0.38, 0.32, 'Red'); m.box(0.26, 0.08, 0.02, x, 0.4, 0.2, 'Glass'); m.box(0.08, 0.05, 0.7, x, 0.38, 0.7, 'Metal')

@model('cityhall')
def cityhall(m):  # 시청
    m.lot('Paving')
    m.box(1.8, 0.065, 0.7, 0, 0, 0.6, 'Grass')
    m.box(1.4, 1.5, 0.9, -0.1, 0.06, -0.5, 'Stone'); m.windows(1.4, 0.9, 0.06, 4, 0.37, -0.1, -0.5, bw=0.24, lit=0.5, frame='Stone')
    m.box(1.44, 0.1, 0.94, -0.1, 1.56, -0.5, 'Granite'); m.box(0.4, 0.2, 0.4, -0.1, 1.66, -0.5, 'Granite')
    m.cyl(0.6, 1.3, 0.45, 0.06, -0.3, 'GlassBlueLit', seg=24, r2=0.25, caps=True, sx=0.9, sz=0.7)
    for i in range(8): m.cyl(0.6 - i * 0.045, 0.02, 0.45, 0.06 + i * 0.16, -0.3, 'White', seg=24, sx=0.9, sz=0.7)
    m.box(0.9, 0.14, 0.04, -0.2, 1.15, -0.04, 'Sign_White')
    for i, c in enumerate(['Red', 'Blue', 'Green']):
        x = -0.6 + i * 0.25
        m.cyl(0.012, 1.1, x, 0.06, 0.25, 'Metal', seg=5); m.box(0.18, 0.12, 0.01, x + 0.09, 1.0, 0.25, c)
    m.cyl(0.25, 0.08, 0.4, 0.06, 0.6, 'Stone', seg=16); m.cyl(0.22, 0.02, 0.4, 0.13, 0.6, 'Water', seg=16)

@model('community')
def community(m):  # 행정복지센터
    m.lot('Paving')
    m.box(1.5, 1.05, 0.95, 0, 0.06, -0.35, 'BrickTan'); m.windows(1.5, 0.95, 0.06, 3, 0.35, 0, -0.35, bw=0.28, lit=0.5)
    m.box(1.54, 0.08, 0.99, 0, 1.11, -0.35, 'Concrete'); m.box(0.95, 0.12, 0.04, 0, 0.86, 0.14, 'Sign_Blue')
    m.box(0.7, 0.04, 0.4, 0, 0.42, 0.33, 'White'); m.cyl(0.02, 0.36, -0.3, 0.06, 0.5, 'White', seg=5); m.cyl(0.02, 0.36, 0.3, 0.06, 0.5, 'White', seg=5)
    m.tree(-0.8, 0.8, 0.45); m.tree(0.8, 0.8, 0.45); m.bench(0.5, 0.75)

@model('post')
def post(m):  # 우체국
    m.lot('Paving')
    m.box(1.4, 0.8, 0.9, 0, 0.06, -0.35, 'Plaster_White'); m.windows(1.4, 0.9, 0.06, 2, 0.4, 0, -0.35, bw=0.28, lit=0.5)
    m.box(1.44, 0.1, 0.94, 0, 0.86, -0.35, 'Sign_Red'); m.box(0.6, 0.12, 0.04, 0, 0.66, 0.11, 'Sign_Red')
    m.box(0.14, 0.32, 0.12, 0.6, 0.06, 0.5, 'Sign_Red'); m.box(0.16, 0.03, 0.14, 0.6, 0.38, 0.5, 'Sign_Red')
    m.box(0.45, 0.25, 0.25, -0.45, 0.1, 0.55, 'Sign_Red'); m.box(0.18, 0.22, 0.24, -0.15, 0.08, 0.55, 'Sign_Red'); m.box(0.04, 0.1, 0.22, -0.06, 0.2, 0.55, 'Glass')

@model('daycare')
def daycare(m):  # 어린이집
    m.lot('Lawn')
    m.box(1.3, 0.8, 0.8, -0.2, 0.06, -0.45, 'Plaster_Yellow')
    for i, c in enumerate(['Red', 'Blue', 'Green', 'Orange']):
        m.cyl(0.11, 0.01, -0.65 + i * 0.3, 0.42, -0.044, 'GlassLit', seg=12, caps=True) if False else m.quad(-0.65 + i * 0.3, 0.45, -0.044, 0, 1, 0.2, 0.2, 'GlassLit')
        m.box(0.24, 0.04, 0.03, -0.65 + i * 0.3, 0.33, -0.04, c)
    m.gable(1.3, 0.8, 0.4, -0.2, 0.86, -0.45, 'Roof_Red', ry=math.pi / 2)
    m.box(1.0, 0.02, 0.7, 0.3, 0.06, 0.45, 'Rubber')
    m.box(0.25, 0.4, 0.25, 0.1, 0.06, 0.35, 'Blue'); m.box(0.18, 0.03, 0.5, 0.1, 0.28, 0.65, 'Yellow', 0)
    m.sphere(0.12, 0.6, 0.18, 0.3, 'Red', seg=10, rings=6, half=True); m.sphere(0.1, 0.65, 0.16, 0.65, 'Green', seg=10, rings=6, half=True)
    for i in range(10): m.box(0.03, 0.18, 0.03, -0.9 + i * 0.2, 0.06, 0.92, ['Red', 'Yellow', 'Blue', 'Green'][i % 4])

@model('museum')
def museum(m):  # 박물관 (유리 피라미드)
    m.lot('Paving')
    m.box(1.8, 0.75, 0.75, 0, 0.06, -0.55, 'Stone'); m.box(0.6, 0.75, 1.1, -0.6, 0.06, 0.05, 'Stone')
    for i in range(7): m.box(0.04, 0.55, 0.02, -0.6 + i * 0.2, 0.15, -0.17, 'Glass')
    m.box(1.84, 0.06, 0.79, 0, 0.81, -0.55, 'Granite'); m.box(0.64, 0.06, 1.14, -0.6, 0.81, 0.05, 'Granite')
    m.cone(0.62, 0.7, 0.35, 0.06, 0.35, 'GlassSilverLit', seg=4)
    for k in range(1, 4): m.cyl(0.62 - k * 0.15, 0.01, 0.35, 0.06 + k * 0.17, 0.35, 'Metal', seg=4, ry=0)
    m.box(0.5, 0.02, 0.2, 0.35, 0.06, 0.85, 'Water')

@model('arts')
def arts(m):  # 문화예술회관
    m.lot('Paving')
    m.box(1.7, 0.6, 1.2, 0, 0.06, -0.2, 'GlassLit')
    for i in range(3):
        x = -0.55 + i * 0.55
        m.cyl(0.32, 1.2, x, 0.66, -0.2, 'White', seg=20, sx=0.9, sz=1.6, r2=0.1) if False else m.sphere(0.5, x, 0.66, -0.2, 'White', seg=18, rings=8, half=True, sx=0.6, sz=1.2, sy=1.4)
    m.box(1.74, 0.06, 1.24, 0, 0.62, -0.2, 'Concrete')
    m.box(1.2, 0.2, 0.05, 0, 0.42, 0.42, 'Sign_Purple' if False else 'Purple')
    for x in (-0.7, 0.7): m.lamp(x, 0.8, 0.9)

@model('gym')
def gym(m):
    m.lot('Paving')
    m.cyl(0.88, 0.5, 0, 0.06, 0, 'Plaster_White', seg=32)
    m.windows(1.2, 1.2, 0.1, 1, 0.4, bw=0.3, sides=(1, 0, 0, 0), lit=0.6) if False else None
    for k in range(24):
        a = 2 * math.pi * k / 24
        m.quad(math.cos(a) * 0.885, 0.3, math.sin(a) * 0.885, math.cos(a), math.sin(a), 0.18, 0.3, 'GlassLit' if k % 3 else 'Glass')
    m.sphere(0.9, 0, 0.56, 0, 'GlassSilver', seg=32, rings=10, half=True, sy=0.5)
    for k in range(12):
        a = 2 * math.pi * k / 12
        m.box(0.03, 0.02, 0.9, math.cos(a) * 0.45, 0.56 + 0.3, math.sin(a) * 0.45, 'White', ry=-a + math.pi / 2)

@model('pool')
def pool(m):  # 수영장
    m.lot('Paving')
    m.box(1.4, 0.05, 1.0, -0.15, 0.06, 0.25, 'White'); m.box(1.3, 0.02, 0.9, -0.15, 0.09, 0.25, 'Water')
    for i in range(5): m.box(1.3, 0.01, 0.015, -0.15, 0.115, -0.1 + i * 0.18, 'Sign_Red' if i % 2 else 'Yellow')
    m.box(1.8, 0.6, 0.45, 0, 0.06, -0.72, 'Plaster_Blue'); m.windows(1.8, 0.45, 0.06, 1, 0.6, 0, -0.72, bw=0.3, lit=0.6, sides=(1, 0, 0, 0))
    m.box(1.84, 0.05, 0.49, 0, 0.66, -0.72, 'White')
    m.box(0.1, 0.7, 0.1, 0.8, 0.06, 0.1, 'Yellow'); m.box(0.12, 0.03, 0.75, 0.8, 0.45, 0.45, 'Blue', 0)
    for i in range(3): m.cone(0.13, 0.1, -0.75 + i * 0.3, 0.6, 0.85, ['Sign_Red', 'Sign_Blue', 'Sign_Yellow'][i], seg=8); m.cyl(0.01, 0.55, -0.75 + i * 0.3, 0.06, 0.85, 'White', seg=4)

@model('stadium')
def stadium(m):  # 축구 경기장
    m.lot('Paving')
    m.box(1.1, 0.012, 0.7, 0, 0.06, 0, 'Field'); m.box(0.02, 0.013, 0.7, 0, 0.061, 0, 'White')
    m.cyl(0.12, 0.013, 0, 0.061, 0, 'Field', seg=16, caps=True)
    for k in range(28):
        a = 2 * math.pi * (k + 0.5) / 28
        x, z = math.cos(a) * 0.82, math.sin(a) * 0.6
        m.box(0.2, 0.45 + 0.1 * abs(math.sin(a)), 0.18, x, 0.06, z, 'Plaster_Gray' if k % 2 else 'Concrete', ry=-a + math.pi / 2)
        m.box(0.2, 0.04, 0.2, x * 1.04, 0.5 + 0.1 * abs(math.sin(a)), z * 1.04, 'Sign_Blue' if k % 2 else 'Sign_Red', ry=-a + math.pi / 2)
    for (x, z) in [(-0.85, -0.75), (0.85, -0.75), (-0.85, 0.75), (0.85, 0.75)]:
        m.cyl(0.02, 1.2, x, 0.06, z, 'MetalDark', seg=6); m.box(0.2, 0.12, 0.05, x, 1.26, z, 'Lamp')

@model('senior')
def senior(m):  # 노인 복지관 (한옥풍)
    m.lot('Lawn')
    m.box(1.5, 0.12, 0.95, 0, 0.06, -0.35, 'Stone'); m.box(1.4, 0.6, 0.85, 0, 0.18, -0.37, 'Plaster_Cream')
    for i in range(7): m.box(0.05, 0.6, 0.05, -0.66 + i * 0.22, 0.18, 0.07, 'Wood')
    m.windows(1.4, 0.85, 0.18, 1, 0.6, 0, -0.37, bw=0.22, lit=0.5, sides=(1, 0, 1, 1))
    m.hip(1.4, 0.85, 0.45, 0, 0.78, -0.37, 'Giwa', over=0.22)
    m.box(0.6, 0.1, 0.4, 0.45, 0.06, 0.55, 'Wood'); m.tree(-0.7, 0.6, 0.6, 'pine'); m.bench(0.0, 0.75); m.tree(0.8, 0.85, 0.4, 'blossom')
    for i in range(4): m.box(0.18, 0.08, 0.3, -0.55 + i * 0.22, 0.06, 0.85, 'Soil'); m.box(0.14, 0.06, 0.26, -0.55 + i * 0.22, 0.14, 0.85, 'LeafLight')

@model('play')
def play(m):
    m.lot('Sand')
    m.box(1.1, 0.012, 1.1, -0.35, 0.06, -0.35, 'Rubber')
    m.box(0.35, 0.65, 0.35, -0.55, 0.06, -0.55, 'Red'); m.box(0.42, 0.04, 0.42, -0.55, 0.71, -0.55, 'Yellow'); m.cone(0.32, 0.3, -0.55, 0.75, -0.55, 'Blue', seg=4)
    m.box(0.22, 0.03, 0.85, -0.55, 0.4, -0.05, 'Yellow', 0)
    for x in (0.25, 0.85):
        m.cyl(0.02, 0.9, x, 0.06, 0.3, 'Orange', seg=5); m.cyl(0.02, 0.9, x, 0.06, 0.7, 'Orange', seg=5)
    m.hcyl(0.02, 0.65, 0.55, 0.96, 0.3, 'Orange'); m.hcyl(0.02, 0.65, 0.55, 0.96, 0.7, 'Orange')
    for x in (0.4, 0.7): m.box(0.16, 0.025, 0.1, x, 0.3, 0.5, 'Blue'); m.cyl(0.004, 0.65, x - 0.06, 0.32, 0.5, 'MetalDark', seg=3); m.cyl(0.004, 0.65, x + 0.06, 0.32, 0.5, 'MetalDark', seg=3)
    m.box(0.8, 0.03, 0.12, 0.45, 0.22, -0.5, 'Green'); m.cyl(0.05, 0.16, 0.45, 0.06, -0.5, 'MetalDark', seg=8)
    m.sphere(0.25, 0.4, 0.06, 0.0, 'Purple', seg=12, rings=6, half=True); m.tree(-0.85, 0.85, 0.5)

@model('recycle')
def recycle(m):
    m.lot('Concrete')
    m.box(1.3, 0.85, 0.95, -0.25, 0.06, -0.45, 'Plaster_Green'); m.gable(1.3, 0.95, 0.3, -0.25, 0.91, -0.45, 'Metal', ry=math.pi / 2)
    m.box(0.6, 0.5, 0.02, -0.25, 0.06, 0.03, 'MetalDark'); m.box(0.3, 0.3, 0.04, 0.2, 0.6, 0.04, 'Sign_Green')
    for i, c in enumerate(['Blue', 'Yellow', 'Green', 'Red', 'White']):
        m.box(0.24, 0.32, 0.22, -0.7 + i * 0.3, 0.06, 0.55, c); m.box(0.26, 0.03, 0.24, -0.7 + i * 0.3, 0.38, 0.55, 'MetalDark')
    m.box(0.3, 0.3, 0.7, 0.75, 0.1, -0.2, 'Green'); m.box(0.3, 0.25, 0.22, 0.75, 0.1, 0.25, 'White'); m.box(0.28, 0.12, 0.02, 0.75, 0.22, 0.36, 'Glass')

@model('sewage')
def sewage(m):
    m.lot('Concrete')
    for (x, z, r) in [(-0.45, -0.4, 0.48), (0.45, 0.4, 0.45), (0.5, -0.5, 0.3)]:
        m.cyl(r, 0.28, x, 0.06, z, 'Concrete', seg=28); m.cyl(r - 0.04, 0.01, x, 0.32, z, 'Water', seg=28)
        m.box(r * 2, 0.03, 0.04, x, 0.37, z, 'Steel'); m.cyl(0.04, 0.08, x, 0.33, z, 'Steel', seg=8)
    m.box(0.55, 0.5, 0.45, -0.55, 0.06, 0.55, 'Plaster_Blue'); m.windows(0.55, 0.45, 0.06, 1, 0.5, -0.55, 0.55, bw=0.25, lit=0.5)

@model('waterworks')
def waterworks(m):  # 정수장
    m.lot('Lawn')
    for i in range(3): m.box(0.5, 0.15, 1.0, -0.6 + i * 0.55, 0.06, -0.35, 'Concrete'); m.box(0.44, 0.01, 0.94, -0.6 + i * 0.55, 0.2, -0.35, 'Water')
    m.cyl(0.3, 0.9, 0.55, 0.06, 0.55, 'Plaster_Blue', seg=20); m.sphere(0.3, 0.55, 0.96, 0.55, 'Plaster_Blue', seg=20, rings=5, half=True, sy=0.4)
    m.box(0.6, 0.45, 0.35, -0.4, 0.06, 0.6, 'Plaster_White'); m.windows(0.6, 0.35, 0.06, 1, 0.45, -0.4, 0.6, bw=0.25, lit=0.5)

@model('solar')
def solar(m):
    m.lot('Gravel')
    for a in range(3):
        for b in range(3):
            x, z = -0.6 + a * 0.6, -0.6 + b * 0.6
            m.cyl(0.015, 0.28, x, 0.06, z, 'Metal', seg=4)
            m.box(0.5, 0.025, 0.4, x, 0.32, z, 'Solar', 0)
            for k in range(3): m.box(0.5, 0.027, 0.006, x, 0.322, z - 0.13 + k * 0.13, 'Metal')
    m.box(0.25, 0.3, 0.2, 0.85, 0.06, 0.85, 'White')

@model('wind')
def wind(m):  # 풍력 발전기 (타워; 날개는 별도)
    m.lot('Grass')
    m.cyl(0.09, 3.0, 0, 0.06, 0, 'White', seg=14, r2=0.05)
    m.box(0.32, 0.14, 0.14, 0, 3.0, -0.05, 'White'); m.sphere(0.07, 0, 3.07, 0.12, 'White', seg=10, rings=5)
    m.box(0.3, 0.2, 0.2, 0.6, 0.06, 0.6, 'Plaster_Gray')

@model('wind_blades')
def wind_blades(m):
    for k in range(3):
        a = 2 * math.pi * k / 3
        V = [(0, 0, 0), (math.cos(a + 0.08) * 0.25, math.sin(a + 0.08) * 0.25, 0), (math.cos(a) * 1.3, math.sin(a) * 1.3, 0), (math.cos(a - 0.08) * 0.25, math.sin(a - 0.08) * 0.25, 0)]
        m._add(V, [(0, 1, 2, 3)], 'White')

@model('market')
def market(m):  # 전통시장 (아케이드 지붕)
    m.lot('PavingRed')
    cols = ['Sign_Red', 'Sign_Yellow', 'Sign_Blue', 'Sign_Green', 'Orange', 'Purple']
    for side in (-1, 1):
        for i in range(4):
            z = -0.7 + i * 0.46
            m.box(0.55, 0.55, 0.42, side * 0.65, 0.06, z, 'Plaster_Cream')
            m.box(0.04, 0.1, 0.4, side * 0.37, 0.48, z, cols[(i + side) % 6])
            m.box(0.2, 0.08, 0.3, side * 0.3, 0.2, z, m.r.choice(['Red', 'Yellow', 'Green', 'Orange']))
            m.box(0.22, 0.18, 0.34, side * 0.3, 0.06, z, 'Wood')
    m.hcyl(0.75, 1.95, 0, 0.7, 0, 'GlassSilver', seg=16, axis='z')
    m.box(1.6, 0.18, 0.05, 0, 1.25, 0.98, 'Sign_Red')
    for z in (-0.95, 0.95):
        m.box(0.06, 1.2, 0.06, -0.72, 0.06, z, 'Steel'); m.box(0.06, 1.2, 0.06, 0.72, 0.06, z, 'Steel')

# ====================================================== TRANSIT
@model('bus')
def bus(m):  # 버스 정류장
    m.lot('Paving')
    m.box(1.2, 0.03, 0.45, 0, 0.82, -0.6, 'GlassSilver')
    for x in (-0.55, 0.55):
        m.box(0.04, 0.78, 0.04, x, 0.06, -0.78, 'Steel'); m.box(0.04, 0.78, 0.04, x, 0.06, -0.42, 'Steel')
    m.quad(0, 0.45, -0.8, 0, 1, 1.1, 0.62, 'GlassSilver'); m.box(0.9, 0.04, 0.16, 0, 0.3, -0.7, 'Wood')
    m.box(0.25, 0.55, 0.04, 0.4, 0.2, -0.79, 'GlassLit')
    m.cyl(0.025, 1.2, 0.85, 0.06, -0.3, 'Steel', seg=6); m.cyl(0.16, 0.03, 0.85, 1.2, -0.3, 'Sign_Blue', seg=16)
    # 버스
    m.box(1.6, 0.42, 0.42, 0, 0.12, 0.35, 'Green'); m.box(1.58, 0.17, 0.43, 0, 0.32, 0.35, 'Glass'); m.box(1.6, 0.05, 0.42, 0, 0.53, 0.35, 'White')
    for x in (-0.5, 0.5): m.hcyl(0.1, 0.44, x, 0.1, 0.35, 'Black', axis='z')
    m.box(0.02, 0.06, 0.1, 0.81, 0.18, 0.25, 'Lamp'); m.box(0.02, 0.06, 0.1, 0.81, 0.18, 0.45, 'Lamp')

@model('busterm')
def busterm(m):  # 버스 터미널
    m.lot('Asphalt')
    m.box(1.8, 0.7, 0.55, 0, 0.06, -0.7, 'Plaster_White'); m.windows(1.8, 0.55, 0.06, 1, 0.7, 0, -0.7, bw=0.3, lit=0.7, pane=(0.85, 0.75), sides=(1, 0, 0, 0))
    m.box(1.84, 0.06, 0.59, 0, 0.76, -0.7, 'Sign_Blue'); m.box(0.9, 0.15, 0.04, 0, 0.6, -0.41, 'Sign_White')
    m.box(1.8, 0.04, 0.7, 0, 0.7, 0.0, 'GlassSilver')
    for x in (-0.8, 0, 0.8): m.box(0.05, 0.64, 0.05, x, 0.06, 0.3, 'Steel')
    for i, c in enumerate(['Green', 'Blue', 'Red']):
        x = -0.6 + i * 0.6
        m.box(0.36, 0.38, 1.0, x, 0.1, 0.35, c); m.box(0.37, 0.14, 0.98, x, 0.3, 0.35, 'Glass'); m.box(0.36, 0.04, 1.0, x, 0.48, 0.35, 'White')

@model('subway')
def subway(m):  # 지하철역 출입구
    m.lot('Paving')
    m.box(0.7, 0.05, 1.3, 0, 0, 0.0, 'Granite')
    for i in range(6): m.box(0.6, 0.06, 0.15, 0, 0.0 - 0.0, 0.5 - i * 0.15, 'ConcreteDark')
    m.box(0.06, 0.25, 1.2, -0.33, 0.06, 0.0, 'Granite'); m.box(0.06, 0.25, 1.2, 0.33, 0.06, 0.0, 'Granite')
    m.box(0.8, 0.03, 1.3, 0, 0.8, -0.05, 'GlassSilver')
    for (x, z) in [(-0.38, -0.65), (0.38, -0.65), (-0.38, 0.55), (0.38, 0.55)]: m.box(0.04, 0.74, 0.04, x, 0.06, z, 'Steel')
    m.box(0.02, 0.6, 1.1, -0.38, 0.2, -0.05, 'GlassSilver'); m.box(0.02, 0.6, 1.1, 0.38, 0.2, -0.05, 'GlassSilver')
    m.cyl(0.03, 1.3, 0.65, 0.06, 0.6, 'Steel', seg=6); m.box(0.3, 0.3, 0.06, 0.65, 1.2, 0.6, 'Sign_Green'); m.box(0.18, 0.18, 0.07, 0.65, 1.26, 0.6, 'Sign_White')
    m.tree(-0.75, -0.6, 0.45); m.tree(0.75, -0.6, 0.45); m.bench(-0.75, 0.3, math.pi / 2)

@model('station')
def station(m):  # 기차역 (플랫폼은 +x쪽 철도 방향)
    m.lot('Paving')
    m.box(1.0, 1.0, 1.5, -0.4, 0.06, 0, 'BrickTan'); m.windows(1.0, 1.5, 0.06, 2, 0.45, -0.4, 0, bw=0.3, lit=0.6, frame='White')
    m.gable(1.0, 1.5, 0.45, -0.4, 1.06, 0, 'Roof_Slate')
    m.box(0.3, 0.5, 0.3, -0.4, 1.3, 0.55, 'BrickTan'); m.cyl(0.11, 0.02, -0.4, 1.55, 0.71, 'White', seg=16); m.hip(0.3, 0.3, 0.25, -0.4, 1.8, 0.55, 'Roof_Slate', over=0.03)
    m.box(0.6, 0.14, 0.04, -0.4, 0.85, 0.76, 'Sign_Blue')
    m.box(0.7, 0.2, 1.96, 0.55, 0.06, 0, 'Concrete'); m.box(0.04, 0.02, 1.96, 0.88, 0.26, 0, 'Yellow')
    m.box(0.75, 0.04, 1.8, 0.55, 0.9, 0, 'Roof_Slate')
    for z in (-0.7, 0, 0.7): m.cyl(0.03, 0.64, 0.55, 0.26, z, 'Steel', seg=6)
    m.bench(0.45, -0.35, math.pi / 2); m.bench(0.45, 0.35, math.pi / 2)

@model('bike')
def bike(m):  # 공영 자전거 대여소
    m.lot('Paving')
    m.box(1.6, 0.06, 0.5, 0, 0.06, 0.1, 'Sign_Green')
    for i in range(7):
        x = -0.72 + i * 0.24
        m.hcyl(0.1, 0.02, x, 0.24, -0.05, 'Black', axis='x'); m.hcyl(0.1, 0.02, x, 0.24, 0.3, 'Black', axis='x')
        m.box(0.02, 0.03, 0.35, x, 0.32, 0.12, 'Sign_Green'); m.box(0.02, 0.18, 0.02, x, 0.3, 0.27, 'MetalDark'); m.box(0.12, 0.02, 0.03, x, 0.47, 0.27, 'MetalDark')
    m.box(0.3, 0.6, 0.2, 0.75, 0.06, -0.65, 'Sign_Green'); m.quad(0.75, 0.5, -0.549, 0, 1, 0.2, 0.18, 'GlassLit')
    m.tree(-0.8, -0.7, 0.5); m.tree(0.0, -0.75, 0.45, 'columnar'); m.bench(-0.4, 0.8)

@model('parking')
def parking(m):  # 주차 타워
    m.lot('Asphalt')
    for lv in range(3):
        y = 0.06 + lv * 0.42
        m.box(1.8, 0.06, 1.6, 0, y, -0.1, 'Concrete')
        for i in range(4):
            if m.r.random() < 0.8: m.car(-0.6 + i * 0.4, -0.55, math.pi / 2, y=y + 0.06)
            if m.r.random() < 0.7: m.car(-0.6 + i * 0.4, 0.35, math.pi / 2, y=y + 0.06)
        for (x, z) in [(-0.85, -0.85), (0.85, -0.85), (-0.85, 0.65), (0.85, 0.65)]: m.box(0.08, 0.42, 0.08, x, y + 0.06, z, 'Concrete')
        m.box(1.8, 0.1, 0.02, 0, y + 0.06, 0.69, 'Sign_Blue') if lv else None
    m.box(1.8, 0.06, 1.6, 0, 1.32, -0.1, 'Concrete'); m.box(0.4, 0.4, 0.06, 0.6, 1.38, 0.68, 'Sign_Blue'); m.box(0.2, 0.25, 0.07, 0.6, 1.45, 0.68, 'Sign_White')

# ====================================================== LANDSCAPE
@model('tree')
def tree_(m):
    m.box(1.96, 0.05, 1.96, 0, 0, 0, 'Grass')
    for (x, z, s, k) in [(-0.45, -0.4, 1.1, 'round'), (0.5, -0.3, 1.0, 'pine'), (-0.1, 0.5, 0.95, 'round'), (0.6, 0.6, 0.7, 'columnar')]: m.tree(x, z, s, k, y=0.05)
    for i in range(5): m.sphere(0.12, m.r.uniform(-0.8, 0.8), 0.05, m.r.uniform(-0.8, 0.8), 'Hedge', seg=6, rings=3, half=True)

@model('tree2')
def tree2(m):
    m.box(1.96, 0.05, 1.96, 0, 0, 0, 'Grass')
    for (x, z, s) in [(-0.45, -0.45, 1.0), (0.45, -0.45, 1.1), (-0.45, 0.45, 1.0), (0.45, 0.45, 0.9)]: m.tree(x, z, s, 'blossom', y=0.05)

@model('tree3')
def tree3(m):
    m.box(1.96, 0.05, 1.96, 0, 0, 0, 'Grass')
    for (x, z, s) in [(-0.5, -0.5, 1.2), (0.4, -0.55, 1.0), (-0.3, 0.3, 1.3), (0.55, 0.45, 1.0), (0.0, -0.05, 0.8)]: m.tree(x, z, s, 'pine', y=0.05)

@model('flower')
def flower(m):
    m.box(1.96, 0.05, 1.96, 0, 0, 0, 'Lawn')
    cols = ['Red', 'Yellow', 'Blossom', 'Purple', 'White', 'Orange']
    for r in range(5):
        z = -0.72 + r * 0.36
        m.box(1.7, 0.08, 0.24, 0, 0.05, z, 'Soil')
        c = cols[r % len(cols)]
        for i in range(12): m.sphere(0.055, -0.77 + i * 0.14, 0.17, z + m.r.uniform(-0.06, 0.06), c, seg=6, rings=3, smooth=False)
    for (w, d, x, z) in [(1.9, 0.08, 0, -0.93), (1.9, 0.08, 0, 0.93), (0.08, 1.9, -0.93, 0), (0.08, 1.9, 0.93, 0)]: m.box(w, 0.14, d, x, 0.05, z, 'Hedge')

@model('park')
def park(m):
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Lawn')
    m.box(1.98, 0.055, 0.26, 0, 0, 0, 'Paving'); m.box(0.26, 0.055, 1.98, 0, 0, 0, 'Paving')
    m.cyl(0.4, 0.06, 0.55, 0.0, 0.55, 'Stone', seg=20); m.cyl(0.36, 0.01, 0.55, 0.06, 0.55, 'Water', seg=20)
    m.tree(-0.6, -0.6, 1.1); m.tree(0.6, -0.6, 1.0, 'blossom'); m.tree(-0.6, 0.6, 1.0, 'pine'); m.tree(-0.3, -0.85, 0.6, 'columnar')
    m.bench(-0.35, 0.25); m.bench(0.25, -0.35, math.pi / 2); m.lamp(0.2, 0.2, 0.9); m.lamp(-0.2, -0.2, 0.9)
    for i in range(6): m.sphere(0.05, 0.25 + i * 0.1, 0.06, 0.95 - 0.0, m.r.choice(['Red', 'Yellow', 'Blossom']), seg=6, rings=3)

@model('plaza')
def plaza(m):
    m.box(1.98, 0.06, 1.98, 0, 0, 0, 'Paving')
    for i in range(8):
        a = i * math.pi / 4
        m.box(0.9, 0.003, 0.05, math.cos(a) * 0.45, 0.06, math.sin(a) * 0.45, 'PavingRed', ry=-a)
    m.cyl(0.65, 0.2, 0, 0.06, 0, 'Stone', seg=28); m.cyl(0.6, 0.01, 0, 0.25, 0, 'Water', seg=28)
    m.cyl(0.12, 0.45, 0, 0.26, 0, 'Stone', seg=12); m.cyl(0.3, 0.05, 0, 0.7, 0, 'Stone', seg=16); m.cyl(0.25, 0.01, 0, 0.75, 0, 'Water', seg=16)
    for (x, z) in [(-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)]:
        m.box(0.28, 0.2, 0.28, x, 0.06, z, 'Granite'); m.tree(x, z, 0.5, 'round', y=0.26)
    for a in range(4): m.bench(math.cos(a * 1.57) * 0.85, math.sin(a * 1.57) * 0.85, -a * 1.57 + math.pi / 2)

@model('lamp')
def lamp_(m):
    m.box(1.96, 0.05, 1.96, 0, 0, 0, 'Grass'); m.box(0.5, 0.06, 1.96, 0, 0, 0, 'Paving')
    for z in (-0.6, 0.6):
        m.cyl(0.03, 1.6, 0.3, 0.06, z, 'MetalDark', seg=8); m.box(0.4, 0.03, 0.04, 0.15, 1.6, z, 'MetalDark'); m.box(0.16, 0.04, 0.1, -0.02, 1.57, z, 'Lamp')
    m.box(0.12, 0.08, 0.08, 0.3, 1.2, 0, 'White'); m.cyl(0.03, 1.2, 0.3, 0.06, 0, 'Metal', seg=6); m.box(0.03, 0.03, 0.05, 0.25, 1.2, 0.05, 'Black')
    m.tree(-0.6, -0.5, 0.6, 'round'); m.tree(-0.6, 0.5, 0.6, 'round'); m.box(0.3, 0.12, 1.6, 0.75, 0.05, 0, 'Hedge')

@model('pond')
def pond(m):  # 연못 + 징검다리
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Lawn')
    m.cyl(0.8, 0.02, 0, 0.04, 0, 'Sand', seg=24, sx=1.0, sz=0.8); m.cyl(0.72, 0.01, 0, 0.065, 0, 'Water', seg=24, sx=1.0, sz=0.78)
    for i in range(6): m.cyl(0.07, 0.03, -0.55 + i * 0.22, 0.06, 0.05 * math.sin(i), 'Stone', seg=8)
    for k in range(12):
        a = m.r.uniform(0, 6.28)
        m.sphere(0.08, math.cos(a) * 0.82, 0.05, math.sin(a) * 0.66, 'Granite', seg=6, rings=3, half=True, smooth=False)
    for k in range(10): m.cyl(0.008, 0.3, m.r.uniform(0.4, 0.7), 0.05, m.r.uniform(-0.5, -0.2), 'LeafLight', seg=3)
    for (x, z) in [(0.2, 0.25), (-0.3, -0.2)]: m.cyl(0.08, 0.005, x, 0.075, z, 'Leaf', seg=8)
    m.tree(-0.8, 0.8, 0.8, 'blossom'); m.tree(0.85, -0.8, 0.7, 'round')

@model('pavilion')
def pavilion(m):  # 정자
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Lawn')
    m.box(1.0, 0.15, 1.0, 0, 0.05, 0, 'Stone'); m.box(0.9, 0.06, 0.9, 0, 0.3, 0, 'Wood')
    for (x, z) in [(-0.4, -0.4), (0.4, -0.4), (-0.4, 0.4), (0.4, 0.4)]: m.cyl(0.04, 0.8, x, 0.2, z, 'DancheongRed', seg=8); m.cyl(0.035, 0.1, x, 0.2, z, 'Stone', seg=8)
    m.box(1.0, 0.08, 1.0, 0, 0.98, 0, 'Dancheong')
    m.hip(0.95, 0.95, 0.42, 0, 1.06, 0, 'Giwa', over=0.25)
    m.cone(0.08, 0.1, 0, 1.46, 0, 'Giwa', seg=4)
    m.tree(-0.8, -0.8, 0.8, 'pine'); m.tree(0.8, 0.8, 0.7, 'pine'); m.tree(0.8, -0.8, 0.6, 'blossom')
    for i in range(5): m.cyl(0.1, 0.02, -0.8 + i * 0.12, 0.05, 0.75, 'Stone', seg=8)

@model('garden')
def garden(m):  # 공동체 텃밭
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Grass')
    for r in range(4):
        z = -0.65 + r * 0.38
        m.box(1.3, 0.1, 0.26, -0.25, 0.05, z, 'Soil'); m.box(1.34, 0.12, 0.3, -0.25, 0.04, z, 'Wood') if False else None
        for i in range(8):
            c = ['LeafLight', 'Leaf', 'Red', 'LeafLight'][r]
            m.sphere(0.065, -0.8 + i * 0.16, 0.17, z, c, seg=6, rings=3, smooth=False)
    m.box(0.4, 0.45, 0.35, 0.72, 0.05, -0.6, 'Wood'); m.gable(0.4, 0.35, 0.18, 0.72, 0.5, -0.6, 'Roof_Green', over=0.04)
    m.cyl(0.12, 0.3, 0.72, 0.05, 0.1, 'Blue', seg=10); m.box(0.05, 0.6, 0.05, 0.75, 0.05, 0.6, 'Wood'); m.box(0.3, 0.05, 0.05, 0.75, 0.45, 0.6, 'Wood')

@model('statue')
def statue(m):  # 조형물 광장
    m.box(1.98, 0.06, 1.98, 0, 0, 0, 'Paving')
    m.cyl(0.5, 0.1, 0, 0.06, 0, 'Granite', seg=8); m.box(0.4, 0.5, 0.4, 0, 0.16, 0, 'Stone')
    for k in range(5):
        m.box(0.12, 0.35, 0.12, math.cos(k * 1.256) * 0.1, 0.66 + k * 0.15, math.sin(k * 1.256) * 0.1, 'Steel', ry=k * 0.5)
    m.sphere(0.15, 0, 1.5, 0, 'GlassGold', seg=12, rings=8)
    for a in range(8):
        aa = a * math.pi / 4
        m.sphere(0.07, math.cos(aa) * 0.62, 0.08, math.sin(aa) * 0.62, ['Red', 'Yellow', 'Blossom', 'Purple'][a % 4], seg=6, rings=3)
    m.tree(-0.8, -0.8, 0.6); m.tree(0.8, 0.8, 0.6); m.bench(0.8, -0.6); m.bench(-0.8, 0.6)

@model('splash')
def splash(m):  # 바닥분수 놀이터
    m.box(1.98, 0.06, 1.98, 0, 0, 0, 'Paving')
    m.cyl(0.8, 0.005, 0, 0.06, 0, 'PavingRed', seg=24)
    for i in range(3):
        for j in range(3):
            x, z = -0.4 + i * 0.4, -0.4 + j * 0.4
            m.cyl(0.03, 0.5 + 0.2 * ((i + j) % 2), x, 0.065, z, 'Water', seg=6, r2=0.06)
    m.box(0.3, 0.6, 0.3, 0.8, 0.06, 0.8, 'Yellow'); m.cone(0.25, 0.2, 0.8, 0.66, 0.8, 'Red', seg=4)
    m.bench(-0.8, 0.0, math.pi / 2)

@model('walk')
def walk(m):  # 산책로
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Lawn')
    for i in range(14):
        t = i / 13
        x = -0.95 + t * 1.9; z = math.sin(t * math.pi * 1.5) * 0.4
        m.box(0.2, 0.012, 0.32, x, 0.05, z, 'PavingRed', ry=-math.cos(t * math.pi * 1.5) * 0.5)
    m.tree(-0.6, 0.6, 0.8, 'columnar'); m.tree(0.3, 0.75, 0.9, 'round'); m.tree(0.7, -0.6, 0.8, 'blossom'); m.tree(-0.2, -0.75, 0.75, 'pine')
    m.bench(0.0, 0.0, 0.0); m.lamp(-0.35, 0.05, 0.9); m.lamp(0.55, 0.3, 0.9)

@model('wetland')
def wetland(m):  # 생태 습지 + 데크
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Grass')
    for (x, z, r) in [(-0.4, -0.3, 0.45), (0.45, 0.35, 0.4), (0.4, -0.5, 0.25)]: m.cyl(r, 0.01, x, 0.055, z, 'Water', seg=16, sx=1.2, sz=0.9)
    for k in range(30): m.cyl(0.006, m.r.uniform(0.2, 0.4), m.r.uniform(-0.9, 0.9), 0.05, m.r.uniform(-0.9, 0.9), m.r.choice(['LeafLight', 'Leaf', 'Autumn']), seg=3)
    for i in range(9): m.box(0.22, 0.03, 0.3, -0.9 + i * 0.22, 0.15, 0.05, 'Wood')
    for i in range(5): m.cyl(0.02, 0.15, -0.9 + i * 0.45, 0.0, -0.08, 'WoodDark', seg=4); m.cyl(0.02, 0.15, -0.9 + i * 0.45, 0.0, 0.18, 'WoodDark', seg=4)
    m.box(1.98, 0.02, 0.02, 0, 0.3, -0.1, 'Wood'); m.tree(0.85, 0.85, 0.6, 'round')

@model('tower')
def tower(m):  # 전망대
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Lawn')
    m.cyl(0.25, 0.1, 0, 0.05, 0, 'Granite', seg=12)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        m.cyl(0.03, 2.4, math.cos(a) * 0.22, 0.15, math.sin(a) * 0.22, 'Steel', seg=6, r2=0.03)
    for lv in range(1, 6): m.cyl(0.24, 0.02, 0, 0.15 + lv * 0.45, 0, 'Steel', seg=4, caps=False, ry=math.pi / 4)
    m.cyl(0.45, 0.05, 0, 2.55, 0, 'Wood', seg=12); m.cyl(0.45, 0.3, 0, 2.6, 0, 'GlassSilver', seg=12, caps=False); m.cone(0.5, 0.25, 0, 2.9, 0, 'Roof_Red', seg=12)
    m.tree(-0.75, 0.7, 0.8, 'pine'); m.tree(0.7, -0.75, 0.7)

# ====================================================== VEHICLES
@model('v_train')
def v_train(m):  # 기관차 (+x 방향)
    m.box(1.7, 0.36, 0.42, 0, 0.12, 0, 'White'); m.box(1.7, 0.1, 0.43, 0, 0.28, 0, 'Sign_Blue')
    m.box(1.66, 0.12, 0.44, 0, 0.35, 0, 'GlassLit'); m.box(1.7, 0.05, 0.4, 0, 0.48, 0, 'Metal')
    m.box(0.3, 0.3, 0.4, 0.92, 0.12, 0, 'White', 0); m.box(0.1, 0.12, 0.38, 1.05, 0.3, 0, 'Glass')
    for x in (-0.6, -0.4, 0.4, 0.6): m.hcyl(0.07, 0.38, x, 0.08, 0, 'Black', axis='z')

@model('v_car')
def v_car(m):  # 객차
    m.box(1.7, 0.36, 0.42, 0, 0.12, 0, 'White'); m.box(1.7, 0.1, 0.43, 0, 0.28, 0, 'Sign_Blue')
    m.box(1.66, 0.12, 0.44, 0, 0.35, 0, 'GlassLit'); m.box(1.7, 0.05, 0.4, 0, 0.48, 0, 'Metal')
    for x in (-0.6, -0.4, 0.4, 0.6): m.hcyl(0.07, 0.38, x, 0.08, 0, 'Black', axis='z')

@model('v_bus')
def v_bus(m):
    m.box(1.0, 0.32, 0.34, 0, 0.1, 0, 'Green'); m.box(0.98, 0.13, 0.35, 0, 0.28, 0, 'GlassLit'); m.box(1.0, 0.04, 0.34, 0, 0.42, 0, 'White')
    for x in (-0.32, 0.32): m.hcyl(0.075, 0.36, x, 0.08, 0, 'Black', axis='z')
    m.box(0.02, 0.05, 0.08, 0.5, 0.15, 0.1, 'Lamp'); m.box(0.02, 0.05, 0.08, 0.5, 0.15, -0.1, 'Lamp')



# ---- road vehicles (+x forward). 'Paint' is recoloured per vehicle in three.js ----
def wheels(m, xs, r=0.065, w=0.3):
    for x in xs: m.hcyl(r, w + 0.02, x, r, 0, 'Black', seg=10, axis='z')
def lights(m, L, y, w=0.3):
    for z in (-w * 0.32, w * 0.32): m.box(0.02, 0.04, 0.06, L / 2, y, z, 'Lamp'); m.box(0.02, 0.04, 0.06, -L / 2, y, z, 'LightRed')

@model('v_sedan')
def v_sedan(m):
    m.box(0.64, 0.12, 0.3, 0, 0.06, 0, 'Paint'); m.box(0.2, 0.03, 0.29, 0.21, 0.18, 0, 'Paint', 0)
    m.box(0.34, 0.11, 0.27, -0.03, 0.18, 0, 'Glass'); m.box(0.3, 0.02, 0.27, -0.03, 0.29, 0, 'Paint')
    wheels(m, (0.2, -0.2)); lights(m, 0.64, 0.12)
@model('v_hatch')
def v_hatch(m):
    m.box(0.52, 0.13, 0.29, 0, 0.06, 0, 'Paint'); m.box(0.32, 0.12, 0.27, -0.06, 0.19, 0, 'Glass'); m.box(0.32, 0.025, 0.27, -0.06, 0.31, 0, 'Paint')
    wheels(m, (0.16, -0.16)); lights(m, 0.52, 0.12, 0.29)
@model('v_suv')
def v_suv(m):
    m.box(0.68, 0.17, 0.33, 0, 0.07, 0, 'Paint'); m.box(0.46, 0.14, 0.31, -0.06, 0.24, 0, 'Glass'); m.box(0.46, 0.025, 0.31, -0.06, 0.38, 0, 'Paint')
    m.box(0.3, 0.02, 0.02, -0.06, 0.405, 0.12, 'MetalDark'); m.box(0.3, 0.02, 0.02, -0.06, 0.405, -0.12, 'MetalDark'); m.box(0.03, 0.08, 0.3, 0.345, 0.08, 0, 'MetalDark')
    wheels(m, (0.22, -0.22), 0.075, 0.33); lights(m, 0.68, 0.17, 0.33)
@model('v_pickup')
def v_pickup(m):
    m.box(0.74, 0.15, 0.32, 0, 0.07, 0, 'Paint'); m.box(0.26, 0.14, 0.3, 0.12, 0.22, 0, 'Glass'); m.box(0.26, 0.025, 0.3, 0.12, 0.36, 0, 'Paint')
    m.box(0.3, 0.08, 0.02, -0.2, 0.22, 0.15, 'Paint'); m.box(0.3, 0.08, 0.02, -0.2, 0.22, -0.15, 'Paint'); m.box(0.02, 0.08, 0.3, -0.36, 0.22, 0, 'Paint')
    m.box(0.12, 0.1, 0.2, -0.2, 0.22, 0, 'Wood')
    wheels(m, (0.24, -0.22), 0.075, 0.32); lights(m, 0.74, 0.16, 0.32)
@model('v_van')
def v_van(m):
    m.box(0.72, 0.36, 0.33, -0.02, 0.07, 0, 'Paint'); m.box(0.12, 0.14, 0.32, 0.31, 0.22, 0, 'Glass', 0)
    m.quad(0.05, 0.33, 0.166, 0, 1, 0.35, 0.1, 'Glass'); m.quad(0.05, 0.33, -0.166, 0, -1, 0.35, 0.1, 'Glass')
    wheels(m, (0.22, -0.22), 0.07, 0.33); lights(m, 0.76, 0.13, 0.33)
@model('v_taxi')
def v_taxi(m):
    m.box(0.64, 0.12, 0.3, 0, 0.06, 0, 'Orange'); m.box(0.34, 0.11, 0.27, -0.03, 0.18, 0, 'Glass'); m.box(0.3, 0.02, 0.27, -0.03, 0.29, 0, 'Orange')
    m.box(0.1, 0.05, 0.08, -0.03, 0.31, 0, 'Sign_Yellow'); wheels(m, (0.2, -0.2)); lights(m, 0.64, 0.12)
@model('v_police')
def v_police(m):
    m.box(0.64, 0.12, 0.3, 0, 0.06, 0, 'White'); m.box(0.64, 0.05, 0.305, 0, 0.1, 0, 'Sign_Blue'); m.box(0.34, 0.11, 0.27, -0.03, 0.18, 0, 'Glass'); m.box(0.3, 0.02, 0.27, -0.03, 0.29, 0, 'White')
    m.box(0.06, 0.04, 0.09, -0.03, 0.31, 0.06, 'LightRed'); m.box(0.06, 0.04, 0.09, -0.03, 0.31, -0.06, 'LightBlue'); wheels(m, (0.2, -0.2)); lights(m, 0.64, 0.12)
@model('v_truck')
def v_truck(m):  # 탑차
    m.box(0.3, 0.3, 0.34, 0.45, 0.09, 0, 'Paint'); m.box(0.04, 0.14, 0.32, 0.6, 0.24, 0, 'Glass')
    m.box(0.75, 0.42, 0.36, -0.12, 0.12, 0, 'White'); m.box(0.7, 0.08, 0.37, -0.12, 0.35, 0, 'Paint')
    wheels(m, (0.45, -0.05, -0.35), 0.08, 0.34); lights(m, 1.2, 0.16, 0.34)
@model('v_tanker')
def v_tanker(m):  # 탱크로리
    m.box(0.3, 0.3, 0.34, 0.6, 0.09, 0, 'Paint'); m.box(0.04, 0.14, 0.32, 0.75, 0.24, 0, 'Glass')
    m.box(0.95, 0.06, 0.3, -0.12, 0.09, 0, 'MetalDark'); m.hcyl(0.17, 0.9, -0.12, 0.32, 0, 'Steel', seg=14)
    m.box(0.9, 0.04, 0.02, -0.12, 0.32, 0.172, 'Orange'); m.box(0.9, 0.04, 0.02, -0.12, 0.32, -0.172, 'Orange')
    wheels(m, (0.6, 0.1, -0.35, -0.5), 0.08, 0.34); lights(m, 1.5, 0.16, 0.34)
@model('v_container')
def v_container(m):  # 컨테이너 트레일러
    m.box(0.3, 0.32, 0.34, 0.75, 0.09, 0, 'Paint'); m.box(0.04, 0.14, 0.32, 0.9, 0.26, 0, 'Glass'); m.box(0.08, 0.12, 0.3, 0.6, 0.41, 0, 'Paint')
    m.box(1.25, 0.06, 0.3, -0.05, 0.1, 0, 'MetalDark')
    m.box(1.2, 0.36, 0.36, -0.07, 0.16, 0, 'Container')
    for i in range(12): m.box(0.012, 0.34, 0.37, -0.62 + i * 0.1, 0.17, 0, 'ContainerRib')
    wheels(m, (0.75, 0.42, -0.4, -0.55), 0.08, 0.34); lights(m, 1.8, 0.16, 0.34)
@model('v_mixer')
def v_mixer(m):  # 레미콘
    m.box(0.3, 0.32, 0.34, 0.5, 0.09, 0, 'Sign_Yellow'); m.box(0.04, 0.14, 0.32, 0.65, 0.26, 0, 'Glass')
    m.box(0.8, 0.06, 0.3, -0.15, 0.1, 0, 'MetalDark')
    m.sphere(0.2, -0.15, 0.36, 0, 'White', seg=14, rings=8, sx=2.0, sy=1.0, sz=0.85); m.box(0.5, 0.04, 0.02, -0.15, 0.37, 0.172, 'Orange')
    wheels(m, (0.5, -0.2, -0.4), 0.08, 0.34); lights(m, 1.3, 0.16, 0.34)
@model('v_fire')
def v_fire(m):  # 소방차
    m.box(1.1, 0.36, 0.36, 0, 0.09, 0, 'Red'); m.box(0.06, 0.15, 0.34, 0.53, 0.28, 0, 'Glass'); m.box(0.9, 0.04, 0.04, -0.1, 0.47, 0.08, 'Steel'); m.box(0.9, 0.04, 0.04, -0.1, 0.47, -0.08, 'Steel')
    m.box(0.1, 0.04, 0.2, 0.4, 0.46, 0, 'LightRed'); m.box(1.12, 0.03, 0.37, 0, 0.25, 0, 'White')
    wheels(m, (0.35, -0.15, -0.35), 0.08, 0.36); lights(m, 1.1, 0.16, 0.36)
@model('v_bike')
def v_bike(m):  # 오토바이(배달)
    m.hcyl(0.05, 0.02, 0.12, 0.05, 0, 'Black', seg=8, axis='z'); m.hcyl(0.05, 0.02, -0.12, 0.05, 0, 'Black', seg=8, axis='z')
    m.box(0.26, 0.06, 0.06, 0, 0.08, 0, 'Paint'); m.box(0.1, 0.1, 0.1, -0.1, 0.14, 0, 'Sign_Red'); m.box(0.05, 0.14, 0.06, 0.02, 0.12, 0, 'Black'); m.sphere(0.035, 0.02, 0.29, 0, 'White', seg=6, rings=4)

# ---- road furniture for street decoration ----
@model('st_tree')
def st_tree(m):
    m.box(0.22, 0.03, 0.22, 0, 0, 0, 'Granite'); m.tree(0, 0, 0.6, 'round', y=0.03)
@model('st_tree2')
def st_tree2(m):
    m.box(0.22, 0.03, 0.22, 0, 0, 0, 'Granite'); m.tree(0, 0, 0.62, 'blossom', y=0.03)
@model('st_tree3')
def st_tree3(m):
    m.box(0.22, 0.03, 0.22, 0, 0, 0, 'Granite'); m.tree(0, 0, 0.55, 'columnar', y=0.03)
@model('st_lamp')
def st_lamp(m):
    m.cyl(0.022, 1.2, 0, 0, 0, 'MetalDark', seg=8); m.box(0.32, 0.025, 0.03, -0.14, 1.2, 0, 'MetalDark'); m.box(0.14, 0.035, 0.08, -0.27, 1.17, 0, 'Lamp')
@model('st_cctv')
def st_cctv(m):
    m.cyl(0.02, 1.0, 0, 0, 0, 'Metal', seg=6); m.box(0.16, 0.02, 0.02, -0.06, 0.98, 0, 'Metal'); m.box(0.12, 0.06, 0.06, -0.14, 0.92, 0, 'White'); m.box(0.02, 0.04, 0.04, -0.2, 0.92, 0, 'Black')
    m.sphere(0.02, 0.0, 1.03, 0, 'LightRed', seg=6, rings=3)


# ====================================================== RURAL (촌락)
@model('farm_rice')
def farm_rice(m):  # 논
    m.box(1.98, 0.04, 1.98, 0, 0, 0, 'Soil')
    for (x, z) in [(-0.48, -0.48), (0.48, -0.48), (-0.48, 0.48), (0.48, 0.48)]:
        m.box(0.86, 0.015, 0.86, x, 0.04, z, 'Water')
        for r in range(6):
            for c in range(6): m.box(0.04, 0.12, 0.04, x - 0.33 + c * 0.13, 0.04, z - 0.33 + r * 0.13, 'LeafLight')
    for (w, d, x, z) in [(1.98, 0.08, 0, 0), (0.08, 1.98, 0, 0)]: m.box(w, 0.07, d, x, 0.04, z, 'Grass')
    for (x, z) in [(0.8, -0.85), (0.95, -0.85), (0.8, -0.7), (0.95, -0.7)]: m.cyl(0.02, 0.35, x, 0.04, z, 'Wood', seg=5)
    m.box(0.25, 0.03, 0.25, 0.875, 0.39, -0.775, 'Wood'); m.hip(0.25, 0.25, 0.15, 0.875, 0.42, -0.775, 'Canvas', over=0.05)

@model('farm_field')
def farm_field(m):  # 밭 + 비닐하우스
    m.box(1.98, 0.04, 1.98, 0, 0, 0, 'Grass')
    for r in range(5):
        z = -0.85 + r * 0.2
        m.box(1.0, 0.07, 0.12, -0.4, 0.04, z, 'Soil')
        for c in range(7): m.sphere(0.05, -0.85 + c * 0.15, 0.13, z, ['LeafLight', 'Leaf', 'Red', 'LeafLight', 'Orange'][r], seg=6, rings=3, smooth=False)
    m.hcyl(0.32, 1.0, 0.55, 0.04, -0.4, 'GlassSilver', seg=12, axis='z')
    m.box(0.62, 0.04, 1.0, 0.55, 0.0, -0.4, 'Soil')
    m.box(0.55, 0.45, 0.5, -0.5, 0.04, 0.55, 'Plaster_White'); m.gable(0.55, 0.5, 0.25, -0.5, 0.49, 0.55, 'Roof_Blue', ry=math.pi / 2)
    m.box(0.3, 0.18, 0.18, 0.45, 0.1, 0.6, 'Red'); m.box(0.12, 0.14, 0.16, 0.38, 0.28, 0.6, 'Glass')
    for x in (0.34, 0.58): m.hcyl(0.09, 0.2, x, 0.12, 0.6, 'Black', axis='z')

@model('orchard')
def orchard(m):  # 과수원
    m.box(1.98, 0.04, 1.98, 0, 0, 0, 'Grass')
    for r in range(3):
        for c in range(3):
            x, z = -0.62 + c * 0.62, -0.62 + r * 0.62
            m.cyl(0.04, 0.3, x, 0.04, z, 'Trunk', seg=6)
            m.sphere(0.25, x, 0.48, z, 'Leaf', seg=8, rings=5, smooth=False)
            for k in range(5):
                a = k * 1.25 + r
                m.sphere(0.04, x + math.cos(a) * 0.2, 0.45 + (k % 2) * 0.1, z + math.sin(a) * 0.2, 'Red' if (r + c) % 2 else 'Orange', seg=6, rings=3)
    for i in range(4): m.box(0.15, 0.12, 0.15, 0.85, 0.04, -0.6 + i * 0.18, 'Wood')

@model('ranch')
def ranch(m):  # 목장
    m.box(1.98, 0.04, 1.98, 0, 0, 0, 'Lawn')
    m.box(0.7, 0.55, 0.55, -0.5, 0.04, -0.55, 'Red'); m.gable(0.7, 0.55, 0.3, -0.5, 0.59, -0.55, 'White', ry=0)
    m.box(0.25, 0.35, 0.02, -0.5, 0.04, -0.27, 'White')
    m.cyl(0.15, 0.9, 0.0, 0.04, -0.75, 'Metal', seg=12); m.sphere(0.15, 0.0, 0.94, -0.75, 'Metal', seg=12, rings=5, half=True)
    for i in range(10):
        a = i / 10
        m.box(0.03, 0.18, 0.03, -0.9 + a * 1.8, 0.04, 0.9, 'Wood'); m.box(0.03, 0.18, 0.03, 0.9, 0.04, -0.9 + a * 1.8, 'Wood')
    m.box(1.8, 0.02, 0.02, 0, 0.17, 0.9, 'Wood'); m.box(0.02, 0.02, 1.8, 0.9, 0.17, 0, 'Wood')
    for (x, z, ry) in [(0.2, 0.3, 0.3), (0.55, -0.1, 1.2), (-0.2, 0.55, 2.0), (0.5, 0.55, -0.6)]:
        c, sn = math.cos(ry), math.sin(ry)
        m.box(0.24, 0.12, 0.12, x, 0.14, z, 'White', ry); m.box(0.08, 0.08, 0.08, x + c * 0.14, 0.2, z - sn * 0.14, 'Black', ry)
        m.box(0.07, 0.05, 0.13, x + c * 0.02, 0.2, z - sn * 0.02, 'Black', ry)
        for (dx, dz) in [(0.08, 0.04), (-0.08, 0.04), (0.08, -0.04), (-0.08, -0.04)]: m.box(0.025, 0.1, 0.025, x + c * dx + sn * dz, 0.04, z - sn * dx + c * dz, 'White', ry)

@model('fishery')
def fishery(m):  # 어촌 나루 (물 방향 +z)
    m.box(1.98, 0.04, 1.0, 0, 0, -0.49, 'Sand')
    m.box(0.35, 0.05, 1.3, 0.3, 0.08, 0.4, 'Wood')
    for z in (0.0, 0.5, 0.95): m.cyl(0.03, 0.4, 0.15, -0.3, z, 'WoodDark', seg=5); m.cyl(0.03, 0.4, 0.45, -0.3, z, 'WoodDark', seg=5)
    for (x, z, col) in [(-0.3, 0.55, 'Blue'), (0.75, 0.7, 'Red')]:
        m.box(0.22, 0.08, 0.6, x, -0.04, z, col); m.cone(0.11, 0.18, x, -0.04, z + 0.3, col, seg=4, ry=0) if False else None
        m.box(0.16, 0.12, 0.18, x, 0.04, z - 0.08, 'White'); m.cyl(0.01, 0.35, x, 0.04, z + 0.12, 'Wood', seg=4)
    m.box(0.8, 0.45, 0.45, -0.45, 0.04, -0.6, 'Plaster_Blue'); m.gable(0.8, 0.45, 0.2, -0.45, 0.49, -0.6, 'Roof_Blue')
    m.box(0.6, 0.12, 0.04, -0.45, 0.32, -0.36, 'Sign_Blue')
    for i in range(3): m.box(0.15, 0.1, 0.12, 0.7, 0.04 + i * 0.1, -0.7, 'Blue' if i % 2 else 'White')

@model('forestrest')
def forestrest(m):  # 자연휴양림
    m.box(1.98, 0.04, 1.98, 0, 0, 0, 'Grass')
    for (x, z) in [(-0.4, -0.45), (0.5, 0.35)]:
        m.box(0.45, 0.3, 0.35, x, 0.04, z, 'Wood'); m.gable(0.45, 0.35, 0.22, x, 0.34, z, 'Roof_Green', ry=math.pi / 2); m.box(0.12, 0.2, 0.02, x, 0.04, z + 0.18, 'WoodDark')
    for (x, z, s) in [(0.6, -0.6, 1.1), (-0.65, 0.5, 1.0), (0.0, 0.0, 0.9), (-0.8, -0.85, 0.8), (0.85, 0.85, 0.8), (0.15, -0.8, 0.9)]: m.tree(x, z, s, 'pine', y=0.04)
    for i in range(8): m.box(0.14, 0.01, 0.2, -0.85 + i * 0.22, 0.04, 0.05 * math.sin(i), 'PavingRed')

# ====================================================== UTILITIES / SAFETY
@model('power')
def power(m):  # LNG 발전소
    m.lot('Concrete')
    m.box(1.1, 0.8, 0.8, -0.35, 0.06, -0.45, 'Plaster_Gray'); m.windows(1.1, 0.8, 0.4, 1, 0.3, -0.35, -0.45, bw=0.3, style='ribbon', lit=0.6, pane=(1, 0.4))
    m.box(1.14, 0.06, 0.84, -0.35, 0.86, -0.45, 'Blue')
    for x in (0.4, 0.75):
        m.cyl(0.11, 2.4, x, 0.06, -0.6, 'White', seg=12, r2=0.09); m.cyl(0.1, 0.12, x, 2.25, -0.6, 'Red', seg=12)
    emit(m, (0.4, 2.5, -0.6), (0.75, 2.5, -0.6))
    for x in (-0.55, -0.05): m.sphere(0.28, x, 0.4, 0.5, 'White', seg=14, rings=8); m.cyl(0.03, 0.26, x, 0.06, 0.5, 'Steel', seg=5)
    for i in range(3): m.box(0.15, 0.3, 0.15, 0.55 + (i % 2) * 0.2, 0.06, 0.35 + i * 0.18, 'Metal')
    for i in range(3): m.box(0.02, 0.5, 0.02, 0.85, 0.06, 0.2 + i * 0.25, 'Steel')
    m.box(0.02, 0.02, 0.6, 0.85, 0.5, 0.45, 'Steel')

@model('pump')
def pump(m):  # 취수장 (물 방향 +z)
    m.lot('Concrete')
    m.box(0.9, 0.55, 0.7, -0.35, 0.06, -0.45, 'Plaster_Blue'); m.windows(0.9, 0.7, 0.06, 1, 0.55, -0.35, -0.45, bw=0.28, lit=0.5)
    m.box(0.94, 0.06, 0.74, -0.35, 0.61, -0.45, 'Roof_Blue')
    m.cyl(0.2, 1.0, 0.55, 0.06, 0.55, 'Concrete', seg=16); m.cyl(0.22, 0.1, 0.55, 1.06, 0.55, 'Blue', seg=16)
    m.hcyl(0.07, 1.0, 0.1, 0.25, 0.1, 'Blue', axis='x'); m.hcyl(0.07, 0.6, 0.55, 0.25, 0.3, 'Blue', axis='z')
    m.box(0.25, 0.25, 0.25, 0.6, 0.06, -0.55, 'Metal')

@model('levee')
def levee(m):  # 제방 (강 방향 +z)
    m.box(1.98, 0.04, 1.98, 0, 0, 0, 'Grass')
    V = [(-0.99, 0.04, 0.99), (0.99, 0.04, 0.99), (0.99, 0.55, 0.45), (-0.99, 0.55, 0.45), (-0.99, 0.55, 0.05), (0.99, 0.55, 0.05), (0.99, 0.04, -0.5), (-0.99, 0.04, -0.5)]
    m._add(V, [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)], 'Concrete')
    m._add([(-0.99, 0.04, 0.99), (-0.99, 0.55, 0.45), (-0.99, 0.55, 0.05), (-0.99, 0.04, -0.5)], [(0, 1, 2, 3)], 'Concrete')
    m._add([(0.99, 0.04, 0.99), (0.99, 0.04, -0.5), (0.99, 0.55, 0.05), (0.99, 0.55, 0.45)], [(0, 1, 2, 3)], 'Concrete')
    m.box(1.98, 0.02, 0.38, 0, 0.55, 0.25, 'PavingRed')
    for x in (-0.9, -0.3, 0.3, 0.9): m.box(0.04, 0.25, 0.04, x, 0.57, 0.44, 'Metal')
    m.box(1.98, 0.03, 0.03, 0, 0.8, 0.44, 'Metal')
    m.lamp(0.0, 0.1, 0.8, y=0.55)

# ====================================================== LANDMARKS
@model('lm_tower')
def lm_tower(m):  # 전망 타워
    m.box(1.98, 0.06, 1.98, 0, 0, 0, 'Paving')
    m.cyl(0.55, 0.3, 0, 0.06, 0, 'Granite', seg=20); m.windows(0.9, 0.9, 0.06, 1, 0.3, bw=0.3, glass='Glass', lit=0.8, sill=False, sides=(1, 1, 1, 1)) if False else None
    m.cyl(0.16, 5.2, 0, 0.36, 0, 'White', seg=16, r2=0.11)
    for k in range(3): m.cyl(0.13, 0.05, 0, 1.2 + k * 1.3, 0, 'Concrete', seg=16)
    m.cyl(0.5, 0.15, 0, 5.4, 0, 'White', seg=24); m.cyl(0.52, 0.45, 0, 5.55, 0, 'GlassBlueLit', seg=24); m.cyl(0.48, 0.12, 0, 6.0, 0, 'White', seg=24)
    m.cyl(0.32, 0.25, 0, 6.12, 0, 'Concrete', seg=16, r2=0.12)
    m.cyl(0.04, 1.6, 0, 6.37, 0, 'Steel', seg=6); m.sphere(0.05, 0, 8.0, 0, 'LightRed', seg=6, rings=3)
    for (x, z) in [(-0.8, 0.8), (0.8, 0.8), (-0.8, -0.8), (0.8, -0.8)]: m.tree(x, z, 0.5, 'round', y=0.06)

@model('lm_hanok')
def lm_hanok(m):  # 한옥 마을
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Sand')
    m.box(0.3, 0.052, 1.98, 0, 0, 0, 'Stone')
    for (x, z, ry) in [(-0.55, -0.45, 0), (0.55, -0.45, 0), (-0.55, 0.5, math.pi), (0.55, 0.5, math.pi)]:
        m.box(0.7, 0.1, 0.55, x, 0.05, z, 'Stone'); m.box(0.62, 0.34, 0.45, x, 0.15, z, 'Plaster_White')
        for i in range(4): m.box(0.04, 0.34, 0.04, x - 0.27 + i * 0.18, 0.15, z + (0.23 if ry == 0 else -0.23), 'WoodDark')
        m.box(0.68, 0.03, 0.52, x, 0.49, z, 'WoodDark'); m.hip(0.62, 0.45, 0.28, x, 0.52, z, 'Giwa', over=0.14)
    for (x, z) in [(-0.95, 0), (0.95, 0)]: m.box(0.06, 0.24, 1.9, x, 0.05, z, 'Stone'); m.box(0.1, 0.04, 1.94, x, 0.29, z, 'Giwa')
    m.tree(-0.15, 0.95, 0.5, 'pine'); m.cyl(0.12, 0.1, 0.25, 0.05, -0.05, 'Stone', seg=10)

@model('lm_gate')
def lm_gate(m):  # 성문 (숭례문 양식)
    m.box(1.98, 0.05, 1.98, 0, 0, 0, 'Paving')
    m.box(1.5, 0.55, 0.8, -0.0, 0.05, 0, 'Granite')
    m.box(0.4, 0.4, 0.82, 0, 0.05, 0, 'Black')
    m.box(1.3, 0.08, 0.7, 0, 0.6, 0, 'Wood')
    for i in range(6): m.cyl(0.03, 0.42, -0.55 + i * 0.22, 0.68, 0.28, 'DancheongRed', seg=8); m.cyl(0.03, 0.42, -0.55 + i * 0.22, 0.68, -0.28, 'DancheongRed', seg=8)
    m.box(1.2, 0.08, 0.62, 0, 1.08, 0, 'Dancheong')
    m.hip(1.25, 0.68, 0.22, 0, 1.16, 0, 'Giwa', over=0.25)
    m.box(1.0, 0.25, 0.5, 0, 1.3, 0, 'DancheongRed'); m.box(1.04, 0.05, 0.54, 0, 1.55, 0, 'Dancheong')
    m.hip(1.0, 0.5, 0.4, 0, 1.6, 0, 'Giwa', over=0.25)
    m.box(0.25, 0.12, 0.02, 0, 1.38, 0.26, 'Sign_Yellow')
    for x in (-0.95, 0.95): m.box(0.3, 0.4, 0.5, x * 0.95, 0.05, 0, 'Granite')


# ====================================================== STYLE VARIANTS (c, d, e)
# ---- residential
@model('res1c')
def res1c(m):  # 현대식 큐브 주택
    m.lot('Lawn'); m.box(1.96, 0.065, 0.4, 0, 0, 0.78, 'Paving')
    m.box(1.0, 0.7, 0.8, -0.3, 0.06, -0.25, 'Plaster_White'); m.box(0.7, 0.45, 0.85, 0.35, 0.76, -0.3, 'WoodDark')
    m.quad(-0.3, 0.42, 0.153, 0, 1, 0.8, 0.5, 'GlassLit'); m.quad(0.35, 0.98, 0.128, 0, 1, 0.6, 0.32, 'Glass')
    m.box(0.55, 0.7, 0.8, 0.45, 0.06, -0.25, 'Concrete'); m.box(1.04, 0.04, 0.84, -0.3, 0.76, -0.25, 'White')
    m.box(0.7, 0.03, 0.8, 0.35, 1.21, -0.3, 'White'); m.box(0.6, 0.05, 0.55, -0.45, 0.06, 0.4, 'Wood')
    m.tree(0.8, 0.5, 0.5, 'columnar'); m.tree(-0.85, -0.8, 0.6); m.car(0.45, 0.75, math.pi / 2)
@model('res1d')
def res1d(m):  # 전원주택 + 텃밭·태양광
    m.lot('Lawn')
    m.box(1.2, 0.65, 0.75, -0.15, 0.06, -0.35, 'Wood'); m.windows(1.2, 0.75, 0.1, 1, 0.55, -0.15, -0.35, bw=0.3, lit=0.5, frame='WoodDark')
    m.gable(1.2, 0.75, 0.55, -0.15, 0.71, -0.35, 'Roof_Green', ry=math.pi / 2)
    for i in range(3): m.box(0.3, 0.02, 0.22, -0.45 + i * 0.32, 1.0, -0.12, 'Solar', 0)
    m.box(1.2, 0.04, 0.35, -0.15, 0.06, 0.2, 'Wood')
    for r in range(3): m.box(0.5, 0.07, 0.12, 0.55, 0.06, 0.25 + r * 0.2, 'Soil'); [m.sphere(0.04, 0.35 + c * 0.1, 0.15, 0.25 + r * 0.2, 'LeafLight', seg=5, rings=3) for c in range(5)]
    m.tree(-0.75, 0.7, 0.8, 'blossom'); m.tree(0.8, -0.8, 0.7, 'pine')
    for i in range(10): m.box(0.03, 0.15, 0.03, -0.95 + i * 0.21, 0.06, 0.94, 'Wood')
@model('res2c')
def res2c(m):  # 3층 다세대 벽돌
    m.lot('Paving')
    m.box(1.5, 1.35, 1.0, 0, 0.06, -0.3, 'Brick'); m.windows(1.5, 1.0, 0.06, 3, 0.45, 0, -0.3, bw=0.3, lit=0.45, frame='Concrete')
    m.box(1.56, 0.1, 1.06, 0, 1.41, -0.3, 'Concrete'); m.box(0.35, 0.3, 0.35, 0.4, 1.51, -0.45, 'Concrete')
    for f in (1, 2): m.box(0.5, 0.03, 0.18, -0.4, 0.06 + f * 0.45, 0.29, 'Concrete'); m.box(0.5, 0.14, 0.01, -0.4, 0.09 + f * 0.45, 0.38, 'MetalDark')
    m.cyl(0.15, 0.2, -0.55, 1.51, -0.45, 'Blue', seg=10); m.car(0.4, 0.7, 0, 'White'); m.tree(-0.8, 0.75, 0.5)
@model('res2d')
def res2d(m):  # 상가주택 (1층 가게 + 2·3층 집)
    m.lot('Paving')
    m.box(1.5, 0.45, 1.1, 0, 0.06, -0.25, 'Plaster_Gray'); m.quad(0, 0.27, 0.305, 0, 1, 1.3, 0.34, 'GlassLit')
    m.box(1.5, 0.12, 0.05, 0, 0.42, 0.31, 'Sign_Yellow')
    m.box(1.4, 0.85, 1.0, 0, 0.51, -0.3, 'Plaster_Cream'); m.windows(1.4, 1.0, 0.51, 2, 0.42, 0, -0.3, bw=0.32, lit=0.5)
    m.gable(1.4, 1.0, 0.45, 0, 1.36, -0.3, 'Roof_Red', ry=math.pi / 2)
    m.box(0.25, 0.25, 0.25, -0.6, 0.06, 0.6, 'Granite'); m.tree(-0.6, 0.6, 0.35, 'round', y=0.31)
@model('res3c')
def res3c(m):  # 계단식 테라스 하우스
    m.lot('Lawn')
    for k in range(4):
        z = -0.65 + k * 0.32; h = 1.5 - k * 0.35
        m.box(1.6, h, 0.36, 0, 0.06, z, 'Plaster_White'); m.box(1.62, 0.04, 0.36, 0, 0.06 + h, z, 'Grass')
        m.quad(0, 0.06 + h - 0.22, z + 0.181, 0, 1, 1.3, 0.3, 'GlassLit' if k % 2 else 'Glass')
        for x in (-0.6, 0, 0.6): m.sphere(0.07, x, 0.12 + h, z + 0.05, 'LeafLight', seg=6, rings=3)
    m.tree(-0.85, 0.8, 0.5, 'columnar'); m.tree(0.85, 0.8, 0.5, 'columnar')
@model('res3d')
def res3d(m):  # 중정형 타운하우스 단지
    m.lot('Paving')
    m.box(1.0, 0.05, 1.0, 0, 0.06, 0.1, 'Grass'); m.tree(0, 0.1, 0.7, 'blossom', y=0.06)
    for (x, z, w, d) in [(0, -0.75, 1.9, 0.45), (-0.75, 0.15, 0.45, 1.35), (0.75, 0.15, 0.45, 1.35)]:
        m.box(w, 1.1, d, x, 0.06, z, 'BrickTan'); m.windows(w, d, 0.06, 3, 0.36, x, z, bw=0.28, lit=0.45, sill=False)
        m.box(w + 0.04, 0.06, d + 0.04, x, 1.16, z, 'Roof_Slate')
    m.bench(0, 0.75)
@model('res4c')
def res4c(m):  # 붉은 벽돌 중층 아파트 (6층 2동)
    m.lot('Lawn')
    for z in (-0.5, 0.35):
        m.box(1.7, 1.8, 0.55, 0, 0.06, z, 'Brick'); m.windows(1.7, 0.55, 0.06, 6, 0.3, 0, z, bw=0.28, lit=0.45, frame='Concrete', sill=False)
        m.box(1.74, 0.1, 0.59, 0, 1.86, z, 'Concrete'); m.box(0.3, 0.25, 0.3, 0.6, 1.96, z, 'Concrete')
    for x in (-0.7, 0, 0.7): m.tree(x, -0.05, 0.35, 'round')
@model('res4d')
def res4d(m):  # 옥상정원 테라스 아파트
    m.lot('Lawn')
    y = 0.06
    for k, w in enumerate([1.6, 1.45, 1.3, 1.15]):
        h = 0.9; m.box(w, h, 1.1, 0, y, -0.15 - k * 0.04, 'Plaster_White'); m.windows(w, 1.1, y, 3, 0.3, 0, -0.15 - k * 0.04, bw=0.25, lit=0.45, sill=False, glass='GlassBlue')
        y += h; m.box(w, 0.05, 1.12, 0, y, -0.15 - k * 0.04, 'Grass')
        for x in (-w / 2 + 0.12, w / 2 - 0.12): m.sphere(0.1, x, y + 0.1, 0.3 - k * 0.04, 'Leaf', seg=6, rings=3, smooth=False)
    m.tree(0.8, 0.75, 0.5); m.tree(-0.8, 0.75, 0.5, 'blossom')
@model('res5c')
def res5c(m):  # 고급 단독 저택 + 수영장
    m.lot('Lawn'); m.box(0.9, 0.02, 0.45, 0.35, 0.06, 0.55, 'Plaster_White'); m.box(0.82, 0.01, 0.37, 0.35, 0.08, 0.55, 'Water')
    m.box(1.4, 0.6, 0.8, -0.1, 0.06, -0.45, 'Stone'); m.quad(-0.1, 0.36, -0.049, 0, 1, 1.2, 0.48, 'GlassLit')
    m.box(1.0, 0.55, 0.75, 0.1, 0.66, -0.5, 'Plaster_White'); m.quad(0.1, 0.93, -0.124, 0, 1, 0.9, 0.42, 'Glass')
    m.box(1.5, 0.05, 0.9, -0.05, 0.66, -0.42, 'WoodDark'); m.box(1.1, 0.05, 0.85, 0.1, 1.21, -0.5, 'WoodDark')
    for x in (-0.6, -0.3): m.box(0.18, 0.02, 0.4, x, 0.07, 0.5, 'Wood')
    for (x, z) in [(-0.85, 0.85), (0.85, -0.85), (-0.85, -0.2)]: m.tree(x, z, 0.75, 'columnar')
    for i in range(12): m.box(0.15, 0.12, 0.08, -0.9 + i * 0.165, 0.06, 0.92, 'Hedge')
@model('res5d')
def res5d(m):  # 예술가의 곡선 주택 (어긋 쌓은 층)
    m.lot('Lawn'); m.box(1.96, 0.065, 0.35, 0, 0, 0.8, 'Paving')
    y = 0.06
    for k in range(7):
        a = k * 0.38; w, d = 1.1, 0.75
        m.box(w, 0.42, d, math.sin(a) * 0.15, y, -0.1 + math.cos(a) * 0.08, 'Plaster_White', ry=a)
        m.box(w * 0.9, 0.28, d + 0.02, math.sin(a) * 0.15, y + 0.06, -0.1 + math.cos(a) * 0.08, 'GlassTealLit' if k % 3 == 0 else 'GlassTeal', ry=a)
        y += 0.44
    m.box(0.25, 0.2, 0.25, 0.6, 0.06, 0.6, 'Granite'); m.sphere(0.13, 0.6, 0.38, 0.6, 'Orange', seg=10, rings=6)
    m.cyl(0.08, 0.5, -0.65, 0.06, 0.6, 'Red', seg=8, r2=0.02); m.tree(-0.8, -0.8, 0.6, 'blossom')
@model('res5e')
def res5e(m):  # 고급 저층 빌라 단지
    m.lot('Lawn'); m.box(0.7, 0.02, 0.5, 0, 0.06, 0.05, 'Plaster_White'); m.box(0.62, 0.01, 0.42, 0, 0.08, 0.05, 'Water')
    for (x, z, ry) in [(-0.55, -0.6, 0), (0.55, -0.6, 0), (-0.6, 0.65, math.pi), (0.6, 0.65, math.pi)]:
        m.box(0.7, 0.85, 0.55, x, 0.06, z, 'Stone', ry); m.windows(0.7, 0.55, 0.06, 3, 0.28, x, z, bw=0.23, lit=0.5, glass='GlassGold', sill=False)
        m.box(0.76, 0.05, 0.61, x, 0.91, z, 'Copper', ry); m.box(0.3, 0.2, 0.3, x, 0.96, z, 'Glass', ry)
    for (x, z) in [(-0.95, 0), (0.95, 0)]: m.tree(x, z, 0.6, 'columnar')
# ---- commercial
@model('com1c')
def com1c(m):  # 분식점·꽃집 골목
    m.lot('PavingRed')
    for i, (col, sg) in enumerate([('Plaster_Yellow', 'Sign_Red'), ('Plaster_Pink', 'Sign_Green'), ('Plaster_Blue', 'Sign_Blue')]):
        x = -0.6 + i * 0.6
        m.box(0.55, 0.75, 0.9, x, 0.06, -0.35, col); m.quad(x, 0.3, 0.101, 0, 1, 0.45, 0.4, 'GlassLit'); m.box(0.57, 0.1, 0.05, x, 0.62, 0.12, sg)
        m.box(0.5, 0.03, 0.3, x, 0.52, 0.25, sg, 0); m.box(0.4, 0.2, 0.25, x, 0.06, 0.45, 'Wood')
    for i in range(6): m.sphere(0.05, 0.4 + (i % 3) * 0.1, 0.3, 0.42 + (i // 3) * 0.08, ['Red', 'Yellow', 'Blossom'][i % 3], seg=5, rings=3)
@model('com1d')
def com1d(m):  # 주유소
    m.lot('Asphalt')
    m.box(1.4, 0.06, 0.9, 0.1, 0.62, 0.15, 'White'); m.box(1.42, 0.1, 0.92, 0.1, 0.58, 0.15, 'Sign_Red')
    for x in (-0.4, 0.6): m.box(0.06, 0.56, 0.06, x, 0.06, 0.15, 'White')
    for x in (-0.15, 0.35): m.box(0.15, 0.32, 0.12, x, 0.06, 0.15, 'White'); m.box(0.15, 0.1, 0.13, x, 0.3, 0.15, 'Sign_Red')
    m.box(0.7, 0.5, 0.45, -0.5, 0.06, -0.6, 'Plaster_White'); m.quad(-0.5, 0.28, -0.374, 0, 1, 0.55, 0.3, 'GlassLit')
    m.box(0.12, 1.1, 0.12, 0.85, 0.06, -0.8, 'White'); m.box(0.35, 0.3, 0.08, 0.85, 1.0, -0.8, 'Sign_Red')
    m.car(0.1, 0.45, math.pi / 2)
@model('com2c')
def com2c(m):  # 은행 지점
    m.lot('Granite')
    m.box(1.5, 1.0, 1.0, 0, 0.06, -0.3, 'Stone')
    for i in range(4): m.cyl(0.05, 0.75, -0.5 + i * 0.33, 0.06, 0.25, 'White', seg=10)
    m.box(1.5, 0.2, 0.12, 0, 0.81, 0.25, 'White'); m.quad(0, 0.4, 0.201, 0, 1, 1.2, 0.6, 'GlassLit')
    m.windows(1.5, 1.0, 0.06, 2, 0.45, 0, -0.3, bw=0.3, sides=(0, 1, 1, 1), lit=0.5)
    m.box(1.54, 0.08, 1.04, 0, 1.06, -0.3, 'Granite'); m.box(0.6, 0.14, 0.04, 0, 0.92, 0.32, 'Sign_Blue')
    m.box(0.2, 0.35, 0.15, 0.75, 0.06, 0.6, 'Sign_Blue')
@model('com2d')
def com2d(m):  # 대형 마트
    m.lot('Asphalt')
    m.box(1.9, 0.75, 1.0, 0, 0.06, -0.45, 'Plaster_White'); m.box(1.92, 0.18, 0.04, 0, 0.6, 0.06, 'Sign_Yellow')
    m.quad(0, 0.28, 0.051, 0, 1, 0.8, 0.4, 'GlassLit'); m.box(1.94, 0.04, 1.04, 0, 0.81, -0.45, 'Sign_Red')
    for i in range(4):
        for j in range(2): m.car(-0.7 + i * 0.45, 0.35 + j * 0.42, math.pi / 2)
    for i in range(5): m.box(0.04, 0.012, 0.35, -0.9 + i * 0.45, 0.06, 0.55, 'White')
    m.box(0.12, 0.08, 0.3, 0.85, 0.06, 0.15, 'Metal')
@model('com3c')
def com3c(m):  # 호텔
    m.lot('Paving')
    m.box(1.8, 0.4, 1.3, 0, 0.06, -0.2, 'Granite'); m.quad(0, 0.26, 0.451, 0, 1, 1.5, 0.3, 'GlassLit')
    fl, fh = 9, 0.3; m.box(1.3, fl * fh, 0.7, 0, 0.46, -0.35, 'Plaster_Cream'); m.windows(1.3, 0.7, 0.46, fl, fh, 0, -0.35, bw=0.22, lit=0.55, sill=False)
    for f in range(fl): m.box(1.3, 0.025, 0.1, 0, 0.46 + f * fh, 0.05, 'White')
    top = 0.46 + fl * fh; m.box(1.34, 0.12, 0.74, 0, top, -0.35, 'Concrete'); m.box(0.9, 0.22, 0.05, 0, top + 0.12, 0.0, 'Sign_Yellow')
    m.box(0.9, 0.04, 0.5, 0, 0.42, 0.65, 'Sign_Red'); [m.cyl(0.02, 0.38, x, 0.06, 0.85, 'Metal', seg=5) for x in (-0.4, 0.4)]
@model('com3d')
def com3d(m):  # 영화관 복합몰
    m.lot('Paving')
    m.box(1.85, 1.5, 1.2, 0, 0.06, -0.3, 'ConcreteDark')
    m.box(1.86, 0.5, 0.04, 0, 0.9, 0.31, 'Sign_Blue'); m.box(0.6, 0.6, 0.05, -0.55, 0.85, 0.33, 'Sign_Red'); m.box(0.6, 0.6, 0.05, 0.25, 0.85, 0.33, 'Sign_Yellow')
    m.quad(0, 0.35, 0.301, 0, 1, 1.6, 0.5, 'GlassLit')
    m.cyl(0.3, 1.7, 0.75, 0.06, 0.15, 'GlassSilverLit', seg=16); m.cyl(0.32, 0.05, 0.75, 1.76, 0.15, 'Sign_Red', seg=16)
    m.box(1.89, 0.06, 1.24, 0, 1.56, -0.3, 'Concrete')
@model('com4c')
def com4c(m):  # 원통형 오피스 타워
    m.lot('Paving')
    m.cyl(0.85, 0.5, 0, 0.06, 0, 'Granite', seg=24)
    fl, fh = 14, 0.3
    m.cyl(0.62, fl * fh, 0, 0.56, 0, 'GlassBlue', seg=20)
    for f in range(fl + 1): m.cyl(0.64, 0.025, 0, 0.56 + f * fh, 0, 'White', seg=20)
    for f in range(fl):
        for k in range(20):
            if m.r.random() < 0.35: a = 2 * math.pi * (k + 0.5) / 20; m.quad(math.cos(a) * 0.625, 0.56 + f * fh + fh / 2, math.sin(a) * 0.625, math.cos(a), math.sin(a), 0.18, fh * 0.8, 'GlassBlueLit')
    m.cyl(0.4, 0.3, 0, 0.56 + fl * fh, 0, 'White', seg=20, r2=0.3); m.cyl(0.02, 0.8, 0, 0.86 + fl * fh, 0, 'Steel', seg=5)
@model('com4d')
def com4d(m):  # 백화점
    m.lot('Paving')
    m.box(1.9, 2.4, 1.6, 0, 0.06, -0.15, 'Stone')
    for f in range(4): m.box(1.92, 0.05, 1.62, 0, 0.06 + f * 0.6, -0.15, 'Granite')
    m.box(0.9, 2.3, 0.05, 0, 0.1, 0.66, 'GlassLit'); [m.box(0.02, 2.3, 0.06, -0.45 + i * 0.15, 0.1, 0.67, 'Metal') for i in range(7)]
    m.windows(1.9, 1.6, 0.66, 3, 0.6, 0, -0.15, bw=0.4, sides=(0, 0, 1, 1), lit=0.6, glass='GlassGold', sill=False)
    m.box(1.6, 0.25, 0.05, 0, 2.15, 0.67, 'Sign_White'); m.box(1.94, 0.1, 1.64, 0, 2.46, -0.15, 'Copper')
    m.box(1.2, 0.05, 0.4, 0, 0.5, 0.85, 'GlassSilver')
@model('com5c')
def com5c(m):  # 트위스트 타워
    m.lot('Paving'); m.cyl(0.9, 0.4, 0, 0.06, 0, 'Granite', seg=24)
    fl, fh = 32, 0.27
    for f in range(fl):
        a = f * 0.05
        m.box(0.95, fh - 0.03, 0.95, 0, 0.46 + f * fh, 0, 'GlassSilverLit' if m.r.random() < 0.3 else 'GlassSilver', ry=a)
        m.box(1.0, 0.03, 1.0, 0, 0.46 + f * fh + fh - 0.03, 0, 'White', ry=a)
    m.cone(0.4, 1.0, 0, 0.46 + fl * fh, 0, 'Steel', seg=4, ry=fl * 0.05)
@model('com5d')
def com5d(m):  # 컨벤션 센터
    m.lot('Paving')
    m.box(1.9, 0.8, 1.2, 0, 0.06, -0.3, 'GlassLit'); [m.box(0.03, 0.8, 0.05, -0.9 + i * 0.2, 0.06, 0.31, 'White') for i in range(10)]
    m.hcyl(0.75, 2.0, 0, 0.86, -0.3, 'White', seg=20, axis='x')
    m.box(2.0, 0.2, 1.6, 0, 0.66, -0.3, 'White')
    m.box(1.2, 0.18, 0.04, 0, 0.6, 0.33, 'Sign_Blue')
    for x in (-0.7, -0.35, 0, 0.35, 0.7): m.cyl(0.012, 0.9, x, 0.06, 0.8, 'Metal', seg=4); m.box(0.12, 0.2, 0.01, x + 0.07, 0.75, 0.8, m.r.choice(['Red', 'Blue', 'Yellow', 'Green']))
# ---- industrial
@model('ind1c')
def ind1c(m):  # 목재소
    m.lot('Soil')
    m.box(1.2, 0.6, 0.8, -0.3, 0.06, -0.5, 'Wood'); m.gable(1.2, 0.8, 0.3, -0.3, 0.66, -0.5, 'Metal', ry=math.pi / 2)
    for r in range(3):
        for c in range(4): m.hcyl(0.07, 0.9, 0.45, 0.13 + r * 0.13, 0.2 + c * 0.15 - (r % 2) * 0.06, 'Trunk', seg=8, axis='x')
    for i in range(4): m.box(0.5, 0.05, 0.15, -0.6, 0.06 + i * 0.05, 0.5, 'Wood')
    m.box(0.25, 0.25, 0.3, 0.7, 0.06, -0.6, 'Yellow')
@model('ind1d')
def ind1d(m):  # 자동차 정비소
    m.lot('Concrete')
    m.box(1.6, 0.7, 0.9, 0, 0.06, -0.45, 'Plaster_Gray')
    for x in (-0.5, 0.1): m.box(0.5, 0.5, 0.02, x, 0.06, 0.01, 'MetalDark')
    m.box(0.4, 0.4, 0.02, 0.6, 0.06, 0.01, 'GlassLit'); m.box(1.62, 0.15, 0.05, 0, 0.6, 0.02, 'Sign_Blue')
    m.car(-0.5, 0.45, 0, 'Red'); m.car(0.25, 0.55, 0.3, 'White')
    for i in range(4): m.hcyl(0.08, 0.06, 0.75, 0.08 + i * 0.07, 0.75, 'Black', axis='z')
@model('ind2c')
def ind2c(m):  # 식품 공장
    m.lot('Concrete')
    m.box(1.2, 0.8, 1.2, -0.3, 0.06, -0.2, 'Plaster_White'); m.box(1.22, 0.1, 1.22, -0.3, 0.86, -0.2, 'Sign_Green')
    m.windows(1.2, 1.2, 0.3, 1, 0.4, -0.3, -0.2, bw=0.3, style='ribbon', lit=0.6, pane=(1, 0.4))
    for i in range(3): m.cyl(0.15, 1.2, 0.55, 0.06, -0.65 + i * 0.35, 'Metal', seg=12); m.cone(0.15, 0.15, 0.55, 1.26, -0.65 + i * 0.35, 'Metal', seg=12)
    m.box(0.55, 0.25, 0.25, 0.4, 0.06, 0.7, 'White'); m.box(0.2, 0.22, 0.24, 0.75, 0.06, 0.7, 'Green')
@model('ind2d')
def ind2d(m):  # 섬유·인쇄 공장 (톱니 벽돌)
    m.lot('Gravel')
    m.box(1.7, 0.7, 1.3, 0, 0.06, -0.2, 'BrickDark')
    for i in range(5): m.gable(0.34, 1.3, 0.25, -0.68 + i * 0.34, 0.76, -0.2, 'Roof_Slate', over=0); m.quad(-0.68 + i * 0.34 + 0.085, 0.88, -0.2, 1, 0, 1.25, 0.1, 'GlassLit')
    m.cyl(0.1, 1.6, 0.75, 0.06, 0.65, 'Brick', seg=10, r2=0.08); emit(m, (0.75, 1.7, 0.65))
    m.windows(1.7, 1.3, 0.25, 1, 0.35, 0, -0.2, bw=0.3, lit=0.5, sides=(1, 0, 1, 1))
@model('ind3c')
def ind3c(m):  # 자동차 조립 공장
    m.lot('Concrete')
    m.box(1.9, 0.9, 1.0, 0, 0.06, -0.45, 'Plaster_Blue'); m.box(1.92, 0.1, 1.02, 0, 0.96, -0.45, 'White')
    m.windows(1.9, 1.0, 0.45, 1, 0.35, 0, -0.45, bw=0.3, style='ribbon', lit=0.6, pane=(1, 0.4))
    m.box(1.2, 0.12, 0.05, 0, 0.75, 0.07, 'Sign_White')
    for i in range(5):
        for j in range(2): m.car(-0.8 + i * 0.4, 0.4 + j * 0.42, math.pi / 2, m.r.choice(['Red', 'Blue', 'White', 'Black']))
    m.cyl(0.11, 1.8, -0.85, 0.06, -0.85, 'White', seg=10); emit(m, (-0.85, 1.9, -0.85))
@model('ind3d')
def ind3d(m):  # 물류 항만 크레인 야드
    m.lot('Asphalt')
    cols = ['Red', 'Blue', 'Green', 'Orange', 'Yellow', 'White']
    for i in range(3):
        for j in range(3):
            for k in range(1 + (i + j) % 3): m.box(0.5, 0.2, 0.22, -0.55 + i * 0.0 - 0.0 + (j - 1) * 0.6, 0.06 + k * 0.2, -0.6 + i * 0.3, m.r.choice(cols))
    for x in (-0.9, 0.9): m.box(0.08, 1.4, 0.08, x, 0.06, 0.3, 'Orange'); m.box(0.08, 1.4, 0.08, x, 0.06, 0.8, 'Orange')
    m.box(1.9, 0.12, 0.12, 0, 1.46, 0.3, 'Orange'); m.box(1.9, 0.12, 0.12, 0, 1.46, 0.8, 'Orange'); m.box(0.3, 0.2, 0.6, 0.2, 1.4, 0.55, 'Yellow')
    m.cyl(0.006, 0.8, 0.2, 0.6, 0.55, 'MetalDark', seg=3)
@model('ind4c')
def ind4c(m):  # 정유 공장
    m.lot('Concrete')
    for (x, z, h) in [(-0.6, -0.6, 1.8), (-0.3, -0.6, 2.3), (0.0, -0.6, 1.6)]:
        m.cyl(0.1, h, x, 0.06, z, 'Metal', seg=10)
        for k in range(int(h / 0.4)): m.cyl(0.13, 0.04, x, 0.3 + k * 0.4, z, 'Steel', seg=10)
    m.cyl(0.05, 2.8, 0.7, 0.06, -0.75, 'Steel', seg=8); m.sphere(0.08, 0.7, 2.9, -0.75, 'Orange', seg=8, rings=4); emit(m, (0.7, 2.95, -0.75), (-0.3, 2.4, -0.6))
    for (x, z) in [(-0.5, 0.45), (0.1, 0.45), (0.65, 0.3)]: m.cyl(0.26, 0.45, x, 0.06, z, 'White', seg=18); m.cyl(0.27, 0.03, x, 0.51, z, 'Red', seg=18)
    m.hcyl(0.04, 1.6, 0, 0.7, -0.2, 'Yellow'); m.hcyl(0.04, 1.6, 0, 0.55, -0.1, 'Steel')
@model('ind4d')
def ind4d(m):  # 시멘트 공장
    m.lot('Gravel')
    m.hcyl(0.22, 1.6, -0.1, 0.5, -0.55, 'ConcreteDark', seg=14, axis='x')
    for x in (-0.6, 0.0, 0.5): m.box(0.08, 0.3, 0.3, x, 0.06, -0.55, 'Steel')
    m.box(0.6, 1.8, 0.6, 0.65, 0.06, -0.3, 'Concrete'); m.box(0.5, 0.4, 0.5, 0.65, 1.86, -0.3, 'ConcreteDark')
    m.cyl(0.09, 2.6, 0.65, 0.06, 0.4, 'Concrete', seg=10, r2=0.07); emit(m, (0.65, 2.7, 0.4))
    for i in range(3): m.cyl(0.22, 1.1, -0.7 + i * 0.45, 0.06, 0.45, 'Plaster_Gray', seg=14); m.cone(0.22, 0.2, -0.7 + i * 0.45, 1.16, 0.45, 'Plaster_Gray', seg=14)
    m.box(0.12, 0.08, 1.3, 0.25, 1.4, 0.0, 'Yellow')
@model('ind5c')
def ind5c(m):  # 데이터 센터
    m.lot('Lawn')
    m.box(1.6, 0.8, 1.2, 0, 0.06, -0.3, 'ConcreteDark')
    for i in range(12): m.box(0.04, 0.6, 0.02, -0.75 + i * 0.136, 0.15, 0.31, 'LightBlue' if i % 3 == 0 else 'Black')
    for i in range(4):
        for j in range(3): m.cyl(0.11, 0.08, -0.55 + i * 0.36, 0.86, -0.65 + j * 0.35, 'Metal', seg=12)
    for i in range(6): m.box(0.25, 0.02, 0.2, -0.7 + i * 0.28, 0.25, 0.75, 'Solar', 0); m.box(0.02, 0.2, 0.02, -0.7 + i * 0.28, 0.06, 0.75, 'Metal')
    m.tree(0.85, 0.55, 0.4, 'columnar'); m.tree(-0.85, 0.55, 0.4, 'columnar')
@model('ind5d')
def ind5d(m):  # 바이오·로봇 연구소 (돔)
    m.lot('Lawn'); m.box(1.96, 0.065, 0.3, 0, 0, 0.5, 'Paving')
    m.sphere(0.55, -0.35, 0.06, -0.35, 'GlassTealLit', seg=20, rings=8, half=True)
    m.sphere(0.4, 0.5, 0.06, -0.45, 'GlassTeal', seg=18, rings=7, half=True)
    m.box(1.2, 0.35, 0.35, 0.0, 0.06, 0.15, 'Plaster_White'); m.windows(1.2, 0.35, 0.06, 1, 0.35, 0, 0.15, bw=0.2, style='ribbon', glass='GlassTeal', lit=0.6, pane=(1, 0.6))
    m.box(0.5, 0.12, 0.03, 0, 0.3, 0.33, 'Sign_Green')
    for (x, z) in [(-0.85, 0.85), (0.85, 0.85)]: m.tree(x, z, 0.5)
    m.cyl(0.25, 0.03, 0.6, 0.06, 0.8, 'Water', seg=16)


# ====================================================== LEISURE (multi-tile: 2x2 = 4 units, 3x3 = 6 units)

def ringXY(m, cx, cy, cz, R, n, mat, t=0.06, d=0.06):
    for k in range(n):
        a = (k + 0.5) / n * 2 * math.pi
        for q in range(3):
            aa = a + (q - 1) / n * 2 * math.pi / 3
            m.box(t, t, d, cx + math.cos(aa) * R, cy + math.sin(aa) * R - t / 2, cz, mat)
def spokeXY(m, cx, cy, cz, a, R, mat, t=0.03, steps=12):
    for q in range(steps):
        r = (q + 0.5) / steps * R; m.box(t, t, t, cx + math.cos(a) * r, cy + math.sin(a) * r - t / 2, cz, mat)
def bigLot(m, n, mat='Lawn'): m.box(n * 2 - 0.04, 0.06, n * 2 - 0.04, 0, 0, 0, mat)
@model('le_horse')
def le_horse(m):  # 승마장 2x2
    bigLot(m, 2, 'Grass')
    m.box(2.4, 0.03, 1.6, -0.5, 0.06, 0.6, 'Sand')
    for i in range(14): a = i / 14 * 2 * math.pi; m.box(0.04, 0.3, 0.04, -0.5 + math.cos(a) * 1.25, 0.06, 0.6 + math.sin(a) * 0.85, 'White')
    for i in range(14): a = (i + 0.5) / 14 * 2 * math.pi; m.box(0.5, 0.03, 0.03, -0.5 + math.cos(a) * 1.25, 0.28, 0.6 + math.sin(a) * 0.85, 'White', ry=-a + math.pi / 2)
    m.box(1.4, 0.7, 1.0, 1.1, 0.06, -1.2, 'Wood'); m.gable(1.4, 1.0, 0.45, 1.1, 0.76, -1.2, 'Roof_Red', ry=math.pi / 2)
    for i in range(3): m.box(0.3, 0.4, 0.02, 0.7 + i * 0.4, 0.06, -0.69, 'WoodDark')
    for (x, z, c) in [(-0.9, 0.5, 'WoodDark'), (-0.1, 0.9, 'Trunk'), (0.4, 0.3, 'White')]:
        m.box(0.36, 0.16, 0.12, x, 0.3, z, c); [m.box(0.03, 0.24, 0.03, x + dx, 0.06, z + dz, c) for dx in (-0.14, 0.14) for dz in (-0.04, 0.04)]
        m.box(0.08, 0.2, 0.08, x + 0.2, 0.38, z, c); m.box(0.14, 0.07, 0.07, x + 0.27, 0.54, z, c)
        m.box(0.05, 0.12, 0.05, x - 0.1, 0.42, z, 'Red')
    m.box(1.0, 0.9, 1.0, -1.2, 0.06, -1.2, 'Plaster_Cream'); m.hip(1.1, 1.1, 0.4, -1.2, 0.96, -1.2, 'Roof_Green')
    for (x, z) in [(1.6, 1.5), (-1.7, 0.2), (1.7, 0.4)]: m.tree(x, z, 0.8)
@model('le_golf')
def le_golf(m):  # 골프장 3x3
    bigLot(m, 3, 'Turf')
    for (x, z, r) in [(-1.8, -1.6, 0.7), (1.5, 1.4, 0.8), (0.2, -0.3, 0.6)]: m.cyl(r, 0.012, x, 0.06, z, 'Lawn', seg=20)
    for (x, z) in [(-1.8, -1.6), (1.5, 1.4), (0.2, -0.3)]: m.cyl(0.01, 0.5, x, 0.06, z, 'White', seg=4); m.box(0.18, 0.12, 0.01, x + 0.09, 0.44, z, 'Red')
    for (x, z, r) in [(-1.1, -1.2, 0.35), (1.0, 0.8, 0.3), (0.8, -0.6, 0.28)]: m.cyl(r, 0.012, x, 0.07, z, 'Bunker', seg=14)
    m.cyl(0.6, 0.02, -1.5, 0.06, 1.2, 'Water', seg=20)
    m.box(1.5, 0.6, 0.9, 2.0, 0.06, -2.1, 'Stone'); m.quad(2.0, 0.36, -1.649, 0, 1, 1.3, 0.4, 'GlassLit'); m.box(1.6, 0.06, 1.0, 2.0, 0.66, -2.1, 'WoodDark')
    for i in range(3): m.box(0.25, 0.16, 0.4, 1.2 + i * 0.4, 0.06, -1.3, 'White'); m.box(0.25, 0.02, 0.4, 1.2 + i * 0.4, 0.32, -1.3, 'Green')
    for i in range(26):
        x, z = m.r.uniform(-2.9, 2.9), m.r.uniform(-2.9, 2.9)
        if abs(x) < 2.6 and abs(z) < 2.6 and m.r.random() < 0.7: continue
        m.tree(x, z, m.r.uniform(0.6, 0.9), m.r.choice(['round', 'pine']))
@model('le_ski')
def le_ski(m):  # 스키장 3x3 (산비탈)
    m.box(5.96, 0.06, 5.96, 0, 0, 0, 'Snow')
    for (x, w) in [(-1.6, 1.0), (0.4, 1.2)]: m.box(w, 0.02, 5.4, x, 0.07, 0.1, 'Ice')
    for i in range(30):
        x, z = m.r.uniform(-2.9, 2.9), m.r.uniform(-2.9, 2.9)
        if -2.2 < x < 1.1 and m.r.random() < 0.85: continue
        m.tree(x, z, m.r.uniform(0.6, 1.0), 'pine')
    for k in range(7): z = -2.6 + k * 0.85; m.box(0.08, 1.0, 0.08, 1.8, 0.06, z, 'Steel'); m.box(0.5, 0.05, 0.05, 1.8, 1.02, z, 'Steel')
    m.box(0.02, 0.02, 5.2, 1.6, 0.98, 0, 'MetalDark'); m.box(0.02, 0.02, 5.2, 2.0, 0.98, 0, 'MetalDark')
    for k in range(5): z = -2.2 + k * 1.1; m.box(0.25, 0.12, 0.18, 1.6, 0.75, z, 'Red'); m.box(0.25, 0.12, 0.18, 2.0, 0.75, z + 0.5, 'Blue')
    m.box(1.6, 0.9, 1.0, 1.9, 0.06, 2.3, 'Wood'); m.gable(1.6, 1.0, 0.6, 1.9, 0.96, 2.3, 'Roof_Red', ry=math.pi / 2); m.box(1.7, 0.06, 1.1, 1.9, 1.38, 2.3, 'Snow')
    for i in range(6): m.box(0.05, 0.2, 0.05, -1.8 + i * 0.25, 0.08, 2.2 + (i % 2) * 0.3, m.r.choice(['Red', 'Blue', 'Yellow', 'Orange']))
@model('le_camp')
def le_camp(m):  # 캠핑장 2x2
    bigLot(m, 2, 'Grass')
    for (x, z, c) in [(-1.2, -1.0, 'Orange'), (-0.2, -1.3, 'Green'), (1.0, -0.9, 'Blue'), (-1.1, 0.4, 'Yellow'), (0.9, 0.6, 'Red')]:
        m.cone(0.4, 0.45, x, 0.06, z, c, seg=4, ry=math.pi / 4); m.box(0.3, 0.02, 0.3, x, 0.06, z + 0.45, 'Wood')
    m.cyl(0.2, 0.06, 0, 0.06, 0, 'Granite', seg=10); m.cone(0.12, 0.25, 0, 0.1, 0, 'Orange', seg=6); emit(m, (0, 0.4, 0))
    for a in range(4): m.hcyl(0.05, 0.4, math.cos(a * 1.57) * 0.45, 0.1, math.sin(a * 1.57) * 0.45, 'Trunk', axis='x' if a % 2 else 'z')
    m.car(0.2, 1.4, 0.3, 'White'); m.box(0.7, 0.4, 0.35, -0.6, 0.06, 1.45, 'White'); m.box(0.7, 0.05, 0.35, -0.6, 0.46, 1.45, 'Sign_Blue')
    for i in range(14):
        x, z = m.r.uniform(-1.95, 1.95), m.r.uniform(-1.95, 1.95)
        if abs(x) < 1.5 and abs(z) < 1.6: continue
        m.tree(x, z, m.r.uniform(0.6, 0.9), m.r.choice(['pine', 'round']))
@model('le_water')
def le_water(m):  # 워터파크 2x2
    bigLot(m, 2, 'PavingRed')
    m.box(2.2, 0.05, 1.6, -0.6, 0.06, 0.8, 'White'); m.box(2.1, 0.02, 1.5, -0.6, 0.1, 0.8, 'Water')
    m.cyl(0.6, 0.05, 1.1, 0.06, 1.1, 'White', seg=20); m.cyl(0.55, 0.02, 1.1, 0.1, 1.1, 'Water', seg=20)
    m.box(0.6, 1.8, 0.6, 1.3, 0.06, -1.3, 'Plaster_Blue'); m.box(0.7, 0.1, 0.7, 1.3, 1.86, -1.3, 'Yellow')
    for k in range(18):
        a = k * 0.42; r = 0.9 - k * 0.025
        m.box(0.28, 0.06, 0.22, 1.3 + math.cos(a) * r - 0.4, 1.8 - k * 0.095, -1.3 + math.sin(a) * r + 0.3, ['Red', 'Orange', 'Yellow'][k % 3], ry=-a)
    for k in range(10): m.box(0.22, 0.06, 0.3, 0.3 - k * 0.12, 1.5 - k * 0.14, -1.6 + k * 0.17, 'Blue')
    for (x, z) in [(-1.6, -1.5), (-1.0, -1.5), (-0.4, -1.5)]: m.cyl(0.02, 0.5, x, 0.06, z, 'White', seg=5); m.cone(0.3, 0.12, x, 0.56, z, m.r.choice(['Red', 'Sign_Blue', 'Yellow']), seg=8)
@model('le_theme')
def le_theme(m):  # 놀이공원 3x3
    bigLot(m, 3, 'Paving')
    cx, cz = -1.5, -1.4
    for sx in (-1, 1):
        for q in range(12): t = q / 12; m.box(0.08, 0.2, 0.08, cx + sx * 0.8 * (1 - t), 0.06 + t * 2.4, cz, 'Steel')
    ringXY(m, cx, 2.4, cz - 0.2, 1.3, 40, 'Red', t=0.07)
    for k in range(10): spokeXY(m, cx, 2.4, cz - 0.2, k / 10 * math.pi * 2, 1.3, 'White', steps=10)
    for k in range(10): a = k / 10 * 2 * math.pi; m.box(0.22, 0.22, 0.22, cx + math.cos(a) * 1.3, 2.3 + math.sin(a) * 1.3, cz - 0.2, ['Yellow', 'Blue', 'Green', 'Orange'][k % 4])
    for k in range(40):
        t = k / 40; x = -2.4 + t * 4.8; y = 0.6 + 0.9 * abs(math.sin(t * 6.3)) ; z = 1.6 + math.sin(t * 9) * 0.6
        m.box(0.16, 0.04, 0.2, x, y, z, 'Yellow'); 
        if k % 4 == 0: m.box(0.05, y, 0.05, x, 0.06, z, 'White')
    m.cyl(0.8, 0.08, 1.4, 0.06, -1.2, 'White', seg=16); m.cone(0.9, 0.5, 1.4, 0.9, -1.2, 'Red', seg=12); m.cyl(0.05, 0.85, 1.4, 0.06, -1.2, 'Yellow', seg=6)
    for k in range(8): a = k / 8 * 2 * math.pi; m.cyl(0.015, 0.6, 1.4 + math.cos(a) * 0.65, 0.12, -1.2 + math.sin(a) * 0.65, 'Metal', seg=4); m.box(0.12, 0.14, 0.2, 1.4 + math.cos(a) * 0.65, 0.3, -1.2 + math.sin(a) * 0.65, 'White', ry=-a)
    m.box(1.2, 1.2, 0.3, 0, 0.06, 2.75, 'Purple'); m.box(1.3, 0.25, 0.32, 0, 1.0, 2.75, 'Sign_Yellow'); m.cone(0.2, 0.5, -0.55, 1.26, 2.75, 'Red', seg=8); m.cone(0.2, 0.5, 0.55, 1.26, 2.75, 'Red', seg=8)
    for (x, z) in [(2.6, 2.6), (-2.6, 0.4), (2.6, 0.4)]: m.tree(x, z, 0.8)
@model('le_marina')
def le_marina(m):  # 요트 마리나 1x1 (물가)
    m.box(1.96, 0.06, 0.6, 0, 0, -0.7, 'Paving')
    m.box(0.25, 0.04, 1.4, 0, 0.0, 0.3, 'Wood'); [m.box(0.7, 0.04, 0.15, s * 0.45, 0.0, 0.1 + k * 0.5, 'Wood') for s in (-1, 1) for k in range(2)]
    for (x, z) in [(-0.6, 0.35), (0.6, 0.35), (-0.6, 0.85)]:
        m.box(0.2, 0.08, 0.55, x, -0.1, z, 'Hull'); m.cone(0.1, 0.12, x, -0.1, z + 0.32, 'Hull', seg=4); m.cyl(0.012, 0.75, x, -0.02, z, 'White', seg=4)
        m.quad(x + 0.01, 0.35, z, 1, 0, 0.35, 0.5, 'Canvas')
    m.box(0.6, 0.4, 0.4, 0.6, 0.06, -0.75, 'Plaster_White'); m.box(0.65, 0.06, 0.45, 0.6, 0.46, -0.75, 'Sign_Blue')
@model('le_para')
def le_para(m):  # 패러글라이딩장 (언덕)
    m.box(1.2, 0.05, 1.2, 0, 0, 0, 'Turf'); m.cyl(0.015, 0.6, 0.6, 0.05, -0.6, 'White', seg=4); m.cone(0.08, 0.3, 0.6, 0.35, -0.6, 'Orange', seg=6)
    for (x, y, z, c) in [(-0.4, 1.6, 0.6, 'Red'), (0.5, 2.1, 0.9, 'Yellow'), (-0.1, 2.6, -0.4, 'Blue')]:
        for k in range(5): a = (k - 2) * 0.22; m.box(0.16, 0.03, 0.22, x + math.sin(a) * 0.4, y + math.cos(a) * 0.12, z, c, ry=0)
        m.box(0.06, 0.12, 0.06, x, y - 0.55, z, 'Black'); m.cyl(0.004, 0.5, x, y - 0.45, z, 'MetalDark', seg=3)
    m.tree(-0.75, -0.75, 0.6, 'pine'); m.tree(0.8, 0.75, 0.6)

# ====================================================== LANDMARKS
@model('lm_pagoda')
def lm_pagoda(m):  # 천년 석탑
    m.lot('Gravel'); m.box(1.3, 0.12, 1.3, 0, 0.06, 0, 'Granite'); m.box(1.0, 0.15, 1.0, 0, 0.18, 0, 'Stone')
    y = 0.33; w = 0.7
    for k in range(5):
        m.box(w * 0.7, 0.32 - k * 0.03, w * 0.7, 0, y, 0, 'Stone'); y += 0.32 - k * 0.03
        m.box(w, 0.07, w, 0, y, 0, 'Granite'); y += 0.07; w *= 0.88
    m.cyl(0.05, 0.4, 0, y, 0, 'Granite', seg=6); m.sphere(0.07, 0, y + 0.4, 0, 'Granite', seg=6, rings=4)
    for (x, z) in [(-0.8, 0.8), (0.8, 0.8)]: m.cyl(0.08, 0.5, x, 0.06, z, 'Stone', seg=6); m.box(0.25, 0.1, 0.25, x, 0.56, z, 'Granite')
    m.tree(-0.8, -0.8, 0.8, 'pine'); m.tree(0.85, -0.75, 0.7, 'pine')
@model('lm_fortress')
def lm_fortress(m):  # 산성 2x2
    bigLot(m, 2, 'Grass')
    pts = [(-1.7, -1.7), (1.7, -1.7), (1.7, 1.7), (-1.7, 1.7)]
    for q in range(4):
        (x0, z0), (x1, z1) = pts[q], pts[(q + 1) % 4]; L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0)
        m.box(L, 0.55, 0.3, (x0 + x1) / 2, 0.06, (z0 + z1) / 2, 'Stone', ry=-a)
        for k in range(10): t = (k + 0.5) / 10; m.box(0.18, 0.15, 0.32, x0 + (x1 - x0) * t, 0.61, z0 + (z1 - z0) * t, 'Granite', ry=-a)
    m.box(0.9, 0.5, 0.5, 0, 0.61, 1.7, 'WoodDark'); m.hip(1.2, 0.8, 0.45, 0, 1.11, 1.7, 'Giwa', curve=0.15); m.box(0.4, 0.4, 0.34, 0, 0.06, 1.7, 'Black')
    m.box(0.6, 0.45, 0.6, -1.7, 0.61, -1.7, 'Stone'); m.hip(0.8, 0.8, 0.35, -1.7, 1.06, -1.7, 'Giwa')
    m.box(1.0, 0.5, 0.7, 0, 0.06, -0.3, 'Wood'); m.hip(1.3, 1.0, 0.5, 0, 0.56, -0.3, 'Giwa', curve=0.2)
    for (x, z) in [(-0.9, 0.6), (1.0, -1.0), (0.9, 0.8)]: m.tree(x, z, 0.8, 'pine')
    for k in range(3): m.cyl(0.01, 0.6, -1.3 + k * 0.4, 1.16, 1.75, 'Wood', seg=3); m.box(0.18, 0.12, 0.01, -1.21 + k * 0.4, 1.6, 1.75, ['Red', 'Yellow', 'Blue'][k])
@model('lm_lighthouse')
def lm_lighthouse(m):  # 빨간 등대 (물가)
    m.box(1.96, 0.06, 1.96, 0, 0, 0, 'Granite')
    for k in range(4): m.cyl(0.42 - k * 0.04, 0.6, 0, 0.06 + k * 0.6, 0, 'Red' if k % 2 == 0 else 'White', seg=16, r2=0.38 - k * 0.04)
    m.cyl(0.32, 0.08, 0, 2.46, 0, 'MetalDark', seg=16); m.cyl(0.22, 0.35, 0, 2.54, 0, 'GlassGoldLit', seg=12); m.cone(0.28, 0.3, 0, 2.89, 0, 'Red', seg=12)
    m.cyl(0.38, 0.04, 0, 2.5, 0, 'MetalDark', seg=16)
    m.box(0.6, 0.35, 0.5, 0.6, 0.06, 0.55, 'Plaster_White'); m.gable(0.6, 0.5, 0.25, 0.6, 0.41, 0.55, 'Roof_Blue', ry=math.pi / 2)
    for i in range(6): m.sphere(m.r.uniform(0.15, 0.3), m.r.uniform(-0.9, 0.9), 0.04, m.r.choice([-0.85, 0.85]), 'Granite', seg=5, rings=3, smooth=False)
@model('lm_wheel')
def lm_wheel(m):  # 대관람차 2x2
    bigLot(m, 2, 'Paving')
    R = 1.6; cy = 2.0
    for sz in (-0.25, 0.25):
        ringXY(m, 0, cy, sz, R, 48, 'White', t=0.07)
        for k in range(12): spokeXY(m, 0, cy, sz, k / 12 * math.pi * 2, R, 'White', steps=14)
    m.hcyl(0.12, 0.7, 0, cy, 0, 'Steel', axis='z')
    for sx in (-1, 1):
        for sz in (-0.4, 0.4):
            for q in range(14): t = q / 14; m.box(0.09, 0.16, 0.09, sx * 0.9 * (1 - t), 0.06 + t * cy, sz, 'Steel')
    for k in range(12): a = k / 12 * math.pi * 2; m.box(0.26, 0.28, 0.32, math.cos(a) * R, cy + math.sin(a) * R - 0.3, 0, ['Red', 'Blue', 'Yellow', 'Green', 'Orange', 'Purple'][k % 6])
    m.box(1.0, 0.35, 0.6, 0, 0.06, 1.3, 'White'); m.box(1.1, 0.05, 0.7, 0, 0.41, 1.3, 'Sign_Red')
    for (x, z) in [(-1.6, 1.5), (1.6, 1.5), (-1.6, -1.5), (1.6, -1.5)]: m.tree(x, z, 0.7, 'blossom' if x < 0 else 'round')
@model('lm_observ')
def lm_observ(m):  # 산 정상 전망대
    m.box(1.4, 0.06, 1.4, 0, 0, 0, 'WoodDark'); m.cyl(0.12, 1.3, 0, 0.06, 0, 'Concrete', seg=10)
    m.cyl(0.75, 0.08, 0, 1.36, 0, 'Wood', seg=16); m.cyl(0.78, 0.25, 0, 1.44, 0, 'GlassSilver', seg=16, caps=False)
    for k in range(10): a = k / 10 * math.pi * 2; m.box(0.03, 0.3, 0.03, math.cos(a) * 0.76, 1.44, math.sin(a) * 0.76, 'MetalDark')
    for k in range(12): a = k / 12 * math.pi * 2; m.box(0.25, 0.04, 0.12, math.cos(a) * 0.35, 0.1 + k * 0.105, math.sin(a) * 0.35, 'Wood', ry=-a)
    m.cone(0.55, 0.35, 0, 1.7, 0, 'Roof_Green', seg=10)
    for (x, z) in [(-0.75, 0.75), (0.8, -0.7), (0.75, 0.8)]: m.tree(x, z, 0.6, 'pine')
@model('lm_fountain')
def lm_fountain(m):  # 음악 분수 광장 2x2
    bigLot(m, 2, 'Paving')
    m.cyl(1.4, 0.12, 0, 0.06, 0, 'Granite', seg=28); m.cyl(1.32, 0.04, 0, 0.14, 0, 'Water', seg=28)
    for k in range(16): a = k / 16 * math.pi * 2; m.cyl(0.04, 0.5 + (k % 3) * 0.3, math.cos(a) * 1.0, 0.16, math.sin(a) * 1.0, 'Ice', seg=6, r2=0.015)
    m.cyl(0.08, 1.6, 0, 0.16, 0, 'Ice', seg=8, r2=0.02); m.sphere(0.3, 0, 0.3, 0, 'Ice', seg=10, rings=5, half=True)
    for k in range(8): a = k / 8 * math.pi * 2; m.cyl(0.05, 0.03, math.cos(a) * 1.25, 0.16, math.sin(a) * 1.25, ['LightRed', 'LightBlue', 'Lamp'][k % 3], seg=6)
    for (x, z) in [(-1.7, -1.7), (1.7, -1.7), (-1.7, 1.7), (1.7, 1.7)]: m.tree(x, z, 0.7, 'columnar'); m.bench(x * 0.75, z, 0)
@model('lm_windmill')
def lm_windmill(m):  # 풍차 언덕
    m.lot('Lawn')
    m.cyl(0.45, 1.5, 0, 0.06, 0, 'Plaster_White', seg=12, r2=0.32); m.cone(0.42, 0.5, 0, 1.56, 0, 'Roof_Brown', seg=12)
    m.box(0.25, 0.4, 0.05, 0, 0.06, 0.42, 'WoodDark'); m.quad(0, 1.0, 0.36, 0, 1, 0.18, 0.2, 'GlassLit')
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        for q in range(9): r = 0.1 + q * 0.09; m.box(0.13, 0.13, 0.02, math.cos(a) * r, 1.55 + math.sin(a) * r, 0.5, 'Canvas')
        spokeXY(m, 0, 1.55, 0.52, a, 0.92, 'WoodDark', t=0.035, steps=10)
    m.sphere(0.06, 0, 1.55, 0.52, 'WoodDark', seg=6, rings=4)
    for i in range(8):
        for j in range(2): m.sphere(0.06, -0.85 + i * 0.12, 0.1, 0.6 + j * 0.15, ['Red', 'Yellow', 'Purple', 'Blossom'][(i + j) % 4], seg=5, rings=3)
    m.tree(0.8, -0.8, 0.6)
@model('lm_cave')
def lm_cave(m):  # 석회 동굴 (언덕)
    m.lot('Grass')
    m.sphere(1.0, 0, 0.0, -0.3, 'Granite', seg=10, rings=6, sy=0.9, half=True, smooth=False); m.sphere(0.7, 0.6, 0.0, 0.1, 'Stone', seg=9, rings=5, half=True, smooth=False)
    m.sphere(0.4, 0, 0.02, 0.6, 'Black', seg=10, rings=5, sy=1.1, half=True)
    m.box(0.8, 0.03, 0.5, 0, 0.06, 0.9, 'Wood'); m.box(0.5, 0.35, 0.05, 0.6, 0.06, 0.85, 'WoodDark'); m.box(0.5, 0.12, 0.04, 0.6, 0.3, 0.88, 'Sign_Yellow')
    for (x, z) in [(-0.85, 0.7), (0.85, -0.8), (-0.8, -0.85)]: m.tree(x, z, 0.6, 'pine')

# ====================================================== VILLAGE PROPS (diorama)
@model('vl_boat')
def vl_boat(m):  # 어선
    m.box(0.3, 0.14, 0.9, 0, 0, 0, 'Hull'); m.cone(0.15, 0.25, 0, 0.0, 0.5, 'Hull', seg=4); m.box(0.32, 0.04, 0.92, 0, 0.14, 0, 'Blue')
    m.box(0.22, 0.22, 0.25, 0, 0.18, -0.2, 'White'); m.quad(0, 0.3, -0.074, 0, 1, 0.16, 0.08, 'Glass'); m.cyl(0.01, 0.5, 0, 0.18, 0.15, 'MetalDark', seg=4)
    for k in range(3): m.box(0.04, 0.02, 0.04, 0, 0.6, 0.15 - k * 0.0, ['Red', 'Yellow', 'Blue'][k])
@model('vl_pier')
def vl_pier(m):  # 방파제·부두
    m.box(0.6, 0.18, 3.0, 0, -0.1, 0, 'Concrete'); m.box(1.6, 0.18, 0.5, 0.5, -0.1, -1.3, 'Concrete')
    for k in range(5): m.cyl(0.04, 0.12, 0.25, 0.08, -1.2 + k * 0.6, 'MetalDark', seg=6)
    for k in range(6): m.box(0.25, 0.22, 0.25, -0.4, -0.12, -1.3 + k * 0.5, 'Granite', ry=0.6)
@model('vl_aqua')
def vl_aqua(m):  # 양식장 부표
    for i in range(5):
        for j in range(4): m.sphere(0.06, -0.8 + i * 0.4, 0.0, -0.6 + j * 0.4, 'Buoy', seg=6, rings=3)
    for j in range(4): m.box(1.7, 0.01, 0.01, 0, 0.0, -0.6 + j * 0.4, 'Black')
@model('vl_terrace')
def vl_terrace(m):  # 계단식 밭
    for k in range(5):
        m.box(1.96, 0.14, 0.4, 0, k * 0.14, 0.8 - k * 0.4, 'Soil'); m.box(1.96, 0.03, 0.36, 0, k * 0.14 + 0.14, 0.8 - k * 0.4, 'Field' if k % 2 else 'LeafLight')
        for i in range(7): m.sphere(0.06, -0.85 + i * 0.28, k * 0.14 + 0.2, 0.8 - k * 0.4, 'Leaf', seg=5, rings=3)
@model('vl_neowa')
def vl_neowa(m):  # 너와집 (산지촌 집)
    m.box(1.0, 0.45, 0.7, 0, 0, 0, 'Wood'); m.gable(1.0, 0.7, 0.4, 0, 0.45, 0, 'Granite', ry=math.pi / 2, over=0.12)
    m.box(0.25, 0.3, 0.03, 0, 0, 0.36, 'WoodDark'); m.box(0.08, 0.35, 0.08, 0.3, 0.6, -0.1, 'Stone')
    for k in range(5): m.hcyl(0.05, 0.6, -0.75, 0.05 + k * 0.1, 0.15, 'Trunk', seg=6, axis='z')
@model('vl_hall')
def vl_hall(m):  # 마을회관
    m.box(1.2, 0.5, 0.8, 0, 0, 0, 'Plaster_White'); m.gable(1.2, 0.8, 0.35, 0, 0.5, 0, 'Roof_Blue', ry=math.pi / 2)
    m.box(0.8, 0.1, 0.03, 0, 0.36, 0.41, 'Sign_Blue'); m.quad(0, 0.2, 0.405, 0, 1, 0.3, 0.3, 'GlassLit'); m.cyl(0.01, 0.9, 0.7, 0, 0.5, 'White', seg=4); m.box(0.25, 0.15, 0.01, 0.82, 0.72, 0.5, 'White')
@model('vl_house')
def vl_house(m):  # 농가
    m.box(0.9, 0.4, 0.6, 0, 0, 0, 'Plaster_Cream'); m.gable(0.9, 0.6, 0.3, 0, 0.4, 0, m.r.choice(['Roof_Red', 'Roof_Blue', 'Roof_Green']), ry=math.pi / 2)
    m.box(0.4, 0.25, 0.4, 0.6, 0, 0.1, 'Wood'); m.box(0.2, 0.15, 0.03, 0, 0.0, 0.31, 'WoodDark')
@model('vl_market')
def vl_market(m):  # 수산시장·위판장
    m.box(1.6, 0.5, 0.9, 0, 0, 0, 'Plaster_Blue'); m.box(1.7, 0.06, 1.0, 0, 0.5, 0, 'Sign_Blue')
    for i in range(5): m.box(0.25, 0.08, 0.2, -0.6 + i * 0.3, 0.0, 0.6, 'Ice'); m.box(0.2, 0.03, 0.15, -0.6 + i * 0.3, 0.09, 0.6, 'Metal')
@model('vl_greenhouse')
def vl_greenhouse(m):  # 비닐하우스 한 동
    m.hcyl(0.3, 1.6, 0, 0.0, 0, 'Vinyl', seg=12, axis='z'); m.box(0.6, 0.02, 1.6, 0, 0, 0, 'Soil')

# ====================================================== MISC
@model('construct')
def construct(m):  # 재개발 공사장
    m.lot('Soil')
    for i in range(8): m.box(0.02, 0.35, 0.5, -0.97, 0.06, -0.75 + i * 0.22, 'Sign_Yellow' if i % 2 else 'White')
    for i in range(8): m.box(0.5, 0.35, 0.02, -0.75 + i * 0.22, 0.06, 0.97, 'Sign_Yellow' if i % 2 else 'White')
    m.box(1.0, 0.9, 0.8, 0.1, 0.06, -0.2, 'Concrete'); m.box(1.0, 0.04, 0.8, 0.1, 0.5, -0.2, 'ConcreteDark')
    for x in (-0.38, 0.1, 0.58):
        for z in (-0.58, 0.18): m.box(0.04, 0.5, 0.04, x, 0.96, z, 'Steel')
    m.box(0.12, 2.6, 0.12, 0.75, 0.06, 0.6, 'Yellow'); m.box(1.8, 0.08, 0.1, 0.25, 2.6, 0.6, 'Yellow'); m.box(0.25, 0.25, 0.2, 1.05, 2.4, 0.6, 'ConcreteDark')
    m.cyl(0.005, 0.9, -0.4, 1.75, 0.6, 'MetalDark', seg=3); m.box(0.3, 0.05, 0.2, -0.4, 1.7, 0.6, 'Wood')
    m.box(0.45, 0.2, 0.25, -0.5, 0.06, 0.4, 'Yellow'); m.box(0.2, 0.15, 0.22, -0.4, 0.26, 0.4, 'Glass'); m.box(0.4, 0.05, 0.08, -0.85, 0.2, 0.4, 'Yellow')
    emit(m, (0.1, 1.2, -0.2))
@model('veh_tram')
def veh_tram(m):  # 트램
    for k, z in enumerate((-0.45, 0.45)):
        m.box(0.36, 0.3, 0.85, 0, 0.05, z, 'White'); m.box(0.37, 0.12, 0.8, 0, 0.17, z, 'GlassLit'); m.box(0.37, 0.06, 0.86, 0, 0.05, z, 'Sign_Green')
        m.box(0.3, 0.04, 0.7, 0, 0.35, z, 'Metal')
    m.box(0.02, 0.15, 0.02, 0, 0.39, 0, 'MetalDark'); m.box(0.25, 0.02, 0.02, 0, 0.54, 0, 'MetalDark')
@model('veh_bus')
def veh_bus(m):  # 노선 버스
    m.box(0.36, 0.32, 1.05, 0, 0.06, 0, 'Sign_Blue'); m.box(0.37, 0.12, 0.95, 0, 0.22, 0, 'GlassLit'); m.box(0.36, 0.03, 1.05, 0, 0.38, 0, 'White')
    m.box(0.3, 0.06, 0.02, 0, 0.3, 0.53, 'Sign_Yellow')
    for z in (-0.35, 0.35): m.hcyl(0.07, 0.38, 0, 0.07, z, 'Black', axis='x')
@model('person')
def person(m):  # 1인칭 아바타(다른 시민)
    m.cyl(0.05, 0.22, 0, 0, 0, 'Blue', seg=6); m.cyl(0.07, 0.2, 0, 0.22, 0, 'Red', seg=6, r2=0.05); m.sphere(0.06, 0, 0.48, 0, 'Plaster_Pink', seg=6, rings=4)


# ====================================================== MORE INDUSTRIAL STYLES (e, f)
@model('ind1e')
def ind1e(m):  # 작은 철공소·공방
    m.lot('Concrete')
    m.box(1.1, 0.6, 0.9, -0.35, 0.06, -0.4, 'MetalDark'); m.gable(1.1, 0.9, 0.25, -0.35, 0.66, -0.4, 'Metal', ry=math.pi / 2)
    for i in range(5): m.box(0.02, 0.6, 0.92, -0.85 + i * 0.25, 0.06, -0.4, 'Steel')
    m.box(0.5, 0.45, 0.02, -0.35, 0.06, 0.06, 'Orange'); m.box(1.12, 0.1, 0.04, -0.35, 0.55, 0.07, 'Sign_Blue')
    for k in range(4): m.hcyl(0.03, 0.9, 0.55, 0.1 + k * 0.06, 0.3 + (k % 2) * 0.05, 'Steel', seg=6, axis='z')
    m.box(0.3, 0.25, 0.3, 0.6, 0.06, -0.6, 'Blue'); m.cyl(0.06, 0.8, 0.0, 0.66, -0.7, 'MetalDark', seg=8); emit(m, (0.0, 1.5, -0.7))
    m.car(0.55, 0.65, 0.2, 'White')
@model('ind1f')
def ind1f(m):  # 택배 물류 창고
    m.lot('Asphalt')
    m.box(1.8, 0.75, 1.0, 0, 0.06, -0.45, 'Plaster_Gray'); m.box(1.82, 0.06, 1.02, 0, 0.81, -0.45, 'Sign_Yellow')
    for i in range(5): m.box(0.28, 0.4, 0.02, -0.72 + i * 0.36, 0.06, 0.06, 'MetalDark'); m.box(0.28, 0.05, 0.03, -0.72 + i * 0.36, 0.5, 0.07, 'Sign_Yellow')
    m.box(1.0, 0.16, 0.04, -0.3, 0.6, 0.07, 'Sign_White')
    for (x, ry) in [(-0.72, 0), (0.0, 0), (0.72, 0)]:
        m.box(0.26, 0.22, 0.5, x, 0.1, 0.4, 'White'); m.box(0.26, 0.15, 0.16, x, 0.1, 0.72, 'Sign_Yellow'); m.box(0.22, 0.08, 0.15, x, 0.2, 0.72, 'Glass')
        for z in (0.3, 0.68): m.hcyl(0.05, 0.28, x, 0.08, z, 'Black', axis='x')
    for i in range(6): m.box(0.12, 0.1, 0.1, 0.65 + (i % 3) * 0.13, 0.06 + (i // 3) * 0.1, -0.85, 'BrickTan')
@model('ind2e')
def ind2e(m):  # 음료 병입 공장
    m.lot('Concrete')
    m.box(1.2, 0.8, 1.1, -0.35, 0.06, -0.3, 'Plaster_White'); m.box(1.22, 0.12, 1.12, -0.35, 0.86, -0.3, 'Sign_Red')
    m.windows(1.2, 1.1, 0.25, 1, 0.4, -0.35, -0.3, bw=0.3, style='ribbon', glass='GlassBlue', lit=0.6, pane=(1, 0.4))
    for i, x in enumerate((0.5, 0.82)):
        for j, z in enumerate((-0.65, -0.25)): m.cyl(0.14, 1.0, x, 0.06, z, 'Metal', seg=14); m.sphere(0.14, x, 1.06, z, 'Metal', seg=12, rings=5, half=True)
    m.hcyl(0.03, 0.7, 0.42, 0.9, -0.45, 'Steel', axis='x')
    for i in range(8): m.box(0.12, 0.12, 0.16, 0.2 + (i % 4) * 0.15, 0.06 + (i // 4) * 0.12, 0.6, 'Sign_Red' if i % 2 else 'White')
    m.box(0.62, 0.02, 0.2, 0.42, 0.06, 0.38, 'Wood')
@model('ind2f')
def ind2f(m):  # 가구 공장
    m.lot('Gravel')
    m.box(1.5, 0.7, 1.0, -0.2, 0.06, -0.4, 'Wood'); m.gable(1.5, 1.0, 0.35, -0.2, 0.76, -0.4, 'Roof_Brown', ry=math.pi / 2)
    m.windows(1.5, 1.0, 0.2, 1, 0.4, -0.2, -0.4, bw=0.3, lit=0.5, frame='WoodDark')
    m.box(0.6, 0.5, 0.03, -0.2, 0.06, 0.11, 'WoodDark'); m.box(0.9, 0.12, 0.04, -0.2, 0.6, 0.12, 'Sign_Green')
    for r in range(3):
        for c in range(3): m.box(0.6, 0.05, 0.12, 0.6, 0.06 + r * 0.06, 0.25 + c * 0.16, 'Wood')
    for (x, z) in [(-0.7, 0.55), (-0.4, 0.62)]: m.box(0.2, 0.18, 0.2, x, 0.06, z, 'WoodDark'); m.box(0.2, 0.03, 0.2, x, 0.24, z, 'Wood')
    m.cyl(0.07, 1.2, 0.75, 0.06, -0.75, 'MetalDark', seg=8); emit(m, (0.75, 1.3, -0.75))
@model('ind3e')
def ind3e(m):  # 조선 블록 공장 (크레인)
    m.lot('Concrete')
    m.box(1.8, 0.9, 0.9, 0, 0.06, -0.5, 'Plaster_Blue'); m.box(1.82, 0.08, 0.92, 0, 0.96, -0.5, 'White')
    m.box(0.8, 0.7, 0.02, -0.3, 0.06, -0.04, 'MetalDark')
    m.box(0.9, 0.4, 0.5, 0.2, 0.06, 0.5, 'Red'); m.box(0.9, 0.2, 0.5, 0.2, 0.46, 0.5, 'ConcreteDark'); m.box(0.6, 0.15, 0.4, 0.2, 0.66, 0.5, 'Red')
    for x in (-0.85, 0.85): m.box(0.1, 1.9, 0.1, x, 0.06, 0.5, 'Yellow')
    m.box(1.9, 0.14, 0.14, 0, 1.96, 0.5, 'Yellow'); m.box(0.3, 0.2, 0.3, -0.3, 1.86, 0.5, 'Orange'); m.cyl(0.006, 1.0, -0.3, 0.86, 0.5, 'MetalDark', seg=3)
@model('ind3f')
def ind3f(m):  # 전자 부품 공장
    m.lot('Lawn'); m.box(1.96, 0.065, 0.35, 0, 0, 0.75, 'Paving')
    m.box(1.7, 0.9, 1.1, 0, 0.06, -0.3, 'White'); m.box(1.72, 0.08, 1.12, 0, 0.96, -0.3, 'Sign_Blue')
    m.windows(1.7, 1.1, 0.3, 1, 0.5, 0, -0.3, bw=0.3, style='ribbon', glass='GlassBlue', lit=0.6, pane=(1, 0.5))
    m.box(0.5, 0.55, 0.3, -0.5, 0.06, 0.4, 'GlassBlueLit'); m.box(0.6, 0.05, 0.4, -0.5, 0.61, 0.4, 'White')
    for i in range(3):
        for j in range(2): m.box(0.3, 0.12, 0.25, -0.5 + i * 0.5, 1.04, -0.55 + j * 0.45, 'Metal')
    m.tree(0.7, 0.45, 0.4, 'columnar'); m.tree(0.4, 0.45, 0.4, 'columnar')
@model('ind4e')
def ind4e(m):  # 2차전지 배터리 공장
    m.lot('Concrete')
    m.box(1.9, 1.1, 1.5, 0, 0.06, -0.2, 'Plaster_White'); m.box(1.92, 0.08, 1.52, 0, 1.16, -0.2, 'Sign_Green')
    for i in range(6):
        for j in range(4): m.box(0.26, 0.02, 0.3, -0.75 + i * 0.3, 1.26, -0.75 + j * 0.36, 'Solar')
    m.windows(1.9, 1.5, 0.4, 1, 0.5, 0, -0.2, bw=0.3, style='ribbon', glass='GlassTeal', lit=0.6, pane=(1, 0.5))
    m.box(0.9, 0.2, 0.04, -0.4, 0.85, 0.56, 'Sign_White'); m.box(0.12, 0.2, 0.04, 0.2, 0.85, 0.57, 'Green')
    for x in (0.5, 0.8): m.box(0.22, 0.2, 0.4, x, 0.06, 0.75, 'White'); m.box(0.22, 0.12, 0.12, x, 0.06, 0.9, 'Sign_Green')
@model('ind4f')
def ind4f(m):  # 제지 공장
    m.lot('Gravel')
    m.box(1.3, 1.0, 1.0, -0.3, 0.06, -0.4, 'BrickTan'); m.box(1.32, 0.08, 1.02, -0.3, 1.06, -0.4, 'ConcreteDark')
    m.windows(1.3, 1.0, 0.3, 2, 0.35, -0.3, -0.4, bw=0.28, lit=0.45)
    for x in (0.55, 0.8): m.cyl(0.09, 2.4, x, 0.06, -0.75, 'Concrete', seg=10, r2=0.07); m.cyl(0.1, 0.12, x, 2.2, -0.75, 'Red', seg=10)
    emit(m, (0.55, 2.5, -0.75), (0.8, 2.5, -0.75))
    m.cone(0.45, 0.45, 0.45, 0.06, 0.45, 'Wood', seg=10, smooth=True); m.cone(0.3, 0.3, -0.3, 0.06, 0.55, 'Wood', seg=10, smooth=True)
    for i in range(3): m.box(0.35, 0.3, 0.35, -0.75 + i * 0.0, 0.06 + i * 0.3, 0.45, 'Plaster_White')
    m.box(0.08, 0.06, 1.0, 0.25, 0.9, 0.0, 'Yellow')
@model('ind5e')
def ind5e(m):  # 우주항공 연구소
    m.lot('Lawn'); m.box(1.96, 0.065, 0.3, 0, 0, 0.8, 'Paving')
    m.box(1.2, 0.5, 0.8, -0.35, 0.06, -0.35, 'White'); m.windows(1.2, 0.8, 0.06, 1, 0.5, -0.35, -0.35, bw=0.2, style='ribbon', glass='GlassBlue', lit=0.6, pane=(1, 0.6))
    m.sphere(0.35, -0.6, 0.56, -0.4, 'White', seg=16, rings=6, half=True)
    m.cyl(0.11, 2.4, 0.6, 0.06, 0.15, 'White', seg=14); m.cone(0.11, 0.35, 0.6, 2.46, 0.15, 'Red', seg=14, smooth=True)
    for a in range(3): ang = a * 2.09; m.box(0.04, 0.3, 0.16, 0.6 + math.cos(ang) * 0.12, 0.06, 0.15 + math.sin(ang) * 0.12, 'MetalDark', ry=-ang)
    for x in (0.85, 0.35):
        for q in range(6): m.box(0.05, 0.42, 0.05, x, 0.06 + q * 0.42, -0.15, 'Orange')
    m.box(0.55, 0.05, 0.05, 0.6, 1.5, -0.15, 'Orange'); m.box(0.55, 0.05, 0.05, 0.6, 2.3, -0.15, 'Orange')
    m.box(0.5, 0.02, 0.5, 0.6, 0.06, 0.15, 'Concrete')
@model('ind5f')
def ind5f(m):  # 스마트 팩토리 (옥상 정원·로봇 팔)
    m.lot('Lawn')
    m.box(1.8, 0.75, 1.3, 0, 0.06, -0.25, 'GlassSilver'); m.box(1.82, 0.05, 1.32, 0, 0.81, -0.25, 'White'); m.box(1.7, 0.04, 1.2, 0, 0.86, -0.25, 'Grass')
    for i in range(4): m.box(0.02, 0.7, 1.32, -0.6 + i * 0.4, 0.06, -0.25, 'White')
    for (x, z) in [(-0.5, -0.4), (0.0, -0.1), (0.5, -0.4)]:
        m.cyl(0.08, 0.2, x, 0.06, z, 'Orange', seg=8); m.box(0.06, 0.3, 0.06, x, 0.26, z, 'Orange'); m.box(0.3, 0.05, 0.05, x + 0.12, 0.55, z, 'Orange'); m.box(0.05, 0.12, 0.05, x + 0.27, 0.44, z, 'MetalDark')
    for i in range(5): m.sphere(0.1, -0.7 + i * 0.35, 0.95, -0.25 + (i % 2) * 0.3, 'Leaf', seg=6, rings=3, smooth=False)
    m.box(0.8, 0.14, 0.03, 0, 0.6, 0.41, 'Sign_Blue'); m.tree(0.8, 0.75, 0.45); m.tree(-0.8, 0.75, 0.45, 'columnar')
    for i in range(3): m.box(0.25, 0.02, 0.18, -0.3 + i * 0.3, 0.07, 0.75, 'Solar')


# ====================================================== AUTO DETAIL: rooftop equipment & parapets
SKIP_TOP = ('v_', 'veh_', 'st_', 'tree', 'vl_', 'person', 'wind_blades', 'flower', 'lm_', 'le_', 'farm', 'orchard', 'ranch', 'fishery', 'forestrest', 'construct', 'park', 'walk', 'garden', 'pond', 'plaza', 'statue', 'splash', 'wetland', 'pavilion', 'solar', 'wind', 'bus', 'bike', 'res1', 'res2b', 'levee', 'pump')
NO_TOP_MAT = ('Glass', 'Water', 'Grass', 'Lawn', 'Leaf', 'Solar', 'Turf', 'Field', 'Hedge', 'Canvas', 'Sign', 'Rubber', 'Track', 'Ice', 'Snow')
def rooftop(m):
    if m.name.startswith(SKIP_TOP): return
    cands = [b for b in m.boxes if abs(b[6]) < 1e-6 and b[3] * b[5] >= 0.3 and b[1] + b[4] > 0.45 and not b[7].startswith(NO_TOP_MAT)]
    if not cands: return
    def covered(b):
        x, y, z, w, h, d = b[:6]; t = y + h
        for (rx, ry_, rz, ext) in m.roofs:
            if ry_ >= t - 0.06 and abs(rx - x) < w / 2 + ext - 0.05 and abs(rz - z) < d / 2 + ext - 0.05: return True
        for c in m.boxes:
            if c is b: continue
            cx, cy, cz, cw, ch, cd = c[:6]
            if cy >= t - 0.015 and cy <= t + 0.02 and cw * cd >= w * d * 0.6 and abs(cx - x) < (w + cw) / 2 and abs(cz - z) < (d + cd) / 2: return True
        return False
    tops = sorted([b for b in cands if not covered(b)], key=lambda b: -(b[1] + b[4]))
    if not tops: return
    b = tops[0]; x, y, z, w, h, d = b[:6]; t = y + h
    occ = [(c[0], c[2], c[3], c[5]) for c in m.boxes if abs(c[1] - t) < 0.03 and c is not b]
    def free(px, pz, sx, sz):
        return all(not (abs(px - ox) < (sx + ow) / 2 + 0.02 and abs(pz - oz) < (sz + od) / 2 + 0.02) for (ox, oz, ow, od) in occ)
    # parapet
    if w * d > 0.5 and not b[7].startswith(('Roof', 'Giwa', 'Copper')):
        pm = 'Concrete' if not b[7].startswith(('Brick', 'Stone')) else b[7]
        m.box(w, 0.045, 0.03, x, t, z - d / 2 + 0.015, pm); m.box(w, 0.045, 0.03, x, t, z + d / 2 - 0.015, pm)
        m.box(0.03, 0.045, d - 0.06, x - w / 2 + 0.015, t, z, pm); m.box(0.03, 0.045, d - 0.06, x + w / 2 - 0.015, t, z, pm)
    n = 2 + int(min(4, w * d * 2)); placed = 0
    for _ in range(n * 6):
        if placed >= n: break
        kind = m.r.choice(['ac', 'ac', 'vent', 'tank', 'sky', 'ac2'])
        sx, sz = {'ac': (0.16, 0.13), 'ac2': (0.26, 0.14), 'vent': (0.06, 0.06), 'tank': (0.2, 0.2), 'sky': (0.22, 0.14)}[kind]
        px = x + m.r.uniform(-w / 2 + sx / 2 + 0.07, w / 2 - sx / 2 - 0.07); pz = z + m.r.uniform(-d / 2 + sz / 2 + 0.07, d / 2 - sz / 2 - 0.07)
        if w - 0.14 < sx or d - 0.14 < sz or not free(px, pz, sx, sz): continue
        occ.append((px, pz, sx, sz)); placed += 1
        if kind == 'ac': m.box(0.16, 0.09, 0.13, px, t, pz, 'Metal'); m.cyl(0.045, 0.012, px, t + 0.09, pz, 'MetalDark', seg=10)
        elif kind == 'ac2': m.box(0.26, 0.1, 0.14, px, t, pz, 'Plaster_Gray'); [m.cyl(0.04, 0.012, px + o, t + 0.1, pz, 'MetalDark', seg=10) for o in (-0.07, 0.07)]
        elif kind == 'vent': m.cyl(0.02, 0.13, px, t, pz, 'Steel', seg=6); m.cone(0.04, 0.04, px, t + 0.13, pz, 'Steel', seg=6)
        elif kind == 'tank': m.cyl(0.09, 0.15, px, t + 0.04, pz, 'Plaster_Blue', seg=12); [m.box(0.02, 0.04, 0.02, px + a, t, pz + c, 'Steel') for a in (-0.06, 0.06) for c in (-0.06, 0.06)]
        else: m.box(0.22, 0.035, 0.14, px, t, pz, 'Concrete'); m.box(0.18, 0.012, 0.1, px, t + 0.035, pz, 'Glass')

exec(open('/home/claude/blender/real.py').read())
exec(open('/home/claude/blender/detail.py').read())
exec(open('/home/claude/blender/hero.py').read())
exec(open('/home/claude/blender/gallery24.py').read())
exec(open('/home/claude/blender/transit12.py').read())
exec(open('/home/claude/blender/land14.py').read())
exec(open('/home/claude/blender/lm20.py').read())
exec(open('/home/claude/blender/tr20.py').read())
exec(open('/home/claude/blender/lei9.py').read())
exec(open('/home/claude/blender/up3.py').read())
exec(open('/home/claude/blender/cruise.py').read())
exec(open('/home/claude/blender/up4.py').read())
exec(open('/home/claude/blender/sport5.py').read())
exec(open('/home/claude/blender/cars6.py').read())
exec(open('/home/claude/blender/heavy7.py').read())
exec(open('/home/claude/blender/json3.py').read())
# ---------------- build all ----------------
if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for name, (fn, seed) in MODELS.items():
        if only and name not in only: continue
        mm = Model(name, seed)
        fn(mm)
        if '--nodetail' not in sys.argv and name not in HERO: facade_detail(mm); rooftop(mm); lot_dress(mm)
        ob = mm.finish()
        if name in EMIT: ob['emit'] = json.dumps(EMIT[name])
    out = '/home/claude/blender/city.glb'
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_texcoords=False,
                              export_normals=True, export_extras=True, export_materials='EXPORT', use_selection=False)
    with open('/home/claude/blender/emit.json', 'w') as f: json.dump(EMIT, f)
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/blender/city_models.blend')
    with open('/home/claude/game/src/ext_lmanim.js', 'w') as f: f.write('var LM_ANIM = ' + json.dumps(dict(lm20_anim_info(), theme=lei_anim_info())) + ';\n')
    print('MODELS', len(MODELS), 'OK')
