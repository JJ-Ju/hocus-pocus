# Danchi weathering by rule

The round-7 danchi building weathered in facade space and checked against the rulebook in
`scripts/weathering/` (rendered as `.claude/skills/procedural-materials/references/weathering-rules.md`).
A build is shown for review only when the gate accepts it.

## Data

The scripts read the round-7 building as facade planes at 50 px per metre: `WX_DATA` (default
`./data`) holds `real/clean_{S,W,N}.npz` (albedo, depth, position, normal, class per pixel) and
`out/elev_r7/` (the capture conventions, frames and building plan). They are not committed: the
planes are about 0.4 GB each. Regenerate them with hython from the round-7 hip:

```
hython elevation_capture.py <WX_DATA>/out/elev_r7 clean,clean_dressed
hython export_building.py <WX_DATA>/out/elev_r7
hython clean_to_npz.py <WX_DATA>/out/elev_r7 <WX_DATA>/real
```

`elevation_capture.py` renders Karma orthographic elevations of the asset at exactly 50 px per
metre (set `WX_HIP` to the round-7 hip if it is not at `examples/danchi/work/danchi_v007.hiplc`).

The coat set the material terms and close-ups read is in `examples/danchi/tex/round_e/`
(`WX_TEX`).

## Running

```
python -I run_real.py <out_dir> <preset> [--seed N] [--override layer=value ...] [--gains gs,ga,k]
python -I ../../../scripts/weathering/weather_gate.py check <out_dir> --json <out_dir>/gate.json
./runset_real.sh <tag>                  # the seven preset builds, four at a time, each gated
./sweeps_all.sh <tag> <gs,ga,k>         # streaks, damage, grime, stain-field sweeps at fixed gains
./sweep_grime_fine.sh <tag> <gs,ga,k>   # grime at 0.1-0.6, the range the rules accept
python -I pipeline_g.py <tag> [N]       # round G: presets, then the six sweeps at Typical's gains, N builds at a time
python -I pipeline_h.py <tag> [N]       # round H: presets with matched seeds, then six sweeps (rust its own; no damage)
python -I pipeline_i.py <tag> [N]       # round I: presets, then the rust, streak and growth sweeps
python -I render_review.py <jobs.json>  # review images: the engine-mirror composite or the 50 px/m sheet of a build
python -I pipeline_j.py <tag> [N]       # round J: as round I, and every build's texture checks (batch_j.py) must pass too
python -I ../../../scripts/weathering/weather_gate.py texture <out_dir> --json <out_dir>/texcheck.json   # T0-T3, P3, R7c
python -I render_player_j.py <out_dir> <dir> [view ...]   # player views at 1:1: 1 m on 4K, 2 m and 8 m on 1080p
python -I pipeline_k.py <tag> [N]       # round K: presets, and the rust sweep as soon as Typical's gains are solved
python -I render_player_k.py <build_dir> <out_dir> [--spec view,...] [view ...]   # round K: player views; --spec adds the sheen's sky-reflection pair
python -I pipeline_l.py <tag> [N]       # round L: presets, Decayed and the years-vacant steps, and the rust control on its curve
python -I pipeline_m.py <tag> [N]       # round M: presets, the rust control on its curve, and rust 1.25 alone (no Decayed)
python -I pipeline_n.py <tag> [N] [base]  # round N: Decayed and the years-vacant steps (+5, +10) over round M's accepted builds
python -I pipeline_o.py <tag> [N] [base]  # round O: as round N with the structural damage, plus Decayed at corrosion 0.5 and 1 (sea air)
```

`pipeline_k.py` reads `real/<tag>_slots.txt`, when present, as the number of builds at once, so two pipelines can share
the machine (four builds of about 10 GB each at most).

Run them from this folder. Builds go to `$WX_OUT` (default `./builds`, not committed); use the gains
Typical solved for (`meta.json`, `gains`) so a sweep changes only its control.

Presets: `new` (0 years), `kept` (10 years, upkeep 1.0), `typical` (35 years, upkeep 0.9, the
default), `worn` (35 years, upkeep 0.5), `derelict` (45 years, upkeep 0.12). A build writes one
`<plane>.npz` per facade plane (darkening, each layer's own map, classes, sources, edges, joints,
the material field, clean and weathered albedo), `meta.json` (config, solved gains, coverage,
targets), lit JPG previews, and 1 m close-ups at 1 mm per pixel (`closeup_<plane>_<spot>`).

