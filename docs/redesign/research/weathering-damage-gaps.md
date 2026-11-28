# Structural damage for Decayed: filling the gaps (round O research)

Prepared 2026-11-18. It fills the gaps listed in rH §7 ("Not found") and rD §6, and does not repeat them.
- **rH** = `docs/redesign/research/weathering-structural-damage.md` (round H; K12-K21)
- **rD** = `docs/redesign/research/decayed-preset-evaluation.md`
- **skill** = `.claude/skills/procedural-mesh-damage/SKILL.md`

**Subject:** a 1960s-70s wall-type RC danchi, about 70 years old: 45 years of neglected use, then 25 years vacant. Inland temperate Japan.

**Tags**
- **[S]**: I read the page or PDF myself in this session.
- **[S/2]**: a search snippet, or a value quoted second-hand.
- **[I]**: my inference or arithmetic.

Sources are numbered **B1-B20** (building) and **G1-G18** (games), listed in §13. Each number is also labelled **measured** (on a real building) or **guidance** (a design rule, a repair allowance, an estimate).


---

## 0. The short version

**What changes the plan**
1. **The soffit, not the wall, is where the bars are.**
   - In a 1975 five-storey wall-type block at 46 years, the balcony slab's *bottom* bars had 28.9 ± 11.9 mm of cover, against carbonation of 32.4 ± 10.2 mm [S, B1, measured].
   - The outer wall had 51.5 ± 14.5 mm of cover against 18.8 ± 10.2 mm of carbonation.
   - The slab top had 51.9 ± 10.1 mm of cover.
2. **Water decides which carbonated bars actually rot.**
   - In 21 buildings about 50 years old, bar corrosion of grade 4-5 (section loss) occurred only where all three held: rain reached the concrete, cover was ≤30 mm, and less than 10 mm of uncarbonated concrete was left over the bar [S, B4, measured].
   - Sheltered spots stayed at grade ≤3 even where carbonation was past the bar.
3. **Once a member cracks, it goes fast.**
   - On Hashima, over two years: 3 % of grade-I members changed visibly, 17 % of grade II, 52 % of grade III, 67 % of grade IV and 70 % of grade V [S, B8, measured].
   - A 75-year-old unmaintained tower shed about 200 flakes a year, mostly 5-10 cm across [S, B6, measured].
4. **What falls is small, and it lands close.**
   - Measured fallen pieces: 9 × 7 × 4 cm to 50 × 15 × 3 cm, and 0.17-5 kg [S, B9, B10].
   - Debris lands mostly within 0.15 × the building's height of the wall [S, B6].
5. **Slabs hold even when their bars are nearly gone.** On Hashima, no slab was holed except in one 1916 building [S, B7]. Collapse is a story option, not a default.

**Games, in one line.** Studios keep the intact module and add damage on top:
- Fallout 4 [S, G2]: damage overlay pieces, and wall holes split into half-variants.
- Frostbite [S, G1]: detail meshes plus a coarse projected mask.
- CryEngine [S, G3]: edge decals that hide the cut seam.
- THE FINALS [S, G8]: pre-fractured, watertight pieces.

---

## PART 1: THE BUILDING

### 1. Spalls from bar corrosion (爆裂): sizes, depth, counts, exposed bar

**Measured: sizes of fallen or spalled pieces**

| Case | Size | Mass | Member, age | Source |
|---|---|---|---|---|
| Osaka market, sunshade beam, 6 m up | 24 × 14 × 9 cm and 9 × 7 × 4 cm | 1.4 kg and 0.17 kg | RC beam top; cause given as rainwater; age not stated | [S, B9] |
| Itoman school, external stair wall | 50 × 15 × 3 cm | about 5 kg | built 1988, about 37 years old; bar corrosion cracked the concrete, it lifted, then fell; coastal | [S, B10] |
| Shime derrick (Fukuoka, 1943, unmaintained) | read from the paper's Fig. 5, about 270 flakes collected: ~93 at ≤5 cm, ~93 at 5-10 cm, ~51 at 11-15 cm, ~26 at 16-20 cm, ~9 at 21-30 cm, ~1 at 31-35 cm; the authors give "around 10 cm in diameter" | — | columns and beams; spalls only where cover <25 mm | [S, B6]; the bin counts are my reading of a bar chart [I] |
| Hashima No. 65, sizes of the changes in 2018-20 | small ≤200 cm² (columns) or ≤300 cm² (beams); medium 200-1,200 or 300-1,500 cm²; large above that | — | 1945-58 RC, marine, vacant since 1974 | [S, B8] |

**Depth.**
- Pieces are 3-9 cm thick [S, B9, B10].
- Spalls happen where cover is under 25 mm [S, B6]. A spall therefore goes down to the bar: cover plus half the bar diameter, so about 15-45 mm on soffits [I].
- No survey gave depth distributions for balcony noses. **Not found.**

