# The Decayed facade: dirt, growth, paint and rust after 25 vacant years

Date: 2026-11-09. For the Decayed preset of `docs/redesign/research/decayed-preset-evaluation.md`: the most neglected
danchi (about 45 years old) left vacant 25 more years, at rulebook 1.8 (12abbaa). Round L held Decayed back because
rules calibrated on lighter levels fail: the D ratios of F5 (top band, top corners), G5 (joint crossings) and G7
(inside corners, recesses); the growth-cover ratios of F5 and G7; M2's black share; P2 and P3 past 25 % paint loss;
C3 and D1 as marks merge. This note asks what a real facade looks like then. Research only: nothing was changed. It
builds on round L's `joint-cracks-tank-corners.md` (driving rain, Kyoto algae) and on `coatings-concrete-corrosion.md`
§2, `weathering-organic-growth.md` and `weathering-rust-water.md` §6.

## Conventions

- [S n]: source n states it. Reading key: (R) I read the source text; (Rh) the fetch tool read the page and
  summarised it for me; (A) abstract or landing page only; (Sn) search snippet only; (via n) second-hand, read in
  source n; (L) read in round L's note, not re-opened here; (repo) an existing note in `docs/redesign/research/`.
- [I]: my inference from sources, logic given. (calc): my arithmetic on sourced numbers or on the brief's numbers.
- [C]: a craft estimate with no source.
- D = 1 − Y/Y_clean, as in the rulebook. For a zone against its reference, the luminance ratio is
  r = Y_zone/Y_ref = (1 − D_zone)/(1 − D_ref), and ΔOD = −log10 r. ΔL* uses CIE 1976 lightness with Y_clean = 0.60
  (L* 82).
- Quotes are paraphrased. Sources on stone or roofs are flagged.

## Limits of this round

- English PDFs were read with pdftotext after fetching. Japanese PDFs in Shift-JIS fonts could not be decoded (a BRI
  soiling lecture, two Kyoto algae reports, a Hokkaido report).
- Seen only as abstracts: [6], [9], [10–12], [19]. The 2009 ceiling values [5] are second-hand, via [4].
- Not found anywhere:
  - a decades-long reflectance series for painted concrete facades;
  - measured zone-against-wall soiling contrast over 20–50 years on any facade;
  - maximum biological cover per wetness class, or measured cover at top corners;
  - area shares of black, green and orange growth on old facades;
  - the share of paint loss by zone as total loss rises; flake or island sizes past ISO 4628-5's 15 %;
  - measured colours of decades-old rust stains on concrete.

## Key answers

1. **Soiling levels off.** Long exposures fit models with a ceiling: a bounded exponential [S 4] or a spreading
   opaque soil layer [S 1]. The square-root fit suits only the first few years [S 4, 6, 7].
2. **The air sets the ceiling.** Lightness after infinite soiling is 75–80 % of clean in remote air (elemental carbon
   under 1 µg/m³), 60–70 % at 2–3 µg/m³, 30–40 % beside heavy traffic [S 5 via 4]. On an off-white wall that is
   D 0.42–0.51, 0.58–0.71 and 0.88–0.93 (calc). Decayed's open wall, D 0.44, sits at the clean-air ceiling.
3. **Years to decades.** White wall coats in Milan lost 0.20 of solar reflectance in 4 years, then nearly stopped
   [S 2]. Fitted rates give e-folding times of about 2 years at kerbside soot and 20–27 at 1 µg/m³ (calc, [S 4]).
4. **Large zones keep their contrast; fine marks merge.** Under cleaner air, a soot-black tower's washed corners and
   upper floors turned white over decades while sheltered parts stayed dark [S 8, 9]. Paint-panel streaks widened and
   spread over the whole face by 11 years [S 13].
5. **Contrast reads as a luminance ratio.** Dark patches follow Weber's law [S 15]; deposits act as an optical
   density [S 14]. In the brief's numbers the top corners keep r ≈ 0.60 (ΔL* ≈ 13) from Derelict to Decayed while
   their D ratio falls from 1.79 to 1.51 (calc).
6. **Growth follows water and saturates there.** Kyoto: north walls about 2× the algae soiling of south walls, 60–70 %
   of it on rain-wetted parts; hot walls stayed clean [S 16c, 16d]. Galway: a grey-black film on every weathered wall
   [S 18]. Maximum cover per wetness class: not found.
