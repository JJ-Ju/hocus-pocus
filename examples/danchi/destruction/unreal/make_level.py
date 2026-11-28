"""
make_level.py: build the destruction test map from a JSON config (headless, editor Python).

Run (commandlet, no window):
  UnrealEditor-Cmd.exe D:/HocusPocus-work/ue/DanchiSlice/DanchiSlice.uproject -run=pythonscript
      -script="D:/HocusPocus-work/ue/scripts/make_level.py D:/HocusPocus-work/ue/configs/cube_wall.json"
      -unattended -nosplash -nopause
  (or set env SLICE_CONFIG=<json>; the script path argument wins)

UNITS AND AXES (read this before writing a config)
  * Config lengths are METRES, masses kg, velocities m/s, angles degrees, focal length mm.
  * Axes are UNREAL WORLD AXES, Z UP (left-handed): +X forward, +Y right, +Z up.
    The script multiplies every length by 100 (Unreal works in cm). Nothing assumes Y-up.
    Houdini (Y-up, right-handed) -> Unreal: the Houdini Engine plugin converts
    (x, y, z)_houdini_m -> (x, z, y)_unreal * 100 cm; config values here are already in Unreal axes.
  * Rotations are [roll, pitch, yaw] in degrees, matching unreal.Rotator(roll, pitch, yaw).
  * "location_m" of a static mesh is its pivot. Engine BasicShapes (Cube, Sphere) have the pivot at the
    centre and are 1 m across at scale 1.

What it builds (map path from config, default /Game/Slice/L_SliceTest), replacing it if it exists:
  ground slab (static, matte mid grey), sun (directional, movable, soft source angle), sky atmosphere,
  movable real-time sky light (distance-field AO), unbound post-process volume (manual exposure, SSAO,
  no motion blur/bloom/vignette), cine camera (position, look-at, focal length), a wrecking ball
  (sphere, simulated, radius + mass; free fall from "start_m", or a pendulum on "pivot_m"; or a
  Geometry Collection ball with an initial velocity), and the subject:
     subject.static_meshes  : list of {asset, location_m, rotation_deg, scale, simulate, mass_kg, start_awake}
     subject.cube_wall      : generator that expands into static_meshes (stand-in test)
     subject.geometry_collection : {asset, location_m, rotation_deg, scale, component_props, anchor}
Also writes the Level Sequence (camera cut) and the Movie Render Queue config used by capture.ps1.
"""
import json
import math
import os
import sys

import unreal

M = 100.0  # metres -> centimetres

# ----------------------------------------------------------------------------------------------
# config
# ----------------------------------------------------------------------------------------------
def _config_path():
    for a in sys.argv[1:]:
        if a.lower().endswith(".json"):
            return a
    return os.environ.get("SLICE_CONFIG", "D:/HocusPocus-work/ue/configs/cube_wall.json")


CFG_PATH = _config_path()
with open(CFG_PATH, "r", encoding="utf-8") as f:
    CFG = json.load(f)

MAP = CFG.get("map", "/Game/Slice/L_SliceTest")
SLICE_DIR = MAP.rsplit("/", 1)[0]
MAT_DIR = SLICE_DIR + "/Materials"
CAP = CFG.get("capture", {})
PHYS = CFG.get("physics", {})
SEQ_PATH = CAP.get("sequence", SLICE_DIR + "/LS_SliceTest")
MRQ_PATH = CAP.get("mrq_config", SLICE_DIR + "/MRQ_SliceTest")

asset_tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    unreal.log("SLICE " + str(msg))


def v_cm(p):
    return unreal.Vector(p[0] * M, p[1] * M, p[2] * M)


def rot(r):
    r = r or [0, 0, 0]
    return unreal.Rotator(roll=r[0], pitch=r[1], yaw=r[2])