**Counts per length or area.**
- No Japanese count of spalls per 100 m of slab edge was found.
  - Searched: 爆裂 補修 寸法 バルコニー 先端; 鉄筋露出 箇所; 劣化調査報告書.
  - Municipal reports were either image-only or gave no counts.
- The closest per-length figure is a US 59-storey tower about 10 years old (not comparable). A visual survey found 31 distressed slab-edge locations on about 2.8 km of exposed slab edge, i.e. ~1.1 per 100 m [S/2, B16; I for the ratio]. More than 85 % of the edges sampled had inadequate cover.
- Guidance, UK 1960s-70s council blocks, from a 2020 repair estimate [S, B14]:
  - Concrete repairs are priced at **2 %** of the exposed concrete area (soffits; walls, parapets, banding), and **5 %** on the worst block.
  - Spalling was found at walkway soffits and parapets, exposed slab edges, downstand beams over windows, and roof parapets.
  - These are the surveyor's allowances, not counts.

**Exposed bar per spot.**
- No measured length was found. **Not found.**
- Photographs show two scales [S, B7, B6; I for the reading]:
  - Hashima corridor and room soffits: whole bottom-bar grids exposed over a large part of a ceiling bay.
  - The Shime derrick: a vertical run of bars about 1 m tall.

**For Decayed this means:**
- Spall outlines follow a long-tailed size law: median equivalent diameter about 8 cm, 90th percentile about 20 cm, largest single piece 35-50 cm [I←B6, B8, B10].
- Merged soffit patches may reach 0.15-0.5 m² (Hashima "large", ≥0.12-0.15 m²) [S, B8].
- Spall depth = local cover + 0.5 × bar diameter, clamped to 15-60 mm.
- Fill K5's 3-10 % from these pieces, not from a few big holes.

### 2. Cover and bar layout in 1955-1975 Japanese public housing

**Design guidance**
- 建築基準法施行令 Art. 79 [S/2, B19; not read verbatim]:
  - floors and non-bearing walls ≥2 cm
  - bearing walls, columns and beams ≥3 cm
  - more where in contact with soil
- UK CP114 (comparison): 1.5 in (40 mm) in exposed external locations [S, B14].
- Smooth round bars (丸鋼, written 9φ, 13φ) were still in use up to the 1970s [S/2, B20]. Older blocks may show smooth bars, not ribbed ones.

**Measured, as built**

| Building | Element | Cover (mm) | Carbonation (mm) | n | Source |
|---|---|---|---|---|---|
| 5-storey wall-type RC housing, Toride, 1975, at 46 years | outer wall, outdoor face | 51.5 ± 14.5 | 18.8 ± 10.2 | 94 | [S, B1] |
| same | wall, indoor face | 40.9 ± 11.6 | 25.4 ± 15.9 | 88 | [S, B1] |
| same | **balcony slab, top** | 51.9 ± 10.1 | 18.4 ± 9.27 | 30 | [S, B1] |
| same | **balcony slab, bottom (soffit)** | **28.9 ± 11.9** | **32.4 ± 10.2** | 30 | [S, B1] |
| H housing, 1965, at 44 years | outdoor south, sprayed mortar | 20 | 35.2 (grade 3 corrosion) | 1 | [S, B4] |
| same | indoor, fair-faced | 54 | 61.2 (grade 1) | 1 | [S, B4] |
| London council blocks (Kentmere House) | downstand beams | 14 (average) | 38 (average) | — | [S, B14] |
| Shime derrick (1943) | columns and beams; the paper's Fig. 6 histogram | spalled bars at 5-25; sound bars at 15-100 | — | about 100 | [S, B6] |

**Why cover goes thin, in the sources**
- The UK report blames variable workmanship and "poor detailing such as drip profiles and asphalt tucks" [S, B14].
- The BRI eave (庇) study of a 1963 apartment block maps corrosion along the eave's bar grid [S, B2]. It gives no pitch.

**Bar pitch and diameter in balcony slabs, slab noses, parapets and drip grooves:** **not found.** These are the UR standard tables (BRI 建築研究資料 No. 210, ch. 9). That PDF has no text layer this session could read. rG's D10-D13 at 200-300 mm stays the working value.

**For Decayed this means:**
- Use one cover field per element, not one for the whole wall:
  - outer wall: mean 50 mm, SD 15 mm
  - balcony soffit: mean 29 mm, SD 12 mm
  - slab top: mean 52 mm, SD 10 mm [S, B1]
- Thin the cover by 10-15 mm in a 0.1-0.2 m strip along drip grooves and at external corners [I←B14].
- Bars show only where cover is under 25-30 mm [S, B4, B6]. So:
  - nearly every exposed grid is on soffits and noses;
  - walls get bars mainly at opening edges and corners.

### 3. Time course once the paint fails and nobody repairs

