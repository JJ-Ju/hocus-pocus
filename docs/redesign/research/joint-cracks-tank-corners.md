# Joint cracks, the rooftop FRP tank, facade top corners

Date: 2026-11-08. For `examples/danchi/weathering/generator/wx_hires.py` (the groove's crack), `weather_fields.py` (the props layer and the
top-end zone), `rust_flow.py` (the tank's stand) and the rulebook (A7, F5, F6, N6), at rulebook 1.8 (12abbaa). The
user's round-K notes: the walkway's groove crack, "give it more of a jagged or zigzag pattern ... Still straight overall
as a crack between seams, but locally more jagged"; the presets, "The circled top left corner seems a little unusually
clean to me under derelict ... that roof cover thing on the top that I also circled in red also looks unusually clean.
That one needs some attention."

Written by a research agent from the sources in §5; the agent's reading key is kept below.

## Conventions

- [n] is the source number in the list at the end.
- Access tags:
  - (R) I read the number in the source text.
  - (R*) I read it, but the extracted text was partly garbled (scanned or CID-font PDF).
  - (Rf) I read it off a figure in the source. Contour labels are exact. Positions are my pixel measurements, good to about ±0.3 m.
  - (Rh) A helper agent read the source text in this session. I did not re-open it.
  - (A) Abstract or landing page only.
  - (Sn) Search snippet only.
  - (calc) My arithmetic on sourced numbers.
- In the "Proposed bands" lists: S = a source states the number. I = my inference from sourced numbers (logic given). C = craft estimate with no source.

## Limits of this round

- The shared web-search budget ran out mid-round. Later steps used cached copies and URLs already found.
- Several Japanese PDFs use CID fonts. Their text came out partly garbled. Numbers and Latin text were recoverable.
- I read ISO 15927-3 only through the CEN draft table reproduced in [42] (its Fig. 16). I did not read the ISO text.
- Not found anywhere:
  - a measured zigzag amplitude or segment length on a 0.1-0.5 mm surface crack;
  - how far a joint crack wanders across a 20 mm groove floor;
  - offsets or overlaps of en-echelon crack segments;
  - outdoor ΔE, L* or yellowness data for FRP tanks over 10-40 years;
  - tank-specific data on streaks or algae;
  - a danchi survey of top-corner soiling, or measured biological cover at top corners.

## Key answers

1. Real crack paths are 10-26 % longer than straight [1][2]. Their roughness is self-affine, exponent 0.75-0.8 [8][10]. In mortar the typical feature is about 5 mm along and 0.6 mm across [8]. So: zigzags of 1-5 mm with 0.2-0.6 mm offsets, on a line that stays in the groove.
2. Joints catch 70 % or more of the cracks when they cut 20 % or more of the wall and sit 3 m or less apart [12]. Shallow decorative joints let 30-40 % form elsewhere [16].
3. The FRP tank's design life is 15 years. The maker says replace at about 25 [29]. MLIT says replace in year 26-30 [21]. Unprotected GRP shows its glass fibres within about 5 years [28]. A 45-year tank is 1.5-3 lives old.
4. Urban Japanese air takes about 8 g/m² of zinc a year [37]. That uses up the zinc on M10 bolts (250-350 g/m² [38]) in 28-39 years and on an HDZ35 stand (350 g/m²) in about 39 years (calc). Expect rusty bolt rows and a rusting stand.
5. CFD for a 100 m long, 20 m high slab: catch ratio 1.45 at the top corner, 0.4 at 5 m down mid-length, 0.2 at 11 m down [44]. Over the last 10 m of the length the contours drop: the 0.4 line goes from 5 m down to 8-13.5 m down. On a 50 m long, 60 m high slab the lower 58 % of the face gets under 0.05 [44].
6. Sooty cities: the wettest zones wash white [44][45][47]. Humid, clean-air Kyoto: algae soiling follows running rainwater and favours north walls. Only sun-baked walls (over 40 °C for months) stay clean [49][50]. A neglected danchi's top corner should not read as a clean patch.
7. Correction to rule F5's origin. "The top quarter takes 41-47 % of the driving rain" misreads Choi's table. 0.41-0.47 are catch ratios, not shares. The top quarter's share of the facade's driving rain is 32-55 % (calc from [42]).

---

## 1. Crack jaggedness in a joint groove

### Findings

**Tortuosity (true length over straight length)**

- **1.1** Split mortar specimens, residual crack openings 51, 127 and 152 µm, X-ray CT. Tortuosity 1.25, 1.26 and 1.25. The authors: about 1.25 "irrespective of the crack opening width" and of fly ash. [1] (R)
- **1.2** Split concrete cylinders with surface cracks 0.05-0.45 mm wide, CT at 58 µm voxels. Median tortuosity rises from 1.10 at 2 mm maximum aggregate to 1.18 at 16 mm. Interquartile ranges are tight, e.g. 1.08-1.11 and 1.17-1.19. The highest single value is 1.37. [2] (R)
- **1.3** Same study. Round aggregate: the crack usually passes around it. Angular aggregate: it more often passes through. Failure along the aggregate-paste interface is visible. So are local branching into two cracks and tilts in the path. [2] (R)
- **1.4** Split mortar discs, widths 119-431 µm. Crack depth 51.5-54.3 mm through a 50 mm disc, so 1.03-1.09. [3] (Rh, the ratio is the helper's arithmetic)
- **1.5** Tortuosity plus roughness cut water flow by a factor of 4-6 against smooth parallel plates. The tortuosity values were not visible. [4] (A)

**Fractal dimension and roughness exponent**

- **1.6** Concrete fracture profiles: D about 1.20, fractal over two orders of magnitude. [5] (A)
- **1.7** Concrete profiles 100 mm long, 0.1 mm steps, ±0.01 mm heights. Divider method D = 1.09 raw and 1.21 after height magnification. Box counting 1.16. Spectral 1.21 (1.48 before detrending). D falls toward 1 at larger scales. Above a crossover the profile is straight. [6] (R)
- **1.8** Mortar fracture surfaces sampled at 20 µm. Local roughness exponent 0.78, so D = 2 − 0.78 ≈ 1.22 (calc). [7] (R)
- **1.9** Mortar, glass, aluminium and wood crack faces all give a roughness exponent of about 0.75 along the crack front. On mortar (a 1400 × 140 × 140 mm notched beam), typical features are about 5 mm in-plane and 0.6 mm out-of-plane. [8] (R)
- **1.10** Mortar crack surfaces: exponent about 0.79 at small scales and 0.41 at large scales. [9] (A, via helper)
- **1.11** Concrete crack surfaces: Hurst exponent 0.8 ± 0.05, matching 0.7-0.8 in earlier work. RMS slope 1.16 ± 0.19. Most probable spacing between aggregates on the crack face 0.83 mm; mean aggregate section 0.86 mm. [10] (R)
- **1.12** D rises with specimen size and maximum aggregate (9.5-76 mm). No values seen. [11] (A, via helper)
- **1.13** Why the surface exponent applies to the trace: the line seen on the wall is the crack face cut by the wall plane. Its sideways wiggle is the face's height along the crack front, where the exponent is about 0.75. (I)

**Zigzag size at the mm scale**

- **1.14** Not found: any measured zigzag amplitude or segment length on a 0.1-0.5 mm surface crack.
- **1.15** Best proxy: 0.6 mm of relief per 5 mm of length in mortar [8], scaling as length^0.75 [8][10]. That gives about 0.18 mm per 1 mm, 0.6 mm per 5 mm and 1.7 mm per 20 mm. (calc)
- **1.16** Above about 10-20 mm the exponent drops toward 0.4 [9] and D toward 1 [6]. Using 0.4 above 20 mm: about 3 mm of wander per 0.1 m and about 8 mm per 1 m. (calc)
- **1.17** Tortuosity at render scales. The measured 1.10-1.26 [1][2] includes wiggles down to 20-60 µm. Summing the same scaling only from 0.5-1 mm upward gives about 1.03-1.07. (calc)

**Crack-inducing joints (誘発目地)**

- **1.18** Survey of seven buildings. With joint depth 20 % or more of the wall thickness and spacing within 3 m, 70 % or more of the cracks gathered in the joints. Harmful cracks fell to 30 % or less. Joints at opening edges gathered 80 % on average; walls with joints away from openings, 57 %. With deeper section loss, 80 % or more can be expected. [12] (R*)
- **1.19** An analytical study reproduces cracks gathering in the joints. It cites 70-80 % or more concentration at 20 % section loss and 3 m spacing. [13] (abstract R; the percentages Rh)
- **1.20** The AIJ 2006 rule as quoted by Osaka Prefecture: joint depth at least 1/5 of the wall, spacing at most 3 m. Worked example: 20 × 20 mm joints on both faces of a 200 mm wall. [14] (Rh)
- **1.21** Wall tests. With a 5 % notch, 2 of 3 specimens cracked outside the joint first. Inside the notch, the surface crack ran straight. [15] (Rh, decoded from a garbled PDF)
- **1.22** Conventional decorative joints are shallow, 1/5 of the wall or less. About 30-40 % of cracks form outside them. Obayashi's column joint cuts 1/4-1/3 of the wall. [16] (R)
- **1.23** Half-scale wall, 100 mm thick, 10 × 10 mm joints on both faces (20 % loss). At 16 weeks the centre-joint crack ran the full height, up to 0.25 mm wide. Cracks elsewhere on the wall stayed under 0.05 mm. [17] (R; wall dimensions Rh)
- **1.24** With a properly fixed inducer, field cracks ran nearly straight along the joint, with none beside it (civil walls). [18] (Rh)
- **1.25** How far a crack wanders across a groove floor: not found. In a pavement with a misplaced joint, the crack ran parallel 1-5 cm away. [19] (Sn)
- **1.26** A real through-wall shrinkage crack (0.1 mm or less) opened and closed by 0.09 mm on the south face and 0.05 mm on the north face over one autumn-winter. [20] (R)

**Paint and sealant over the joint**

- **1.27** MLIT example cycle: re-caulk concrete construction joints, sash surrounds and tile joints every 12-15 years. [21] (R)
- **1.28** Sealant grades from a 1987 guide, tabulated in [22] (R):
  - surface crack width: under 0.5 mm, 0.5-1 mm, 1-2 mm (grades I, II, III);
  - loss of adhesion at the joint face: under 2 mm, 2-5 mm, 5 mm or more deep (or under 1/4, 1/4-1/2, over 1/2 of the depth);
  - sagging and necking unevenness: 0.1-0.5 mm (II), 1-2 mm (III).
- **1.29** Accelerated weathering of 14 sealants in 21 × 23 mm channels. Crack depth about 0.5 mm in polyurethane, 0.1-0.6 mm in polysulfide, up to 0.64 mm. Modes seen: cracking, chalking, peeling from the joint face. [22] (R)
- **1.30** Under a 1.0 mm urethane coat, a 0.5 mm crack stretched the film thin and was only faintly visible. [23] (Rh; I confirmed the test widths 0.2, 0.5 and 1.0 mm)
- **1.31** EN 1062-7 crack-bridging classes: A1 over 0.1 mm up to A5 over 2.5 mm. [24] (Sn)
- **1.32** Not found: numbers for cracks showing through thin rigid paint; the cell size of sealant crazing.

**Branching and en-echelon segments**

- **1.33** Concrete macrocracks are highly discontinuous: overlapping pieces joined by intact bridges, near large aggregates. Bridges carry load above about 50 µm of opening. [25] (A, via helper)
- **1.34** Local branching into two cracks [2]. Wider where the crack passes pores; runs around aggregates [1]. (R)
- **1.35** Offset, overlap length or spacing of en-echelon pieces: not found.

### Proposed bands

The walkway close-up runs at 1,920 px/m, so 1 mm is about 1.9 px.

- **B1.1** The crack stays inside the groove floor along 100 % of its length at Typical and at least 95 % at Derelict. Its centreline offset is 3 mm or less along 90 % of the length; 5 mm at most. I (1.18-1.24: a working joint keeps the crack in the groove; 1.25: no measured wander) / C.
- **B1.2** Long-wave meander 1-3 mm per 0.1 m, up to 8 mm per 1 m, clamped by B1.1. I (1.16).
- **B1.3** Zigzag segments 1-5 mm long (2-10 px). I from S (1.9: 5 mm features; 1.11: 0.8 mm aggregate spacing).
- **B1.4** Sideways offset A(L) = 0.6 mm × (L / 5 mm)^0.75: 0.2 mm at 1 mm, 0.6 mm at 5 mm, 1.7 mm at 20 mm. S for 0.6 mm per 5 mm and the 0.75 exponent [8]; the formula is I.
- **B1.5** Roughness exponent 0.7-0.8 below 10-20 mm; about 0.4 above. S [8][9][10]; the crossover is I.
- **B1.6** Fractal dimension of the trace 1.1-1.25 at mm scales, falling to 1.0 above about 20 mm. S [5][6][7].
- **B1.7** Tortuosity: the true path is 1.10-1.26 (S [1][2]). Drawn at 0.5-1 mm per px, aim for 1.03-1.07 (I, 1.17). Drawing 1.2 at render scale would read as a scribble.
- **B1.8** Coarse-aggregate jogs: a 2-10 mm sideways jog over 5-20 mm of length, at most one per 0.3-0.5 m. C. (Tortuosity rises with aggregate size [2]; the groove floor is a mortar skin, so jogs are rare, I.)
- **B1.9** Width along the crack varies 0.5-2× its mean; wider at pores and jogs. S qualitative [1]; numbers C.
- **B1.10** Branches: spurs 2-10 mm long, one per 0.1-0.5 m. Bridged breaks: 1-5 mm gaps where the line steps 0.2-1 mm sideways, one per 0.05-0.2 m. C (S that both exist [2][25]).
- **B1.11** At least 70 % of crack length in the joints when they cut 20 % or more of the wall (S [12]). 30-40 % outside when joints are shallow (S [16]). Open-wall cracks are finer: under 0.05 mm against 0.25 mm in the joint at 16 weeks (S [17]). A 1960s-70s danchi probably has shallow joints, so keep some cracks on the open wall (I).
- **B1.12** If the joint is sealed: at 45 years it is three re-caulk cycles overdue [21] (calc). Crazing widths under 0.5 mm at Typical, 0.5-1 mm at Worn, 1-2 mm at Derelict. Adhesion loss along one joint face, under 2 / 2-5 / 5 mm or more deep. S for the grade classes [22]; the mapping to presets is I. The visible failure is then a straight dark gap along one groove edge plus crazing, not a centre crack (I).
- **B1.13** Under elastic coats about 1 mm thick, a 0.5 mm crack is only faintly visible (S [23]). Under thin rigid paint, show the crack through its dirt halo, as rule K10 does (I).

---

## 2. The rooftop FRP water tank

### Findings

**What the panels are**

- **2.1** HISHITANK panels are pressed SMC (unsaturated polyester with glass roving), ivory, 1 × 1 m (KSF30BX) and 1 × 2 m. Walls at least 5 mm thick (1 × 1 m); roof 3.5 mm. Glass content 37.7 %. [26] (R)
- **2.2** Sekisui panels: ivory unsaturated polyester on 1.0 m and 0.5 m modules. [27] (Rh)
- **2.3** Neither maker mentions a gelcoat. Press-moulded SMC usually has none (I). So gelcoat data is only a partial guide.

**How the FRP weathers**

- **2.4** Conventional GRP sheet: fibre prominence (glass fibres standing proud of the resin) "could be extensive" after about 5 years outdoors. [28] (R)
- **2.5** The shaded underside showed "considerably less" fibre pop-out even after 8 years. [28] (R)
- **2.6** Microcracking stays in the outer 5-10 µm of the exposed face. Discoloration and surface pitting also occur. [28] (R)
- **2.7** After 5 years the sheets kept 85-92 % of their tensile strength. [28] (R)
- **2.8** Fire-retardant sheets deteriorate 2.5-3× faster. [28] (R)
- **2.9** A gel coat protects the glass-resin interface, so no fibre prominence occurs. [28] (R)
- **2.10** Sekisui's renewal brochure: a photo caption reads "tank where UV degradation made the glass fibres stand out". It offers to repaint "faded and dirty" tank exteriors. [29] (R)
- **2.11** 10 years outdoors: gel-coated laminates showed minimal weathering. [30] (Sn)
- **2.12** 4 years at three Australian sites: gloss loss, yellowing, fibre whitening and fibre prominence; little mechanical loss. [31] (Sn)
- **2.13** 17 years on a pultruded GFRP bridge: UV uncovered the fibres ("fiber blooming"). [32] (A)
- **2.14** Lab only (UV cabinet, duration not given), polyester FRP enclosures: ΔE 5.1-6.6, Δb* 3.6-4.7, gloss change 40-47 %. [33] (Rh, read off bar charts)
- **2.15** The best accelerated devices ran 7-10× faster than Miami exposure on gel coats. [34] (A)
- **2.16** Not found: outdoor ΔE, L* or yellowness over 10-40 years; erosion rate in µm per year. Japanese outdoor data: only an exposure-test title for FRP plates [35] (Sn).

**Light and algae**

- **2.17** Japan's algae guideline for FRP tanks sets the light ratio (照度率) at 0.1 % or less [27] (Rh). Sekisui's renewal coat is sold to that same "0.1 % or less" [29] (R). Sekisui designs new tanks to 0.05 % or less [27] (I confirmed "0.05%" in the decoded text).
- **2.18** Light transmission: unpainted FRP about 2.0 %; white topcoat only about 0.4 %; black primer plus topcoat 0.001 % or less. It varies with FRP type and thickness. [36] (R*)
- **2.19** Algae grew in some tanks made in or before the Showa 50s (1975-84), and in tanks with advanced surface deterioration. [29] (R)

**Dirt and growth outside**

- **2.20** Sekisui lists "exterior deterioration and dirt" (水槽外面劣化や汚れ) as a typical symptom of old tanks. [29] (R)
- **2.21** A paint system for FRP tank exteriors says: remove mould and algae first; rust and sealant stains defeat its low-soiling topcoat; parts with poor drips or no rain stay dirtier. [36] (Rh)
- **2.22** Not found: tank-specific streak or algae data. The building data in section 3 applies by analogy (I).

**Bolts, flanges, ladders**

- **2.23** Sekisui standard: outer panel bolts hot-dip galvanized carbon steel, SUS304 optional. Outer reinforcement HDZ35, HDZ55 or SUS304 optional. Ladders and fences galvanized. [27] (Rh; I confirmed HDZ35, HDZ55 and SUS304 in the decoded text)
- **2.24** HISHITANK: M10 panel bolts are stainless or hot-dip galvanized. Side members and the steel footing are hot-dip galvanized. Footing bolts M12 or M16. [26] (R)
- **2.25** Zinc on galvanized bolts: M8-M10 250-350 g/m²; M12-M20 300-400 g/m²; M22 and up 350-400 g/m². [38] (Rh)
- **2.26** Stainless bolts on galvanized steel speed up zinc loss at the contact. The effect was largest in urban-industrial Yokohama, smaller in rural Nara. [40] (Rh)
- **2.27** Sekisui's yearly checklist covers rust on assembly bolts and reinforcement; the fix is paint or replace. Owners should check anchor bolts for loosening and severe corrosion. [27] (Rh)
- **2.28** Inside, bolts above the waterline and roof beams rust (chlorine). Panel joints leak with age. [29] (R)

**Service life**

- **2.29** Sekisui: FRP tank design life 15 years, with proper maintenance. After 15 years: diagnose, repair and plan. Replace at about 25 years. [29] (R)
- **2.30** Sekisui's current seismic spec dates from April 1997. Older tanks are "initial" or "old" seismic spec; replace them soon. [29] (R)
- **2.31** MLIT long-term repair guideline: water tanks (受水槽, 高置水槽) repair every 12-16 years, replace in year 26-30. [21] (R)
- **2.32** Tax life for building plumbing equipment: 15 years. [41] (Rh)

**Steel stand and anchors**

- **2.33** Japan Galvanizers Association average zinc loss: urban/industrial 8.0, rural 4.4, coastal 19.6 g/m² per year. Life = coating mass ÷ rate × 0.9: 62 / 113 / 25 years for 550 g/m². [37] (R)
- **2.34** Coastal sites over 3 years: 13 g/m²/yr 1 km from a bay, 20 at 200 m, 40 at 100 m on Miyake-jima. Coastal rates fall markedly with time. [37] (R)
- **2.35** HDZ35 is at least 350 g/m² (about 49 µm). HDZ55 is at least 550 g/m² (about 77 µm). [39] (Rh)
- **2.36** Fresh galvanizing is about Munsell N7. It greys to N6-6.5 as it loses gloss. White rust is bulky, white and powdery, sometimes with light-brown spots. [38] (Rh)
- **2.37** MLIT: rain-exposed steel, stands (架台) included, is scraped, primed and repainted every 5-7 years. [21] (R)

### Proposed bands

- **B2.1** Panel grid 1.0 m (some 0.5 m), ivory. S [26][27].
- **B2.2** Fibre bloom (rough, whitish, fibrous texture) at 45 years: 60-100 % of the roof and the south and west walls; 10-40 % of the north wall. I from S: extensive at 5 years and much less on the shaded side at 8 years [28]; Sekisui's photo [29].
- **B2.3** Gloss: matte all over. I (lab gloss change 40-47 % [33]; fibre bloom).
- **B2.4** Sun faces: chalky, slightly yellow-grey. L* within ±5 of new; b* +2 to +6. C (the lab ΔE of 5-7 [33] is a floor).
- **B2.5** North and shaded faces: grime and green-black algae, L* −10 to −25 against new. Most in the lower half and under each horizontal flange. C, with I from section 3 (algae follows running water and shade [49][50]).
- **B2.6** Streaks: one per 0.2-0.5 m along the roof edge and under horizontal flange rows; 0.1-0.6 m long. C.
- **B2.7** Galvanized panel bolts, urban air: zinc gone at 28-39 years (calc: 250-350 g/m² × 0.9 ÷ 8.0 [37][38]). At 45 years, 70-100 % of bolts show red rust, with orange-brown runs 20-150 mm long under the bolt rows. I for the share, C for the runs. Coastal: zinc gone at 11-16 years (calc).
- **B2.8** Stainless bolts: no rust on the bolts; a zinc-loss halo and rust on the galvanized angle around each one, 5-20 mm across. S qualitative [40]; size C.
- **B2.9** HDZ35 stand, urban air: first red rust at about 39 years (calc). At 45 years, red rust on 30-70 % of the steel. HDZ55: about 62 years (S [37]). So mostly dull grey (N6-6.5, about L* 62-67, calc from the Munsell values [38]), with rust at edges, welds, bolt holes and base plates. C for the shares.
- **B2.10** Painted stand: 6-9 repaint cycles missed (calc from 5-7 years [21]). Paint lost on 50 % or more at Derelict. Worst on the top faces of horizontal members, base plates and anchor bolts. C, with I from the railing research (horizontal steel corrodes 2-3× faster).
- **B2.11** Age: a 45-year tank is 3× its 15-year design life and 15-20 years past the replacement point (calc from [21][29]). If original, it predates the 1997 seismic spec [29]. An original tank fits only because the building is unmaintained (I).

---

## 3. Top corners of facades

### Findings

**Where the rain lands**

- **3.1** Wall-mounted gauges show the "classic" wetting pattern. Wetting rises from bottom to top and from the middle to the sides. The top corners are wettest, then the top and side edges. On high and wide buildings most of the facade gets little rain, except the corners and the top and side edges. [42] (R)
- **3.2** PCI: corners may get 20-30× the rain impact of the face centre. A wide face stays drier overall, especially in its centre. The taller the building and the stronger the wind, the narrower the band of high impact. Less than half the rain passing through the building's cross-section reaches the wall. [47] (R)
- **3.3** CFD for four isolated buildings, U10 = 10 m/s, Rh = 1 mm/h, wind normal to the wide face [44] (Rf, Fig. 7, from Blocken & Carmeliet 2006):
  - cube 10 × 10 × 10 m: maximum 1.72 at a top corner; about 0.6 near the bottom;
  - wide slab 100 m long, 20 m high: maximum 1.45 at the top corner (depths in 3.4);
  - high-rise slab 50 m long, 60 m high: maximum 1.14; under 0.05 below about 25 m from the top at mid-length and below about 33 m near the ends;
  - tower 20 × 20 × 80 m: maximum 1.45; 0.2-0.4 over most of the face.
- **3.4** Contour depths below the top, wide slab (100 × 20 m). (Rf, from [44] Fig. 7b)

  | Along the length | 0.8 | 0.6 | 0.4 | 0.2 |
  |---|---|---|---|---|
  | mid-length | 1.1 m | 2.3 m | 4.9 m | 11.3 m |
  | 20 m from the end | 1.5 m | 2.8 m | 6.2 m | 12.3 m |
  | 10 m | 2.0 m | 3.5 m | 8.0 m | 14.8 m |
  | 5 m | 2.3 m | 5.5 m | 10.7 m | 18.1 m |
  | 2 m | 2.9 m | 7.7 m | 12.9 m | 19.4 m |
  | 0.5 m | 3.4 m | 8.8 m | 13.5 m | reaches the bottom corner |

  The 1.0 contour lies within about 0.4-2 m of the top. The 1.2 contour appears only near the corners.
- **3.5** High-rise slab (50 × 60 m), same method. Mid-length: 0.4 at 3.7 m, 0.2 at 10.8 m. 0.5 m from the end: 0.8 at 3.9 m, 0.6 at 7.1 m, 0.4 at 13.5 m, 0.2 at 23.2 m. In metres, the wet zone is about as deep as on the 20 m slab. It is a smaller share of the height. (Rf, from [44] Fig. 7c)
- **3.6** The higher and wider the building, the stronger the wind-blocking effect and the drier its lower facade. [44] (R)
- **3.7** Choi (1994): a 40 m tall, 10 m wide tower in thirds across and quarters up. Catch ratios at a 10 m/s reference wind (at 250 m): top side strip 0.46-0.47, top centre 0.41-0.44, bottom side 0.09-0.11, bottom centre 0.05-0.08. At 20 m/s: 1.17-1.19, 1.16-1.23, 0.47-0.51, 0.34-0.43. At 30 m/s: 2.15-2.37, 2.03-2.20, 1.39-1.43, 1.30-1.31. [42] (R, its Table 5)
- **3.8** Etyemezian et al.: the 42-storey Cathedral of Learning as a 30 × 30 × 160 m block, in 3 strips × 5 rows of 10 × 32 m. At 10 m/s, 1.25 mm drops: top row 49 / 41 / 49 %. Lower rows: sides 4.6-31 %, centre 0-5.8 %. At 1.25-2.5 m/s the top row got 1-11 % and the rows below 2.4 % at most. [45] (R)
- **3.9** Same study, measured weather over 7 weeks (rain at 1210 mm/yr equivalent). The mostly white Fifth Avenue face: 59-104 mm/yr in the top row, 23-64 at the sides below, 1.8-7.4 in the centre strip below. The heavily soiled Forbes Avenue face: 18-24 mm/yr in its top row. [45] (R)
- **3.10** ISO 15927-3 (CEN draft table). Multi-storey flat-roof building: average W = 0.2 "for e.g. ten storey". Distribution: 0.5 for the top 2.5 m, 0.2 for the remainder. Two-storey flat roof: 0.5 / 0.4 / 0.2 from top to bottom. Note: the data apply to "multi-storey blocks of normal aspect width". [42] (Rf, its Fig. 16)
- **3.11** The ISO model assumes the same exposure across the width, although measurements show it rises from the middle to the sides. ISO wall factors and Straube-Burnett RAF can differ by more than 2× at the top and side edges of high-rise buildings. [43] (R)
- **3.12** Straube and Burnett RAF. Low-rise wide building (H/W much less than 1): 0.8-1.0 along the top, 0.5-0.8 in an arch below, under 0.5 elsewhere. The arch comes lower at the ends. Tall building (over 10 m, H/W much more than 1): 0.9-1.0+ in a frame along the top and both sides, then 0.5-0.9, then under 0.5. [43] (Rf, its Fig. 2)
- **3.13** Stockholm concrete facades (Beijer & Johansson 1976), four buildings. Wind-driven rain at mid-height was 20-40 % of the top value; at 30 % of the height, 5-30 %. Runoff was 1-10 L/(m·h). It starts at the top and peaks some way down. [44] (R, and Rf from its Fig. 19)

**What the wetting does to the look**

- **3.14** Soot-era limestone (Cathedral of Learning): sections with more rain matched the white areas; soiled areas got less rain. The rain landing above a spot also matters, through runoff. [45] (R)
- **3.15** Over 60 years the stone soiled while still being built. Pollution fell from the late 1940s-50s. Rain then slowly washed the corners, upper floors and windward faces white. Washing took decades; soiling is much faster. [46] (A, via helper)
- **3.16** PCI: run-off usually cleans the top of a building, then picks up dirt and soils lower down. Where it reaches the zone sheltered by the ground vortex it soaks in and leaves "a typical zigzag dirt line". Rain-washed parts stay clean while the rest soils. Its photo shows a pale top and a dark, streaked lower wall. [47] (R)
- **3.17** Stockholm: the top 4-5 m of the 20 m concrete facade (a fifth to a quarter) is white-washed. Below it the wall is soiled, with a ragged, fingered boundary. [44] (Rf, its Fig. 19)
- **3.18** Atmospheric dirt soils fairly evenly. Runoff rinses some places pale ("white washing") and leaves dirt where it soaks in ("dirt washing"). Together this is "differential surface soiling". [44] (R)
- **3.19** Japan, 1992-94: the high-rise test tower of the Housing and Urban Development Corporation (UR's predecessor) in Hachioji. White paints on boards at 31, 55, 79 and 108 m, four orientations, 24 months. Wall rain Rv = 0.0527 × Rh × V × D. More wall rain first soiled faster. Once the dirt load saturated, more wall rain washed it off. After 24 months, higher positions were less soiled. East and north faces soiled faster than south and west. [48] (R*)
- **3.20** Kyoto survey: about half of buildings had algae soiling, whatever the greenery, water or density nearby. 60 % of soiled parts were directly rain-wetted; 30 % rarely got rain. Most soiled parts faced north. Every soiled sample held algae, on concrete, wood and metal. Surfaces above 40 °C for months, with RH under 20 %, killed the algae and stayed uncoloured. [49] (R)
- **3.21** Kyoto street surveys: 322 of 435 buildings (74 %) had algae soiling; the paper's conclusion says about half. About 70 % of soiled buildings were soiled on rain-wetted parts. North walls had about 2× the soiled areas of south walls. Soiling ran down from roof edges and window bottoms and grew around cracks. Painted walls were soiled most often. "Algae growth appeared to be concentrated along the course of running rainwater." [50] (Rh)
- **3.22** Algae generally need 80 % RH or more. The wall just under eaves stayed humid longer than the wall 1 m lower. [51] (Rh)
- **3.23** Chiba: 234 of 8,776 buildings (2.7 %) had rain streaks. North 37 %, east 26 %, west 22 %, south 15 %. Sources: window surrounds 62 %, projections 19 %, parapets 17 %, joints 2 %. Coated finishes 61 %. [52] (R)
- **3.24** Tokyo area: copings (笠木) were the top source of streaks. Causes: short overhangs, cracked or unsealed mortar copings, no drip. [53] (Rh)
- **3.25** 32 paints facing south for 11 years 4 months: staining was lower at 11 years than at 2 years. The more chalking and gloss loss, the more stain stuck. [54] (R)
- **3.26** Holzkirchen, Germany: staining mainly on west walls, the driving-rain side. Worst on wet but shaded parts. Less than 1 K of extra warmth stopped growth (clean 5 cm spots over anchors). [55] (R)
- **3.27** Cleaner air means more growth. Sulphur dioxide long held algae back in Europe. [56] (Rh) Facades facing the main wind are colonised more easily; typical spots include north walls, overhangs, drains and water streaks. [57] (Rh)
- **3.28** Reported growth thresholds: 70-80 % surface RH. [58] (Rh)
- **3.29** Not found: measured biological cover at the top corners of tall facades; a Japanese source contrasting soot-era with clean-air soiling.

**A correction to the rulebook**

- **3.30** Rule F5's origin says "the top quarter takes 41-47 % of the driving rain". This comes from docs/redesign/research/coatings-concrete-corrosion.md §4, citing the rust note's S31. In Choi's table, 0.41-0.47 are catch ratios of the top-centre quarter at 10 m/s, not shares. From the same table, the top quarter takes 55 % of the facade's driving rain at 10 m/s, 38 % at 20 m/s and 32 % at 30 m/s. (calc from [42])

### Proposed bands

- **B3.1** Wetting map for our 80 × 30 m slab. In metres, the wet zone is about as deep on the 20 m and the 60 m slab (3.4, 3.5), so use those depths directly. Catch ratios at U10 = 10 m/s, Rh = 1 mm/h (S for both slabs [44]; using them for ours is I):
  - top corner 1.1-1.45;
  - mid-length: 0.8 within about 1 m of the top; 0.4 at 4-5 m down; 0.2 at about 11 m; under 0.05 below about 25 m (60 m slab). Our bottom 10 m: about 0.05-0.15 (I);
  - within 0.5-2 m of an end: 0.6 down to 7-9 m; 0.4 down to 13-13.5 m; 0.2 down to 19-23 m.
  - For a mask, divide by the corner value: 0.55 for the top metre mid-length, about 0.3 at 5 m, about 0.15 at 11 m (calc).
- **B3.2** The corner zone, where the 0.4-0.6 contours bend down: the last 5-10 m of the length (1-3 bays) and the top 7-14 m (3-5 storeys). It is about 3-6× wetter than the facade's mid-height centre. I from [44] Fig. 7b-c (3.4, 3.5). It contains the user's "end two bays, top three storeys".
- **B3.3** Top band: the top 2.5 m (one storey) is 2.5× wetter than the wall below. S [42] (ISO/CEN).
- **B3.4** Peak ratios: top corner about 6-7× the facade's mid-height centre on the 20 m slab (calc: 1.45 against about 0.2-0.25 at 10 m down [44]); about 10× on a 30 m slab (I). 20-30× against the centre of the face on taller buildings (S [47]; [44]: 1.14 against under 0.05).
- **B3.5** Look of the corner zone at Derelict (E 18 or more), humid Japan, clean-air decades:
  - North and east faces: mean darkness at least 1.3× the wall mean (keep F5's 1.6-3×). Green-black growth along runoff paths, streaks off the coping, dark bands at cracks. Never lighter than the wall mean. I from S [49][50][52][48].
  - South and west faces (sun-baked): the zone may sit ΔL* +3 to +8 above the wall mean, from washing and chalk. Dark streaks and growth must still cover 20-40 % of it, at drips, cracks and the coping. I from S [48][49][54]; numbers C.
- **B3.6** The washed area's lower boundary is jagged and fingered, not a smooth gradient. S qualitative: the "zigzag dirt line" [47] and the fingers in [44] Fig. 19. Finger length 0.3-2 m: C.
- **B3.7** Rule F5's corner box: widen it from 1.5 × 1.5 m to the zone in B3.2. Grade it: strongest at the arris, fading over 5-10 m across and 7-14 m down. I.
- **B3.8** Top-band streak sources: copings and parapets (S [52][53]). Streaks start within 0.15 m under the coping, as rule G1 does. North faces carry 37 % of streaked buildings against 15 % south (S [52]).
- **B3.9** Which regime: wash the wet zone pale where soot or dust dominates and the surface is sound: 20th-century industrial cities [45][46][47], the first 2 years on new paint [48], and sun-baked faces [49]. Darken and green it where air is clean, the climate humid, the face shaded and the paint chalky: 45 years of neglect in Japan [49][50][54][56]. S for each regime; applying them to our building is I.

---

## 4. What the generator took

- **The crack** (B1.2-B1.7): a self-affine trace, octaves from 1.25 mm to 10 cm with the measured scaling (exponent 0.75
  to 10 mm, 0.4 above), the small octaves at 1.5x for the user's zigzag; soft-limited at 4 mm, never past 5 mm from the
  groove's middle. Visible tortuosity 1.046 over 20 seeds (B1.7: 1.03-1.07); at the player's 1:1 view on round L's
  builds 1.058 / 1.051 / 1.051 at Typical / Worn / Derelict, at most 3.4 / 3.4 / 3.4 mm from the groove's middle (N6's
  path clause).
- **The tank** (B2.4-B2.7): runs only under its top edge and each flange row, one per 0.2-0.5 m, 0.1-0.6 m long; a
  yellowed grey-tan film (chalked, UV-yellowed polyester and dirt); grime and growth under each flange, more on the
  north; rust runs under most bolts (12 per metre of bolt line at rust 1.0). The stand: the steel above the roof seeded
  along its members and twice as wet; it rusts on every face, so R3's railing rules leave it to A7.
- **The top corners** (B3.2, B3.5): the top-end zone 8 m along by 10 m down, its dirt at least the wall's from Derelict
  (its large-scale tone floored at the wall's mean, as at the splash zone).
- **F5's origin**: 32-55 %, not 41-47 % (3.30).

## 5. Sources

1. Darma I.S., Sugiyama T., Promentilla M.A.B. "Application of X-ray CT to study diffusivity in cracked concrete through the observation of tracer transport." Journal of Advanced Concrete Technology 11, 266-281, 2013. https://eprints.lib.hokudai.ac.jp/dspace/handle/2115/54934 (R)
2. Mengel L., Krauss H.-W., Lowke D. "Water transport through cracked concrete structures..." Materials 15, 5807, 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC9456823/ (R)
3. Lee, Shin, Lee. "Crack width evaluation of cracked mortar specimen using gas diffusion characteristics." Materials 16, 586, 2023. https://pmc.ncbi.nlm.nih.gov/articles/PMC9861096/ (Rh)
4. Akhavan A., Shafaatian S.M.H., Rajabipour F. "Quantifying the effects of crack width, tortuosity, and roughness on water permeability of cracked mortars." Cement and Concrete Research 42, 313-320, 2012. https://manuscript.isc.ac/Inventory/10/1217069.htm (A)
5. Saouma V.E., Barton C.C., Gamaleldin N.A. "Fractal characterization of fracture surfaces in concrete." Engineering Fracture Mechanics 35, 47-53, 1990. https://corescholar.libraries.wright.edu/ees/112 (A)
6. Carpinteri A., Chiaia B. "Multifractal nature of concrete fracture surfaces and size effects on nominal fracture energy." Materials and Structures 28, 435-443, 1995. https://staff.polito.it/alberto.carpinteri/papers/CARPINTERI_1995_N.148_MS.pdf (R)
7. Mourot G., Morel S., Bouchaud E., Valentin G. "Roughness development of mortar fracture surfaces." ICF11 conference, 2005. https://gruppofrattura.it/ocs/index.php/ICF/ICF11/paper/download/10170/9550 (R)
8. Ponson L. et al. "Anisotropic self-affine properties of experimental fracture surfaces." International Journal of Fracture 140, 27-36, 2006. Preprint: https://arxiv.org/abs/cond-mat/0601086 (R)
9. Morel S., Bonamy D., Ponson L., Bouchaud E. "Transient damage spreading and anomalous scaling in mortar crack surfaces." Physical Review E 78, 016112, 2008. https://authors.library.caltech.edu/11234 (A, via helper)
10. Pundir M., Anciaux G. "Numerical generation and contact analysis of rough surfaces in concrete." Journal of Advanced Concrete Technology 19, 864-885, 2021. https://www.jstage.jst.go.jp/article/jact/19/7/19_864/_article/-char/en (R)
11. Issa M.A., Issa M.A., Islam M.S., Chudnovsky A. "Fractal dimension - a measure of fracture roughness and toughness of concrete." Engineering Fracture Mechanics 70, 125-137, 2003. https://manuscript.isc.ac/Inventory/10/2340300.htm (A, via helper)
12. 大谷博 (Otani H.). 「鉄筋コンクリート造外壁のひびわれ対策における収縮目地の効果に関する研究」 (control joints as a crack countermeasure in RC external walls). AIJ Journal of Structural and Construction Engineering 392, 18-25, 1988. https://www.jstage.jst.go.jp/article/aijsx/392/0/392_KJ00004080924/_article/-char/ja (R*)
13. 平岩陸・朴相俊 (Hiraiwa R., Park S.). 「誘発目地によるひび割れ発生状況の変化に関する解析的研究」. JCI Proceedings 40(1), 2018. https://www.data.jci-net.or.jp/data_pdf/40/040-01-1069.pdf (abstract R; body Rh)
14. 大阪府 (Osaka Prefecture). 設計補助資料 資料1 「耐震壁のひび割れ誘発目地が剛性および耐力に与える影響」. Undated, after 2020. https://www.pref.osaka.lg.jp/documents/35034/12_dai2busekkeihozyosiryo_1.pdf (Rh)
15. 閑田ほか (Kanda et al., Kajima). 「耐震壁の収縮ひび割れ誘発目地に関する実験検討」. JCI Proceedings 30(1), 2008. https://www.data.jci-net.or.jp/data_pdf/30/030-01-1067.pdf (Rh)
16. 大林組 (Obayashi Corp.). 「外壁の誘発目地工法『カラム目地工法』」. Obayashi chronicle, about 2011. https://www.obayashi.co.jp/chronicle/database/t71.html (R)
17. 松井亮夫ほか (Matsui A. et al.). 「誘発材に異形鉄筋を用いたRC造耐震壁の長期ひび割れ性状に関する研究」. JCI Proceedings 38(1), 2016. https://www.data.jci-net.or.jp/data_pdf/38/038-01-1088.pdf (R)
18. 阿部諭史ほか (Abe S. et al.). 「設置が容易で確実なひび割れ誘発目地の適用効果に関する検討」. JCI Proceedings 33(2), 2011. https://www.data.jci-net.or.jp/data_pdf/33/033-02-1228.pdf (Rh)
19. 日本道路協会 (Japan Road Association). Pavement repair case sheet izi-shuzen_03 (title not confirmed). Undated. https://www.road.or.jp/img/technique/pdf/izi-shuzen_03.pdf (Sn)
20. 張玉露ほか (Zhang Y. et al.). 「乾燥収縮ひび割れの開閉挙動に及ぼす壁面温度と部材拘束条件の影響に関する研究」. JCI Proceedings 41(1), 2019. https://data.jci-net.or.jp/data_pdf/41/041-01-1066.pdf (R)
21. 国土交通省 (MLIT). 「長期修繕計画作成ガイドライン・同コメント」 (long-term repair plan guideline). 2008, revised 2024. https://www.mlit.go.jp/jutakukentiku/house/content/001747006.pdf (R)
22. 鈴木・永井・高橋・松井 (Suzuki et al.). 「シーリング材の劣化評価方法に関する研究 その1」. Nihon University CIT meeting 45, paper 4-83, 2012. https://www.cit.nihon-u.ac.jp/laboratorydata/kenkyu/kouennkai/reference/No.45/pdf/4-83.pdf (R)
23. 塚越雅幸ほか (Tsukagoshi M. et al.). 「アクティブサーモグラフィによる塗膜系仕上材料下のコンクリートひび割れ位置の推定法の提案」. JCI Proceedings 40(1), 2018. https://www.data.jci-net.or.jp/data_pdf/40/040-01-1296.pdf (Rh; test widths R)
24. "Crackbridging Summary" (EN 1062-7 classes). Scribd, undated. https://www.scribd.com/document/634297953/Crackbridging-Summary (Sn)
25. van Mier J.G.M. "Mode I fracture of concrete: discontinuous crack growth and crack interface grain bridging." Cement and Concrete Research 21, 1-15, 1991. https://trid.trb.org/View/366568 (A, via helper)
26. ICC-ES. "ESR-4446 FRP Panel Tank (HISHITANK)", Mitsubishi Chemical Infratec. Reissued August 2026. https://icc-es.org/wp-content/uploads/report-directory/ESR-4446.pdf (R)
27. 積水アクアシステム (Sekisui Aqua Systems). 「セキスイパネルタンク」 catalogue, code 240412, 2024. https://www.sekisuia.co.jp/wp-content/uploads/2022/10/②セキスイパネルタンク-2.pdf (Rh; Latin text and numbers R*)
28. Blaga A. "CBD-205 Glass fibre-reinforced polyester composites." Canadian Building Digest, NRC Canada, 1979. https://web.mit.edu/parmstr/Public/NRCan/CanBldgDigests/cbd205_e.html (R)
29. 積水アクアシステム (Sekisui Aqua Systems). 「タンクリニューアル」 (r2) renewal brochure, about 2020. https://www.sekisuia.co.jp/wp-content/uploads/2022/10/③タンクリニューアル_-r2.pdf (R)
30. Jain, Saxena, Bansal, Asthana. "Weathering behaviour of glass fibre reinforced polyester sheets - 10 years outdoor exposure." Durability of Building Materials, vol. 2. https://mci.si.edu/node/1196788 (Sn)
31. Burn et al. "Climatic degradation of translucent GRP." Taylor & Francis chapter. https://www.taylorfrancis.com/chapters/edit/10.4324/9781315025025-71/climatic-degradation-translucent-grp-burn-bruno (Sn)
32. Keller T., Theodorou N.A., Vassilopoulos A.P., de Castro J. "Effect of natural weathering on durability of pultruded glass fiber-reinforced bridge and building structures." Journal of Composites for Construction, 2016. https://infoscience.epfl.ch/record/217785 (A, via helper)
33. Allied Moulded Products. "ULTRAGUARD Material Formulation." 2025. https://alliedmoulded.com/wp-content/uploads/Ultraguard_Bulletin_2025.pdf (Rh)
34. Crump L.S. "Evaluating the durability of gel coats using outdoor accelerated weathering techniques." SPI, 1996. https://www.osti.gov/biblio/392414 (A, via helper)
35. 富板・樫野 (Tomiita, Kashino). 「繊維強化プラスチック成形板の屋外ばくろ試験」. AIJ, 2000. https://cir.nii.ac.jp/crid/1390001205638690688 (Sn)
36. エスケー化研 (SK Kaken). 「ミラクプライマーSR」 (primer for FRP tank exteriors), 2022. https://www.paint-city.com/imgdb/webman_file/214-1.pdf (R*)
37. 日本溶融亜鉛鍍金協会 (Japan Galvanizers Association). 「溶融亜鉛めっきの耐食性」. Undated web page. https://www.aen-mekki.or.jp/mekki/corrosion-resistance/ (R)
38. 日本溶融亜鉛鍍金協会 (Japan Galvanizers Association). 「めっきFAQ」. Undated web page. https://www.aen-mekki.or.jp/mekki/faq/ (Rh)
39. 日建連 (Japan Federation of Construction Contractors). Q&A A-7-28, 溶融亜鉛めっき JIS 改正, 2024. https://nikkenren.com/kenchiku/sekou/steel_frame_Q&A/A-7-28.pdf (Rh)
40. 日建連. Q&A A-7-12, 異種金属接触腐食 (galvanic corrosion), 2019. https://www.nikkenren.com/kenchiku/sekou/steel_frame_Q&A/A-7-12.pdf (Rh)
41. 国税庁 (National Tax Agency). 「耐用年数（建物／建物附属設備）」. https://www.keisan.nta.go.jp/r5yokuaru/aoiroshinkoku/hitsuyokeihi/genkashokyakuhi/taiyonensutatemono.html (Rh)
42. Blocken B., Carmeliet J. "A review of wind-driven rain research in building science." Journal of Wind Engineering and Industrial Aerodynamics 92, 1079-1130, 2004 (preprint). Includes Choi's Table 5 and the CEN draft wall factors (Fig. 16). https://aecb.net/wp-content/uploads/2024/11/Blocken_Carmeliet_A-review-of-wind-driven-rain-research-in-building-science-2.pdf (R; Fig. 16 Rf)
43. Blocken B., Carmeliet J. "Overview of three state-of-the-art wind-driven rain assessment models and comparison based on model theory." Building and Environment 45, 691-703, 2010 (preprint). Includes the Straube-Burnett RAF figure. https://www.urbanphysics.net/2010_BAE_BB_JC_2010_WDRcomp_review__Preprint.pdf (R; Fig. 2 Rf)
44. Blocken B., Derome D., Carmeliet J. "Rainwater runoff from building facades: a review." Building and Environment 60, 339-361, 2013 (preprint). Fig. 7 reproduces the CFD of Blocken & Carmeliet 2006; Fig. 19 reproduces Beijer & Johansson 1976. https://www.urbanphysics.net/2013_BAE_Runoff_Review__Preprint.pdf (R; Figs 7, 15, 19 Rf)
45. Etyemezian V., Davidson C.I., et al. "Impingement of rain drops on a tall building." Atmospheric Environment 34, 2399-2412, 2000. https://www.nps.gov/subjects/ncptt/upload/2000-12.pdf (R)
46. Davidson C.I., Tang W., et al. "Soiling patterns on a tall limestone building: changes over 60 years." Environmental Science & Technology 34(4), 560-565, 2000. https://www.osti.gov/biblio/20020727-soiling-patterns-tall-limestone-building-changes-over-years (A, via helper)
47. PCI (Precast/Prestressed Concrete Institute). "Designer's Notebook DN-29: Weathering." About 2013. https://www.saraschok.com/corporate787/corporateFiles/1834/DN-29Weathering.pdf (R)
48. 橘高義典・鈴木清隆 (Kitsutaka Y., Suzuki K.). 「外装仕上材料の汚染に及ぼす高さ・方位の影響 その1」 (influence of height and direction on the soiling of external finishes, part 1). 日本建築仕上学会論文報告集 3(1), 20-25, 1995. https://www.jstage.jst.go.jp/article/jsftjounals/3/1/3_KJ00002574712/_article/-char/ja (R*)
49. 中島ほか (Nakajima M., Hokoi S., Ogura D.). 「建物外壁における藻類の生育状況に関する研究」 (algal growth on exterior walls). Journal of Environmental Engineering, AIJ 80(710), 331-337, 2015. https://www.jstage.jst.go.jp/article/aije/80/710/80_331/_article/-char/ja (R, English summary)
50. Nakajima M., Hokoi S., Ogura D., Iba C. "Relationship between environmental conditions and algal growth on the exterior walls of the Ninna-ji Temple, Kyoto." Energy Procedia 78, 1329-1334, 2015. https://repository.kulib.kyoto-u.ac.jp/server/api/core/bitstreams/bca6bd1e-1a26-45ee-b0e7-b62792b95931/content (Rh)
51. 中島ほか (Nakajima M. et al.). 「軒下外壁における藻類の生育状況に関する研究」. AIJ Kinki branch meeting, 2011. https://repository.kulib.kyoto-u.ac.jp/server/api/core/bitstreams/705353c5-e489-42f4-bf1d-909060c0080b/content (Rh)
52. 大西智哲・松井勇・湯浅昇 (Onishi T., Matsui I., Yuasa N.). 「建築外装材料の雨筋よごれの実態調査」. Nihon University CIT meeting 43, paper 4-4, 2010. https://www.cit.nihon-u.ac.jp/kouendata/No.43/4_kenchiku/4-004.pdf (R)
53. 岡部貴之ほか (Okabe T. et al.). 「建物外装の雨筋よごれの実態調査」. Nihon University CIT meeting 44, paper 4-9, 2011. https://www.cit.nihon-u.ac.jp/laboratorydata/kenkyu/kouennkai/reference/No.44/pdf/4-9.pdf (Rh)
54. 下田ありさほか (Shimoda A. et al.). 「長期屋外暴露試験による各種塗膜面の雨筋よごれと表面劣化に関する研究」. Journal of Structural and Construction Engineering, AIJ 91(844), 705-715, 2026. https://www.jstage.jst.go.jp/article/aijs/91/844/91_705/_article/-char/ja (R)
55. Kuenzel H.M., Sedlbauer K. "Biological growth on stucco." ASHRAE Buildings VIII conference, about 2001. https://publica-rest.fraunhofer.de/server/api/core/bitstreams/264e5ffa-2afa-420c-bb8d-150e30ffd87a/content (R)
56. VDPM, BAF, BFS, VdL with Fraunhofer IBP. "Merkblatt Mikrobiologischer Bewuchs auf Fassaden." November 2020. https://www.lacke-und-farben.de/fileadmin/user_upload/Merkblatt_Mikrobiologischer_Bewuchs_11_2020.pdf (Rh)
57. RIBuild (EU Horizon 2020 project). "Typical damages: algae growth." Undated. https://ribuild.squarespace.com/algae-growth (Rh)
58. Johansson S., Wadsö L., Sandin K. "Estimation of mould growth levels on rendered façades based on surface relative humidity and surface temperature measurements." Building and Environment 45, 1153-1160, 2010. https://lup.lub.lu.se/search/files/3016345/1579740.pdf (Rh)
## 6. Actions

| # | Action | Status |
|---|---|---|
| 1 | The groove's crack as a self-affine trace (B1.2-B1.7) | done (`examples/danchi/weathering/generator/wx_hires.py` `crack_path`, CRACK_OCT, and the groove's direction handed to the check; N6's path bands in `examples/danchi/weathering/generator/wx_texcheck.py`, rulebook 1.9) |
| 2 | Branches and bridged breaks (B1.10) | parked (craft estimates; the breaks along the joint already come from the crack's coverage; revisit if a review asks for more crack detail) |
| 3 | A sealed joint's failure (B1.12: a dark gap along one edge, crazing) | parked (the kit's grooves are unsealed; revisit if the kit gets sealant) |
| 4 | Cracks on the open wall beside shallow joints (B1.11: 30-40 %) | parked (the crack tracer of decayed-preset-evaluation action 4) |
| 5 | The FRP tank: runs from the top edge and the flanges, a yellowed film, grime under the flanges, bolt-row rust (B2.4-B2.7) | done (`examples/danchi/weathering/generator/weather_fields.py` FRP_STREAKS, FRP_WASH, C_FRP_DIRT, FRP_FLANGE, FRP_BLEED; rule A7) |
| 6 | Fibre bloom at the tank's surface (B2.2) | parked (needs a fibre-bloom detail tile for the fine stage; revisit at the next close-up of the roof) |
| 7 | The tank's stand rusting at 45 years (B2.9-B2.10) | done (`examples/danchi/weathering/generator/rust_flow.py` ROOF_SEEDS, C_ROOF, W_ROOF; A7's stand clause) |
| 8 | The top-end zone per B3.2, never cleaner than the wall | done (`examples/danchi/weathering/generator/weather_fields.py` F6_M, F6_FLOOR; rule F6) |
| 9 | Streak and growth cover per orientation in the zone (B3.5: 20-40 % on sun faces; N and E at least 1.3x the wall) | parked (F6 binds the zone's mean dirt; revisit when the north front's corners are reviewed) |
| 10 | F5's origin corrected (3.30) | done (rulebook 1.9 F5 and its revision; `scripts/skill_lint.py` entry) |
| 11 | A washed, fingered regime for sooty-city or sun-baked variants (B3.6, B3.9) | parked (Derelict in humid clean air soils its wet zones; revisit if a sooty-city variant is wanted) |