`crop_capture.py` (hython) renders the geometry of review crops at their own density (classes, albedo,
normal) for the compositor. `entry_images.py` cuts the review images (lit elevations at 2/5 scale and 1:1 crops at fixed
places). `real_planes.py` turns the captures into planes with their features: tops, sill ends,
corner heads, fixings, shelter, flow starts at depth steps, and the construction joints on the
solid walls. `run_proto.py` holds the build loop and the stand-in planes (`facade_synth.py`) used
for fast iteration.

## Accepted builds, round O

Rulebook 1.12 (round O), 108 rules. Round O adds structural damage for the vacant years (`wx_struct.py`): cracks along
the bars, fallen cover with the bars showing, rust bleeding from both. It acts on vacant years only (New to Derelict
are round M's builds; on the gable at Derelict all 60 saved arrays equal round N's generator's). Accepted in
pipeline 109, each through the gate (85 single-building rules), the texture checks and the structure rules
(`gate_o.py`): Derelict + 5, Derelict + 10, Decayed, and Decayed at corrosion 0.5 and 1.0. The years-vacant series
(Y1, Y2), S1 over 0 / 5 / 10 / 25 years and S7 over the three corrosion settings are accepted.

The evidence (`docs/redesign/research/weathering-decayed-photo-refs.md`, 48 photos; `weathering-damage-gaps.md`):
inland blocks 15 to 55 years empty show no exposed bar on walls or slab edges; they lose concrete at the roof parapet
(10-30 % of the run) and carry rust stain bands on slab edges. Hashima, in sea spray, is the harsh end: slab edges
10-35 % broken, gallery parapets 30-70 % with the bar grid showing, open walls mostly whole. So the default
(`corrosion` 0) is the inland block and `--corrosion 1` is sea air; between them a build is held inside the two ends'
envelope and between the two ends' builds.

The generator: a plan of the bars as built (a mesh at 0.2 m in walls and parapets, an edge bar along every slab edge,
top, sill and jamb), each 0.1 m of bar with a cover depth and a wetness, and from them the vacant year its cover
cracks and the year it falls (carbonation, or chloride in sea air, reaches the bar after (cover / k) squared years;
then it rusts while wet). The plan is saved with the build (`struct_<plane>.pkl.gz`) and drawn from vectors at any
pixel density, so the fine stage draws the same breaks at 5 mm a pixel that the gate measures at 20 mm. Clocks are
fixed, so a later year only adds. A break's floor is darker and browner than the wall and soaks up rust with age; its
bars are dark, swollen and a little out of line; rust comes down in tongues below an exposed bar and soaks in round a
cracked edge bar.

The rules: S1 a later year keeps what an earlier year lost; S2 fallen length by member inside the photo bands; S3 a
bar shows only where its cover has fallen, and fallen cover shows its bar; S4 the largest break; S5 the open wall
holds; S6 inland, slab edges are stained more often than broken; S7 harder air never means less loss. Fallen cover is
left out of the wall A1-A3, D1, G5, G7 and R6 measure, as flakes and chips are. The paint layer is not re-solved
round the new cracks (doing so moved flakes over the whole wall).

| Fallen, south / north, % | + 5 | + 10 | Decayed | corrosion 0.5 | corrosion 1 |
|---|---|---|---|---|---|
| Slab edges (length) | 0.0 / 0.0 | 0.0 / 0.1 | 3.1 / 3.5 | 10.2 / 9.9 | 36.4 / 36.3 |
| Roof parapet tops (length) | 0.0 / 0.0 | 0.1 / 0.3 | 10.1 / 11.4 | 16.6 / 18.5 | 40.5 / 42.2 |
| Balcony and gallery parapet tops (length) | 0.0 / 0.0 | 0.0 / 0.0 | 1.3 / 1.3 | 6.8 / 6.5 | 32.1 / 31.4 |
| Parapet faces (bar length) | 0.0 / 0.0 | 0.0 / 0.0 | 0.4 / 0.3 | 2.3 / 1.3 | 21.8 / 16.2 |
| Open walls (bar length) | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 | 1.7 / 1.3 |
| Slab edges stained | 0.0 / 0.1 | 0.6 / 0.6 | 10.0 / 9.4 | 20.7 / 19.0 | 58.2 / 56.2 |
| Largest break off the roof, m | 0 / 0 | 0.13 / 0.16 | 0.44 / 0.36 | 0.69 / 0.61 | 1.69 / 2.15 |

Known weak points: the bar mesh keeps its 0.2 m grid; paint runs right up to a break's edge (no ring of lifted paint);
slab soffits, where most exposed bar belongs, are not among the planes; the silhouette does not change (missing
chunks are geometry); the rates are tuned to the photo bands; the sea-air end rests on 7 photos of one island; the
images are the numpy engine mirror, not an engine.

## Accepted builds, round N

Rulebook 1.11 (round N), 101 rules. Round N adds Decayed (Derelict left vacant for 25 years) and the years-vacant control
between them (Derelict + 5, + 10). Everything new acts only on vacant years: New to Derelict and the rust control are
round M's builds (pipeline 103), bit-identical at zero years, re-checked under the changed rule measures and not rebuilt.
Accepted in pipeline 106, each through the gate (85 single-building rules) and the texture checks: Derelict + 5,
Derelict + 10, Decayed; the years-vacant series (Y1, Y2) over 0 / 5 / 10 / 25 years is accepted.

After the first review page (pipeline 105) the user found dark areas, streaks and growth fading between 10 years and
Decayed. Each build had solved its own gain for streaks and stains (0.47 / 1.03 / 1.53 / 0.47), so marks were three
times stronger at 10 years than at Decayed. A years-vacant build now keeps the gain its preset solved
(`run_real.py --accent-from <the preset's build>`, which `pipeline_n.py` passes), and rule Y2 compares the steps place
by place: on wall painted at both steps, at most 5 % of the darkest 15 % may lighten by more than 0.05, and the streak
and stain layers may not weaken. What is left under that limit is growth: a few colonies change place between steps.

The generator: dirt rises toward a ceiling over decades and growth follows the years; flakes re-weather by the years
they have been open (dirt in the concrete's texture, growth, rust that soaks in; the older coat on a 5-year clock);
added streaks go to the vertical lines; growth collects at the feet of inside corners and recesses, each foot on its
own clock; on the open wall fine marks merge while deposit settles more in inside corners, at seam crossings, at the
foot and under the top; a thick deposit's colour levels off toward a dark neutral.

The rules (each with its evidence in the rulebook's revisions): zone floors on the deposit ratio
k = ln(1 - D_zone) / ln(1 - D_wall) and growth on the hazard ratio; years-vacant entries judged between Derelict's and
Decayed's rows; C3 counted at the layer's own 90th percentile; A2 and D1 count a 4 m cell from a quarter measured
(flakes are masked out, and at one half Decayed's south front kept 19 of 180 cells); E1 compares the unit bays beside
a stair core about their own mean; T3 split into painted cells, flaked cells (summed luminance) and 6 cm blocks.

| | Derelict | + 5 | + 10 | Decayed (+ 25) |
|---|---|---|---|---|
| D1, 4 m cells, south / north | 0.31 / 0.33 | 0.31 / 0.33 | 0.32 / 0.32 | 0.33 / 0.31 |
| E1 bay to bay, north | 0.53 | 0.41 | 0.40 | 0.34 |
| G7 growth at corner feet, north (-ln ratio) | 3.5 | 3.5 | 3.5 | 2.8 |
| F5 growth at top corners, north (-ln ratio) | 2.6 | 3.3 | 3.1 | 2.2 |
| M1 light growth, b* per 0.1 D | 3.05 | 2.93 | 2.69 | 2.75 |
| N5 drip edges, b* | 3.07 | 3.21 | 3.25 | 3.21 |
| Y2 dark wall that lightens by the next step, worst plane | - | 2.0 % | 3.0 % | 4.0 % |

Known weak points: young growth is soft patches without crusts or rims; the north foot's dark spires go soft with the
vacant years; the structure (cracks, spalls, railings, glass) is still Derelict's. Research:
`docs/redesign/research/decayed-facade-evidence.md`.

## Accepted builds, round M

Rulebook 1.10 (round M), 100 rules; no rule's measure or band changed. A fix round on round L's review page: the bars'
coat failure is placed as bites of uneven depth from each edge instead of an even outline (R12c: 86 % of the edge rust
in the outer quarters at Derelict, 81 % at rust 1.0 and 1.25, was 99 %; the floor is 70 %), the walkway groove's crack is
a zigzag (N6's path: 0.8 / 1.56 / 1.56 mm off line and 16 / 15 / 14 direction changes per 10 cm at Typical / Worn /
Derelict), and the rooftop tank and the roof-edge band are drawn at the fine grid with runs in clusters (A7 on the south
front at Derelict: the tank 0.94x and the band 0.84x the wall's colour change). The amounts decided at 50 px/m are
unchanged for the bars and the crack; the tank and the band were regenerated, so every build was rebuilt. Accepted
presets: New, Kept, Typical, Worn, Derelict (pipeline 103, every one through the gate and the texture checks). Decayed
and the years-vacant steps were not built this round.

At Typical's solved gains (1.9599,1.2530,0.7089):

| Control | Accepted steps | Rejected steps | Series |
|---|---|---|---|
| rust, on its curve (the control's 0-1.0 set rust 0, 0.25, 0.38, 0.51, 0.75, 1) | 0, 0.2, 0.4, 0.6, 0.8, 1 | none | accepted |

Rust 1.25 (past the control's top, the extreme look) was built alone and accepted.

After the round's review (every question passed) one small change followed the user's note on Rust 1.25: as a bar
loses its last paint, the paint left down its middle breaks into shorter pieces and a few small flakes stay near the
edges (`EDGE_MIX` in `wx_hires.py`, the close-up stage only). R12c, R7c and R8c were re-run on the twelve builds and pass
(R12c: 86 % at Derelict, 81 % at rust 1.0 and 1.25). The review's three-balcony views had been drawn without their
200 px/m capture (half the bars came from the 50 px/m map as grey blocks); they were re-rendered with it.

## Accepted builds, round L

Rulebook 1.9 (round L), 100 rules. New this round: the coat fails along the bars' edges and shows steel before rust builds (R12; R12c at the player's 1 m view; Derelict's uprights 48 % paint, 30 % exposed steel, 26 % rust by area), the top rail's top rusts along its length from Worn (R10), runs are narrower and read by their opacity (R8), every exterior surface weathers, the rooftop FRP tank and its stand included (A7), the top ends are at least as dirty as the wall (F6), the walkway groove's crack is jagged locally and straight overall (N6's path), and a years-vacant control with Decayed = Derelict + 25 years (Y1, Y3). Accepted presets: New, Kept, Typical, Worn, Derelict (pipeline 102, every one through the gate and the texture checks). After the pipeline three checks were corrected without changing anything drawn, and every build re-checked (patches `_patch_l22.py`-`_patch_l25.py` in the round's scratch, recorded as revisions): R3 read the tank's rusting stand as railing panels and, since the arris rust came in, no longer counted the rust at the feet; R7c read rust as bare metal from rust 1.0, where the arris rust covers the rust patches' metal rims; N6's crack-path clause never ran (the groove's direction did not reach the check; N6 now fails when it cannot measure the path). Decayed and Derelict + 5 and + 10 years were built and held back (`docs/redesign/research/decayed-preset-evaluation.md` action 3): past Derelict the rules that compare a zone with the open wall as a ratio saturate as the wall nears the dirt's own darkness, growth stops at the E 27.1 anchor, and the vacant steps are judged by Derelict's own bands.

At Typical's solved gains (1.9599,1.2530,0.7089):

| Control | Accepted steps | Rejected steps | Series |
|---|---|---|---|
| rust, on its curve (the control's 0-1.0 set rust 0, 0.25, 0.38, 0.51, 0.75, 1) | 0, 0.2, 0.4, 0.6, 0.8, 1 | none | accepted (L3: coverage x1.73, x1.65, x1.89, x1.39 per step) |

On even steps (rust 0-1.25 in 0.25: 0, 0.25, 0.5, 0.75, 1, 1.25) every step passed but the series failed L1 and L3: the coat's failure along the edges falls mostly between rust 0.25 and 0.75, so the first step jumped and the last barely moved. The control now follows a curve (`controls.rust` in the rulebook); the presets keep their own amounts. A curve up to rust 1.25 failed R4 (from 0.75, its last step's new rust continued along the flow at 0.654 against 0.70), so the control ends at rust 1.0, the standards' worst class; years vacant carry rust past it. The rust 1.25 build passed every single-building rule and the texture checks and is shown on its own as Decayed's rust.

## Accepted builds, round K

Rulebook 1.8 (round K), 94 rules. New this round: rust runs down the bars as a share of each bar (R8) and reads at the
player's 1 m view (R8c), the Ts rust first at their underside corners (R3's T clause), the top rails rust along the drip
line, then the face, then the top (R10), exposed metal is tarnished (R7c's colour clause), the sheen on dense dark scale
is a material mask, never a colour (R11), flakes and breaks stay on their own surface across a depth step (P4) and the
walkway groove's lips, floor and crack are respected (N6). Accepted presets: New, Kept, Typical, Worn, Derelict
(pipeline 101, every one through the gate and the texture checks). Pipelines 99 and 100 found three bugs and two gaps,
fixed before anything was shown (patches `_patch_k11.py`-`_patch_k15.py` in the round's scratch, recorded as
revisions): the rust's alpha was clipped at 0.92, so round J's opaque dark scale never showed; the line where a balcony
front hides the wall behind it counted as an arris, so chips were stamped on both; R4 did not count a T's corners as
where rust starts; the bottom rail's wetness sat below the research's 1.8, so the rails' rust grew by new spots rather
than lengthening (R4); and the gains solver could not trade accent for film when B1's T5 band was thin.

At Typical's solved gains (1.9599,1.2530,0.7089):

| Control | Accepted steps | Rejected steps | Series |
|---|---|---|---|
| rust | 0, 0.25, 0.5, 0.75, 1.0 | none | accepted (R4: the rails' mean rusted run 11 / 17 / 23 / 45 cm at 0.25 / 0.5 / 0.75 / 1.0) |

The streak and growth controls were not swept this round; round J's results for them stand.

## Accepted builds, round J

Rulebook 1.7 (round J), 89 rules. New this round: paint failure in the ISO 4628-5 amounts (P1-P3), rust down the uprights, dark and bright rust and bare metal (R7-R9), Derelict's top band and corners (F5), inside corners and recess faces (G7), coat chroma (J1b), concrete voids, flecks and pits (J3) and on-screen magnification (T0). Accepted presets: New, Kept, Typical, Worn, Derelict (pipeline 98, every one through the gate and the texture checks). After the pipeline, three measures were corrected without changing the generator (R8 measures each run from the joint's lower end over 1-2 px holes in the captured steel; R7c counts rims on the edge that borders painted steel; the texture checks read the crop captures), and every build was re-gated rather than rebuilt; the revisions carry the numbers.

At Typical's solved gains (1.9599,1.3406,0.6229):

| Control | Accepted steps | Rejected steps | Series |
|---|---|---|---|
| rust | 0.25, 0.5, 0.75 | 0 (series R4 on the first step from no rust: R3's onset puts rust on the top rail's upper face, which R4's first step cannot count; a rule question); 1.0 (R7c: heavy rust lacks rims where it meets paint) | accepted |
| streaks | 0 | 0.25 (H4); 0.5 (G5); 0.75 (D1, E1, G5, T3); 1.0 (C3, D1, H1, G6, H6, G7, T3) | failed L4 |
| growth | 0.25 | 0 (B2); 0.5 (G5, M3); 0.75 (E1, G5); 1.0 (B2, C3, E1, F1, G4, G5, M1) | one step |

## Accepted builds, round I

Rulebook 1.6 (round I), 78 rules. New this round: the texture stage (tiling detail revealed by the masks, checked by T1-T3), marks that grow in area with each preset (L5), streaks in the vertical lines (H6), one organic colour continuum in its own growth layer (I4-I6), and rust by water flow (R3-R6). Accepted presets: New, Kept, Typical, Worn, Derelict. Seeds were not rebuilt (round H: the same state). The round's review page shows the presets and the rust control; the streak and growth controls fail at their upper steps (below) and wait for the next round.

At Typical's solved gains (2.1024,1.3406,0.8365):

| Control | Accepted steps | Rejected steps | Series |
|---|---|---|---|
| rust | 0.25, 0.5, 0.75, 1 | 0 (B2) | accepted |
| streaks | 0, 0.5 | 0.25 (H4); 0.75 (D1); 1.0 (C3, D1, H6) | failed L4 |
| growth | 0, 0.25 | 0.5 (B2, G5, M3); 0.75 (G5); 1.0 (B2, C3, E1, F1, G4, G5, M1) | accepted (two steps) |

## Accepted builds, round H

Rulebook 1.5 (round H), 68 rules. The presets follow the user's rename through the soiling clock: Typical (35 years, upkeep 0.9) has round G's Kept look, Worn round G's Typical, Derelict (45 years, upkeep 0.12, was Neglected) round G's Worn, and Kept (10 years, upkeep 1.0) is new, halfway from New. Accepted presets: New, Kept, Typical, Worn, Derelict. Typical seeds 2-6 are matched to seed 1 (A5); accepted seeds: 1, 6 (rejected: seed 2 G6; seed 3 G6; seed 4 F1; seed 5 C3). Damage has no sweep this round (the user asked for the other areas first); rust is its own control.

At Typical's solved gains (2.0538, 0.9861, 0.6411):

| Control | Accepted steps | Rejected steps | Series |
|---|---|---|---|
| rust | 0-1 | none | accepted |
| growth | 0-0.25 | 0.5 (M2); 0.75 (G5); 1.0 (B2, C3, E1, G5, M1) | accepted, but two steps: not reviewed |
| stain fields | 0-0.5 | 0.75 (C3, E1, I3); 1.0 (A3, C3, D1, G6, I3) | accepted |
| edges | 0-1 | none | accepted |
| grime | 0.2-0.6 | 0.1 (B3, G5); 0.3 (B2) | failed L3: not reviewed |
| streaks | 0.25-0.75 | 0 (B2); 1.0 (C3, H1) | accepted |

## Accepted builds, round G

Rulebook 1.4 (round G), 61 rules. The presets, the Typical seeds and each control sweep's steps listed as accepted passed every single-building rule; the accepted presets passed A4 together. A sweep is reviewed only when its accepted steps also pass its series rules (L1-L4, K2 for damage, M5 and M8 for growth); grime and growth did not. Rejected preset: Neglected (C3, D1).

At Typical's solved gains (2.4478, 0.7312, 0.6851):

| Control | Accepted steps | Rejected steps | Series |
|---|---|---|---|
| streaks | 0.25-1.0 | 0 (B2) | accepted |
| damage | 0-0.75 | 1.0 (M1) | accepted |
| grime | 0.2-0.5 | 0.1 (B2, B3, G5, I3); 0.6 (F3) | failed L3 (uneven cover steps): not reviewed |
| stain fields | 0-0.75 | 1.0 (C3, G6) | accepted |
| growth | 0-0.5 | 0.75 (M3); 1.0 (B2, C3, M1) | failed M8: not reviewed |
| edges | 0-1.0 | none | accepted |

Growth is time unattended: 3.7, 5.9, 10.2 and 22 years at 0.25-1.0. Damage carries cracks and rail rust with it.

## Accepted builds, round F

Rulebook 1.2. All 30 single-building rules passed on New, Kept, Typical (seeds 1-3), Worn and
Neglected; the presets passed A4 and each control sweep passed L1, L2 (and K2 for damage) over
the steps it shows. The steps the gate accepts, at Typical's solved gains:

| Control | Accepted | Rejected |
|---|---|---|
| streaks | 0-1 | none |
| edge damage | 0-1 | none |
| grime (soiling) | 0.3-0.5 | 0.1, 0.2 (B3 flat tint), 0.6 (F3 darker base); on the coarse sweep 0 (A2, D1), 0.75 (D1, F3), 1 (D1, F1, F3) |
| stain fields | 0.25-1 | 0 (C3, G4) |

Damage is nested, so a review crop at one place shows the control's progression: the pier
between two windows on the south front (x 923-1323, y 905-1105 at 50 px/m).
