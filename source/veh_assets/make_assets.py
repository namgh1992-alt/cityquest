# 게임용 차량 에셋 빌드: KTX-I(동력차·객차) + Porsche 911(992) 저폴리 + 기존 차량 원거리 LOD
#   python3 make_assets.py  →  /home/claude/game/veh_glb.js (gltf 바이너리 base64 ES 모듈)
# 입력: stats.py 로 만든 부품 피클(p911_0.4.pkl, pc_0.4.pkl, coach_0.4.pkl), extract.py 로 뽑은 game_veh.json
import json, pickle, struct, base64, subprocess, sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/game/veh_glb.js'

# ───────── 재질: 파이프라인 재질 → 게임 재질 이름(게임에 이미 있는 재질을 그대로 써서 드로우콜이 늘지 않게) ─────────
CAR_MAT = {'paint': 'Paint', 'black_gloss': 'TrimBlack', 'underframe': 'WellBlack', 'glass': 'CarGlass', 'glass_side': 'CarGlass',
           'rubber': 'Tire', 'chrome': 'Chrome', 'lens': 'HeadLED', 'black': 'CarbonBlk', 'lamp': 'DRL', 'lens_red': 'TailRed',
           'lamp_red': 'TailRed', 'grille_dark': 'WellBlack', 'plate': 'Plate', 'tire': 'Tire', 'rim': 'GunMetal', 'steel': 'ChromeDark',
           'caliper': 'Caliper'}
TRAIN_MAT = {'body_white': 'CarPearl', 'livery_blue': 'KTXBlue', 'skirt_gray': 'CarGray', 'body_silver': 'CarSilver', 'roof_gray': 'CarSilver',
             'glass': 'GlassTint', 'glass_side': 'GlassTint', 'grille_dark': 'TrimBlack', 'grille': 'MetalDark', 'black': 'TrimBlack',
             'chrome': 'Steel', 'lens_lit': 'Lamp', 'lamp': 'Lamp', 'lamp_red': 'LightRed', 'steel': 'Steel', 'underframe': 'MetalDark',
             'pinstripe': 'TrimBlack', 'wheel_steel': 'Steel', 'bogie_frame': 'MetalDark', 'insulator': 'Copper', 'copper': 'Copper',
             'rubber': 'TrimBlack', 'bellows': 'TrimBlack', 'door_bluegray': 'KTXBlue', 'emblem_blank': 'CarSilver'}

# 게임 크기에서 보이지 않는 부품은 뺀다(실내, 이음선 홈, 스프링·축 같은 하부 잔부품)
DROP_911 = {'panel_gaps', 'seats', 'dashboard_console', 'steering_wheel', 'suspension', 'chassis_powertrain', 'brake_disc_front', 'brake_disc_rear',
            'wheel_hub_front', 'wheel_hub_rear', 'lug_nuts_front', 'lug_nuts_rear', 'headlamp_projector_L', 'headlamp_projector_R', 'headlamp_trim_L',
            'headlamp_trim_R', 'headlamp_housing_L', 'headlamp_housing_R', 'rear_reflectors', 'exhaust_recess', 'plate_recess', 'side_mirror_stalks',
            'taillight_bar_back', 'engine_grille_back', 'intake_c_back', 'intake_s_back'}
DROP_TRAIN = lambda p: (p['col'] == 'INTERIOR' or p['mat'] in ('gasket', 'spring') or p['id'] in (
    'brake_discs', 'wheel_discs', 'axle', 'axle_brake_discs', 'bogie_dampers', 'underframe_piping', 'water_tank_piping', 'air_reservoirs',
    'gearbox', 'coupler_cover_hinge', 'coupler_cover_emblem_blank', 'headlamp_reflector_L', 'headlamp_reflector_R', 'headlamp_housing_L', 'headlamp_housing_R',
    'roof_hv_insulator', 'roof_busbar', 'cab_door_handles', 'rear_side_handles', 'side_door_handles', 'roof_sign_blank'))
CATW = {'BODY': 1.0, 'POWER_CAR': 1.0, 'PASSENGER_COACH': 1.0, 'GLASS': 0.7, 'LIGHTS': 1.5, 'WHEELS': 0.8, 'BOGIES': 0.5, 'UNDERFRAME': 0.25, 'ROOF_EQUIPMENT': 0.8}

def tri_area(V, T): return 0.5 * np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum()

