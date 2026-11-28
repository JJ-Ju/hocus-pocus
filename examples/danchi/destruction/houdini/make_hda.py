"""make_hda.py - the loader asset Unreal instantiates through Houdini Engine: it reads a built variant
(.bgeo.sc from slice_build.py) and outputs either a Chaos Geometry Collection (one packed piece per name,
unreal_gc_* attributes) or one static mesh.  hython make_hda.py <out.hdalc>"""
import sys
import hou
OUT = sys.argv[1]
geo = hou.node("/obj").createNode("geo", "tmp")
sub = geo.createNode("subnet", "slice_gc")
f = sub.createNode("file", "load")
f.parm("file").setExpression('chs("../file")', hou.exprLanguage.Hscript)
w = sub.createNode("attribwrangle", "pieces")
w.setInput(0, f)
w.parm("class").set("primitive")
w.parm("snippet").set(r'''
int bars = chi("../bars");            // 0 none, 1 the thin members' (parapets, kerb), 2 all
if (s@mat == "rebar") {
    int thin = s@member == "roof_parapet" || s@member == "bal_parapet" || s@member == "kerb";
    if (bars == 0 || (bars == 1 && !thin)) { removeprim(0, @primnum, 1); return; }
}
string m = chs("../matdir");
string look = chs("../look");      // which facade texture and paint: new, worn, decayed
s@unreal_material = m + (s@face == "bar" ? "M_Rebar.M_Rebar" : s@face == "spall" ? "M_ConcreteSpall.M_ConcreteSpall" :
                         s@face == "broken" ? "M_ConcreteBroken.M_ConcreteBroken" : s@face == "scar" ? "M_ConcreteScar.M_ConcreteScar" :
                         s@face == "front" ? sprintf("M_Facade_%s.M_Facade_%s", look, look) : s@face == "floor" ? sprintf("M_Floor_%s.M_Floor_%s", look, look) :
                         s@face == "steel" ? sprintf("M_Steel_%s.M_Steel_%s", look, look) : s@face == "alu" ? sprintf("M_Alu_%s.M_Alu_%s", look, look) :
                         s@face == "glass" ? sprintf("M_Glass_%s.M_Glass_%s", look, look) : s@face == "glassedge" ? "M_GlassEdge.M_GlassEdge" : s@face == "board" ? sprintf("M_Board_%s.M_Board_%s", look, look) : sprintf("M_Paint_%s.M_Paint_%s", look, look));
if (chi("../mode") == 0) {
    // one level: every piece hangs straight off the root. With clusters between (level 2), the pieces the anchor
    // field holds are grandchildren, and after the first break Chaos lets everything else fall (tested).
    // A bar's stretch is part of the piece it is cast in.
    i@unreal_gc_piece = chi("../levels") > 1 ? 2 : 1;
    i@unreal_gc_cluster = chi("../levels") > 1 ? i@cluster : -1;
}
''')
d = sub.createNode("attribwrangle", "collection")
d.setInput(0, w)
d.parm("class").set("detail")
d.parm("snippet").set(r'''
if (chi("../mode") == 0) {
    f[]@unreal_gc_clustering_damage_threshold = array(chf("../thr1"), chf("../thr2"), chf("../thr3"));
    i@unreal_gc_collisions_mass_as_density = 1;
    f@unreal_gc_collisions_mass = chf("../density");
    s@unreal_gc_name = chs("../outname");
    // how pieces are tied to their neighbours: the engine's default is a minimal spanning tree, and one broken
    // link then drops everything beyond it; 3 = Delaunay links filtered by overlapping bounds (every neighbour)
    i@unreal_gc_clustering_cluster_connection_type = chi("../conn");
}
''')
pk = sub.createNode("pack", "per_piece")
pk.setInput(0, d)
pk.parm("packbyname").set(1); pk.parm("nameattribute").set("name"); pk.parm("packedfragments").set(0)
sw = sub.createNode("switch", "mode")
sw.setInput(0, pk); sw.setInput(1, d)
sw.parm("input").setExpression('ch("../mode")', hou.exprLanguage.Hscript)
n = sub.createNode("attribwrangle", "name_out")
n.setInput(0, sw)
n.parm("class").set("primitive")
n.parm("snippet").set('s@unreal_output_name = chs("../outname");')
o = sub.createNode("output", "out")
o.setInput(0, n)
o.setDisplayFlag(True); o.setRenderFlag(True)
sub.layoutChildren()
asset = sub.createDigitalAsset(name="hocuspocus::slice_gc::1.0", hda_file_name=OUT, description="Slice GC", min_num_inputs=0,
                               max_num_inputs=0, ignore_external_references=True)
df = asset.type().definition()
P = hou.ParmTemplateGroup([
    hou.StringParmTemplate("file", "Built variant (.bgeo.sc)", 1, default_value=("",), string_type=hou.stringParmType.FileReference),
    hou.IntParmTemplate("mode", "Output (0 collection, 1 static mesh)", 1, default_value=(0,)),
    hou.IntParmTemplate("bars", "Bars (0 none, 1 thin members, 2 all)", 1, default_value=(2,)),
    hou.StringParmTemplate("outname", "Output name", 1, default_value=("slice",)),
    hou.StringParmTemplate("matdir", "Unreal material folder", 1, default_value=("/Game/Slice/Mat/",)),
    hou.StringParmTemplate("look", "Look (new, worn, decayed)", 1, default_value=("decayed",)),
    hou.FloatParmTemplate("thr1", "Damage threshold, level 0", 1, default_value=(500000.0,)),
    hou.FloatParmTemplate("thr2", "Damage threshold, level 1", 1, default_value=(50000.0,)),
    hou.FloatParmTemplate("thr3", "Damage threshold, level 2", 1, default_value=(5000.0,)),
    hou.FloatParmTemplate("density", "Density (kg/m3)", 1, default_value=(2350.0,)),
    hou.IntParmTemplate("conn", "Cluster connection type", 1, default_value=(3,)),
    hou.IntParmTemplate("levels", "Hierarchy levels (1 flat, 2 clusters)", 1, default_value=(1,)),
])
df.setParmTemplateGroup(P)
df.save(df.libraryFilePath())
print("saved", df.libraryFilePath(), df.nodeTypeName())
# check: load a variant, count packed pieces
asset.parm("file").set("D:/HocusPocus-work/slice/out/v0/damaged_pieces.bgeo.sc")
g = asset.geometry()
print("mode 0: prims", len(g.prims()), "packed", sum(1 for p in g.prims() if p.type() == hou.primType.PackedGeometry), [a.name() for a in g.primAttribs()], asset.errors(), asset.warnings())
asset.parm("mode").set(1)
g = asset.geometry()
print("mode 1: prims", len(g.prims()), [a.name() for a in g.primAttribs()][:12])
