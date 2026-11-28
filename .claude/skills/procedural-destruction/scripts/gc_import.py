"""import_slice.py - instantiate the slice loader HDA through Houdini Engine, cook, bake to assets.
STARTS A HOUDINI ENGINE SESSION (private named pipe from DefaultEngine.ini).
args (after the script path): <variant.bgeo.sc> <outname> <mode 0 collection|1 static> [bars 0|1|2]"""
import sys
import unreal

args = sys.argv[1:]
BGEO, OUTNAME, MODE = args[0], args[1], int(args[2])
BARS = int(args[3]) if len(args) > 3 else 1
HDA_DISK = "D:/HocusPocus-work/slice/hda/slice_gc.hdalc"
HDA_DEST = "/Game/Slice/HDA"
BAKE_DIR = "/Game/Slice/GC"
LOOK = args[4] if len(args) > 4 else "decayed"


def log(*a):
    unreal.log("SLICE: " + " ".join(str(x) for x in a))


TEX_DIR = "D:/HocusPocus-work/slice/tex"


def texture(name, normal=False):
    """Import tex/<name>.png as /Game/Slice/Tex/T_<name> (again each time: the file may have changed)."""
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", "%s/%s.png" % (TEX_DIR, name))
    task.set_editor_property("destination_path", "/Game/Slice/Tex")
    task.set_editor_property("destination_name", "T_" + name)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    t = unreal.load_asset("/Game/Slice/Tex/T_" + name)
    if normal:
        t.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_NORMALMAP)
        t.set_editor_property("srgb", False)
    unreal.EditorAssetLibrary.save_loaded_asset(t)
    return t


AGED = """
// An old broken face. VC: red growth, green rust stain, blue dirt (from the Houdini build). N: tiling noise.
float3 c = Base;
float lum = dot(c, float3(0.3, 0.59, 0.11));
float3 grey = lerp(c, lum.xxx, 0.7) * float3(0.50, 0.49, 0.46);
c = lerp(c, grey, saturate(VC.b * (0.7 + 0.9 * N.r)));
float r = saturate(VC.g * (0.25 + 1.2 * N.b) * (0.6 + 0.8 * N.r));
c = lerp(c, float3(0.115, 0.05, 0.022) * (0.6 + 0.8 * N.g), r * 0.75);
float g = saturate((VC.r + 0.8 * N.r - 0.75) * 3.0);
float m = saturate((VC.r + N.g - 1.15) * 4.0);
c = lerp(c, lerp(float3(0.028, 0.032, 0.022), float3(0.06, 0.085, 0.026), m), g * 0.92);
return c;
"""


RUSTY = """
// Painted steel going to rust: the noise sheet picks where the paint has gone; K is how far it has got (0..1).
float t = saturate((N.r * 0.75 + N.b * 0.25 + K - 1.0) * 6.0);
float3 rust = float3(0.075, 0.035, 0.018) * (0.6 + 0.9 * N.g);
return lerp(Paint, rust, t);
"""