def baked(p):
    V, T = p['V'], np.asarray(p['T']).reshape(-1, 3)
    if not p['inst']: return V, T
    Vs, Ts, o = [], [], 0
    for M in p['inst']:
        M = np.asarray(M); Vs.append(V @ M[:3, :3].T + M[:3, 3]); Ts.append(T + o); o += len(V)
    return np.vstack(Vs), np.vstack(Ts)

def qem_batch(jobs):
    """jobs: [(key, V, T, target)] → {key: (V, T)}"""
    inp = [dict(id=k, V=np.round(V, 6).reshape(-1).tolist(), T=np.asarray(T).reshape(-1).tolist(), target=int(t)) for k, V, T, t in jobs]
    json.dump(inp, open('/tmp/qin.json', 'w'))
    subprocess.run(['node', '--max-old-space-size=6000', os.path.join(HERE, 'qem.mjs'), '/tmp/qin.json', '/tmp/qout.json'], check=True)
    return {o['id']: (np.asarray(o['V'], float).reshape(-1, 3), np.asarray(o['T'], int).reshape(-1, 3)) for o in json.load(open('/tmp/qout.json'))}

def plan(parts, budget, matmap):
    """부품별 면적·분류 가중으로 목표 면수를 나눠요."""
    items = []
    for p in parts:
        V, T = baked(p)
        if len(T) == 0: continue
        w = (tri_area(V, T) ** 0.75) * CATW.get(p['col'], 1.0)
        items.append([p, V, T, w])
    W = sum(i[3] for i in items)
    jobs = []
    for p, V, T, w in items:
        t = int(np.clip(round(budget * w / W), 24, len(T)))
        jobs.append((p['id'], V, T, t))
    return jobs

def to_game(V, s):
    """파이프라인 좌표(앞 -X, 오른쪽 +Y, 위 +Z) → 게임 좌표(앞 +X, 오른쪽 +Z, 위 +Y). s = (길이, 폭, 높이) 배율"""
    sx, sy, sz = s
    return np.stack([-V[:, 0] * sx, V[:, 2] * sz, V[:, 1] * sy], 1)

def hard_normals(V, T, angle=42.0):
    """각진 모서리에서 정점을 나눠 법선 계산(게임은 법선을 그대로 써요)."""
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fa = np.linalg.norm(fn, axis=1, keepdims=True); fu = fn / np.maximum(fa, 1e-12)
    cosl = np.cos(np.radians(angle)); inc = [[] for _ in range(len(V))]
    for f, tri in enumerate(T):
        for k in range(3): inc[tri[k]].append((f, k))
    NV, NN, T2 = [], [], T.copy()
    for v, lst in enumerate(inc):
        cl = []
        for f, k in lst:
            n = fu[f]; hit = None
            for c in cl:
                if np.dot(c[0], n) >= cosl: hit = c; break
            if hit is None: hit = [n.copy(), len(NV), np.zeros(3)]; cl.append(hit); NV.append(V[v]); NN.append(None)
            hit[2] += fn[f]; T2[f, k] = hit[1]
        for c in cl: NN[c[1]] = c[2] / max(np.linalg.norm(c[2]), 1e-12)
    return np.asarray(NV), np.asarray(NN), T2

def transfer_normals(V0, T0, V, T, angle=40.0):
    """고해상도 원본의 (각진 모서리 분리) 정점 법선을 단순화된 면의 꼭짓점마다 옮겨요 → 적은 면수로도 매끈한 곡면 음영."""
    from scipy.spatial import cKDTree
    SV, SN, _ = hard_normals(V0, T0, angle)
    tree = cKDTree(SV)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); fu = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    P = V[T].reshape(-1, 3); k = min(10, len(SV)); d, ii = tree.query(P, k=k)
    if k == 1: d, ii = d[:, None], ii[:, None]
    F = np.repeat(fu, 3, axis=0)
    dots = np.einsum('nkj,nj->nk', SN[ii], F)
    scale = np.maximum(d[:, :1], 1e-4) * 3 + 1e-3
    score = dots - 0.6 * d / scale
    best = ii[np.arange(len(P)), score.argmax(1)]
    N = SN[best]; bad = np.einsum('ij,ij->i', N, F) < 0.2; N[bad] = F[bad]
    return N.reshape(-1, 3, 3)

