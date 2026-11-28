---
name: procedural-destruction
description: Make a generated building breakable in a game engine — closed structural solids with reinforcing bars from the generator, pre-damage carved from the weathering plan, fracture into pieces that keep their names across variants, per-piece strength, old breaks that look old, and the route into Unreal 5 Chaos (Houdini Engine Geometry Collections, anchoring, local breaking, strength per piece). Use when an asset must be torn down or damaged at run time, when pre-damaged set pieces are needed, or when a Geometry Collection bursts, falls whole or ignores its settings. Status — first slice only (one danchi balcony bay, 2026-11-27); read "What went wrong" before starting.
---

# Breakable buildings: from the generator to Chaos

One slice has run end to end: a top-floor balcony bay of the danchi, built as solid concrete with
bars in Houdini 22.0.466, imported into Unreal 5.8 as a Chaos Geometry Collection, in three states
(new, worn, pre-damaged after 25 vacant years). It breaks locally under a 3-tonne ball. **It does not
meet the art bar**, and the reasons are the first thing to read.

The final target is the user's own destruction engine; Unreal is the stand-in. Keep the Houdini
source (solids, pieces, bars, strengths, what is held) engine-neutral, and treat Unreal as one
adapter.

## What went wrong in the first slice (do not repeat)

In the user's words: "you regressed back to the beginning of this overall session and churned out bad
assets with a coat of paint over them". A new task and a summarised context led to a fresh start
from boxes, with none of the method the other skills hold. The five points below are how that showed.

1. **The slice was rebuilt from boxes beside the generator.** The danchi HDA already had the balcony
   front with damage variants, the sash door, window, partition, 16 materials and an Unreal recipe.
   The slice measured numbers off an elevation and modelled everything again, worse. *Destruction is
   a stage of the generator: it consumes the generator's pieces, UVs, materials and attributes. If
   the generator's pieces are not closed solids, add a solids output to the generator.*
2. **The skills were not re-read after a context reset.** The coat and formed-concrete texture sets
   (`procedural-materials/references/concrete.md`, engine path included) were on disk and unused;
   non-facade faces shipped with one flat colour. *Before building anything new, load
   `procedural-assets`, `procedural-materials`, `procedural-mesh-damage` and `large-scale-texturing`,
   and read the generator's README.*
3. **One facade sheet was stretched over the front** (400 px/m), which `large-scale-texturing` exists
   to prevent.
4. **It was judged from 5–10 m only.** The player's camera is third person over the shoulder (2–4 m),
   sometimes aimed (about 1 m) or scoped. At those views every arris was razor sharp, the rail was box
   sections, the glass a flat tint. *Render the player's views first and judge those; anything that
   reads as a primitive is a blockout and is shown as one.*
5. **A working pipeline was reported as a result.** The pipeline is the means. Report the asset's
   quality by level, as `procedural-assets` Phase 9 asks.

## The stages