def set_props(obj, props):
    """Set editor properties from a dict; enum values may be given as 'EnumType.NAME' or 'NAME'."""
    for k, v in (props or {}).items():
        cur = obj.get_editor_property(k)
        if isinstance(cur, unreal.EnumBase) and isinstance(v, str):
            v = getattr(type(cur), v.split(".")[-1])
        elif isinstance(v, dict):                      # a struct: set its members
            for kk, vv in v.items():
                cur.set_editor_property(kk, vv)
            v = cur
        elif isinstance(cur, unreal.Vector) and isinstance(v, list):
            v = unreal.Vector(*v)
        obj.set_editor_property(k, v)
        log("  set %s.%s = %s" % (obj.get_name(), k, v))


# ----------------------------------------------------------------------------------------------
# materials: one parent (Color / Roughness / Metallic parameters) + instances
# ----------------------------------------------------------------------------------------------
def parent_material():
    path = MAT_DIR + "/M_HarnessMatte"
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    mel = unreal.MaterialEditingLibrary
    mat = asset_tools.create_asset("M_HarnessMatte", MAT_DIR, unreal.Material, unreal.MaterialFactoryNew())
    col = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, -400, 0)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(0.18, 0.18, 0.18, 1))
    rough = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -400, 200)
    rough.set_editor_property("parameter_name", "Roughness")
    rough.set_editor_property("default_value", 0.9)
    metal = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -400, 300)
    metal.set_editor_property("parameter_name", "Metallic")
    metal.set_editor_property("default_value", 0.0)
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(metal, "", unreal.MaterialProperty.MP_METALLIC)
    # usable on geometry collections too
    for usage in ("MATUSAGE_GEOMETRY_COLLECTIONS", "MATUSAGE_NANITE"):
        if hasattr(unreal.MaterialUsage, usage):
            mel.set_material_usage(mat, getattr(unreal.MaterialUsage, usage))
    mel.recompile_material(mat)
    eal.save_asset(path)
    return mat


def material_instance(name, color, roughness=0.9, metallic=0.0):
    path = "%s/MI_%s" % (MAT_DIR, name)
    parent = parent_material()
    if eal.does_asset_exist(path):
        mi = unreal.load_asset(path)
    else:
        mi = asset_tools.create_asset("MI_" + name, MAT_DIR, unreal.MaterialInstanceConstant,
                                      unreal.MaterialInstanceConstantFactoryNew())
    mel = unreal.MaterialEditingLibrary
    mel.set_material_instance_parent(mi, parent)
    mel.set_material_instance_vector_parameter_value(mi, "Color", unreal.LinearColor(color[0], color[1], color[2], 1))
    mel.set_material_instance_scalar_parameter_value(mi, "Roughness", roughness)
    mel.set_material_instance_scalar_parameter_value(mi, "Metallic", metallic)
    eal.save_asset(path)
    return mi


# ----------------------------------------------------------------------------------------------
# level
# ----------------------------------------------------------------------------------------------
def new_map():
    if eal.does_asset_exist(MAP):
        # load something else first so the old map can be replaced
        unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
        eal.delete_asset(MAP)
    world = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    if not world:
        raise RuntimeError("new_blank_map failed")
    return world


def spawn(cls, loc=(0, 0, 0), r=None, label=None):
    a = actors.spawn_actor_from_class(cls, unreal.Vector(*loc), rot(r))
    if label:
        a.set_actor_label(label)
    return a


def static_mesh_actor(mesh_path, loc_m, rot_deg, scale, mi, label, simulate, mass_kg=None,
                      start_awake=True, ccd=False, max_depen_mps=None):
    mesh = unreal.load_asset(mesh_path)
    if not mesh:
        raise RuntimeError("static mesh not found: " + mesh_path)
    a = spawn(unreal.StaticMeshActor, (0, 0, 0), None, label)
    a.set_actor_location(v_cm(loc_m), False, True)
    a.set_actor_rotation(rot(rot_deg), True)
    a.set_actor_scale3d(unreal.Vector(*scale))
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE if simulate else unreal.ComponentMobility.STATIC)
    c.set_static_mesh(mesh)
    if mi:
        for i in range(max(1, c.get_num_materials())):
            c.set_material(i, mi)
    if simulate:
        c.set_simulate_physics(True)
        if mass_kg:
            c.set_mass_override_in_kg("None", float(mass_kg), True)
        bi = c.get_editor_property("body_instance")
        bi.set_editor_property("start_awake", bool(start_awake))
        bi.set_editor_property("use_ccd", bool(ccd))
        bi.set_editor_property("linear_damping", 0.0)
        bi.set_editor_property("angular_damping", 0.05)
        # 0 = unlimited (engine default): overlapping bodies get pushed apart at any speed, which
        # throws pieces far too high when the constrained ball drives into a stack.
        bi.set_editor_property("max_depenetration_velocity",
                               float(PHYS.get("max_depenetration_mps", 1.0) if max_depen_mps is None else max_depen_mps) * M)
        c.set_editor_property("body_instance", bi)
    return a


