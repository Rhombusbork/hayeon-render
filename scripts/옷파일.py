"""체형 비교 20개를 피부·머리·옷(기본 티셔츠·반바지) 입힌 MPFB 사람으로 한 .blend에. 체중마다 컬렉션.
~/tools/blender/blender -b --python 체형비교_옷파일.py -- <out_체형 폴더> <저장할 .blend> [옷=female_casualsuit02,shoes01]"""
import bpy, sys, json, math, numpy as np
from pathlib import Path
from mathutils import Matrix
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
a = sys.argv[sys.argv.index("--") + 1:]; D = Path(a[0]); 저장 = a[1]
옷들 = (a[2] if len(a) > 2 else "female_casualsuit02,shoes01").split(",")
열 = (a[3] if len(a) > 3 else "지금,모래시계,하체형,가슴형").split(",")
무게들 = [int(x) for x in (a[4] if len(a) > 4 else "63,69,74,80,88").split(",")]
M = Path.home() / ".config/blender/4.5/extensions/.user/blender_org/mpfb/data"
치수 = json.load(open(D / "치수.json", encoding="utf-8"))
컵 = lambda d: 'AA A B C D E F G H I J K L'.split()[max(0, min(12, round((d - 7.5) / 2.5)))]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
글꼴 = bpy.data.fonts.load(__import__("os").environ.get("FONT_R", "/usr/share/fonts/truetype/nanum/NanumSquareR.ttf"))
sc = bpy.context.scene
for w in 무게들:
    col = bpy.data.collections.new(f"{w}kg"); sc.collection.children.link(col)
    for i, 이름 in enumerate(열):
        전 = set(bpy.data.objects)
        b = HumanService.create_human(); b.shape_key_clear()
        V = np.load(D / f"{w}_{이름}.npy"); co = np.c_[V[:, 0], -V[:, 2], V[:, 1]] / 100.0
        b.data.vertices.foreach_set("co", co.astype(np.float32).ravel()); b.data.update()
        rig = HumanService.add_builtin_rig(b, "default")
        HumanService.set_character_skin(str(M / "skins/young_asian_female/young_asian_female.mhmat"), b, skin_type="ENHANCED_SSS")
        for 종류, f in [("Eyes", "eyes/high-poly/high-poly.mhclo"), ("Eyebrows", "eyebrows/eyebrow001/eyebrow001.mhclo"),
                       ("Eyelashes", "eyelashes/eyelashes01/eyelashes01.mhclo"), ("Hair", "hair/long01/long01.mhclo")]:
            HumanService.add_mhclo_asset(str(M / f), b, asset_type=종류, subdiv_levels=1)
        for c in 옷들: HumanService.add_mhclo_asset(str(M / f"clothes/{c}/{c}.mhclo"), b, asset_type="Clothes", subdiv_levels=1)
        bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="POSE")
        for 쪽, s in (("L", 1), ("R", -1)):
            pb = rig.pose.bones[f"upperarm01.{쪽}"]; h = pb.head.copy()
            돌림 = Matrix.Rotation(math.radians(12), 4, "X") @ Matrix.Rotation(math.radians(s * 28), 4, "Y")
            pb.matrix = Matrix.Translation(h) @ 돌림 @ Matrix.Translation(-h) @ pb.matrix; bpy.context.view_layer.update()
        bpy.ops.object.mode_set(mode="OBJECT")
        rig.location.x = i * 0.85
        for o in set(bpy.data.objects) - 전:
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o); o.name = f"{w}kg {이름} {o.name}"
        m = 치수[f"{w}_{이름}"]
        cu = bpy.data.curves.new(f"글 {w} {이름}", "FONT"); cu.font = 글꼴; cu.size = 0.055; cu.align_x = "CENTER"
        cu.body = f"{이름}\n가슴 {m['가슴']:.0f} / 밑 {m['밑가슴']:.0f} ({round(m['밑가슴']/5)*5}{컵(m['가슴']-m['밑가슴'])})\n허리 {m['허리']:.0f} · 엉덩이 {m['엉덩이']:.0f}\n비율 {m['허리']/m['엉덩이']:.2f} · 허벅지 {m['허벅지']:.0f}"
        t = bpy.data.objects.new(f"{w}kg {이름} 치수", cu); t.location = (i * 0.85, 0, 1.95); t.rotation_euler = (1.5708, 0, 0); col.objects.link(t)
        print(w, 이름, flush=True)
    bpy.context.view_layer.layer_collection.children[col.name].hide_viewport = (w != 74)
sun = bpy.data.objects.new("해", bpy.data.lights.new("해", "SUN")); sun.data.energy = 3; sun.rotation_euler = (0.9, 0.2, -0.5); sc.collection.objects.link(sun)
sc.render.engine = "CYCLES"
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=저장, compress=True); print("저장", 저장)