| Stage | What it does | Carrier |
|---|---|---|
| Description | members (solids), openings, bar rules, fitting rules, the damage plan, what is held | one JSON per piece of building; no engine facts |
| Solids | closed solids from the generator's pieces; arrises worn and chipped (`procedural-mesh-damage`) | geometry, groups for chip faces |
| Pre-damage | fallen cover carved by a Boolean cutter built from the weathering plan's depth map, so the hole sits where the texture shows it | prim group on the carved faces |
| Fracture | the whole body cut at once by fixed seeds (pieces keep their names in every variant); cuts wander | prim `name` per piece |
| Bars and fittings | each bar split among the pieces it is cast in, with stubs; glass and board as weak shards | same `name` as the owning piece |
| Table | per piece: mass, centre of mass, strength (share of the concrete's), held or not | JSON beside the geometry |
| Engine adapter | Unreal: loader HDA, Geometry Collection, collision fix, component settings, run-time strength | `scripts/` |

Rules that held up:
- **Fracture the cast body as one**, not member by member. Cut per member, no piece crossed a joint,
  no link crossed one in Chaos either, and each member fell on its own.
- **Concrete does not break along planes.** Cut the solid on a 6 cm grid, warp it with a noise,
  run `voronoifracture`, warp back, then `rbdinteriordetail` at 5 cm (at 7 cm seams showed on flat
  faces).
- **Bars are not bodies.** A bar as its own piece inside the concrete makes the collection burst.
  Each stretch belongs to the piece it is cast in and runs a 2–7 cm stub into the next.
- **Old breaks are not fresh concrete.** The plan gives each break the years it has stood open.
  Faces carved before play, and faces left by a piece long gone, get point colour (growth, rust stain,
  dirt) that the engine's material turns into colour; faces that open in play stay fresh. This rule is
  by eye so far: it is not in the weathering rulebook or its gate.
- **A break drawn in a texture must be in the geometry.** For looks without a structural plan, read
  the carve off the texture's own height map.

Houdini traps (22.0.466):
- Polygons wind clockwise seen from outside; a box built the other way makes Booleans keep the wrong
  side and volumes negative.
- `voronoifracture` and `attribwrangle` have no verbs: cook nodes fed by `stash`.
- The fracture now and then returns a piece missing one cut face (seen at a seed inside an opening).
  It read as negative volume, a sliver filter dropped it, and a hole appeared. `polyfill` each
  member's pieces before measuring.
- Divide "remove shared edges" to join flat faces tore holes in slab faces. Not a reduction step.
- A point-colour attribute and translucent materials do reach a Geometry Collection through Houdini
  Engine. A pane's cut faces need their own nearly clear material, or seams show through whole glass.

## Unreal 5.8 Chaos: what makes it behave

Each line was found by test or in the engine source.

- **Import.** Python cannot build a Geometry Collection from meshes; Houdini Engine can. A loader HDA
  packs pieces by `name` with `unreal_gc_piece` (`scripts/gc_loader_hda.py`); the import runs in
  `UnrealEditor-Cmd -run=pythonscript` (`scripts/gc_import.py`). The process dies on a Slate assertion
  after the bake; the assets are saved.
- **Re-import replaces nothing by itself.** A changed `.hdalc` does not replace the imported loader,
  and a bake does not replace an existing collection (it fails silently). Delete both first and check
  the file time (`scripts/gc_import.sh`). Half an hour of "no change" conclusions came from testing an
  old asset.
- **Collision.** A baked collection with no hull data is switched to box collision, and interlocking
  boxes push each other apart. Setting `size_specific_data` as an edited property rebuilds fitted
  convex hulls (`scripts/gc_fix_collision.py`).
- **Settings live on the placed component, not the asset:** `damage_threshold` (index = level − 1) and
  `damage_propagation_data.enabled = True`. With propagation off, every hit's impulse reaches every
  piece and the collection breaks all or nothing. This was the cause of the "chain reaction".
- **Materials** need the Geometry Collection usage flag, or the default grid shows.
- **Anchoring.** `FS_AnchorField_Generic` builds a 1 m box where it is spawned; moving or scaling it
  from Python afterwards does nothing. Tile the region, and also call the component's
  `set_anchored_by_box` at run time (`scripts/gc_runtime_init.py`; the Python plugin loads in `-game`).
- **Strength per piece.** Chaos has one threshold per level. `apply_internal_strain(root, point,
  1 cm, 0, 1, amount)` subtracts from the internal strain of the piece whose centre of mass is nearest
  the point, so the table's strengths are applied once at the start of play. Checked: with every piece
  at 0.1 % the same hit brings the whole front down.
- **Not solved:** bars holding a loose chunk. Chaos keeps no bond after a break; it needs joints
  between freed pieces from a C++ module. Meshes are heavy (about 400,000 triangles of concrete for
  one bay); Nanite on the collection is untested. Runs are not identical after contact.
- **Job lists:** write them with `newline="\n"`. A CRLF list made bash pass names ending in `\r`, and
  seven of eight renders came back empty.

## Checks before showing

- The player's views (over the shoulder at 2–4 m, aimed at about 1 m, scoped) rendered in the engine,
  labelled with the renderer, judged before any wide shot.
- Every piece closed; piece count and total volume against the solids' (a drop means lost pieces).
- The standing collection does not move for 4 s untouched; one hit breaks locally; a strength test
  (all pieces weakened) breaks everything.
- A break in the texture has its hollow in the geometry, and the reverse.

## Scripts

Copies of the first slice's working scripts, with its project paths still in them (adapt, do not run
blind): `gc_loader_hda.py`, `gc_import.py`, `gc_import.sh`, `gc_fix_collision.py`,
`gc_runtime_init.py`. The Houdini build of the slice (`slice_plan.py`, `slice_geo.py`,
`slice_build.py`, `slice_wear.py`) is not in the repo: it is the box rebuild described above and is
to be replaced by a stage of the danchi generator.