def build_environment(cfg):
    g = cfg.get("ground", {})
    size = g.get("size_m", [60, 60])
    thick = g.get("thickness_m", 0.5)
    mi_ground = material_instance("Ground", g.get("color", [0.18, 0.18, 0.18]), g.get("roughness", 0.95))
    # top surface at z = 0
    static_mesh_actor("/Engine/BasicShapes/Cube", [0, 0, -thick / 2.0], [0, 0, 0],
                      [size[0], size[1], thick], mi_ground, "Ground", simulate=False)

    s = cfg.get("sun", {})
    sun = spawn(unreal.DirectionalLight, (0, 0, 1000), [0, s.get("pitch_deg", -38), s.get("yaw_deg", 125)], "Sun")
    sc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sun.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("intensity", s.get("lux", 10.0))
    sc.set_editor_property("light_source_angle", s.get("source_angle_deg", 1.5))
    sc.set_editor_property("atmosphere_sun_light", True)
    sc.set_editor_property("cast_shadows", True)

    spawn(unreal.SkyAtmosphere, (0, 0, 0), None, "SkyAtmosphere")
    fg = cfg.get("fog", {"density": 0.02, "start_m": 60.0})
    if fg:
        fog = spawn(unreal.ExponentialHeightFog, (0, 0, 0), None, "HeightFog")
        fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
        fc.set_editor_property("fog_density", fg.get("density", 0.02))
        fc.set_editor_property("start_distance", fg.get("start_m", 60.0) * M)

    k = cfg.get("sky", {})
    sky = spawn(unreal.SkyLight, (0, 0, 500), None, "SkyLight")
    sky.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
    kc = sky.get_component_by_class(unreal.SkyLightComponent)
    kc.set_editor_property("real_time_capture", True)
    kc.set_editor_property("intensity", k.get("intensity", 1.0))
    kc.set_editor_property("cast_shadows", True)                       # distance-field AO from the sky
    kc.set_editor_property("occlusion_max_distance", k.get("occlusion_max_distance_m", 8.0) * M)
    kc.set_editor_property("occlusion_exponent", k.get("occlusion_exponent", 1.0))
    kc.set_editor_property("lower_hemisphere_is_black", False)
    kc.set_editor_property("lower_hemisphere_color", unreal.LinearColor(0.05, 0.05, 0.05, 1))

    p = cfg.get("post", {})
    ppv = spawn(unreal.PostProcessVolume, (0, 0, 0), None, "PostProcess")
    ppv.set_editor_property("unbound", True)
    st = ppv.get_editor_property("settings")
    vals = {
        "auto_exposure_method": unreal.AutoExposureMethod.AEM_MANUAL,
        "auto_exposure_bias": p.get("exposure_bias", 0.0),
        "auto_exposure_apply_physical_camera_exposure": False,
        "ambient_occlusion_intensity": p.get("ao_intensity", 0.75),
        "ambient_occlusion_radius": p.get("ao_radius_m", 1.5) * M,
        "ambient_occlusion_quality": 100.0,
        "ambient_occlusion_static_fraction": 1.0,
        "motion_blur_amount": 0.0,
        "bloom_intensity": 0.0,
        "vignette_intensity": 0.0,
        "lens_flare_intensity": 0.0,
        "depth_of_field_fstop": 22.0,
    }
    if p.get("gi", "none").lower() == "lumen":
        vals["dynamic_global_illumination_method"] = unreal.DynamicGlobalIlluminationMethod.LUMEN
        vals["reflection_method"] = unreal.ReflectionMethod.LUMEN
    for k2, v2 in vals.items():
        st.set_editor_property("override_" + k2, True)
        st.set_editor_property(k2, v2)
    ppv.set_editor_property("settings", st)


