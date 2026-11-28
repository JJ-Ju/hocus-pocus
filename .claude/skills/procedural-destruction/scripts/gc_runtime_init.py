"""init_unreal.py - runs at every start of this project (the Python plugin also loads in -game).
In a game run it anchors the pieces of every Geometry Collection that lie in the boxes of
Saved/slice_runtime.json (written by make_level.py), with the component's own SetAnchoredByBox: the pieces'
anchored flag, which a cluster keeps through its breaks. The engine's anchor field (FS_AnchorField_Generic) only
sets the pieces' state: it holds the collection until its first break, then everything outside the field falls
(tested 2026-11-27)."""
import json
import os

import unreal

_CFG = os.path.join(unreal.Paths.project_saved_dir(), "slice_runtime.json")
_state = {"ticks": 0, "done": 0, "handle": None}


def _tick(dt):
    _state["ticks"] += 1
    try:
        cfg = json.load(open(_CFG, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        cfg = None
    n = 0
    if cfg:
        for comp in unreal.ObjectIterator(unreal.GeometryCollectionComponent):
            try:
                w = comp.get_world()
                if not w or not comp.get_owner() or w.get_name() in ("", "None"):
                    continue
                for lo, hi in cfg.get("anchor_boxes_cm", []):
                    comp.set_anchored_by_box(unreal.Box(unreal.Vector(*lo), unreal.Vector(*hi)), True, -1)
                n += 1
            except Exception as e:  # noqa: BLE001
                unreal.log_warning("SLICE-RT: %r" % (e,))
    if n:
        _state["done"] += 1
        if _state["done"] == 6 and cfg.get("weak"):          # once, after the physics state exists
            thr = float(cfg.get("threshold") or 0.0)
            k = 0
            for comp in unreal.ObjectIterator(unreal.GeometryCollectionComponent):
                try:
                    w = comp.get_world()
                    if not w or not comp.get_owner() or w.get_name() in ("", "None"):
                        continue
                    root = comp.get_root_index() if hasattr(comp, "get_root_index") else 0
                    for x, y, z, part in cfg["weak"]:
                        comp.apply_internal_strain(root, unreal.Vector(x, y, z), 1.0, 0, 1.0, part * thr)
                        k += 1
                except Exception as e:  # noqa: BLE001
                    unreal.log_warning("SLICE-RT: strength %r" % (e,))
            unreal.log("SLICE-RT: strength taken off %d pieces (threshold %.0f)" % (k, thr))
        if _state["done"] == 1:
            unreal.log("SLICE-RT: anchored by box on %d collection(s), tick %d" % (n, _state["ticks"]))
    if _state["done"] >= 30 or _state["ticks"] > 4000:
        unreal.unregister_slate_post_tick_callback(_state["handle"])


if "-game" in unreal.SystemLibrary.get_command_line().lower():
    _state["handle"] = unreal.register_slate_post_tick_callback(_tick)
    unreal.log("SLICE-RT: game run, anchor boxes from %s" % _CFG)
