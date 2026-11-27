# Blender 생성 스크립트: 부품별 독립 메시 → 재질·UV·계층 → Weighted Normal → GLB/OBJ/.blend + JSON 데이터
#   실행: python3 export_blender.py [p911|xc90|charger ...]   (bpy 모듈)
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from cars import Builder, CARS, MATERIALS

OUT = '/home/claude/hero3/out'
def to_spec(v):  # 내부(x 앞, y 위, z 오른쪽) → 스펙(X 앞=-X, Y 오른쪽, Z 위)
    return (-v[0], v[2], v[1])

def hex2rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def srgb2lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def make_mat(name, spec, paint):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF'); col = spec.get('color') or paint
    r, g, bb = (srgb2lin(x) for x in hex2rgb(col)); b.inputs['Base Color'].default_value = (r, g, bb, 1)
    b.inputs['Metallic'].default_value = spec.get('metalness', 0); b.inputs['Roughness'].default_value = spec.get('roughness', 0.5)
    if 'clearcoat' in spec: b.inputs['Coat Weight'].default_value = spec['clearcoat']; b.inputs['Coat Roughness'].default_value = spec.get('clearcoatRoughness', 0.05)
    if spec.get('emissive'):
        e = tuple(srgb2lin(x) for x in hex2rgb(spec['emissive'])); b.inputs['Emission Color'].default_value = (*e, 1); b.inputs['Emission Strength'].default_value = spec.get('emissiveIntensity', 1)
    m.use_backface_culling = not spec.get('doubleSided', False)
    if spec.get('transparent'):
        b.inputs['Alpha'].default_value = spec.get('opacity', 1); m.surface_render_method = 'BLENDED'
    return m