def build_camera(cfg):
    c = cfg["camera"]
    cam = spawn(unreal.CineCameraActor, (0, 0, 0), None, "ShotCam")
    loc = v_cm(c["position_m"])
    tgt = v_cm(c["look_at_m"])
    cam.set_actor_location(loc, False, True)
    cam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(loc, tgt), True)
    cc = cam.get_cine_camera_component()
    sensor = c.get("sensor_mm", [36.0, 20.25])
    fb = cc.get_editor_property("filmback")
    fb.set_editor_property("sensor_width", sensor[0])
    fb.set_editor_property("sensor_height", sensor[1])
    cc.set_editor_property("filmback", fb)
    cc.set_editor_property("current_focal_length", float(c.get("focal_length_mm", 35.0)))
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)
    cc.set_editor_property("focus_settings", fs)
    cc.set_editor_property("current_aperture", 22.0)
    return cam


def build_ball(cfg):
    b = cfg.get("ball")
    if not b:
        return None
    r = float(b.get("radius_m", 0.6))
    mass = float(b.get("mass_kg", 2000))
    mi = material_instance("Ball", b.get("color", [0.04, 0.04, 0.045]), 0.45, 1.0)
    vel = b.get("initial_velocity_mps")
    if b.get("gc_asset"):
        # Geometry Collection ball: supports a real initial velocity (component InitialLinearVelocity).
        a = place_geometry_collection({"asset": b["gc_asset"], "location_m": b["start_m"],
                                       "scale": [b.get("gc_scale", 1.0)] * 3,
                                       "component_props": {"object_type": "CHAOS_OBJECT_DYNAMIC"}}, "WreckingBall")
        gcc = a.get_editor_property("geometry_collection_component")
        if vel:
            gcc.set_editor_property("initial_velocity_type", unreal.InitialVelocityTypeEnum.CHAOS_INITIAL_VELOCITY_USER_DEFINED)
            gcc.set_editor_property("initial_linear_velocity", unreal.Vector(vel[0] * M, vel[1] * M, vel[2] * M))
        return a
    # Sphere basic shape is 1 m in diameter at scale 1.
    a = static_mesh_actor("/Engine/BasicShapes/Sphere", b["start_m"], [0, 0, 0], [2 * r] * 3, mi,
                          "WreckingBall", simulate=True, mass_kg=mass, start_awake=True, ccd=b.get("ccd", False))  # CCD on made runs diverge at the impact
    if vel:
        log("WARNING initial_velocity_mps ignored for a static-mesh ball (no per-body initial velocity "
            "without Blueprints); use 'pivot_m' (pendulum) or 'gc_asset' (Geometry Collection ball).")
    if b.get("pivot_m"):
        pc = spawn(unreal.PhysicsConstraintActor, (0, 0, 0), None, "BallCable")
        pc.set_actor_location(v_cm(b["pivot_m"]), False, True)
        comp = pc.get_editor_property("constraint_comp")
        comp.set_editor_property("constraint_actor1", a)      # actor 2 = none -> world
        # EXPERIMENTAL rigid rod (not a cable). At runtime InitComponentConstraint always rebuilds both
        # frames at the constraint component's location (PhysicsConstraintComponent.cpp:330-333,
        # 605-630), so a cable anchored at a distant pivot (LIMITED distance) is impossible; only a rod
        # (LOCKED linear, free angular, frames at the pivot) swings. Tested 2026-11-27: the swing is
        # right, but on contact Chaos throws the whole cube wall several metres (energy injection by
        # the rigid joint). Use free fall or a Geometry Collection ball with initial velocity instead.
        L = math.dist(b["pivot_m"], b["start_m"])
        comp.set_linear_x_limit(unreal.LinearConstraintMotion.LCM_LOCKED, 0.0)
        comp.set_linear_y_limit(unreal.LinearConstraintMotion.LCM_LOCKED, 0.0)
        comp.set_linear_z_limit(unreal.LinearConstraintMotion.LCM_LOCKED, 0.0)
        comp.set_angular_swing1_limit(unreal.AngularConstraintMotion.ACM_FREE, 0.0)
        comp.set_angular_swing2_limit(unreal.AngularConstraintMotion.ACM_FREE, 0.0)
        comp.set_angular_twist_limit(unreal.AngularConstraintMotion.ACM_FREE, 0.0)
        log("WARNING pivot_m: experimental rigid-rod pendulum, injects energy on impact (see comment)")
        log("pendulum: cable %.2f m, drop %.2f m -> v_bottom ~ %.2f m/s" % (
            L, b["start_m"][2] - (b["pivot_m"][2] - L), math.sqrt(2 * 9.81 * max(0.0, b["start_m"][2] - (b["pivot_m"][2] - L)))))
    return a


