"""slice_look.py - Karma stills of a built variant. hython slice_look.py <variant.bgeo.sc> <out_prefix> <shot,shot> [res_x res_y samples]"""
import sys
import hou
SHOTS = {  # name: (camera position, look-at, focal mm)
    "front": ((0.5, 2.2, 11.0), (0.0, 1.5, 0.6), 30),
    "roof": ((-1.2, 4.3, 4.6), (0.6, 3.1, 1.1), 35),
    "parapet": ((2.6, 3.5, 3.0), (1.2, 3.15, 1.15), 50),
    "balcony": ((3.4, 1.2, 4.2), (1.2, 0.3, 1.1), 40),
    "nose": ((-2.2, -1.0, 3.6), (-1.6, -0.05, 1.15), 50),
    "back": ((-5.5, 4.6, -7.0), (0.0, 1.2, -0.6), 30),
}
src, prefix, shots = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
rx, ry, spp = (int(v) for v in (sys.argv[4:7] + ["1280", "800", "24"][len(sys.argv[4:7]):]))
obj = hou.node("/obj")
geo = obj.createNode("geo", "slice")
f = geo.createNode("file"); f.parm("file").set(src)
n = geo.createNode("normal"); n.setInput(0, f); n.parm("cuspangle").set(40)
n.setDisplayFlag(True); n.setRenderFlag(True)
gr = obj.createNode("geo", "ground")
g = gr.createNode("grid"); g.parmTuple("size").set((60, 60)); g.parmTuple("t").set((0, -3.2, 0))
c = gr.createNode("color"); c.setInput(0, g); c.parmTuple("color").set((0.32, 0.31, 0.29)); c.setDisplayFlag(True); c.setRenderFlag(True)
sun = obj.createNode("hlight::2.0", "sun")
sun.parm("light_type").set("distant"); sun.parmTuple("r").set((-38, 32, 0)); sun.parm("light_intensity").set(1.6)
if sun.parm("light_angle"): sun.parm("light_angle").set(2.0)
sun.parmTuple("light_color").set((1.0, 0.95, 0.86))
env = obj.createNode("envlight", "sky"); env.parm("light_intensity").set(0.45); env.parmTuple("light_color").set((0.72, 0.82, 1.0))
cam = obj.createNode("cam", "cam1")
cam.parmTuple("res").set((rx, ry))
import math
for sh in shots:
    p, t, foc = SHOTS[sh]
    d = hou.Vector3(t) - hou.Vector3(p)
    m = hou.hmath.buildRotateZToAxis(-d.normalized()) if hasattr(hou.hmath, "buildRotateZToAxis") else None
    yaw = math.degrees(math.atan2(-d[0], -d[2])); pitch = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
    cam.parmTuple("t").set(p); cam.parmTuple("r").set((pitch, yaw, 0)); cam.parm("focal").set(foc)
    rop = hou.node("/out").createNode("karma")
    for k, v in (("camera", cam.path()), ("engine", "cpu"), ("samplesperpixel", spp), ("resolutionx", rx), ("resolutiony", ry),
                 ("picture", "%s_%s.jpg" % (prefix, sh)), ("trange", 0), ("soho_foreground", 1)):
        if rop.parm(k) is not None: rop.parm(k).set(v)
        else: print("karma rop has no parm", k)
    rop.render(verbose=False)
    print("rendered", "%s_%s.jpg" % (prefix, sh), rop.errors())
    rop.destroy()
