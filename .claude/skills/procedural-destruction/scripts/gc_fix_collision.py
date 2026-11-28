"""fix_gc.py - after a Houdini Engine bake: give the collection fitted, non-overlapping convex hulls.
The plugin switches a baked collection's collision from Convex to Box when it has no hull data yet
(HoudiniGeometryCollectionTranslator.cpp: "See if we need to force the generation of convex hull data"), and
boxes of interlocking pieces overlap. Setting SizeSpecificData as an edited property makes the engine build the
hulls (UGeometryCollection::PostEditChangeProperty -> UpdateConvexGeometry + CreateSimulationData).
args: <asset path> [<asset path> ...]"""
import sys
import unreal
for path in sys.argv[1:]:
    gc = unreal.load_asset(path)
    if not gc:
        unreal.log_error("FIXGC: no asset " + path)
        continue
    gc.set_editor_property("size_specific_data", [unreal.GeometryCollectionSizeSpecificData()])
    # links between neighbours: Delaunay edges kept where the pieces' bounds overlap. Pieces of two members (a slab on
    # a wall) only touch, so without a margin no link crosses a joint and each member falls on its own.
    gc.set_editor_property("connection_graph_bounds_filtering_margin", 6.0)
    try:
        gc.set_editor_property("cluster_connection_type", unreal.ClusterConnectionTypeEnum.CHAOS_BOUNDS_OVERLAP_FILTERED_DELAUNAY_TRIANGULATION)
    except Exception as e:  # noqa: BLE001
        unreal.log_warning("FIXGC: connection type not set: %r; has %s" % (e, [n for n in dir(unreal.ClusterConnectionTypeEnum) if n.startswith("CHAOS")]))
    unreal.log("FIXGC: connection type %s margin %s" % (gc.get_editor_property("cluster_connection_type"), gc.get_editor_property("connection_graph_bounds_filtering_margin")))
    unreal.EditorAssetLibrary.save_loaded_asset(gc)
    unreal.log("FIXGC: %s size-specific entries %d" % (path, len(gc.get_editor_property("size_specific_data"))))