def expand_cube_wall(w):
    """Stand-in subject: a brick wall of engine cubes. origin_m = bottom centre of the wall face."""
    out = []
    bx, by, bz = w.get("brick_m", [0.4, 0.8, 0.4])   # depth (X), length (Y), height (Z)
    cols, rows = int(w.get("cols", 8)), int(w.get("rows", 8))
    gap = float(w.get("gap_m", 0.004))
    ox, oy, oz = w.get("origin_m", [0, 0, 0])
    for r in range(rows):
        stagger = (by / 2.0) if (r % 2 and w.get("stagger", True)) else 0.0
        n = cols - (1 if stagger else 0)
        for c in range(n):
            y = oy + (c - (n - 1) / 2.0) * (by + gap)
            z = oz + bz / 2.0 + r * (bz + gap) + gap
            out.append({"asset": "/Engine/BasicShapes/Cube", "location_m": [ox, y, z], "rotation_deg": [0, 0, 0],
                        "scale": [bx, by, bz], "simulate": True, "mass_kg": w.get("mass_kg_each", 250.0),
                        "start_awake": w.get("start_awake", False),
                        "material": "SubjectA" if (r + c) % 2 == 0 else "SubjectB"})
    return out


def place_geometry_collection(g, label="Subject_GC"):
    path = g["asset"]
    gc = unreal.load_asset(path)
    if not gc or not isinstance(gc, unreal.GeometryCollection):
        raise RuntimeError("not a Geometry Collection asset: " + path)
    if g.get("asset_props"):
        # never modify engine/plugin content in place: work on a copy under /Game
        if not path.startswith("/Game/"):
            dst = SLICE_DIR + "/GC/" + path.rsplit("/", 1)[-1].split(".")[0]
            if not eal.does_asset_exist(dst):
                eal.duplicate_asset(path, dst)
            gc = unreal.load_asset(dst)
        set_props(gc, g["asset_props"])
        eal.save_loaded_asset(gc)
    a = spawn(unreal.GeometryCollectionActor, (0, 0, 0), None, label)
    a.set_actor_location(v_cm(g.get("location_m", [0, 0, 0])), False, True)
    a.set_actor_rotation(rot(g.get("rotation_deg")), True)
    a.set_actor_scale3d(unreal.Vector(*g.get("scale", [1, 1, 1])))
    gcc = a.get_editor_property("geometry_collection_component")
    gcc.set_editor_property("rest_collection", gc)
    set_props(gcc, g.get("component_props"))
    anc = g.get("anchor")
    # each piece's strength as a share of the damage threshold (from the Houdini build's table): the game run
    # takes the rest off the piece's internal strain at its start (Content/Python/init_unreal.py)
    import json as _json
    weak = []
    if g.get("strength_json"):
        tb = _json.load(open(g["strength_json"], encoding="utf-8"))["pieces"]
        loc = g.get("location_m", [0, 0, 0])
        every = g.get("weaken_all")
        for k, v in tb.items():
            st = v.get("strength", 1.0) if every is None else 1.0 - every
            if v.get("removed") or st >= 0.999 or "com" not in v:
                continue
            c = v["com"]                               # Houdini x, y up, z out -> Unreal x, y = z, z = y
            weak.append([(c[0] + loc[0]) * M, (c[2] + loc[1]) * M, (c[1] + loc[2]) * M, round(1.0 - st, 4)])
        log("strength: %d pieces weakened, from %s" % (len(weak), g["strength_json"]))
    rt = {"anchor_boxes_cm": [], "weak": weak, "threshold": (g.get("component_props") or {}).get("damage_threshold", [0.0])[0]}
    if not anc:
        _json.dump(rt, open(unreal.Paths.project_saved_dir() + 'slice_runtime.json', 'w'))
    if anc:
        bp = anc.get("blueprint", "/Engine/EditorResources/FieldNodes/FS_AnchorField_Generic")
        # EditorAssetLibrary.load_asset/load_blueprint_class go through the asset registry, which does not
        # list /Engine/EditorResources in a commandlet; load the generated class by object path instead.
        name = bp.rsplit("/", 1)[-1].split(".")[0]
        cls = unreal.load_class(None, "%s.%s_C" % (bp.split(".")[0], name))
        if not cls:
            raise RuntimeError("anchor blueprint not loadable: " + bp)
        # FS_AnchorField_Generic builds its field in its construction script, from its transform at that moment:
        # a 1 m box where it is spawned. Moving or scaling the actor afterwards from Python does not run the script
        # again (tested: nothing was held). So the region is tiled with 1 m boxes, each spawned in place.
        import math
        ext = anc.get("size_m", [1, 1, 1])
        c = anc["center_m"]
        n = [max(1, int(math.ceil(e))) for e in ext]
        fields = []
        for i in range(n[0]):
            for j in range(n[1]):
                for k in range(n[2]):
                    pos = [c[0] + (i - (n[0] - 1) / 2.0), c[1] + (j - (n[1] - 1) / 2.0), c[2] + (k - (n[2] - 1) / 2.0)]
                    fa = actors.spawn_actor_from_class(cls, v_cm(pos), rot(None))
                    fa.set_actor_label("%s_Anchor_%d_%d_%d" % (label, i, j, k))
                    fields.append(fa)
        gcc.set_editor_property("initialization_fields", fields)
        log("anchor field %s: %d boxes of 1 m about %s" % (bp, len(fields), c))
        # the same region for the run-time anchors (Content/Python/init_unreal.py reads it in the game run)
        import json as _json
        lo = [(c[i] - n[i] / 2.0) * M for i in range(3)]
        hi = [(c[i] + n[i] / 2.0) * M for i in range(3)]
        rt["anchor_boxes_cm"] = [[lo, hi]]
        _json.dump(rt, open(unreal.Paths.project_saved_dir() + 'slice_runtime.json', 'w'))
    return a


