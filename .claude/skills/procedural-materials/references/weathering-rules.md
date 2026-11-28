# Weathering by number: a rulebook and a gate

Weathering judged by eye drifts: each round fixes what the last review named and breaks something
else. The remedy is a **rulebook** of numeric rules and a **gate** that measures every weathered
build against it before anyone looks. This file is the method. It holds no asset's numbers.

A complete worked rulebook, with every band, its origin and its revision history, is the danchi
example's: [`examples/danchi/docs/weathering-rules.md`](../../../../examples/danchi/docs/weathering-rules.md)
(painted reinforced-concrete housing in a wet temperate climate, about 110 rules). Its generator and
gate are in `examples/danchi/weathering/generator/`. Read it as an example of the form and as a
source of starting bands for similar materials; do not copy its numbers to a different material or
climate without re-deriving them.

## Measures (asset-independent)

Measure weathering as a change against the same surface with no weathering, in the surface's own
space (metres), not in a rendered picture.

- **Darkening D** = 1 − Y_weathered / Y_clean on albedo luminance. 0 is clean, 0.10 is 10 % darker,
  negative is lighter (washed, efflorescence).
- **Local contrast D_local**: D against the least weathered patch nearby (the worked example uses the
  cleanest 10 cm patch within ±1 m, on 4 cm block means). A uniform darkening of a whole surface gives
  0: it reads as a paint colour, not as weathering.
- **Opacity tiers**, as lower bounds on D or D_local, each about 1.6–2× the one below: T1 trace 0.02,
  T2 faint 0.05, T3 light 0.10, T4 medium 0.18, T5 heavy 0.30, T6 very heavy 0.45. T1 is near the
  threshold of seeing on a pale surface; T4 is a clear stain; T6 a black crust.
- **Scale levels**, in octaves of feature size: macro (4–32 m), mid (1–4 m), micro (0.125–1 m). Below
  that is the material's own texture, which belongs to the tiling sets and is checked on close crops.
- **An age clock** that turns the controls (age, upkeep, years without maintenance) into one exposure
  number the amount tables are indexed by.
- **Planes and layers**: which surfaces count as exposed, sheltered or recessed, and the named layers
  (soiling film, streaks, stains, base band, growth, rust, efflorescence, washed, fading, repaint, wear,
  damage, peeling, cracks). Every rule names the plane and layer it measures.

## What a rule is

One measurable statement with a band, an origin and a scope:

| Field | Content |
|---|---|
| id and group | a stable id; groups that proved useful: amount, opacity, scale, clustering, coherence, gradients, placement, separability, colour, material, damage, growth, edges, metal, texture, peeling, structure, controls, presets |
| measure | exactly what is computed, on which plane and layer, at which grid |
| band | the accepted range, per preset or per exposure value where it varies |
| origin | where the band comes from: **U** a reviewer's note or pick, **P** measured on reference photographs, **L** physics or published literature, **C** a craft estimate to recalibrate |
| binding or info | binding rules fail the build; info rules are reported only |

Rules worth having in every rulebook, whatever the asset:
- **Amount by exposure**: mean tone and the share of surface at or above each opacity tier.
- **Scale**: energy at macro, mid and micro levels, so weathering is neither one wash nor only speckle.
- **Clustering**: the share of each notable layer inside its hotspots (about 80 % on 15–25 % of the area),
  with a non-zero background.
- **Coherence**: layers that share a cause sit together (damp, growth, streak and roughness read one
  field).
- **Placement**: marks start at features (ends of ledges, fixings, low points), never mid-surface.
- **Separability**: each control changes its own layer and little else, in even visible steps.
- **Colour**: dirt is a colour family per cause, inside PBR albedo limits.
- **Texture checks at the player's density**: texel density, no tile period, coarse amounts kept
  (`large-scale-texturing`, checks T0–T3).

## The gate

- A build is one folder of maps in surface space (darkening, one map per layer, surface classes,
  sources, edges) plus the configuration that made it.
- The gate computes every rule and writes a report. **A build is accepted only when every binding rule
  passes, and only accepted builds are shown.**
- Series checks compare builds: a preset series must be ordered, a control sweep must be monotonic and
  evenly stepped.
- The gate runs in the pipeline on every build. A check that nothing runs is advice.

## Keeping it honest

- **Never loosen a rule to make a build pass.** Fix the generator, or change the rule for a stated
  reason.
- **Every change to a rule is logged** in a revisions section: the old band, the new one, the evidence.
- **Calibrate on reference.** Bands with origin C are placeholders; replace them with P (measured on
  20 or more photographs of the real material) or U (a reviewer's A/B picks) as soon as possible.
- **Rules are per material and climate.** Paint over concrete on a wet coast, bare metal panels in a
  dry or airless setting, and timber each need their own amount tables, colour families and failure
  order. The measures, the rule form and the gate carry over; the numbers do not.
- **A rule belongs to the asset's project**, beside its generator. A skill keeps the method.

## Starting a rulebook for a new asset family

1. List the planes and the layers the material really shows (reference first).
2. Write the age clock and three to five presets that span new to derelict.
3. Fill the amount tables from measured photographs at each preset.
4. Add placement and coherence rules from what the photographs show recurring (count it).
5. Build the gate before the generator is tuned, and run it on the first output.
6. Review only accepted builds; turn each review note into a rule or a revision.