7. **Old growth goes black on exposed faces.** Long-standing biofilms are dark cyanobacteria [S 18, 20, 21, 23]; green
   algae lead younger growth in Europe [S 19, 22]; rust-red *Trentepohlia* grows mainly on concrete [S 18]. Area
   shares: not found.
8. **Paint loss spreads out of the wet zones.** Facade severity rises steadily with age; some facades pass 63 %
   [S 26]. Zone shares: not found. A saturating model puts the zones' share at 58–73 % at 25–50 % loss (§3.2, I).
9. **Paint islands come late.** Random patches join only near 68 % cover [S 29]. At 25–50 % loss the film still
   holds together, with holes; islands need about 50–70 % local loss (I).
10. **Old rust stains are browner at the head**, compact brown at the source with reddish-brown and yellow-orange
    bands beyond; older ones hold more hematite and maghemite [S 30].

---

## 1. Soiling at long times

### 1.1 Models

- **Square root**: L*_t = L*_0 − SC·√(TSP·t); fits sheltered surfaces over a few years [S 4 (R), 6 (A), 7 (A)].
- **Bounded exponential**: L*_t = (L*_0 − L*_∞)·exp(−SC_e·TSP·t) + L*_∞; the more physical model for long periods
  [S 4 (R), citing Brimblecombe and Grossi 2004, 2009].
- **Opaque soil layer**: aged = γ + β·(initial − γ); γ is the layer's reflectance, 1 − β the covered share [S 1 (R)].
  In lightness: L*/L*_0 = (1 − AC) + (L*_p/L*_0)·AC, settled particles L*_p ≈ 30; 2 % cover is perceptible, 5 % brings
  complaints [S 4 (R), citing Grossi et al. 2003].
- Exposed surfaces soil erratically (deposition against washing). A 30 % reflectance loss, the usual cleaning trigger,
  came after 5.5–8.8 years in Oporto [S 6 (A)].

### 1.2 Levels and time scales

| Source | Surface | Result |
|---|---|---|
| [S 1] (R) | roof products, 3 years (solar band) | soil layer γ = 0.20 for all types; β = 0.76 for field-applied coatings; Title 24: aged = 0.20 + 0.70 (initial − 0.20) |
| [S 2] (R) | vertical ETICS coats, Milan, N and S, open and under a 10 cm overhang, 48 months | white 0.75 → 0.55 solar, beige 0.46 → 0.38; ΔL* to −16 (white), −3.5 to −5 (beige); L* nearly stable in year 4; exposures differed by ≤ 0.03; soot, no growth |
| [S 3] (A) | roof coatings | most loss in year 1; little after year 2 |
| [S 5 via 4] (R) | stone, long term | L*_∞/L*_0 = 0.75–0.80 (EC < 1 µg/m³), 0.60–0.70 (2–3), 0.30–0.40 (> 10) |
| [S 4] (R) | porous limestone, Granada, 2 years | SC_e about 0.9–1.4 × 10⁻⁴ per day per µg/m³ of black carbon |

Calc:
- [S 2]'s white and beige coats fit one ceiling: 0.20 = f·(0.75 − R∞) and 0.08 = f·(0.46 − R∞) give R∞ ≈ 0.27,
  f ≈ 0.41: 41 % of the way to a soil layer near 0.27 in 4 years, close to [S 1]'s 0.20.
- Ceilings as D for L*_0 = 80–85: remote 0.42–0.51, urban background 0.58–0.71, traffic 0.88–0.93. Settled
  particles at L* 30 give D 0.91, matching Decayed's darkest pixels (D 0.92).
- e-folding time 1/(SC_e·BC): about 2 years at 15 µg/m³ of black carbon, 4 at 4–5, 20–27 at 1. Fitted on 2 years of
  limestone: order of magnitude only.

[I] Seventy years is several time constants, so the open wall should sit near its ceiling. No decades-long series
exists for painted concrete.

### 1.3 Do zone contrasts persist?

- **They grew where washing won.** At Pittsburgh's Cathedral of Learning, pollution fell from the late 1940s. Rain
  slowly washed the corners, upper floors and windward faces white; sheltered areas stayed dark. Washing took decades,
  soiling much less [S 9 (A)]. By 1995 the top third was nearly clean; deposition and washing compete, and the balance
  sets the pattern [S 8 (Rh)]. Limestone with soot crusts.