def build_subject(cfg):
    s = cfg.get("subject", {})
    items = list(s.get("static_meshes", []))
    if s.get("cube_wall"):
        items += expand_cube_wall(s["cube_wall"])
    mats = {
        "SubjectA": material_instance("SubjectA", s.get("color_a", [0.42, 0.41, 0.39]), 0.9),
        "SubjectB": material_instance("SubjectB", s.get("color_b", [0.33, 0.33, 0.32]), 0.9),
    }
    for i, it in enumerate(items):
        static_mesh_actor(it["asset"], it.get("location_m", [0, 0, 0]), it.get("rotation_deg"),
                          it.get("scale", [1, 1, 1]), mats.get(it.get("material", "SubjectA")),
                          "Subject_%03d" % i, simulate=it.get("simulate", True), mass_kg=it.get("mass_kg"),
                          start_awake=it.get("start_awake", False))
    log("subject static meshes: %d" % len(items))
    if s.get("geometry_collection"):
        place_geometry_collection(s["geometry_collection"])


# ----------------------------------------------------------------------------------------------
# sequence + MRQ config
# ----------------------------------------------------------------------------------------------
def recreate(path, cls, factory):
    if eal.does_asset_exist(path):
        eal.delete_asset(path)
    d, n = path.rsplit("/", 1)
    return asset_tools.create_asset(n, d, cls, factory)


