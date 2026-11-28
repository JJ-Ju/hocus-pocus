---
name: procedural-destruction
description: Make a procedurally generated asset breakable in a game engine — closed structural solids with reinforcement taken from the generator, pre-damage carved from the weathering plan, fracture into pieces that keep their names across variants, per-piece strength, old breaks that look old, and the route into Unreal 5 Chaos (Houdini Engine Geometry Collections, anchoring, local breaking, strength per piece). Use when an asset must be damaged or torn down at run time, when pre-damaged set pieces are needed, or when a Geometry Collection bursts, falls whole or ignores its settings.
---

# Breakable assets: from the generator to the engine

How to give a generated asset real structure and take it into a physics engine so that a hit breaks
it locally and believably. Houdini node behaviour here was checked in 22.0.466 and the Unreal
findings in 5.8, each by test or in the engine source. One worked example exists, with its scripts
and an account of its mistakes: `examples/danchi/destruction/` and
`examples/danchi/docs/destruction-slice.md`.

**Status: young.** This skill comes from one end-to-end slice, not from research across studios. The
engine findings are solid; the art side is not proven. Treat the method as a starting point and add
researched practice (pre-fracture conventions, performance limits, how shipped games author
destructible structures) before relying on it.

Destruction does not lower the art bar. A breakable asset is first a good asset: build it with
`procedural-assets` (golden piece first, judged from the player's camera), `procedural-materials`,
`procedural-mesh-damage` and `large-scale-texturing`, then add the stages below.

## Principles

1. **Destruction is a stage of the generator.** It consumes the generator's pieces, UVs, materials and
   attributes. If those pieces are not closed solids, add a solids output to the generator. Never
   rebuild the asset from primitives beside it: the surfacing, kit pieces and damage variants are lost
   and the result is a blockout with paint.
2. **Keep the source engine-neutral.** Solids, pieces, reinforcement, strengths and what is held are
   described without engine terms; each engine gets an adapter.
3. **What the texture shows broken is broken in the geometry**, and the reverse. Pre-damage is carved
   from the same plan that paints it.
4. **Faces have an age.** A face broken long ago is weathered; a face that opens in play is fresh.
5. **Judge at the player's camera first.** A wide shot of pieces falling proves the pipeline, not the
   asset.

## The stages

| Stage | What it does | Carrier |
|---|---|---|
| Description | members (solids), openings, reinforcement rules, fitting rules, the damage plan, what is held | one data file per unit of the asset; no engine facts |
| Solids | closed solids from the generator's pieces, edges treated as the kit treats them | geometry, prim groups for chipped faces |
| Pre-damage | material already lost: a Boolean cutter built from the damage plan's depth map | prim group on the carved faces |
| Fracture | the whole cast body cut at once by fixed seeds; cuts wander | prim `name` per piece |
| Reinforcement and fittings | each bar split among the pieces it is cast in; brittle fittings (glass, board) as weak shards | the owning piece's `name` |
| Table | per piece: mass, centre of mass, strength as a share of the material's, held or not | a data file beside the geometry |
| Engine adapter | import, collision, settings, run-time strength | per engine |

Rules that held up:
- **Fracture a monolithic body as one**, not member by member. Cut per member, no piece crosses a
  joint, no link crosses one in the physics either, and each member falls on its own.
- **Fixed seeds per member box**, so every variant (intact, worn, pre-damaged) is cut into the same
  pieces and a piece keeps its name.
- **Brittle solids do not break along planes.** Cut the solid on a grid (6 cm worked), warp it with a
  noise, run `voronoifracture`, warp back, then add interior detail (`rbdinteriordetail`, detail size
  5 cm; at 7 cm seams showed on flat outer faces).
- **Reinforcement is not a body of its own.** A bar as a separate piece inside its concrete makes the
  collection burst. Each stretch belongs to the piece it is cast in and runs a short stub (2–7 cm) into
  the next, which shows when that piece breaks away.
- **Per-piece strength comes from the damage plan**: less where cover is cracked, less again where it
  has fallen. Brittle fittings get a small share (under 1 % for glass against concrete).
- **Aged faces carry data, not colour.** Write per-point amounts (growth, stain, dirt) scaled by the
  years the face has stood open; the engine's material turns them into colour. Faces carved before play
  and faces left by a piece already gone are aged; interior faces are not.
- **Where no structural plan exists**, read the carve from the texture's own height map so geometry
  and texture agree.

## Houdini traps (22.0.466)

- Polygons wind clockwise seen from outside. A box built the other way makes Booleans keep the wrong
  side and volumes negative.
- `voronoifracture` and `attribwrangle` have no verbs: cook nodes fed by `stash`.
- The fracture now and then returns a piece missing one cut face (seen at a seed inside an opening). It
  reads as negative volume; a sliver filter then drops the piece and leaves a hole. Close each member's
  pieces with `polyfill` before measuring, and compare piece count and total volume with the solid's.
- Divide's "remove shared edges" as a way to join flat faces tore holes in large faces. It is not a
  reduction step.
- Point colour and translucent materials do reach a Chaos Geometry Collection through Houdini Engine.
  The cut faces of a pane need their own nearly clear material, or seams show through whole glass.

## Unreal 5.8 Chaos: what makes it behave

- **Import.** Python cannot build a Geometry Collection from meshes; Houdini Engine can. A loader HDA
  packs pieces by `name` and sets `unreal_gc_piece`; the import runs in `UnrealEditor-Cmd
  -run=pythonscript`. The process dies on a Slate assertion after the bake; the assets are saved.
- **Re-import replaces nothing by itself.** A changed `.hdalc` does not replace the imported loader, and
  a bake does not replace an existing collection (it fails silently). Delete both first and check the
  asset's file time, or every later test runs on the old asset.
- **Collision.** A baked collection without hull data is switched to box collision, and the boxes of
  interlocking pieces overlap and push each other apart. Setting `size_specific_data` as an edited
  property makes the engine build fitted convex hulls.
- **Settings live on the placed component, not the asset:** `damage_threshold` (index = level − 1) and
  `damage_propagation_data.enabled = True`. With propagation off, every hit's impulse reaches every
  piece and the collection breaks all or nothing.
- **Materials** need the Geometry Collection usage flag, or the default grid shows.
- **Anchoring.** `FS_AnchorField_Generic` builds a 1 m box where it is spawned; moving or scaling it
  from Python afterwards does nothing, so tile the held region. The anchor field alone holds only until
  the first break when propagation is off; also call the component's `set_anchored_by_box` at run time.
  The Python plugin loads in `-game`, so a startup script can do it.
- **Strength per piece.** Chaos has one threshold per level. `apply_internal_strain(root, point, radius,
  0, 1, amount)` subtracts from the internal strain of the piece whose centre of mass is nearest the
  point (radius 1 cm selects one piece), so the table's strengths are applied once at the start of play.
  Check it: with every piece at 0.1 % the same hit must bring everything down.
- **Not solved.** Reinforcement holding a loose piece: Chaos keeps no bond after a break, so it needs
  joints between freed pieces from a C++ module. Mesh weight: Nanite on the collection is untested.
  Runs are not identical after contact.

## Checks before showing

- The player's views rendered in the engine and judged before any wide shot; anything that reads as a
  primitive is labelled a blockout.
- Every piece closed; piece count and total volume against the solid's.
- The standing collection does not move for several seconds untouched; one hit breaks locally; the
  all-pieces-weakened test breaks everything.
- A break in the texture has its hollow in the geometry, and the reverse.

## Worked example

`examples/danchi/destruction/` holds the first slice's Houdini and Unreal scripts as they ran (project
paths in them: adapt, do not run blind). `examples/danchi/docs/destruction-slice.md` says what it
built, what it got wrong and what is open. The slice was built from primitives beside its generator,
which is the first principle above learned the hard way.
