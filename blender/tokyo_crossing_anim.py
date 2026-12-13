"""
平交道动画 · Crossing Animation
================================
在 tokyo_crossing.py 的场景上加动画：
  - 电车从右往左开过平交道（前几秒先只有警报灯在闪）
  - 两个红灯交替闪（约 0.5 秒换一次，和真的踏切一样）
  - 天上的云慢慢飘（tokyo_alley.build_sky 里的 CloudDrift 节点）
  - 雨天：雨丝真的往下落（一整块雨丝网格沿着倾斜方向往下移），地上的水花每帧换一组
  - 镜头慢慢往前推

CPU 很慢，先做低分辨率短片：
  python dev/render_shot.py tokyo_crossing_anim out_dir --dusk --res 480x270 --samples 12 --frames 72
  （out_dir 里会有 f_0001.png ...，最后用 ffmpeg 合成 out_dir/anim.mp4）
  --still 30：只渲染第 30 帧（调试用）
"""
import os
import sys
import math
import random
import subprocess
import bpy
from mathutils import Vector, Matrix


def _import_crossing():
    import importlib
    try:
        d = os.path.dirname(os.path.abspath(__file__))
        if d not in sys.path:
            sys.path.insert(0, d)
    except NameError:
        pass
    import tokyo_crossing
    return importlib.reload(tokyo_crossing)


tc = _import_crossing()
ta, tp, MB = tc.ta, tc.tp, tc.MB

FPS = 24
TRAIN_SPEED = 0.6          # 米/帧（约 52 km/h）
TRAIN_FRONT0 = 27.0        # 第 1 帧电车车头的位置（x，画面右边房子后面，看不到）
BLINK = 12                 # 警报灯每 12 帧换一次
CLOUD_DRIFT = 0.25         # 整段动画云飘的距离（天空噪波坐标）
PUSH = 1.4                 # 镜头往前推的距离（米）
RAIN_STEP = 0.45           # 雨每帧落下的距离（米）


def key_value(socket, frame, value, interp=None):
    socket.default_value = value
    socket.keyframe_insert("default_value", frame=frame)


def set_interp(id_data, interp):
    ad = id_data.animation_data
    if not ad or not ad.action:
        return
    try:
        curves = ad.action.fcurves
    except AttributeError:                       # Blender 5：layered action
        curves = [fc for layer in ad.action.layers for strip in layer.strips
                  for bag in strip.channelbags for fc in bag.fcurves]
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = interp