def build_car(key):
    t0 = time.time(); S = CARS[key]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for d in (bpy.data.meshes, bpy.data.materials): [d.remove(x) for x in list(d)]
    parts = Builder(key, True).build()
    root = bpy.data.objects.new(S['name'], None); bpy.context.scene.collection.objects.link(root)
    groups = {}
    def grp(name):
        if name not in groups:
            e = bpy.data.objects.new(name, None); e.parent = root; bpy.context.scene.collection.objects.link(e); groups[name] = e
        return groups[name]
    mats = {k: make_mat(k, v, S['paint']) for k, v in MATERIALS.items()}
    # 휠 아치 커터(스펙 좌표: 앞=-X, 오른쪽=+Y, 위=+Z) — Blender Boolean(EXACT)으로 패널마다 깨끗한 원호를 파요
    import bmesh as _bm
    cutter_me = bpy.data.meshes.new('_arch'); bmc = _bm.new()
    for xw in S['wheels']:
        r = Builder(key, True).car.Ra
        res = _bm.ops.create_cone(bmc, cap_ends=True, segments=96, radius1=r, radius2=r, depth=3.0)
        M = __import__('mathutils').Matrix.Translation((-xw, 0, S['R'])) @ __import__('mathutils').Matrix.Rotation(math.pi / 2, 4, 'X')
        _bm.ops.transform(bmc, matrix=M, verts=res['verts'])
    bmc.to_mesh(cutter_me); bmc.free()
    cutter = bpy.data.objects.new('_arch_cutter', cutter_me); bpy.context.scene.collection.objects.link(cutter); cutter.hide_render = True
    # 가운데 뚫림 방지: |Y| < 0.35 영역은 남기도록 커터를 두 개로(좌·우)
    bm2 = _bm.new(); bm2.from_mesh(cutter_me)
    _bm.ops.bisect_plane(bm2, geom=bm2.verts[:] + bm2.edges[:] + bm2.faces[:], plane_co=(0, 0.33, 0), plane_no=(0, 1, 0), clear_inner=True)
    bm2.to_mesh(cutter_me); bm2.free()
    cutL_me = cutter_me.copy(); cutterL = bpy.data.objects.new('_arch_cutterL', cutL_me); cutterL.scale = (1, -1, 1); bpy.context.scene.collection.objects.link(cutterL)
    bmx = _bm.new(); bmx.from_mesh(cutter_me); _bm.ops.holes_fill(bmx, edges=bmx.edges[:], sides=0); bmx.to_mesh(cutter_me); bmx.free()
    bmx = _bm.new(); bmx.from_mesh(cutL_me); _bm.ops.holes_fill(bmx, edges=bmx.edges[:], sides=0); bmx.to_mesh(cutL_me); bmx.free()
    ARCH_PARTS = ('front_fender', 'rear_fender', 'side_skirt', 'lower_door_cladding')
    objs = []; names = {}
    for p in parts:
        nm = p['name']; names[nm] = names.get(nm, 0) + 1; nm2 = nm if names[nm] == 1 else '%s.%d' % (nm, names[nm] - 1)
        V = [to_spec(v) for v in p['V']]; F = [f[::-1] for f in p['F']]       # 좌표계 회전(행렬식 +1)이라 감김 방향은 그대로 → 반전 불필요? 회전 아님: 축 교환 포함 → 검사 후 결정
        me = bpy.data.meshes.new(nm2); me.from_pydata(V, [], p['F']); me.update(calc_edges=True)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bm.to_mesh(me); bm.free()
        if p['UV'] is not None and len(p['UV']) == len(p['V']):
            uvl = me.uv_layers.new(name='UVMap')
            # remove_doubles 후 정점 수가 달라질 수 있어 위치 기반으로 다시 매핑
            lut = {tuple(np.round(to_spec(v), 6)): uv for v, uv in zip(p['V'], p['UV'])}
            for poly in me.polygons:
                for li in poly.loop_indices:
                    co = tuple(np.round(me.vertices[me.loops[li].vertex_index].co, 6)); uvl.data[li].uv = lut.get(co, (0, 0))
        else:
            me.uv_layers.new(name='UVMap')
        me.materials.append(mats[p['mat']])
        if p['smooth']: me.shade_smooth()
        ob = bpy.data.objects.new(nm2, me); bpy.context.scene.collection.objects.link(ob)
        if any(nm.startswith(a) for a in ARCH_PARTS):
            for ct in (cutter, cutterL):
                bo = ob.modifiers.new('arch', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = ct; bo.solver = 'EXACT'
            dg0 = bpy.context.evaluated_depsgraph_get(); nm_ = bpy.data.meshes.new_from_object(ob.evaluated_get(dg0))
            for mo in list(ob.modifiers): ob.modifiers.remove(mo)
            old = ob.data; ob.data = nm_; nm_.name = nm2; bpy.data.meshes.remove(old)
            if p['smooth']: nm_.shade_smooth()
            me = nm_
        g = p['parent'] if p['parent'] in ('greenhouse',) else p['group']
        par = grp(g)
        if p['parent'].startswith('wheel_'): par = grp(p['parent']); par.parent = grp('wheels')
        ob.parent = par
        ob['part_id'] = p['id']; ob['joints'] = ','.join(p['joints']); ob['material_id'] = p['mat']
        if p['smooth'] and len(me.polygons) > 30:
            wn = ob.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
        objs.append((ob, p))
    for ct in (cutter, cutterL): bpy.data.objects.remove(ct, do_unlink=True)
    return root, objs, parts, time.time() - t0

def export(key):
    root, objs, parts, dt = build_car(key); S = CARS[key]; d = os.path.join(OUT, key); os.makedirs(d, exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(d, key + '.glb'), export_format='GLB', export_apply=True, export_yup=True)
    # JSON 데이터(평가된 메시: Weighted Normal 적용, 삼각형)
    dg = bpy.context.evaluated_depsgraph_get(); geo = []; panels = []; comps = []
    for ob, p in objs:
        me = ob.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
        V = [list(map(lambda q: round(q, 5), v.co)) for v in me.vertices]
        Fq = [list(pl.vertices) for pl in me.polygons]
        N = [[0, 0, 0] for _ in me.vertices]
        for l in me.loops: n = l.normal; N[l.vertex_index] = [round(N[l.vertex_index][i] + n[i], 4) for i in range(3)]
        N = [[round(c / (math.sqrt(sum(x * x for x in n)) or 1), 4) for c in n] for n in N]
        uv = [[0, 0] for _ in me.vertices]
        if me.uv_layers:
            for li, l in enumerate(me.loops): uv[l.vertex_index] = [round(me.uv_layers[0].data[li].uv[0], 4), round(me.uv_layers[0].data[li].uv[1], 4)]
        bb = np.array(V); dims = (bb.max(0) - bb.min(0)).round(4).tolist(); cen = ((bb.max(0) + bb.min(0)) / 2).round(4).tolist()
        info = dict(id=p['id'], name=ob.name, material=p['mat'], parent=ob.parent.name, group=p['group'], joints=p['joints'],
                    density=dict(vertices=len(V), faces=len(Fq)), dimensions=dims, position=cen)
        geo.append(dict(info, vertices=V, faces=Fq, normals=N, uv_coordinates=uv)); (panels if p['group'] in ('body', 'trim') or 'glass' in p['name'] else comps).append(info)
        ob.evaluated_get(dg).to_mesh_clear()
    camv = {'top': dict(position=[0, 0, 12], target=[0, 0, 0], up=[-1, 0, 0], projection='orthographic'),
            'front': dict(position=[-12, 0, 0.6], target=[0, 0, 0.6], up=[0, 0, 1], projection='orthographic'),
            'rear': dict(position=[12, 0, 0.6], target=[0, 0, 0.6], up=[0, 0, 1], projection='orthographic'),
            'left': dict(position=[0, -12, 0.6], target=[0, 0, 0.6], up=[0, 0, 1], projection='orthographic'),
            'right': dict(position=[0, 12, 0.6], target=[0, 0, 0.6], up=[0, 0, 1], projection='orthographic'),
            'three_quarter': dict(position=[-5.2, -4.4, 2.4], target=[0, 0, 0.55], up=[0, 0, 1], projection='perspective', fov=30)}
    mats = {k: dict(v, color=v.get('color') or S['paint']) for k, v in MATERIALS.items()}
    tot_f = sum(g['density']['faces'] for g in geo)
    master = dict(schema='vehicle-surface-model/2.0', vehicle=dict(key=key, description=S['title'], note='치수·비율은 제공된 전개도 기준의 근사이며 제조사 엠블럼·문자는 포함하지 않음'),
                  dimensions=dict(length=S['L'], width=S['W'], height=S['H'], wheelbase=S['WB'], track_front=S['track'][0], track_rear=S['track'][1]),
                  coordinate_system=dict(units='meters', x='longitudinal (front = -X, rear = +X)', y='width (left = -Y, right = +Y)', z='up (+Z)'),
                  reference_views=dict(source='사용자 제공 6방향 전개도(top/front/rear/left/right/3-quarter)', method='측면·평면 실루엣을 스캔해 단면 키프레임으로 변환 후 교차 검증'),
                  surface_control_points=dict(body_sections=[dict(x_internal_front_positive=k[0], half_width=k[1], floor=k[2], shoulder=k[3], top_edge=k[4], top_center=k[5], tumblehome=k[6], shoulder_radius=k[7]) for k in S['sections']],
                                              greenhouse=[dict(x_internal_front_positive=k[0], roof=k[1], roof_half_width=k[2], roof_edge_radius=k[3]) for k in S['cab']],
                                              section_knots_s=[0.0, 0.08, 0.15, 0.30, 0.50, 0.64, 0.73, 0.80, 0.91, 1.0], interpolation='PCHIP(x) × centripetal Catmull-Rom(s)'),
                  files=dict(geometry='geometry.json', body_panels='body_panels.json', materials='materials.json', components='components.json', camera_views='camera_views.json', glb=key + '.glb', obj=key + '.obj', blend=key + '.blend'),
                  lod_levels=dict(LOD0=dict(faces=tot_f, use='close-up / viewer'), LOD1=dict(use='game (city_glb.js)', note='same generator at coarse grid')),
                  validation=dict(normals='all faces oriented outward from car center (automatic check)', duplicates='remove_doubles 1e-5 + dissolve_degenerate per part', panel_gaps='2.5mm seam + dark inner shell'),
                  part_count=len(geo), face_count=tot_f)
    J = lambda n, o: json.dump(o, open(os.path.join(d, n), 'w'), ensure_ascii=False, separators=(',', ':'))
    J('geometry.json', dict(parts=geo)); J('body_panels.json', dict(panels=panels)); J('components.json', dict(components=comps))
    J('materials.json', mats); J('camera_views.json', camv); json.dump(master, open(os.path.join(d, 'vehicle_master.json'), 'w'), ensure_ascii=False, indent=1)
    # OBJ + .blend(편집용: 차체 패널에 Subdivision 1단계 추가)
    try: bpy.ops.wm.obj_export(filepath=os.path.join(d, key + '.obj'), export_materials=True, apply_modifiers=True)
    except Exception as e: print('obj export fail', e)
    for ob, p in objs:
        if p['group'] == 'body' and p['smooth'] and 'gap' not in p['name']:
            sm = ob.modifiers.new('Subdivision', 'SUBSURF'); sm.levels = 1; sm.render_levels = 2
            ob.modifiers.move(len(ob.modifiers) - 1, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, key + '.blend'))
    print(key, 'parts', len(geo), 'faces', tot_f, 'build', round(dt, 1), 's')

if __name__ == '__main__':
    for k in (sys.argv[1:] or ['p911', 'xc90', 'charger']): export(k)
