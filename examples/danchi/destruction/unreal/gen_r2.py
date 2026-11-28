"""gen_r2.py: the round 2 capture configs (three looks, cameras, per-piece strength)."""
import json
base = json.load(open("D:/HocusPocus-work/ue/configs/fin_decayed_main.json"))
LOOKS = {"new": ("slice_new", "D:/HocusPocus-work/slice/out/v2/intact.json"),
         "worn": ("slice_worn", "D:/HocusPocus-work/slice/out/v2w/damaged.json"),
         "decayed": ("slice_decayed", "D:/HocusPocus-work/slice/out/v2/damaged.json")}
CAMS = {"main": ([5.6, 9.2, 5.6], [0.0, 0.2, 4.7], 30), "roof": ([2.9, 4.6, 7.3], [1.0, 1.2, 6.25], 35),
        "balc": ([3.9, 4.9, 4.5], [1.2, 1.2, 3.7], 35), "door": ([-1.0, 3.6, 4.6], [-1.0, 0.0, 4.2], 28),
        "in": ([1.6, -2.0, 4.75], [-0.9, 1.0, 4.2], 18)}
jobs = []
for look, (asset, sj) in LOOKS.items():
    for cam, drop in (("main", True), ("roof", True), ("balc", False), ("door", False), ("in", False)):
        c = json.loads(json.dumps(base))
        tag = "r2_%s_%s" % (look, cam)
        g = c["subject"]["geometry_collection"]
        g["asset"] = "/Game/Slice/GC/" + asset
        g["strength_json"] = sj
        p, l, f = CAMS[cam]
        c["camera"] = {"position_m": p, "look_at_m": l, "focal_length_mm": f, "sensor_mm": [36.0, 20.25]}
        if not drop:
            c["ball"]["start_m"] = [40.0, 30.0, 14.0]
        if cam == "in":                     # no block behind the cut: the camera stands in the room
            c["subject"]["static_meshes"] = c["subject"]["static_meshes"][:1]
        c["map"] = "/Game/Slice/L_" + tag
        c["capture"].update({"seconds": 4.0 if drop else 0.4, "output_dir": "D:/HocusPocus-work/ue/frames/" + tag,
                             "sequence": "/Game/Slice/LS_" + tag, "mrq_config": "/Game/Slice/MRQ_" + tag})
        json.dump(c, open("D:/HocusPocus-work/ue/configs/%s.json" % tag, "w"), indent=1)
        jobs.append(tag)
# the strength test: every piece at a thousandth of its strength; the same hit must bring the whole bay down
c = json.load(open("D:/HocusPocus-work/ue/configs/r2_new_main.json"))
c["subject"]["geometry_collection"]["weaken_all"] = 0.999
c["map"] = "/Game/Slice/L_r2_test_weak"
c["capture"].update({"output_dir": "D:/HocusPocus-work/ue/frames/r2_test_weak", "sequence": "/Game/Slice/LS_r2_test_weak", "mrq_config": "/Game/Slice/MRQ_r2_test_weak"})
json.dump(c, open("D:/HocusPocus-work/ue/configs/r2_test_weak.json", "w"), indent=1)
open("D:/HocusPocus-work/ue/configs/r2_jobs.txt", "w", newline="\n").write("\n".join(jobs))
print(len(jobs), "configs")