**Carbonation, measured (√t law)**
- **Re-measured after 30+ years.** Three buildings of 1957-71 were measured at 17-28 years and again at 52-66 years [S, B3].
  - Fair-faced (indoor): 28.9-49.9 mm mean at 52-61 years, about k = 3.7-6.9 mm/√y [I from their values].
  - **Thin paint (lysine), exterior:** 24.6-25.3 mm mean, 28-33.5 mm max, at 66 years: k ≈ 3.1 mm/√y [I].
    - The √t forecast from the earlier painted reading was only slightly high.
    - The authors give thin paint *no* protective credit, because it degrades.
  - **Mortar + paint:** 0-6.7 mm at 52-66 years, barely changed in 30 years. Mortar finishes almost stop carbonation.
  - √t predicted fair-faced concrete closely: 36.4 measured against 34.7 predicted.
- **1963 apartment block, after 50+ years** [S, B2]:
  - outdoor north 39, east 50, west 27 and south 61 mm; south slab soffit 28 mm
  - rain-exposed 46, sheltered 48 mm
  - wall moisture: up to about 7 % by mass where rain reaches it, about 1.5-2 % where it does not
- **1975 block at 46 years:** the values in item 2's table; k ≈ 2.8 mm/√y on the outer wall and ≈ 4.8 on the soffit [I from B1].

**From carbonation at the bar to damage**
- **Water is the switch** [S, B4]: the 21-building condition in §0, point 2.
  - Corrosion peaks at 80-90 % internal RH.
  - Indoor concrete held about 60 % RH. An outdoor rain-exposed spot held 89.6 % (38-day mean).
- **Survival curve for 1975 housing** [S, B1; read from the figure]:
  - Clock: years since less than 10 mm of uncarbonated concrete was left over the bar.
  - Balcony slabs: about 80 % still below grade III at about 35 years; about 45-55 % at 45 years.
  - Walls: about 90 % still below grade III at 45 years.
- **Corrosion rate, Milan, outdoor unsheltered** [S, B12]:
  - Below 90 % RH: icorr <1-2 mA/m², i.e. <1.2-2.3 µm/y (vcorr = 1.16 × icorr).
  - Submerged: 3-10 mA/m², 3.5-12 µm/y.
  - Outdoor readings swung between those values with rain.
  - Propagation to cover cracking on 10 % of the surface (limit 100 ± 30 µm), 30 mm cover: about **60 years for Portland cement**, 18-26 years for blended cements.
- **First visible crack** (<0.1 mm) needs 15-50 µm of radius loss [S/2, B13].
  - Wet spots at 3.5 µm/y: 4-14 years from depassivation.
  - Damp spots at 0.5-1.2 µm/y: 12-100 years [I].
- **Spread once started** [S, B8, B6]:
  - Hashima, two years: the shares in §0, point 3.
  - Members reaching grade III already have delamination over the bars.
  - Shime: about 200 flakes a year at 68-76 years.

**What 25 vacant years add (age 45 → 70)** [I, built on B1, B3, B4, B8, B12]
1. **Carbonation deepens by √(70/45) = 1.25.**
   - Soffit bars past the front: Φ((32.4 − 28.9)/15.7) = **59 % at 45** → Φ((40.0 − 28.9)/17.3) = **74 % at 70**.
   - Outer-wall bars: 3 % → 7 %. Slab-top bars: 0.7 % → 3 %.
   - These assume normal distributions and the B1 statistics.
2. **The paint's loss matters through water, not through CO₂.** Thin paint barely slowed carbonation (B3). Once it is gone, faces wet and dry more, which is B4's condition for active corrosion.
3. **Spots already cracked and rust-stained at slab edges** are Hashima grade II-III. At B8's two-year rates, nearly all of them have spalled and spread after 25 years, even allowing for an inland site that is slower than Hashima's sea air.
4. **New damage starts mostly on wet soffit strips and noses.** Sheltered soffit centres and walls with 50 mm cover mostly stay at the crack-and-stain stage.

**For Decayed this means:**
- A generator clock: depassivation at X = k√t, with k = 3 (painted wall), 5 (soffit) and 4 (fair-faced detail) mm/√y.
- Then a wet-only propagation of **8 years to the first crack and 3-5 more to the first spall** where the wetness class is high. Where it is low there is no spall within the 70 years.
- A spot that is at grade III (cracked with rust stain) when vacancy begins becomes a spall with exposed bar within 5 vacant years [I].

### 4. Cracks: surveys, linking across floors, visibility at 20-50 m

**Measured**
- **Crack-width distributions are lognormal along their length.** On RC wall specimens [S, B15]:
  - log-SD 0.45-0.6
  - mean width 0.4-0.6 mm at 1/500-1/100 rad
  - Drying-shrinkage cracks already present *collect* later cracking: the log-SD falls.
  - These are lab walls loaded in shear, not old blocks.