def material(name, albedo=None, normal=None, color=None, rough=0.9, metal=0.0, tile_m=None, aged=None, rusty=None, opacity=None):
    """A material for Geometry Collections: a texture pair (tiled every tile_m metres when given: those faces'
    UVs are in metres) or a flat colour."""
    at = unreal.AssetToolsHelpers.get_asset_tools()
    mel = unreal.MaterialEditingLibrary
    path = "/Game/Slice/Mat/" + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    m = at.create_asset(name, "/Game/Slice/Mat", unreal.Material, unreal.MaterialFactoryNew())
    uv = None
    if tile_m:
        uv = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, 0)
        uv.set_editor_property("u_tiling", 1.0 / tile_m)
        uv.set_editor_property("v_tiling", 1.0 / tile_m)
    if albedo is not None:
        ta = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, 0)
        ta.set_editor_property("texture", albedo)
        if uv:
            mel.connect_material_expressions(uv, "", ta, "UVs")
        if aged is not None:                       # the face's age from the mesh's point colour
            vc = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -500, -300)
            uvn = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, -500)
            uvn.set_editor_property("u_tiling", 1.0 / 0.77)
            uvn.set_editor_property("v_tiling", 1.0 / 0.77)
            tn_ = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, -500)
            tn_.set_editor_property("texture", aged)
            tn_.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
            mel.connect_material_expressions(uvn, "", tn_, "UVs")
            cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -200, -200)
            cu.set_editor_property("code", AGED)
            cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
            ins = []
            for nm in ("Base", "VC", "N"):
                ci = unreal.CustomInput()
                ci.set_editor_property("input_name", nm)
                ins.append(ci)
            cu.set_editor_property("inputs", ins)
            log("aged graph", mel.connect_material_expressions(ta, "RGB", cu, "Base"), mel.connect_material_expressions(vc, "", cu, "VC"),
                mel.connect_material_expressions(tn_, "RGB", cu, "N"), mel.connect_material_property(cu, "", unreal.MaterialProperty.MP_BASE_COLOR))
        else:
            mel.connect_material_property(ta, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    else:
        c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
        c.set_editor_property("constant", unreal.LinearColor(color[0], color[1], color[2], 1.0))
        if rusty is not None:                      # (noise texture, how far the rust has got)
            uvn = mel.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -900, -500)
            uvn.set_editor_property("u_tiling", 1.0 / 0.61)
            uvn.set_editor_property("v_tiling", 1.0 / 0.61)
            tn_ = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, -500)
            tn_.set_editor_property("texture", rusty[0])
            tn_.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
            mel.connect_material_expressions(uvn, "", tn_, "UVs")
            kk = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, -250)
            kk.set_editor_property("r", rusty[1])
            cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -200, -200)
            cu.set_editor_property("code", RUSTY)
            cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
            ins = []
            for nm in ("Paint", "N", "K"):
                ci = unreal.CustomInput()
                ci.set_editor_property("input_name", nm)
                ins.append(ci)
            cu.set_editor_property("inputs", ins)
            log("rusty graph", mel.connect_material_expressions(c, "", cu, "Paint"), mel.connect_material_expressions(tn_, "RGB", cu, "N"),
                mel.connect_material_expressions(kk, "", cu, "K"), mel.connect_material_property(cu, "", unreal.MaterialProperty.MP_BASE_COLOR))
        else:
            mel.connect_material_property(c, "", unreal.MaterialProperty.MP_BASE_COLOR)
    if opacity is not None:                        # glass: see-through, lit as a surface
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE)
        m.set_editor_property("two_sided", True)
        ko = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 900)
        ko.set_editor_property("r", opacity)
        mel.connect_material_property(ko, "", unreal.MaterialProperty.MP_OPACITY)
    if normal is not None:
        tn = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, -500, 300)
        tn.set_editor_property("texture", normal)
        tn.set_editor_property("sampler_type", unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        if uv:
            mel.connect_material_expressions(uv, "", tn, "UVs")
        mel.connect_material_property(tn, "RGB", unreal.MaterialProperty.MP_NORMAL)
    for val, prop, y in ((rough, unreal.MaterialProperty.MP_ROUGHNESS, 600), (metal, unreal.MaterialProperty.MP_METALLIC, 750)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.set_material_usage(m, unreal.MaterialUsage.MATUSAGE_GEOMETRY_COLLECTIONS)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(path)
    log("material", path)


def materials(look):
    import json
    info = json.load(open("%s/%s.json" % (TEX_DIR, look)))
    material("M_Facade_" + look, texture(look + "_albedo"), texture(look + "_normal", True), rough=0.88)
    material("M_Paint_" + look, color=info["paint_linear"], rough=0.9)
    bn = texture("broken_normal", True)
    material("M_ConcreteBroken", texture("broken_albedo"), bn, rough=0.95, tile_m=1.024)
    an = texture("age_noise")
    an.set_editor_property("srgb", False)
    unreal.EditorAssetLibrary.save_loaded_asset(an)
    material("M_ConcreteSpall", texture("spall_albedo"), bn, rough=0.95, tile_m=1.024, aged=an)
    material("M_ConcreteScar", texture("broken_albedo"), bn, rough=0.95, tile_m=1.024, aged=an)
    material("M_Rebar", color=(0.105, 0.05, 0.03), rough=0.85, metal=0.2)
    k = {"new": 0.0, "worn": 0.32, "decayed": 0.92}[look]      # how far the rail's paint has gone to rust
    paint = {"new": (0.74, 0.74, 0.71), "worn": (0.60, 0.585, 0.54), "decayed": (0.42, 0.40, 0.36)}[look]
    material("M_Steel_" + look, color=paint, rough=0.6 if look == "new" else 0.85, metal=0.0, rusty=(an, k))
    alu = {"new": (0.56, 0.57, 0.58), "worn": (0.44, 0.45, 0.45), "decayed": (0.30, 0.30, 0.285)}[look]   # anodised; chalked and pitted
    material("M_Alu_" + look, color=alu, rough={"new": 0.35, "worn": 0.55, "decayed": 0.8}[look], metal={"new": 0.9, "worn": 0.7, "decayed": 0.35}[look])
    glass = {"new": ((0.02, 0.03, 0.03), 0.22, 0.05), "worn": ((0.05, 0.055, 0.05), 0.32, 0.12), "decayed": ((0.13, 0.125, 0.10), 0.62, 0.45)}[look]
    material("M_Glass_" + look, color=glass[0], rough=glass[2], metal=0.0, opacity=glass[1])
    material("M_GlassEdge", color=(0.04, 0.07, 0.06), rough=0.3, metal=0.0, opacity=0.03)
    board = {"new": (0.66, 0.66, 0.63), "worn": (0.50, 0.49, 0.45), "decayed": (0.31, 0.30, 0.255)}[look]
    material("M_Board_" + look, color=board, rough=0.9, rusty=(an, {"new": 0.0, "worn": 0.12, "decayed": 0.4}[look]))


def import_hda():
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", HDA_DISK)
    task.set_editor_property("destination_path", HDA_DEST)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    paths = list(task.get_editor_property("imported_object_paths") or [])
    log("imported", paths)
    return unreal.load_asset(paths[0]) if paths else None


def main():
    materials(LOOK)
    api = unreal.HoudiniPublicAPIBlueprintLib.get_api()
    if api.is_asset_cooking_paused():
        api.resume_asset_cooking()
    if not api.is_session_valid():
        api.create_session()
    log("session valid", api.is_session_valid())
    if not api.is_session_valid():
        raise RuntimeError("Houdini Engine session did not start")
    hda = import_hda()
    if not hda:
        raise RuntimeError("HDA not imported")
    st = unreal.HoudiniPublicAPISettings()
    st.set_editor_property("transform", unreal.Transform())
    st.set_editor_property("enable_auto_cook", False)
    st.set_editor_property("enable_auto_bake", False)
    st.set_editor_property("bake_directory_path", BAKE_DIR)
    st.set_editor_property("bake_method", unreal.HoudiniEngineBakeOption.TO_ASSET)
    st.set_editor_property("replace_previous_bake", True)
    w = api.instantiate(hda, unreal.HoudiniPublicAPIInstantiationType.HOUDINI_ASSET_COMPONENT, st)
    if not w:
        raise RuntimeError("instantiate failed")
    w.set_proxy_mesh_enabled(False)
    w.set_bake_folder(unreal.DirectoryPath(path=BAKE_DIR))
    log("parms", w.set_string_parameter_value("file", BGEO), w.set_int_parameter_value("mode", MODE),
        w.set_int_parameter_value("bars", BARS), w.set_string_parameter_value("outname", OUTNAME), w.set_string_parameter_value("look", LOOK))
    ok = w.recook(unreal.HoudiniPublicAPICookMode.BLOCKING)
    log("recook", ok, "outputs", w.get_num_outputs())
    for i in range(w.get_num_outputs()):
        log("output", i, w.get_output_type_at(i))
    ok = w.bake_all_outputs_with_settings(unreal.HoudiniEngineBakeOption.TO_ASSET, True, False, False)
    log("bake", ok)
    for o in (w.get_baked_output_objects(None) or []):
        obj = o.get_editor_property("output_object")
        log("BAKED", type(obj).__name__, obj.get_path_name() if obj else None)
    unreal.EditorAssetLibrary.save_directory("/Game/Slice", only_if_is_dirty=True, recursive=True)
    w.delete_instantiated_asset()
    api.stop_session()
    return w, api


W = None
try:
    W, API = main()
except Exception as e:  # noqa: BLE001
    unreal.log_error("SLICE: FAILED %r" % (e,))
    raise
