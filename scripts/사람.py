"""우리 몸(npy, cm, y 위)을 MPFB 사람에 얹고 자세·피부·머리·옷을 입혀 Cycles로 한 장 찍는다.
~/tools/blender/blender -b --python 사람.py -- <몸.npy> <보기: 정면|옆|34> <out.png> [샘플=48] [옷=female_casualsuit01,shoes01] [팔내림=38]
MakeHuman 기본 몸과 꼭짓점 번호가 같아서 basis 좌표를 통째로 바꾸면 리그·옷 맞춤이 그 몸을 따른다."""
import bpy, sys, math, numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

a = sys.argv[sys.argv.index("--") + 1:]
몸, 보기, 출력 = a[0], a[1], a[2]
샘플 = int(a[3]) if len(a) > 3 else 48
옷들 = [x for x in (a[4] if len(a) > 4 else "female_casualsuit01,shoes01").split(",") if x]
팔내림 = float(a[5]) if len(a) > 5 else 38
천 = len(a) > 6 and a[6] == "1"          # 1이면 옷에 천 시뮬레이션(중력·몸과 충돌)
블렌드 = a[7] if len(a) > 7 else ""      # 주면 .blend로 저장(윈도 Blender로 열어 돌려 보기)
프레임 = 50
D = Path.home() / ".config/blender/4.5/extensions/.user/blender_org/mpfb/data"
HDRI = Path.home() / "tools/hdri/studio_small_09_2k.hdr"

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
b = HumanService.create_human()
b.shape_key_clear()
V = np.load(몸)                                  # cm, y 위, 발바닥 0
co = np.c_[V[:, 0], -V[:, 2], V[:, 1]] / 100.0     # Blender: x, -z, y (m)
b.data.vertices.foreach_set("co", co.astype(np.float32).ravel()); b.data.update()

rig = HumanService.add_builtin_rig(b, "default")
HumanService.set_character_skin(str(D / "skins/young_asian_female/young_asian_female.mhmat"), b, skin_type="ENHANCED_SSS")
for 종류, f in [("Eyes", "eyes/high-poly/high-poly.mhclo"), ("Eyebrows", "eyebrows/eyebrow001/eyebrow001.mhclo"),
               ("Eyelashes", "eyelashes/eyelashes01/eyelashes01.mhclo"), ("Hair", "hair/long01/long01.mhclo")]:
    HumanService.add_mhclo_asset(str(D / f), b, asset_type=종류, subdiv_levels=1)
for c in 옷들:
    HumanService.add_mhclo_asset(str(D / f"clothes/{c}/{c}.mhclo"), b, asset_type="Clothes", subdiv_levels=0 if 천 else 1)

# 자세: 위팔을 몸 쪽으로 내린다(앞뒤 축으로 돌림)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="POSE")
for 쪽, s in (("L", 1), ("R", -1)):
    pb = rig.pose.bones.get(f"upperarm01.{쪽}") or rig.pose.bones.get(f"upperarm.{쪽}")
    h = pb.head.copy()
    돌림 = Matrix.Rotation(math.radians(12), 4, "X") @ Matrix.Rotation(math.radians(s * 팔내림), 4, "Y")   # A자 팔은 앞으로 나와 있어 뒤로 12도
    pb.matrix = Matrix.Translation(h) @ 돌림 @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode="OBJECT")

# 천: 몸 복사본(옷 밑 가림 없음)을 충돌체로, 어깨·목과 허리 아래(하의)는 고정, 그 사이(상의 몸판)는 중력으로 처지게
sc = bpy.context.scene
if 천:
    충돌 = b.copy(); sc.collection.objects.link(충돌); 충돌.hide_render = True
    for m in [m for m in 충돌.modifiers if m.type == "MASK"]: 충돌.modifiers.remove(m)
    충돌.modifiers.new("충돌", "COLLISION"); 충돌.collision.thickness_outer = 0.004; 충돌.collision.cloth_friction = 8
    옷객체 = [o for o in bpy.data.objects if o.type == "MESH" and o is not 충돌 and any(c.lower() in o.name.lower() for c in 옷들 if "shoe" not in c)]
    for o in 옷객체:
        # 조각(섬)별로: 가장 높은 곳이 1.2m 넘는 조각은 상의(어깨·목만 고정), 나머지(하의·양말)는 통째로 고정
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); 섬 = {}; 본 = set()
        for v in bm.verts:
            if v.index in 본: continue
            스택, 모음 = [v], []
            while 스택:
                u = 스택.pop()
                if u.index in 본: continue
                본.add(u.index); 모음.append(u.index); 스택 += [e.other_vert(u) for e in u.link_edges]
            높이 = max(o.data.vertices[i].co.z for i in 모음)
            for i in 모음: 섬[i] = 높이
        bm.free()
        idx = [v.index for v in o.data.vertices if 섬[v.index] < 1.2 or v.co.z > 1.36]
        o.vertex_groups.new(name="고정").add(idx, 1.0, "REPLACE")
        o.modifiers.new("잘게", "SUBSURF").levels = 1   # 천 앞에서 잘게 나눠 매끈하게 처지게
        cm = o.modifiers.new("천", "CLOTH"); st = cm.settings; st.shrink_min = -0.06   # 천을 6% 넉넉하게
        st.quality = 6; st.mass = 0.15; st.tension_stiffness = 12; st.compression_stiffness = 12; st.shear_stiffness = 5; st.bending_stiffness = 0.3
        st.vertex_group_mass = "고정"; st.pin_stiffness = 1.0
        cs = cm.collision_settings; cs.distance_min = 0.004; cs.collision_quality = 3; cs.use_self_collision = False
        cm.point_cache.frame_start = 1; cm.point_cache.frame_end = 프레임
    sc.frame_start, sc.frame_end = 1, 프레임
    for f in range(1, 프레임 + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in 옷객체:   # 처진 결과를 메시로 굳히고 곱게
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    bpy.data.objects.remove(충돌)

# 장면
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 샘플
sc.cycles.use_denoising = True; sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = 620, 1100
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(str(HDRI))
nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = 1.0
key = bpy.data.lights.new("key", "AREA"); key.energy = 400; key.size = 2.0
k = bpy.data.objects.new("key", key); sc.collection.objects.link(k); k.location = (-2.2, -3.0, 2.6)
k.rotation_euler = (Vector((0, 0, 0.9)) - k.location).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.cameras.new("c"); cam.lens = 70; c = bpy.data.objects.new("c", cam); sc.collection.objects.link(c); sc.camera = c
각 = {"정면": 0, "옆": 90, "34": 35}[보기]; r = 3.75; t = math.radians(각)
c.location = (r * math.sin(t), -r * math.cos(t), 0.86)
c.rotation_euler = (Vector((0, 0, 0.84)) - c.location).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = 출력; bpy.ops.render.render(write_still=True)
if 블렌드:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=블렌드, compress=True)
print("ok", 출력, "bones", [x.name for x in rig.pose.bones if "arm" in x.name][:6])