def animate(mode, n):
    P = ta.PRESETS[mode]
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, n
    sc.render.fps = FPS

    # ---------- 电车 ----------
    tr = bpy.data.objects.get("Train")
    if tr:
        # 建场景时车头（第一节车厢的前端）在 x = -14；整列往右挪，再匀速往左开
        nose = -14.0
        dx0 = TRAIN_FRONT0 - nose
        tr.location.x = dx0
        tr.keyframe_insert("location", index=0, frame=1)
        tr.location.x = dx0 - TRAIN_SPEED * (n - 1)
        tr.keyframe_insert("location", index=0, frame=n)
        set_interp(tr, "LINEAR")

    # ---------- 警报灯交替闪 ----------
    m_on = bpy.data.materials.get("P_Signal_Red_On")
    m_off = bpy.data.materials.get("P_Signal_Red_Off")
    lamps = [m for m in (m_on, m_off) if m]
    for k, m in enumerate(lamps):
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (0.3, 0.03, 0.02, 1)
        for nm in ("Emission Color", "Emission"):
            if nm in b.inputs:
                b.inputs[nm].default_value = (1.0, 0.08, 0.04, 1)
                break
        es = b.inputs["Emission Strength"]
        for f in range(1, n + BLINK + 1, BLINK):
            on = ((f - 1) // BLINK + k) % 2 == 0
            key_value(es, f, 70.0 if on else 0.0)
        set_interp(m.node_tree, "CONSTANT")
    # 每个灯前面放一盏小红灯，A/B 两组交替：路面、墙、遮断杆上会有一闪一闪的红光
    LT = P["lights"]
    for ob in [o for o in bpy.data.objects if o.name.startswith("SignalGlow")]:
        bpy.data.objects.remove(ob, do_unlink=True)
    RH, (T0, T1) = tc.ROAD_HALF, tc.TRACK_Y
    # (警报机位置, 朝向, 左灯是不是 A 组) —— 和 tokyo_crossing.py 里的 crossing_signal 一致
    sigs = (((-RH - 0.6, T0 - 2.3), (0, -1, 0), True), ((RH + 0.6, T0 - 2.3), (0, -1, 0), True),
            ((RH + 0.6, T1 + 2.3), (0, 1, 0), False))
    coll = ta.get_collection("07_Light")
    for (bx, by), fc, left_a in sigs:
        f_ = Vector(fc)
        sv = Vector((0, 0, 1)).cross(f_).normalized()
        for s_ in (-1, 1):
            grp = 0 if (s_ == -1) == left_a else 1
            c = Vector((bx, by, 2.55)) + sv * (0.45 * s_) + f_ * 0.45
            ld = bpy.data.lights.new("LampGlow", "POINT")
            ld.color, ld.shadow_soft_size = (1.0, 0.12, 0.05), 0.12
            lo = bpy.data.objects.new("LampGlow", ld)
            lo.location = c
            try:
                lo.visible_glossy = False
            except AttributeError:
                pass
            coll.objects.link(lo)
            for f in range(1, n + BLINK + 1, BLINK):
                on = ((f - 1) // BLINK + grp) % 2 == 0
                ld.energy = (12 + 50 * LT) if on else 0.0
                ld.keyframe_insert("energy", frame=f)
            set_interp(ld, "CONSTANT")

    # ---------- 云 ----------
    w = sc.world
    if w and w.node_tree:
        d = w.node_tree.nodes.get("CloudDrift")
        if d:
            key_value(d.outputs[0], 1, 0.0)
            key_value(d.outputs[0], n, CLOUD_DRIFT)
            set_interp(w.node_tree, "LINEAR")

    # ---------- 镜头慢慢推 ----------
    cam = sc.camera
    fwd = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    fwd.z = 0
    fwd.normalize()
    p0 = cam.location.copy()
    cam.keyframe_insert("location", frame=1)
    cam.location = p0 + fwd * PUSH
    cam.keyframe_insert("location", frame=n)
    cam.location = p0

    # ---------- 雨：一整块雨丝往下落 ----------
    pr = bpy.data.objects.get("Precip")
    if pr and P.get("precip") == "rain":
        mats = {m.name: m for m in pr.data.materials if m}
        streak = next((m for k_, m in mats.items() if "Rain_Streak" in k_), None)
        splash = next((m for k_, m in mats.items() if "Splash" in k_), None)
        bpy.data.objects.remove(pr, do_unlink=True)
        coll = ta.get_collection("07_Light")
        RH, (T0, T1) = tc.ROAD_HALF, tc.TRACK_Y
        xr, yr = (-RH - 1.0, RH + 1.0), (-1.5, 40.0)
        fall = RAIN_STEP * (n - 1)
        tilt = Matrix.Rotation(math.radians(8), 3, "X") @ Matrix.Rotation(math.radians(-5), 3, "Y")
        down = tilt @ Vector((0, 0, -1))
        rng = random.Random(tc.SEED + 99)
        rm = MB("RainFall")
        top = 14.0 + fall
        for _ in range(int(7000 * top / 14.0)):
            yy = rng.uniform(*yr)
            dd = max(0.0, yy - yr[0])
            ln = rng.uniform(0.35, 0.8) * (1 + dd / 40)
            th = 0.004 * (1 + dd / 30)
            rm.obox((rng.uniform(*xr), yy, rng.uniform(0.0, top)), (th, th, ln), streak, tilt)
        rob = rm.build(coll)
        rob.visible_shadow = False
        rob.pass_index = 1
        rob.location = (0, 0, 0)
        rob.keyframe_insert("location", frame=1)
        rob.location = down * fall
        rob.keyframe_insert("location", frame=n)
        set_interp(rob, "LINEAR")
        # 水花：4 组轮流出现
        groups = 4
        for gi in range(groups):
            sm = MB("Splash_%d" % gi)
            for _ in range(500):
                sm.cyl((rng.uniform(*xr), rng.uniform(yr[0] + 1.5, yr[0] + 28), 0.005),
                       rng.uniform(0.03, 0.08), 0.004, splash, seg=10)
            so = sm.build(coll)
            so.visible_shadow = False
            so.pass_index = 1
            for f in range(1, n + 1):
                so.hide_render = (f - 1) % groups != gi
                so.keyframe_insert("hide_render", frame=f)


def main(argv):
    mode = "DUSK"
    for m in ta.MODES:
        if "--" + m.lower() in argv:
            mode = m
    n = int(argv[argv.index("--frames") + 1]) if "--frames" in argv else 72
    ta.RES, ta.SAMPLES = (480, 270), 12
    if "--res" in argv:
        w, h = argv[argv.index("--res") + 1].split("x")
        ta.RES = (int(w), int(h))
    if "--samples" in argv:
        ta.SAMPLES = int(argv[argv.index("--samples") + 1])
    tc.build(mode)
    ta.setup_render("CYCLES", mode)
    animate(mode, n)
    sc = bpy.context.scene
    sc.cycles.seed = 0
    sc.cycles.use_animated_seed = False          # 噪点固定，Kuwahara 才不会每帧闪
    if "--render" not in argv:
        return
    out = os.path.abspath(argv[argv.index("--render") + 1])
    if "--still" in argv:
        f = int(argv[argv.index("--still") + 1])
        sc.frame_set(f)
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print("[tokyo_crossing_anim] saved frame", f, out)
        return
    os.makedirs(out, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(out, "f_")
    bpy.ops.render.render(animation=True)
    mp4 = os.path.join(out, "anim.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i",
                    os.path.join(out, "f_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "18", mp4], check=False)
    print("[tokyo_crossing_anim] saved:", mp4)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