- **Hashima: stains along cracks.**
  - Fourth-floor soffits showed rust-stain trails and mould along cracks [S, B7].
  - In the same slab, heavily corroded spots sat beside areas with no cracks; finishes hide them.
  - The worst slabs were on the top floor (rain) and the lowest floors (salt) [S, B7].
- **MLIT, 903 points on 10 buildings** [S, B5]: grade 2 is "cracks along bars, rust run", grade 3 "delamination or exposure along bars".
  - Grade 2 at 96 points (10.6 %), grade 3 at 164 (18.2 %).

**Not found**
- A survey of crack length, width and type per 100 m² on old mid-rise wall-type blocks (only rH's Otaru sheet and the high-rise survey).
- **Any evidence of cracks running across floor lines, or between window corners over more than one storey, without an earthquake or settlement.** These searches returned nothing.

**What makes a crack visible at 20-50 m** [I]
- Normal acuity is about 1 arcmin: 5.8 mm at 20 m, 14.5 mm at 50 m.
- So a 0.3-3 mm opening is far below resolution. A dark line can be seen below that size only at high contrast.
- What reads is what the crack carries:
  - a rust run 10-50 mm wide and up to tens of cm long (B7 photos)
  - efflorescence
  - a wet or dirt band
  - paint lost along the crack lips
  - lip spalls

**For Decayed this means:**
- Crack widths along a chain: lognormal, log-SD 0.5 [S, B15].
- A crack counts as visible at 20 m only if its drawn feature is ≥6 mm wide at ΔL* ≥6, i.e. its halo, run or lost-paint band. At 50 m that becomes ≥15 mm.
- Keep rH K19's halo rule.
- Multi-storey chains stay a story option (settlement) until a photo shows one on a non-seismic danchi.

### 5. Hidden delamination against visible spall

**Measured**
- **MLIT, 903 points** [S, B5]:
  - Of 102 points with corrosion grade 4-5 (section loss), 65 showed delamination or exposure at the surface.
  - 17 showed cracks and rust runs; 20 showed only finish defects or nothing.
  - So 36 % of badly corroded spots gave **no visible delamination**.
- **Hashima** [S, B8]:
  - Tapping with a recorded hammer found hollow-sounding (void) spots in members graded I by eye, sometimes louder than grade-IV members.
  - Tapping over bars gave louder sound than between bars, i.e. the voids sit along the bars.
- **Bridge-deck delaminated ÷ spalled area ratio:** **not found.**
  - The FHWA/ASTM D4580 pages describe the method only.
  - One deck reported delaminations and spalls together, at 1-2 % [S/2].
- The skill's "2-3×" (causes.md) still has no primary source.

**For Decayed this means:**
- By count, hidden, sound-but-hollow spots are about **0.5-0.6 × the visible spalls**: 102 / 65 = 1.57 [I←B5].
- Draw them as 0.5-1 mm bulges and outline hairlines over bars beside existing spalls. These are the next spalls in the clock.
- Do not use 2-3× until a source turns up.

### 6. What falls, where it lands, damage below

**Measured**
- **Distance** [S, B6]:
  - Shime: flakes landed mostly within 7 m of a 47 m tower, i.e. **0.15 × height**.
  - Counts peak in the first few metres. A few blew further on the windward sides.
- **Piece sizes and masses:** item 1 (0.17-5 kg; 5-50 cm; 3-9 cm thick) [S, B6, B9, B10].
- **Hashima** [S, B7]:
  - Slab tops were too littered with fallen material to survey: debris collects on slabs.
  - No slab was holed by falling concrete.
- **Damage to slabs below from falling pieces:** **not found.**
  - A 5 kg piece falling 10 m carries ~0.5 kJ [I]. That is enough to chip a slab surface or paving.
  - It is not enough to break an RC slab.

**For Decayed this means:**
- **Debris placement:**
  - ground-floor and wall spalls drop within **0.15 × wall height** of the foot, i.e. 2.1 m for a 14 m block;
  - balcony-soffit and nose spalls drop onto the balcony slab directly below (and onto the ground for the first floor) [I].
- **Debris pieces:** 70 % under 10 cm, 25 % 10-20 cm, 5 % 20-50 cm [I←B6].
- No impact damage to slabs below.

### 7. Sagging or partial collapse of cantilevers, eaves and galleries

**Measured or reported**
- **Hashima** [S, B7]:
  - Even where bottom bars were almost lost to corrosion, slab concrete did not fall through.
  - Only No. 30 (1916) lost slabs; it first partly collapsed 31 years after the island closed (rD).
- **Naha, Okinawa** [S, B11]:
  - In a 46-year-old, four-storey, *occupied* RC apartment block, a third-floor corridor slab gave way over several metres.
  - Bars were exposed; the landlady said the building had been crumbling for years; a ground-floor garage ceiling had collapsed earlier.
  - Subtropical and coastal.
- **Netherlands, balconies built 1950-70** [S/2, B17]:
  - A ninth-floor balcony failed: pitting chloride corrosion, top bars about 10 % lower than designed, permanent load about 28 % above the assumption.
  - Of 11 similar buildings, 6 needed measures.
- **UK precast canopy collapse** [S/2, B18]: the cantilever root is the weak point for cracking and water entry; the main bars sat low.
- **Japan:** no case was found of an inland wall-type danchi balcony or gallery collapsing within 25-50 years of abandonment. **Not found.**

**What it looks like just before:** **no measured account found.** From the cases above [I]:
- a crack along the top surface at the wall line;
- rust runs and efflorescence on the root's soffit;
- a nose-down tilt of 1/100-1/50 at the tip;
- cracked or missing nose concrete with bowed bottom bars;
- a railing out of line.

**For Decayed this means:**
- At inland Decayed, no cantilever collapses by default.
- As a story option, at most **one gallery or balcony span per building**. Show warning signs on that span only: root crack, a 20-60 mm tip drop on a 1.0-1.2 m cantilever, root rust runs.
- The gallery top bars sit under ~50 mm of cover (B1's slab top), so the trigger must be water at the root: a failed drain or a ponding gallery [I].

---

## PART 2: GAME PRACTICE

### 8. How studios build damaged concrete on large modular buildings

| Studio / game | Method | What it gives us | Source |
|---|---|---|---|
| DICE, Frostbite 1-2 (Battlefield) | Remove the piece, add **detail meshes** around the hole, then a **destruction mask**: a signed distance field from artist spheres in a local volume texture of about **2 m per voxel (typically 8×8×8)**. Detail textures offset the field, then project albedo and normals over the masked geometry, drawn as a deferred decal. Frostbite 1's per-part UV masks were dropped as too slow to author. | Damage as an add-on to intact, instanced geometry; a coarse 3D mask plus projected high-frequency detail | [S, G1] |
| Bethesda, Fallout 4 (GDC 2016, via a transcript) | Identical chips repeated, so **many small damage pieces layered over prefabs**. **11 wall variants with half a hole** each pair into 121 combinations. Floors with holes and platform modules. Decals (cracks, moss, rust, drips) added at final polish without touching modules. Damaged parts can replace originals in a prefab; pivots and footprints never change. | Damage variants that keep the kit's sockets; half-variants for pairing | [S, G2] (a transcript of the talk) |
| Crytek, CryEngine 3 | A broken edge gets an extra strip of geometry overlapping the intact material, with UVs into a broken-edge **alpha-blended decal**, instead of a hard cut to tiling concrete. Costs overdraw. Built from the bake's low-poly with a knife tool. | Hide the seam between the module texture and the cut-face material | [S, G3] |
| Embark, THE FINALS (and ARC Raiders) | **Pre-fractured in Houdini.** Source must be watertight. Interior faces made automatically. Convex collision hulls by a 2D decomposition in VEX, extruded and kept convex through fracture. **Edge-softening, grout and leak decals.** 4-6 min from blockout to fractured asset; >100 unique buildings. Rebar not addressed. | Watertight input; automatic collision; decals for weathering seams | [S, G8] |
| EA, Battlefield 6 | Results of destruction persist as ruins and debris piles. Part destruction and debris spawns are prioritised and culled for networking. | Debris as persistent placed content with a priority | [S, G9] |
| Naughty Dog, The Last of Us Part II | The artists' rule: no damage everywhere; ask how it happened and whether water weakened the structure. Growth only where dirt collects. | Matches our cause-first rules | [S, G10] |
| Star Citizen and others: "mesh decals" | Decal strips cut into or built onto the mesh, picking from a decal atlas through a second UV set. Costs extra draw calls and triangles; gains resolution. | Our slab-nose and edge damage at high texel density | [S/2, G11] |
| GSC, STALKER 2 | Nanite removed manual LODs for photogrammetry-based buildings | Supports Nanite for UE damage variants | [S/2, G12] |
| Remedy, Control (GDC 2020) | A Houdini procedural pipeline for destructible environments | Abstract only; the talk is behind the Vault | [S, G16] |
| The Division, Call of Duty, Chernobylite | **Not found.** No readable breakdown of their damaged-concrete methods. | — | — |

**Exposed rebar.**
- No studio source says how they build it. **Not found.**
- Forum practice [S/2, G18]:
  - Model the bars the silhouette depends on.
  - Alpha cards are acceptable only for thin, repeated strands at distance.
  - Real broken bars curve and twist; they are not sharply kinked.

**For Decayed this means:**
- Keep intact instanced modules. Add three things on top:
  1. a small library of **damage overlay pieces**: 4-8 per piece type (nose runs, soffit grids, corner chunks), with half-variants at seams so neighbours pair;
  2. an **edge-decal strip** along every cut;
  3. a coarse per-bay mask that projects broken-concrete detail.
- Bars are modelled only inside overlay pieces.

### 9. Sizes that work: texel density, smallest modelled spall, crack geometry, decal types

**Texel density** [S, G4]
- Crytek targets 512 texels per metre for most assets (Crysis 3, Ryse), 1024 for hero assets and 256 for background.
- Our facade masks are 50 px/m, so damage detail must come from tiling materials, trims and decals at ≥256-512 px/m (`large-scale-texturing` already says so).

**Smallest spall worth modelling** [I, using the skill's ≥8 px rule]
- Camera: 1920 px wide at 90° horizontal field of view. One pixel ≈ 1.04 mm per metre of distance: 10 mm at 10 m, 21 mm at 20 m, 52 mm at 50 m.
- So 8 px is 8 cm at 10 m, 17 cm at 20 m and 42 cm at 50 m.
- Model a loss only if it is ≥15-20 cm across or changes a silhouette edge by ≥3 cm (noses, corners, parapet tops). Smaller losses go to the bake or to decals.

**Cracks as geometry** [I]
- A 3 mm crack is under 1 px beyond 3 m.
- Use geometry only for openings ≥10-25 mm (story cracks), or where a crack separates pieces (rH's Destroyed state). Everything else is texture or decal plus the halo.

**Decal types in UE5**
- Mesh decals [S, G5]:
  - follow geometry around edges, with fewer draw calls and less overdraw than large projected decals;
  - **write no depth and cast no shadows**;
  - need a small negative world-position offset (the docs' example uses −0.6) against z-fighting at LOD changes and long range.
- Nanite [S, G6]:
  - Nanite meshes **receive projected decals but cannot be mesh decals**, since mesh decals need a translucent blend mode;
  - Nanite supports opaque and masked materials only.
- Hence: in UE, damage meshes can be Nanite; edge strips must be non-Nanite mesh decals or projected decals.
- Whether Nanite tessellation is production-ready was **not verified** this session (the page did not load).

**Decals in Godot 4** [S, G7]
- Only projected `Decal` nodes, with albedo, normal, ORM and emission; no atlas parameter is documented.
- Limits by renderer:
  - Forward+: 512 clustered elements in view by default, shared with lights and probes;
  - Mobile: **8 decals per mesh resource**;
  - Compatibility: **none**.
- Screen coverage drives cost.
- Godot mesh-decal practice: **not found** in the docs.

**For Decayed this means:**
- Constants: `MIN_MODELLED_SPALL = 0.15 m` (or ≥3 cm silhouette change); `CRACK_GEOM_MIN_W = 10 mm`; decal and trim density 512 px/m.
- In Godot, bake soffit and nose damage into the overlay meshes' own textures, because Mobile allows 8 decals per mesh and Compatibility allows none.

### 10. Generating crack and spall decals and broken-edge meshes in Houdini for games

**Found**
- **SideFX "Impact Decals"** (Johnston, Houdini 20.5, 2025) [S, G14]: SOPs, DOPs and Copernicus simulate a ground impact into height, normal, roughness and masks for an Unreal decal with parallax occlusion. It is the nearest published crack or spall decal generator.
- **Tikhomirov, "Concrete Damage Tool"** (80.lv, 2023) [S, G13]:
  - damage from a drawn curve or from a volume mesh;
  - **automatic edge decals with trim-based UVs** on the damaged area;
  - damaged chunks saved separately for scattering;
  - the author says the results need hand refinement.
- **Houdini → UE5 Chaos and Dataflow pipeline** (80.lv) [S, G15]:
  - Voronoi then Boolean fracture with noisy grid cutters;
  - vertex-colour masks to localise damage;
  - three budget presets;
  - interior faces blended by baked thickness, curvature and AO masks.
- **THE FINALS** [S, G8]: watertight input, automatic interiors, collision and occluders.
- **SideFX Labs Edge Damage** [S/2, G17]: users call it quick but slow to compute.

**Not found:** a published Houdini tool that builds a **crack or spall decal atlas from crack graphs** for games, or one that adds **rebar** to broken edges.

**For Decayed this means:**
- Build our own: crack graph (rH §5.1) → Copernicus rasterises each spall outline and crack halo into one atlas (height, normal, mask, at 512 px/m) → the same outlines cut the overlay meshes, after the skill's validate step.
- Budget about **5 minutes per building** from graph to cut overlays, against THE FINALS' 4-6 minutes per fractured building [S, G8].

---

## 11. Not found (all items)

- Spall counts per 100 m of balcony edge or per 100 m² of wall on Japanese blocks; exposed bar length per spot; spall depth distributions (item 1).
- Bar pitch and diameter in 1960s-70s public-housing balcony slabs, noses, drip grooves and parapets. BRI No. 210 ch. 9 had no readable text layer (item 2).
- Crack surveys per 100 m² on old mid-rise blocks beyond rH's; **any** source on cracks linking across floor lines without an earthquake (item 4).
- A delaminated ÷ spalled *area* ratio from hammer surveys or bridge decks (item 5).
- Damage to lower slabs from falling pieces (item 6).
- A Japanese inland case of a balcony or gallery collapse in an abandoned danchi; a measured description of pre-collapse sag (item 7).
- How The Division, Call of Duty, Chernobylite and STALKER 2 build damaged concrete; any studio statement on rebar (item 8).
- Godot mesh-decal practice; the status of Nanite tessellation (item 9).
- A Houdini crack or spall decal-atlas generator, or rebar on broken edges (item 10).

## 12. Where these sources contradict the earlier notes

1. **Wall cover.**
   - rH §3.4 sets one cover field for walls: "mean 22-27 mm, SD 8-10".
   - B1 measured outer walls of a 1975 wall-type block at **51.5 ± 14.5 mm**. Only the balcony soffit (28.9 ± 11.9) matches rH's range.
   - rD §1.4's exposed-bar band of "0.06-0.6 m per m² of wall" therefore belongs mainly on soffits and noses, not on wall faces.
   - A single 1965 point (B4) had 20 mm outdoors, so variation between blocks is large.
2. **Paint and carbonation.**
   - rD §1.3 says carbonation is "slower under intact paint".
   - B3 found thin paint (lysine type) gave little lasting protection: 24.6-25.3 mm at 66 years, close to √t without credit.
   - Only **mortar** (with or without paint) nearly stopped it.
3. **Hidden delamination.**
   - The skill's causes.md "2-3× the visible spall" is unsourced.
   - B5 implies about **1.6×** by count: hidden spots ≈ 0.57 × visible.
4. **Where the corrosion line runs.**
   - rH §2.2 D and §2.4 put the main corrosion damage on slab *noses*.
   - B1 and B7 put the largest exposed-bar areas on **soffits**: bottom bars, whole grids on Hashima ceilings.
   - Noses still matter, as the wet edge and drip [I←B14], but the soffit grid is the bigger area.
5. **Confirmed, not contradicted:**
   - rD's Hashima change rates (3 % at grade I to 52-70 % at III-V over 2018-20) [S, B8];
   - rH's Shime figures (3.71-9.91 % per face; flakes 5-10 cm) [S, B6];
   - No. 30 as the only Hashima slab collapse [S, B7].

## 13. Sources

**Building**
- B1 [S] Nakada (BRI), 経年化したマンション等の物理的耐用年数評価手法 (poster, 2025). Measured. https://www.kenken.go.jp/japanese/research/lecture/r07/pdf/panel_05_nakada.pdf
- B2 [S] Matsuzawa (BRI), 鉄筋腐食抑制技術に関する研究, H30 lecture text, pp. 139-140 (1963 apartment block). Measured. https://www.kenken.go.jp/japanese/research/lecture/h30/pdf/PT08_Matsuzawa.pdf
- B3 [S] Horigome, Kakutani, Hara, Kimura 2024, JCI Proc. 46(2) 937-942. Measured. https://www.data.jci-net.or.jp/data_pdf/46/046-01-2157.pdf
- B4 [S] Yamada, Imamoto, Kiyohara, Noguchi 2018, JCI Proc. 40(1) 621-626 (21 buildings). Measured. https://www.data.jci-net.or.jp/data_pdf/40/040-01-1098.pdf
- B5 [S] MLIT, 外壁等剥落（判定式の検討）, 10 buildings, 903 points. Measured, plus a guidance formula. https://www.mlit.go.jp/jutakukentiku/house/content/001407994.pdf
- B6 [S] Su, Imamoto, Noguchi et al., DBMC 2020, Shime derrick. Measured. https://www.scipedia.com/wd/images/3/3b/Draft_Content_437235182p986.pdf
- B7 [S] Morio, Kishimoto 2017, JCI Proc. 39(2) 1231-1236 (Hashima slabs). Measured. https://www.data.jci-net.or.jp/data_pdf/39/039-02-2206.pdf
- B8 [S] Toyoshima, Kamikashiwa, Horimoto, Kishimoto 2021, JCI Proc. 43(2) 841-846. Measured. https://www.data.jci-net.or.jp/data_pdf/43/043-01-2142.pdf
- B9 [S] Osaka City press release, central wholesale market concrete fall. Measured. https://www.city.osaka.lg.jp/hodoshiryo/shijo/0000673862.html
- B10 [S] Ryukyu Shimpo, Itoman school stair wall. Reported. https://ryukyushimpo.jp/national/entry-5309424.html
- B11 [S] Ryukyu Shimpo, Naha apartment corridor slab collapse. Reported. https://ryukyushimpo.jp/news/entry-1016940.html
- B12 [S] Lollini, Redaelli 2021, Structural Concrete, doi 10.1002/suco.202100246. Measured, plus a model. https://re.public.polimi.it/bitstream/11311/1206462/1/2021_Structural%20Concrete_SL.pdf
- B13 [S/2] Alonso, Andrade, Rodríguez, Díez 1998, Mater. Struct. 31: 435-441. Lab. https://link.springer.com/article/10.1007/BF02480466
- B14 [S] Conisbee for Southwark Council 2020, Structural repairs to blocks of flats v1.3. Measured, plus guidance allowances. https://services.southwark.gov.uk/assets/attach/53894/Structural-Repairs-to-Blocks-of-Flats-V1.3.pdf
- B15 [S] Tsuka, Takahashi 2024, JCI Proc. 46(2) 151-156. Lab. https://www.data.jci-net.or.jp/data_pdf/46/046-01-2026.pdf
- B16 [S/2] ICRI 2020 Project of the Year, the Austonian slab edges (the PDF returned 403). https://icri.org/wp-content/uploads/2023/12/POY-2020.pdf
- B17 [S/2] Mans, de Jonker, Wijte 2014, IABSE, safety of RC balconies (the page returned 403). https://structurae.net/en/literature/conference-paper/assessment-of-the-structural-safety-of-reinforced-concrete-balconies
- B18 [S/2] CROSS, concrete canopy collapse. https://www.buildingengineer.org.uk/news/safety-warning-follows-concrete-canopy-collapse
- B19 [S/2] 建築基準法施行令 第79条 (values not read verbatim). https://elaws.e-gov.go.jp/document?lawid=325CO0000000338
- B20 [S/2] JR East technical review 74 (round bars in use to the 1970s). https://www.jreast.co.jp/development/tech/pdf_74/tech-74-10.pdf

**Games**
- G1 [S] Kihl, Destruction Masking in Frostbite 2, SIGGRAPH 2010. https://www.advances.realtimerendering.com/s2010/Kihl-Destruction%20in%20Frostbite(SIGGRAPH%202010%20Advanced%20RealTime%20Rendering%20Course).pdf
- G2 [S] Fallout 4's Modular Level Design (Burgess, Purkeypile, GDC 2016), Russian transcript. https://dtf.ru/gamedev/3788796-modulnyi-dizain-fallout-4
- G3 [S] CRYENGINE 3 docs, Using Decals for Destroyed Structures. https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/1310733
- G4 [S] CRYENGINE 3 docs, Texels Per Meter. https://www.cryengine.com/docs/static/engines/cryengine-3/categories/1114113/pages/21267831
- G5 [S] Epic, Using Mesh Decals (UE 5.9 page). https://dev.epicgames.com/documentation/en-us/unreal-engine/using-mesh-decals-in-unreal-engine
- G6 [S] Epic, Nanite Virtualized Geometry. https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine
- G7 [S] Godot 4.7 docs, Using decals. https://docs.godotengine.org/en/stable/tutorials/3d/using_decals.html
- G8 [S] SideFX, Making the procedural buildings of THE FINALS. https://www.sidefx.com/community/making-the-procedural-buildings-of-the-finals-using-houdini/
- G9 [S] EA, How Battlefield 6 redefined destruction. https://www.ea.com/en/news/how-battlefield-6-redefined-destruction
- G10 [S] 80.lv, How Naughty Dog created the world of The Last of Us Part II. https://80.lv/articles/how-naughty-dog-created-the-immersive-world-of-the-last-of-us-part-ii
- G11 [S/2] Polycount threads on mesh decals (Star Citizen, Alien: Isolation). https://polycount.com/discussion/comment/2360092
- G12 [S/2] dev.ua on STALKER 2's UE5 features. https://dev.ua/en/news/fichi-ue5-v-stalker-2-1729669199
- G13 [S] 80.lv, Setting up a procedural concrete damage tool in Houdini (Tikhomirov 2023). https://80.lv/articles/setting-up-a-procedural-concrete-damage-tool-in-houdini
- G14 [S] SideFX tutorial, Impact Decals (Johnston 2025). https://www.sidefx.com/tutorials/impact-decals/
- G15 [S] 80.lv, Building a procedural destruction pipeline with Houdini and UE5. https://80.lv/articles/building-a-procedural-destruction-pipeline-with-houdini-and-unreal-engine-5
- G16 [S] GDC Vault, Destructible Environments in Control (Richter 2020), abstract. https://gdcvault.com/play/1030643/Destructible-Environments-in-Control-Lessons
- G17 [S/2] SideFX forum, Labs Edge Damage. https://www.sidefx.com/forum/topic/95170/
- G18 [S/2] Polycount, modelled versus alpha detail and rebar. https://polycount.com/discussion/comment/1650994