# ───────── GLB 작성(KHR_mesh_quantization: 위치 int16, 법선 int8) ─────────
class GLB:
    def __init__(self): self.bin = bytearray(); self.J = dict(asset=dict(version='2.0', generator='cityquest make_assets.py'), scenes=[dict(nodes=[])], scene=0,
                                                        nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], buffers=[], extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization']); self.mat = {}
    def view(self, data, target):
        while len(self.bin) % 4: self.bin += b'\0'
        o = len(self.bin); self.bin += data; self.J['bufferViews'].append(dict(buffer=0, byteOffset=o, byteLength=len(data), target=target)); return len(self.J['bufferViews']) - 1
    def acc(self, **kw): self.J['accessors'].append(kw); return len(self.J['accessors']) - 1
    def material(self, name):
        if name not in self.mat:
            self.J['materials'].append(dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[0.8, 0.8, 0.8, 1], metallicFactor=0, roughnessFactor=0.6)))
            self.mat[name] = len(self.J['materials']) - 1
        return self.mat[name]
    def model(self, name, groups):
        """groups: {game_material: (V, T)} — 게임 좌표. 루트 노드(이름) → 재질별 자식 노드(양자화 변환 포함)."""
        kids = []
        for mn, g in groups.items():
            V, T = g[0], g[1]
            if len(T) == 0: continue
            if len(g) > 2 and g[2] is not None:     # 꼭짓점별 법선 → (정점, 법선) 쌍으로 정점 나누기
                NC = g[2].reshape(-1, 3); vid = T.reshape(-1); qn8 = np.round(NC * 127).astype(np.int32)
                key = vid.astype(np.int64) * 16777216 + ((qn8[:, 0] + 128) * 65536 + (qn8[:, 1] + 128) * 256 + (qn8[:, 2] + 128))
                uk, first, inv = np.unique(key, return_index=True, return_inverse=True)
                V2 = V[vid[first]]; N2 = NC[first]; N2 = N2 / np.maximum(np.linalg.norm(N2, axis=1, keepdims=True), 1e-9); T2 = inv.reshape(-1, 3)
            else: V2, N2, T2 = hard_normals(V, T)
            lo, hi = V2.min(0), V2.max(0); c = (lo + hi) / 2; e = np.maximum((hi - lo) / 2, 1e-6)
            q = np.round((V2 - c) / e * 32767).astype(np.int16); qn = np.round(N2 * 127).astype(np.int8)
            pv = np.zeros((len(q), 4), np.int16); pv[:, :3] = q
            nv = np.zeros((len(qn), 4), np.int8); nv[:, :3] = qn
            a_p = self.acc(bufferView=self.view(pv.tobytes(), 34962), byteOffset=0, componentType=5122, normalized=True, count=len(q), type='VEC3', min=[-1, -1, -1], max=[1, 1, 1])
            self.J['bufferViews'][-1]['byteStride'] = 8
            a_n = self.acc(bufferView=self.view(nv.tobytes(), 34962), byteOffset=0, componentType=5120, normalized=True, count=len(qn), type='VEC3')
            self.J['bufferViews'][-1]['byteStride'] = 4
            big = len(q) > 65535; idx = T2.astype(np.uint32 if big else np.uint16).reshape(-1)
            a_i = self.acc(bufferView=self.view(idx.tobytes(), 34963), byteOffset=0, componentType=5125 if big else 5123, count=len(idx), type='SCALAR')
            self.J['meshes'].append(dict(name=f'{name}:{mn}', primitives=[dict(attributes=dict(POSITION=a_p, NORMAL=a_n), indices=a_i, material=self.material(mn))]))
            self.J['nodes'].append(dict(name=f'{name}:{mn}', mesh=len(self.J['meshes']) - 1, translation=[float(x) for x in c], scale=[float(x) for x in e]))
            kids.append(len(self.J['nodes']) - 1)
        self.J['nodes'].append(dict(name=name, children=kids)); self.J['scenes'][0]['nodes'].append(len(self.J['nodes']) - 1)
    def bytes(self):
        while len(self.bin) % 4: self.bin += b'\0'
        self.J['buffers'] = [dict(byteLength=len(self.bin))]
        js = json.dumps(self.J, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
        body = struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(self.bin), 0x004E4942) + bytes(self.bin)
        return struct.pack('<III', 0x46546C67, 2, 12 + len(body)) + body