- **Japan, early years.** On a Hachioji test tower (white paints, 24 months), more wall rain first soiled faster;
  once the dirt saturated, it washed off, and higher positions ended less soiled [S 16b (L)].
- **Fine streaks merge.** 32 paints faced south for 11 years 4 months. Streaks were sharp at 6 months and 2 years; by
  11 years they were wide and the dirt was spread over the whole face. Low-soiling paints matched ordinary ones by
  then, and chalky, dull coats held the most dirt [S 13 (R)]. Small south-facing panels.
- **Short-term shelter.** A 10 cm overhang made no measurable difference in 4 years [S 2]; in Granada, exposed faces
  soiled more than sheltered ones at two of four sites [S 4 (R)].
- **Patterns that follow the architecture look natural**: soiling that outlines or shadows forms was more acceptable
  than patterns that hide them [S 10 (A), 11 (A)]. In cleaner air, diesel soot browns and growth gains weight
  [S 11 (A)].

[I] Over 20–50 years without cleaning, large zones keep their contrast while its cause stays: shelter, runoff,
wetness. Each zone tends to its own ceiling. Only fine marks lose contrast, by widening and merging.

### 1.4 Perception

- For patches well below their background, equal luminance ratios look equally different (Weber's law) [S 15 (A)].
- Soiling studies score darkening as ΔL*, a cube-root scale [S 2, 4, 7, 12].
- The black smoke index takes absorption as (A/2V)·ln(R0/R): log reflectance scales with a deposit's load
  [S 14 (Sn)].
- Not found: a facade study of zone contrast in log terms. The case rests on vision science and deposit optics [I].

### 1.5 The brief's numbers (calc)

| Level | Wall D | Corner D | D ratio | r | ΔOD | ΔL* |
|---|---|---|---|---|---|---|
| Derelict | 0.33 | 0.59 | 1.79 | 0.61 | 0.21 | 13.0 |
| Decayed | 0.44 | 0.66 | 1.51 | 0.60 | 0.22 | 12.6 |

The corners keep their luminance ratio, optical-density step and ΔL*; only the D ratio falls, because the wall has
used up most of the room below the ceiling. At wall D 0.44 the largest possible ratio is 0.92/0.44 = 2.1, so F5's 3×
is out of reach.

## 2. Biological growth after 20–40 years

### 2.1 Where it grows

- **Kyoto.** About half of buildings had algae soiling (74 % in street surveys); 60–70 % of soiled parts were
  rain-wetted, 30 % rarely got rain. North walls had about 2× the soiled area of south walls. Soiling ran from roof
  edges and window bottoms and grew around cracks; painted walls were soiled most. Surfaces above 40 °C for months
  stayed clean [S 16c, 16d (L)].
- **Paris suburbs.** A shaded north wall under a tree grew far more than a sunny south wall; growth tracked humidity
  [S 17 (Rh)].
- **Galway** (wet, maritime). A grey-black cyanobacterial film covered every weathered wall, at all heights and
  orientations; it was thickest where drainage was poor, with black crusts and ink stripes under broken gutters
  [S 18 (R)].
- **Lisbon ETICS**: 63 % of buildings colonised [S 25 (Sn)]. **Korean stone monuments**, centuries old: biological
  cover up to about 90 % [S 24 (A)].

### 2.2 Does it saturate?

[I] Yes, in the wet zones: cover cannot pass 100 %, and the thickest growth sits on runoff paths, poor drainage and
shade. Whether the open wall stays partly clean depends on the climate: Kyoto's sun-hot parts stay clean [S 16c];
every Galway wall carries a film [S 18]. A danchi's open south wall should stay partly clean; its north wall and
runoff paths should not. Maximum cover per wetness class: not found. [C] For Decayed: runoff paths, copings and the
splash zone 70–95 % covered; north and east open wall 30–60 %; sun-baked south wall 10–30 %.

[I] A fixed cover ratio cannot hold as cover saturates. If colonisation acts like random spots that grow,
−ln(1 − cover) grows with exposure and its ratio between zones stays fixed. A zone with twice the wall's exposure has
a cover ratio of 1.9 at 10 % wall cover, 1.7 at 30 %, 1.55 at 45 %, 1.4 at 60 % (calc).

### 2.3 Top corners

- Driving rain peaks there: catch ratio 1.45 at a top corner of a 100 × 20 m slab, 0.4 at 5 m down and 0.2 at 11 m
  down mid-length; round L read the corner zone as 3–6× wetter than mid-height [S 16a (L)].
- Soot-era cities washed the wettest zones white [S 8, 9]; in humid, clean-air Kyoto, growth follows running water
  from roof edges [S 16c, 16d (L)].
- Not found: measured growth cover at top corners. [I] On a neglected Japanese facade the top corners and the band
  under the copings should be among the most colonised parts, with the splash zone and runoff under sills.

### 2.4 Colour of old growth

- **Younger growth is green in Europe.** In 230 biofilms, algae were the most frequent major biomass in Europe, then
  cyanobacteria; in Latin America, cyanobacteria, then fungi. Fungi led on 40 % of painted surfaces against 12 % of
  others [S 19 (A)]. In France, *Klebsormidium* was in 55 % of 71 samples; dark *Gloeocapsa sanguinea* in 15 %
  [S 22 (Sn)].
- **Long-standing growth is dark.** An old, heavily blackened painted wall in São Paulo carried mainly cyanobacteria, a
  sign of an old biofilm; a newly painted one carried mostly fungi [S 20 (R)]. Clean-air black crusts are cyanobacteria
  with dark sheaths; the black is pigment, not soot [S 21 (A)]. Galway's commonest film was grey-black *Gloeocapsa*
  [S 18]; Okinawa's black stains are cyanobacteria [S 23 (Rh)]; Kyoto's algae soiling is black or green [S 16c (A)].
- **Red.** *Trentepohlia iolithus* formed dark red growths mainly on concrete walls, painted or not [S 18].

[I] Old growth does turn mostly black on exposed faces: cyanobacterial and fungal crusts darken and hold soot. Green
persists where shade and water last (bases, north walls under eaves); rust-red appears in patches on concrete. Area
shares: not found. [C] For Decayed's darkest growth: black 40–70 %, dark green or olive 20–45 %, rust-brown 5–15 %.

## 3. Paint failure at 25+ years without repainting

### 3.1 Where

The zones are known from earlier rounds: tops where water stays, drips and slab noses, crack and joint margins, the
splash zone, soffits, under rails (repo: `coatings-concrete-corrosion.md` §2). One painted-concrete case peeled to bare
concrete in vertical run-down streaks, mostly on upper and middle panels [S 27 (Sn)].

Lisbon, 220 painted coats on 160 buildings: severity rises steadily with age, orientation and nearness to the sea,
which explain 83 % of the variance. End of life was set at 20 % severity (10 % too early, 40 % too widespread); three
facades exceeded 63 % [S 26 (R)]. These are whole-facade indices, not zone shares.

### 3.2 The zones' share as loss rises (model)

Not found in any source. [I] A saturating model: a pixel's chance of loss is 1 − exp(−k·x) in the zones and
1 − exp(−x) on the open wall; x is the open wall's exposure, k the zones' rate factor (3× in the repo's zone factors,
`coatings-concrete-corrosion.md` §2). Zones assumed to cover 40 % of the painted area; measure it on the plane masks.

| Total loss | Zones' share of loss, k = 3 | k = 5 | Zones' own loss, k = 3 |
|---|---|---|---|
| 5 % | 66 % | 76 % | 8 % |
| 25 % | 63 % | 73 % | 40 % |
| 50 % | 58 % | 65 % | 72 % |

As the zones saturate, their share falls toward their area share and the open wall's share rises. A zone share of
65 % or more survives 50 % loss only if k ≥ 5 (calc).

### 3.3 Flakes and islands past 15 %

- ISO 4628-5 stops at 15 % and "over 30 mm" (repo). ASTM D772 rates flaking 10 to 0 against photographs, with no
  public area percentages [S 28 (Sn)]. No standard grades 25–50 % loss.
- [I] Random overlapping patches join into one lost area at about 68 % cover (discs) [S 29 (Sn)]. Below that, loss is
  separate holes in a continuous film: at 25–50 % total loss the open wall shows holes, not islands. Islands need
  about 50–70 % local loss: the tops, noses and splash zone at Decayed.
- [I] Real holes grow from their edges, where water gets behind the film, and run along cracks and runoff lines, so
  they are compact and ragged and stretch along joints and streaks.
- [C] For Decayed: holes of 30–300 mm on the open wall; ragged sheets of 0.3–1 m on tops, noses and the splash zone;
  islands of 10–100 mm inside those. P3's crisp, layered edges still apply.

## 4. Rust runoff colour at long times

- **Phases.** Stains on carbonate stone after 1–4 seasons outdoors mix lepidocrocite, ferrihydrite, nano-goethite and
  nano-hematite. 19th- and 4th-century stains hold goethite, ferrihydrite and nano-magnetite; the oldest hold more
  maghemite and nano-hematite [S 30 (Rh)]. Stone, not concrete.
- **Colour.** Historical stains are compact and brown around the iron source, with reddish-brown and yellow-orange
  bands further out; iron reaches 1–1.7 mm into the stone [S 30 (Rh)].
- **Chemistry.** Ferrihydrite at 24 °C forms the most hematite at pH 7–8 and the most goethite at pH 4 and 12, over up
  to 3 years [S 31 (A)]. Fully carbonated cement paste is about pH 8.4 [S 32 (Sn)]. [I] So aged stains on a carbonated
  facade should hold red hematite with yellow-brown goethite: redder and browner than fresh orange lepidocrocite.
- **Colours** (repo, `weathering-rust-water.md` §6): lepidocrocite 6.8YR 5.5/8.2 (L* ≈ 56), goethite 0.4Y 6.0/6.9
  (L* ≈ 61), hematite 1.2YR 3.6/5.2 (L* ≈ 37).

[I] Run heads get darker and redder-brown with age: more mass, more hematite and maghemite, dirt and growth on top.
Thin tails stay yellow-orange. While the steel keeps rusting, faster under failed coats, an active head keeps a rim of
fresh orange. Not found: measured colours of decades-old stains on concrete. [C] For Decayed: heads L* 30–45, hue
45–60°, C* 12–25; tails hue 65–80°; dirt lowers the heads' chroma in sheltered zones.

## 5. What this means for the rules

(a) contrast persists at a fixed ratio of D; (b) it persists in log or optical-density terms only; (c) it fades.
Conversions use the Derelict open wall, D_ref = 0.33; check that against each rule's calibration level.

| Question and rules | Evidence supports | Numbers that would set a band |
|---|---|---|
| 1. Dirt zones: F5 band and corners; G7 corners and recesses | (b): r, ΔOD and ΔL* hold while the D ratio falls (§1.5); large zones keep contrast [S 8, 9] | F5 band 1.4× → r ≤ 0.80 (ΔL* ≥ 6); corners 1.6× → r ≤ 0.70 (ΔL* ≥ 9); upper limit r ≥ 0.33 [C]. G7 Derelict 1.25–2.0× → r 0.51–0.88; recesses 1.1–1.5× → r 0.75–0.95. At Decayed's wall D 0.44 these mean D ratios ≥ 1.38 (corners), 1.25 (band), 1.16 (inside corners), 1.06 (recesses) (calc); Decayed's corners, r 0.60, pass |
| 1. Joint crossings, G5 | (b); (c) at the finest scale: streaks widen and merge [S 13] | r against the joint itself: 1.15× at joint D 0.45 → r ≤ 0.88 (calc) |
| 1. Open-wall level | a ceiling, reached in decades [S 2, 4, 5] | Decayed open wall D 0.42–0.51 in clean air; ≤ 0.71 in urban background air |
| 2. Growth cover: F5 corners ≥ 2×, G7 bottoms ≥ 2× | (b): cover saturates in wet zones [S 16, 18]; compare −ln(1 − cover) | ratio of −ln(1 − cover) ≥ 2, i.e. (1 − c_zone) ≤ (1 − c_wall)²; wall 45 % → zone ≥ 70 % (calc) |
| 2. Black share, M2 | a shift in kind: old exposed growth turns black [S 18, 20, 21, 23]; no area shares | Decayed's darkest growth: black 40–70 % [C]; keep C* 10–26 in the rest |
| 3. Paint zones, P2 | (c) for the zones' share: it falls toward their area share as they saturate (§3.2) | Decayed: zones ≥ 55 %, open wall ≤ 45 % [I: k = 3, zones 40 % of the area] |
| 3. Flakes, P3 | islands only past 50–70 % local loss [S 29; I] | holes 30–300 mm on the open wall; sheets 0.3–1 m on tops, noses and the splash zone; islands 10–100 mm inside them [C] |
| 4. Rust stain colour | heads darker and redder-brown with age, tails yellow-orange [S 30, 31] | heads hue 45–60°, L* 30–45, C* 12–25 [C]; head L* at least 6 below the tail, as today |
| Merging marks, C3 and D1 | (c) at the finest scale [S 13, 29] | judge Decayed against Derelict's measured values [C] |

## Sources

1. Sleiman M. et al. 2011. "Soiling of building envelope surfaces and its effect on solar reflectance, Part I."
   Sol. Energy Mater. Sol. Cells 95, 3385–3399. Roofs. https://escholarship.org/uc/item/4n18r135 (R)
2. Paolini R., Zani A., Poli T., Antretter F., Zinzi M. 2017. "Natural aging of cool walls." Energy and Buildings.
   https://re.public.polimi.it/bitstream/11311/1045075/4/11311-1045075%20Paolini.pdf (R)
3. Bretz S., Akbari H. 1997. "Long-term performance of high-albedo roof coatings." Energy and Buildings 25, 159–167.
   Roofs. https://eta-publications.lbl.gov/publications/long-term-performance-high-albedo (A)
4. Urošević M. et al. 2012. "Black soiling of an architectural limestone during two-year term exposure to urban air in
   the city of Granada." Sci. Total Environ. 414, 564–575. Stone. https://www.ugr.es/~grupo179/pdf/Urosevic%202012b.pdf (R)
5. Brimblecombe P., Grossi C.M. 2009. "Millennium-long damage to building materials in London." Sci. Total Environ.
   407, 1354–1361. Stone. https://ueaeprints.uea.ac.uk/id/eprint/24480/ (A; ceilings via 4)
6. Pio C.A., Ramos M.M., Duarte A.C. 1998. "Atmospheric aerosol and soiling of external surfaces in an urban
   environment." Atmos. Environ. 32, 1979–1989. https://doi.org/10.1016/S1352-2310(97)00507-4 (A)
7. Grossi C.M. et al. 2003. "Soiling of building stones in urban environments." Building and Environment 38, 147–159.
   Stone. https://portalinvestigacion.uniovi.es/documentos/5e78c7f52999521b3d11d881 (A)
8. Etyemezian V. et al. 1998. "Vertical gradients of pollutant concentrations and deposition fluxes on a tall limestone
   building." JAIC 37(2), 187–210. Stone. https://cool.culturalheritage.org/jaic/articles/jaic37-02-003.html (Rh)
9. Davidson C.I. et al. 2000. "Soiling patterns on a tall limestone building: changes over 60 years." Environ. Sci.
   Technol. 34, 560–565. Stone. https://www.osti.gov/biblio/20020727-soiling-patterns-tall-limestone-building-changes-over-years (A)
10. Grossi C.M., Brimblecombe P. 2004. "Aesthetics of simulated soiling patterns on architecture." Environ. Sci.
    Technol. 38, 3971–3976. https://ueaeprints.uea.ac.uk/id/eprint/26547/ (A)
11. Grossi C.M., Brimblecombe P. 2008. "Past and future colouring patterns of historic stone buildings." Materiales de
    Construcción 58. Stone. https://ueaeprints.uea.ac.uk/id/eprint/25420/ (A)
12. Brimblecombe P., Grossi C.M. 2005. "Aesthetic thresholds and blackening of stone buildings." Sci. Total Environ.
    349, 175–189. Stone. https://ueaeprints.uea.ac.uk/id/eprint/26507/ (A)
13. Shimoda A., Watanabe Y., Nagai K., Matsui I. 2026. 「長期屋外暴露試験による各種塗膜面の雨筋よごれと表面劣化に関する研究」
    (32 paints, 11 years 4 months). J. Struct. Constr. Eng. (AIJ) 91(844), 705–715.
    https://www.jstage.jst.go.jp/article/aijs/91/844/91_705/_article/-char/ja (R)
14. ISO 9835:1993, black smoke index. https://cdn.standards.iteh.ai/samples/17715/98da87adbbe243498e25da0b28d3d10f/ISO-9835-1993.pdf (Sn)
15. Whittle P. 1992. "Brightness, discriminability and the 'crispening effect'." Vision Research 32, 1493–1507.
    https://pubmed.ncbi.nlm.nih.gov/1455722 (A)
16. From round L's `joint-cracks-tank-corners.md` (L): 16a Blocken, Derome, Carmeliet 2013, runoff review,
    https://www.urbanphysics.net/2013_BAE_Runoff_Review__Preprint.pdf ; 16b Kitsutaka, Suzuki 1995, soiling by
    height and direction, https://www.jstage.jst.go.jp/article/jsftjounals/3/1/3_KJ00002574712/_article/-char/ja ;
    16c Nakajima, Hokoi, Ogura 2015, algae on exterior walls, AIJ 80(710),
    https://www.jstage.jst.go.jp/article/aije/80/710/80_331/_article/-char/ja ; 16d Nakajima et al. 2015, Ninna-ji,
    Energy Procedia 78, https://repository.kulib.kyoto-u.ac.jp/server/api/core/bitstreams/bca6bd1e-1a26-45ee-b0e7-b62792b95931/content
17. Reboah P. et al. 2023. "Influence of climatic factors on cyanobacteria and green algae development on building
    surface." PLoS One 18, e0282140. https://pmc.ncbi.nlm.nih.gov/articles/PMC9987821/ (Rh)
18. Rindi F., Guiry M.D. 2003. "Composition and distribution of subaerial algal assemblages in Galway City."
    Cryptogamie Algologie 24(3). https://sciencepress.mnhn.fr/sites/default/files/articles/pdf/cryptogamie-algologie2003v24f3a19.pdf (R)
19. Gaylarde P.M., Gaylarde C.C. 2005. "A comparative study of the major microbial biomass of biofilms on exteriors of
    buildings in Europe and Latin America." Int. Biodeterior. Biodegrad. 55, 131–139.
    https://doi.org/10.1016/j.ibiod.2004.10.001 (A)
20. Shirakawa M.A. et al. 2002. "Fungal colonization and succession on newly painted buildings and the effect of
    biocide." FEMS Microbiol. Ecol. 39, 165–173. https://academic.oup.com/femsec/article/39/2/165/540807 (R)
21. Gaylarde C.C., Ortega-Morales B.O., Bartolo-Pérez P. 2007. "Biogenic black crusts on buildings in unpolluted
    environments." Curr. Microbiol. 54, 162–166. Tropical. https://agris.fao.org/search/en/records/65df64bf0f3e94b9e5d81b40 (A)
22. Barberousse H. et al. 2006. "Diversity of algae and cyanobacteria growing on building façades in France."
    Algological Studies 120. https://www.schweizerbart.de/papers/algol_stud/detail/120/74727/Diversity_of_algae_and_cyanobacteria_growing_on_bu (Sn)
23. Suda S. 2019–2022. KAKEN 19K06090, terrestrial cyanobacteria and black stains on Okinawa buildings.
    https://kaken.nii.ac.jp/en/report/KAKENHI-PROJECT-19K06090/19K06090seika (Rh)
24. Kim Y.-J., Kim O.-J., Lee O.-M. 2011. Aerial algae and biological cover on 9 stone monuments in Korea. J. Conserv.
    Sci. 27(2), 145–154. Stone. https://koreascience.kr/article/JAKO201120241359644.page (A)
25. LNEC 2023. Microbial communities on ETICS facades in residential buildings, Lisbon. Int. Biodeterior. Biodegrad.
    https://repositorio.lnec.pt/bitstream/123456789/1016975/2/NRI_184_1-s2.0-S0964830523000963-main.pdf (Sn)
26. Chai C., de Brito J., Gaspar P.L., Silva A. 2015. "Statistical modelling of the service life prediction of painted
    surfaces." Int. J. Strateg. Prop. Manag. 19, 173–185. https://journals.vilniustech.lt/index.php/IJSPM/article/view/2118 (R)
27. AMPP Materials Performance, March 2026, p. 58: coating failure on a painted concrete warehouse.
    https://ampp.mydigitalpublication.com/march-2026/page-58 (Sn; the page did not load)
28. ASTM D772-24, degree of flaking of exterior paints. https://store.astm.org/d0772-24.html (Sn)
29. Mertens S., Moore C. 2012. "Continuum percolation thresholds in two dimensions." Phys. Rev. E 86, 061109.
    https://link.aps.org/accepted/10.1103/PhysRevE.86.061109 (Sn)
30. Reale R. et al. 2023. "Analytical investigation of iron-based stains on carbonate stones." Molecules. Stone.
    https://pmc.ncbi.nlm.nih.gov/articles/PMC9960802/ (Rh)
31. Schwertmann U., Murad E. 1983. "Effect of pH on the formation of goethite and hematite from ferrihydrite." Clays
    Clay Miner. 31, 277–284. https://rruff.info/uploads/CCM31_277.pdf (A)
32. Understanding Cement, "Carbonation." https://www.understanding-cement.com/carbonation.html (Sn)