def build_sequence_and_mrq(cam):
    fps = int(CAP.get("fps", 30))
    frames = int(round(float(CAP.get("seconds", 4.0)) * fps))
    seq = recreate(SEQ_PATH, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    seq.set_display_rate(unreal.FrameRate(fps, 1))
    seq.set_playback_start(0)
    seq.set_playback_end(frames)
    binding = seq.add_possessable(cam)
    cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
    sec = cut_track.add_section()
    sec.set_range(0, frames)
    try:
        bid = seq.get_portable_binding_id(seq, binding)
    except Exception:
        bid = seq.get_binding_id(binding)
    sec.set_camera_binding_id(bid)
    eal.save_loaded_asset(seq)
    log("sequence %s: %d frames at %d fps" % (SEQ_PATH, frames, fps))

    cfg = recreate(MRQ_PATH, unreal.MoviePipelinePrimaryConfig, unreal.MoviePipelinePrimaryConfigFactory())
    out = cfg.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
    res = CAP.get("resolution", [1280, 720])
    out_dir = CAP.get("output_dir", "D:/HocusPocus-work/ue/frames/run")
    out.set_editor_property("output_directory", unreal.DirectoryPath(out_dir))
    out.set_editor_property("file_name_format", CAP.get("file_name_format", "frame.{frame_number}"))
    out.set_editor_property("output_resolution", unreal.IntPoint(res[0], res[1]))
    out.set_editor_property("use_custom_frame_rate", True)
    out.set_editor_property("output_frame_rate", unreal.FrameRate(fps, 1))
    out.set_editor_property("override_existing_output", True)
    out.set_editor_property("auto_version", False)
    out.set_editor_property("zero_pad_frame_numbers", 4)
    cfg.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
    png = cfg.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
    png.set_editor_property("write_alpha", False)
    aa = cfg.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
    aa.set_editor_property("spatial_sample_count", int(CAP.get("spatial_samples", 4)))
    aa.set_editor_property("temporal_sample_count", 1)          # one physics step set per frame
    aa.set_editor_property("override_anti_aliasing", True)
    aa.set_editor_property("anti_aliasing_method", unreal.AntiAliasingMethod.AAM_NONE)
    aa.set_editor_property("render_warm_up_count", int(CAP.get("render_warm_up", 32)))  # no world time
    aa.set_editor_property("engine_warm_up_count", 0)          # no physics before frame 0
    aa.set_editor_property("use_camera_cut_for_warm_up", False)
    gm = cfg.find_or_add_setting_by_class(unreal.MoviePipelineGameOverrideSetting)
    gm.set_editor_property("cinematic_quality_settings", True)
    gm.set_editor_property("use_lod_zero", True)
    cv = cfg.find_or_add_setting_by_class(unreal.MoviePipelineConsoleVariableSetting)
    for name, val in CAP.get("cvars", {"r.Shadow.Virtual.SMRT.RayCountDirectional": 16,
                                       "r.Shadow.Virtual.SMRT.SamplesPerRayDirectional": 8}).items():
        cv.add_or_update_console_variable(name, float(val))
    eal.save_loaded_asset(cfg)
    log("MRQ config %s -> %s %sx%s png" % (MRQ_PATH, out_dir, res[0], res[1]))


# ----------------------------------------------------------------------------------------------
def main():
    log("config " + CFG_PATH)
    world = new_map()
    build_environment(CFG)
    cam = build_camera(CFG)
    build_ball(CFG)
    build_subject(CFG)
    ws = world.get_world_settings()
    ws.set_editor_property("kill_z", -5000.0)
    ok = unreal.EditorLoadingAndSavingUtils.save_map(world, MAP)
    log("saved map %s ok=%s" % (MAP, ok))
    # the possessable binding must point at the actor in the saved map
    build_sequence_and_mrq(cam)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done")


main()