def build_hero(pkl, drop, matmap, budget_hi, budget_lo, scale, z0=0.0):
    parts = [p for p in pickle.load(open(os.path.join(HERE, pkl), 'rb')) if not drop(p) and p['mat'] in matmap]
    hi = qem_batch(plan(parts, budget_hi, matmap)); lo = qem_batch(plan(parts, budget_lo, matmap))
    res = {}
    for lvl, R in (('hi', hi), ('lo', lo)):
        g = {}
        for p in parts:
            if p['id'] not in R: continue
            V, T = R[p['id']]; V = V.copy()
            if len(T) == 0: continue
            V0, T0 = baked(p)
            N = transfer_normals(V0, T0, V, T)                 # 원본 좌표계에서 법선 옮기기
            V[:, 2] -= z0
            mn = matmap[p['mat']]; Vg = to_game(V, scale)
            sx, sy, sz = scale; Ng = np.stack([-N[..., 0] / sx, N[..., 2] / sz, N[..., 1] / sy], -1)   # 비균등 배율의 법선 = 역전치
            Ng /= np.maximum(np.linalg.norm(Ng, axis=-1, keepdims=True), 1e-12)
            if mn in g: o = len(g[mn][0]); g[mn] = (np.vstack([g[mn][0], Vg]), np.vstack([g[mn][1], T + o]), np.vstack([g[mn][2], Ng]))
            else: g[mn] = (Vg, T, Ng)
        res[lvl] = g
    return res

def stat(name, g): return f"{name}: {sum(len(v[1]) for v in g.values())} tris, {len(g)} mats"

if __name__ == '__main__':
    glb = GLB(); report = []
    # Porsche 911 (992): 게임 차 크기 0.145 배(기존 v_911c 와 같은 크기), 앞 +X
    S911 = 0.145
    m = build_hero('p911_0.4.pkl', lambda p: p['id'] in DROP_911, CAR_MAT, 10000, 1500, (S911, S911, S911))
    glb.model('v_911c', m['hi']); glb.model('v_911c@lo', m['lo']); report += [stat('v_911c', m['hi']), stat('v_911c@lo', m['lo'])]
    # KTX-I: 길이 0.092, 단면 0.152(게임 선로 간격 0.44 에 맞춘 장난감 비율)
    SK = (0.092, 0.152, 0.152)
    m = build_hero('pc_0.4.pkl', DROP_TRAIN, TRAIN_MAT, 7000, 1300, SK)
    glb.model('v_ktx_pc', m['hi']); glb.model('v_ktx_pc@lo', m['lo']); report += [stat('v_ktx_pc', m['hi']), stat('v_ktx_pc@lo', m['lo'])]
    m = build_hero('coach_0.4.pkl', DROP_TRAIN, TRAIN_MAT, 4600, 900, SK)
    glb.model('v_ktx_coach', m['hi']); glb.model('v_ktx_coach@lo', m['lo']); report += [stat('v_ktx_coach', m['hi']), stat('v_ktx_coach@lo', m['lo'])]
    # 기존 차량: 멀리서 쓰는 가벼운 모델(@lo) — 재질 그대로, 모델당 약 1,300면
    G = json.load(open(os.path.join(HERE, 'game_veh.json')))
    jobs = []
    for name, plist in G.items():
        if name == 'v_911c': continue
        tot = sum(len(p['T']) // 3 for p in plist)
        if name.startswith('tree'): budget = int(tot * 0.55)        # 나무: 태블릿에서는 늘 가벼운 나무(@lo)
        elif tot < 2500: continue
        else: budget = 1400 if tot > 12000 else 1100
        W = []
        for i, p in enumerate(plist):
            V = np.asarray(p['V']).reshape(-1, 3); T = np.asarray(p['T']).reshape(-1, 3); W.append((i, V, T, tri_area(V, T) ** 0.75 + 1e-9))
        Ws = sum(w for *_, w in W)
        for i, V, T, w in W: jobs.append((f'{name}|{i}', V, T, int(np.clip(round(budget * w / Ws), 4, len(T)))))
    R = qem_batch(jobs)
    for name, plist in G.items():
        g = {}
        for i, p in enumerate(plist):
            if f'{name}|{i}' not in R: continue
            V, T = R[f'{name}|{i}']
            if len(T): V0 = np.asarray(p['V']).reshape(-1, 3); T0 = np.asarray(p['T']).reshape(-1, 3); g[p['mat']] = (V, T, transfer_normals(V0, T0, V, T, 42.0))
        if g: glb.model(name + '@lo', g); report.append(stat(name + '@lo', g))
    b = glb.bytes()
    open(OUT, 'w').write('export default "' + base64.b64encode(b).decode() + '";\n')
    print('\n'.join(report)); print('GLB', len(b), 'bytes →', OUT, os.path.getsize(OUT))
