# How a painted steel railing fails: edges first, steel before rust, tops most

Date: 2026-11-08. For `examples/danchi/weathering/generator/rust_flow.py` (the coat's failure along the uprights' arrises and the top
rail's top), `wx_hires.py` (their placement at the player's 1:1 view) and the rulebook (R7, R8, R10, R12, R12c), at
rulebook 1.8 (12abbaa). The user's round-K notes on the rails: "the rusting should be more substantial, and
especially on the edges of each bar facing the outside. Also, still needs more exposed. The metal gets exposed before
the rust can build" (with a drawing: rust bands from both edges, grey steel down the middle, little paint, "maybe for
the decayed option"); and on the top rail, "see how much horizontal coverage there is along the top ... if rain lands,
where do you think it'll sit the longest? On the top."

Written by a research agent from the sources in §7; the agent's reading key is kept below. Tags in "Proposed bands":
S sourced, I inferred, C a craft estimate; (R) read in the source, (R*) read in garbled text, (Sn) a snippet only.

## Conventions

- [n] is the source number in the list at the end.
- (R) means I read the source text itself.
- (R*) means I read the source, but the extracted text was partly garbled.
- (Sn) means I only saw a search snippet or a second-hand summary.
- In the "Proposed bands" lists: S means a source states the number. I means my inference from sourced numbers (the logic is given). C means a craft estimate with no source.
- Quotes are paraphrased unless marked. Standards text is paraphrased.

## Limits of this round

- The web-search budget for this turn ran out near the end. Later steps used only pages I already knew.
- The Nagoya University repository returned HTTP 503 all session. So the 1050-day corner-shape study [2] is known from snippets only.
- Not found anywhere: CIELAB values for rust on steel; measured widths or lengths of rust-runoff stains; survey percentages for neglected balcony railings; any source saying the top face of a rail gets the thickest paint.

## Key answers

1. A sharp edge carries about 21-42% of the flat paint film. A 1 mm chamfer carries 41-74%. A 2 mm radius carries 78-114%. [1] (R)
2. In the same test, rust ran along 99% of the sharp-edge length while the 2 mm-radius edge had 6%. [1] (R)
3. Edge rust starts as separate spots. They grow and then join into a continuous line. Spot or segment lengths: not found. [1] (R)
4. On buildings, horizontal skyward bare steel corroded about 2-3x faster than vertical steel in the first year. Your BRANZ recollection is right in substance. BRANZ's own "2-3x" sentence compares 45° with vertical; horizontal was higher still. [16][17] (R)
5. After 25-30 years, horizontal top faces carried 2.3-2.7x thicker rust than vertical faces. [20] (R)
6. The earlier claim (top face has the thickest film and is rain-washed, so it rusts last) has no support in anything I found. The evidence points the other way. [16][17][20][21][22]
7. The grey "bare steel" look has three sourced causes: blue-black mill scale left under the paint, a thin dark magnetite-rich rust, and thin, adherent rust on rain-washed faces. [25][30][31][44]
8. Rust runoff is a thin surface deposit. It runs straight down from its source. It does not harm the paint under it. Water does not remove it. [39][40] (R)

---

## 1. Edge failure on square bars

### Findings

1.1 ISO 12944-3:1998, clause 5.4. Edges should be rounded so the coating goes on evenly and reaches adequate thickness at the edge. Coatings on sharp edges are also damaged more easily. So sharp edges from fabrication should be rounded or chamfered, and burrs removed. The 1998 text gives no radius. [3] (R)

1.2 ISO 12944-3:2017 added radius requirements to its design figures D.5 and D.7. Second-hand descriptions of the figure: sharp edge bad, chamfer better, rounded edge with r ≥ 2 mm good. [3] (Sn)

1.3 ISO 8501-3:2001, Table 1, edges. For grade P3, rolled, sheared or sawn, and thermally cut edges are to be "rounded with a radius of not less than 2 mm". It refers to ISO 12944-3. For rolled edges, grades P1 and P2 leave the edge as rolled. [4] (R*)

1.4 ISO 8501-3:2001, Annex A. P1 matches C1-C2. P2 matches C3-C4. P3 matches C5 and immersion. So even the current standard does not ask for rounded rolled edges in C3-C4 air. A 1960s railing would have had no edge preparation at all (I). [4] (R)

1.5 ISO 8501-3:2001, introduction. Weld and cut-edge imperfections are generally where corrosion starts. They are also hard to protect with paint. [4] (R)

1.6 Shimizu, Itoh and Kim (2007) cut 12 mm steel plates with three corner shapes. They painted them with four Japanese bridge paint systems and measured the film on polished cross-sections. Corner film as a share of flat film: [1] (R)
- C0, sharp (as cut, deburred): 21-42%.
- C1, 1 mm chamfer: 41-74%.
- R2, 2 mm radius: 78-114%.

1.7 Same study, the "A" system. This is blast cleaning, two coats of lead-based rust-preventive primer, then long-oil phthalic alkyd middle and top coats (target 125 µm). It is the closest match to an alkyd-over-lead-primer railing. Flat film: 213 µm. Corner film: C0 44 µm (21%), C1 87 µm (41%), R2 165 µm (78%, as the paper rounds it). [1] (R)

1.8 Same study. The film thins gradually as it nears the corner. Metallic coatings (hot-dip zinc, Zn-Al spray) kept 58-81% at the corner whatever its shape. [1] (R)

1.9 Same study, accelerated test (JIS K 5621 S6 salt-spray cycle, panels at 15° from vertical). The authors use a factor of 19.3 against a marine site. So 200 days is about 10 years and 400 days about 20 years. Results for the A system: [1] (R)
- Rust appeared first at the corners, where the film was thinnest.
- "Rust ratio" = rusted length along the corner divided by the measured length (central 100 mm).
- Example specimen at 200 days: C0 rusted along the whole corner. C1 about 40%. R2 about 10%.
- Mean at 400 days: C0 99%. C1 28%. R2 6%.
- Time course: C0 rose in proportion to time up to 200 days, then levelled off near 100% by 400 days. C1 barely rose until about 100 days, then rose roughly in proportion to time. R2 stayed under 10%.
- Shape of growth: slow start, then linear, then slowing as separate rust spots join up.
- Scatter between specimens was large.
- The other three systems (heavier) showed almost no rust at 400 days.

1.10 Same study, film threshold for the A system. The rust ratio jumps sharply somewhere between 44 µm and 87 µm of film. About 200 µm would protect for a long time. [1] (R)

1.11 Same study, introduction. Rust that starts at corners gradually spreads onto the surrounding faces. It is one of the main factors that set the repaint cycle. [1] (R)

1.12 Itoh, Shimizu and Kitane repeated the idea for 1050 days. Corner shape strongly changed the corner film. For the A system, R2 was much more durable than the sharp corner. For a heavy-duty system (C), the sharp corner was already adequate. [2] (Sn)

1.13 MIL-PRF-23236 edge-retention test: film at the apex of an unchamfered 90° angle divided by film on the flat. An average of 70% over three specimens marks a coating as "edge-retentive". Alkyds are generally poor at edge retention. Edges are often the first place to show rust staining and then corrosion. Coatings that shrink as they cure pull thin over sharp edges. [5] (R) A single specimen below 50% fails. [5] (Sn)

1.14 A vendor test on a sprayed commercial 2K epoxy: average edge retention 39% with the standard rheology package, 85% with a fibre additive. [10] (R)

1.15 A Japanese metal-finishing firm: edge film falls to 30-50% of flat film. [8] (R) Another page of the same firm: about one third. [8] (Sn)

1.16 An AMPP CIP study guide: unstriped edges and weld toes routinely measure 50-70% of flat film. It cites no study. [9] (R)

1.17 Seo et al. (2007, epoxy ballast-tank coatings). With 3-pass grinding or 2R rounding, edge film can end up thicker than the flat. [6] (R)

1.18 IMO PSPC (ship ballast tanks) requires edges finished to 2R (radius ≥ 2 mm) or by three-pass grinding (bevel angle ≥ 157.5°). Kharlamov et al. found edge retention rises with both radius and bevel angle. [7] (R*)

1.19 Counterpoint. Momber et al. (2017, wave chamber, organic coatings) found edge radius had no statistically significant effect on protection. The rounding method and the test position mattered more. [13] (Sn)

1.20 Field data, Japanese steel bridges (PWRC, 2023): [11] (R)
- Bridges never corrode evenly. Damage concentrates at certain parts.
- Bolts, nuts and member corners are hard to give the specified film.
- After repainting with the best system (blast, zinc-rich, epoxy, fluororesin), light rust often shows at edges and bolts 1-2 years later. Flat areas almost never rust early.
- After repainting with a power-tool system at a coastal site, edges rusted heavily within 1 year. Flat areas showed clear rust by 7 years.
- Corrosion makes an edge sharper. The next coat there is thinner still, so the edge re-rusts early.

1.21 Field data, offshore, ballast-tank and bridge inspections (Knudsen et al.). The main start of coating failure is low film over edges and welds. Rounding and stripe coats have not fully solved it. [12] (Sn)

1.22 Bar geometry. Hot-rolled square bar, over 12 up to 20 mm (EN 10059): maximum corner radius 1.5 mm. Over 8 up to 12 mm: 1 mm. [14] (R, vendor copy of the table)

1.23 Cold-formed square hollow section, wall ≤ 6 mm (EN 10219-2): outer corner radius 1.6t to 2.4t. [15] (Sn)

1.24 Continuous line or segments? The only measured data is [1]: spots first, then a continuous line once they join. Typical segment lengths: not found.

1.25 How much earlier do edges fail? Same specimens [1]: 99% of the sharp edge rusted while the 2 mm-radius edge had 6% and the flats had no reported rust. Field [11]: edges at 1-2 years, flats at 7 years or never. [1][11] (R)

### Proposed bands

B1.1 Paint film on an arris, as a share of the flat film:
- Solid square baluster (r ≤ 1.5 mm): 0.25-0.55. (I: radius lies between C0 and R2 in [1]; radius from [14].)
- Square-tube top rail: t = 1.6 mm gives r ≈ 2.6-3.8 mm; t = 2.3 mm gives r ≈ 3.7-5.5 mm. Film share 0.75-1.0. (I: [15] radius with the R2 results of [1].)
- Floor for a sharp alkyd edge: 0.21. (S [1])
- So the 16 mm balusters are the bars with truly thin edges. The tube top rail's corners are nearly as well covered as its faces. (I)

B1.2 Onset: edge first-rust time = 0.15-0.3 × flat first-rust time on the same bar. (I: [11] edges at 1-2 years against flats at 7 years or never; [1] corners always first.)

B1.3 Growth of rusted length along a sharp arris: an S-curve. A short delay, then linear growth, then saturation at 100%. In [1] the linear phase to about 100% took about 10 marine-equivalent years for the sharp alkyd edge. (S for the shape [1]; I for the time scale.)

B1.4 Share of arris length rusted. Alkyd over lead primer, no edge preparation, no repaint since the given year, C3-C4 air. (I/C. Anchored on the C0 and C1 curves of [1]. I assume a C3-C4 site runs slower than the S6 marine equivalent.)

| Years since last paint | Outward arris of baluster | Inward arris of baluster | Top-rail corners |
|---|---|---|---|
| 5 | 10-40% | 5-20% | 0-5% |
| 15 | 70-100% | 40-80% | 5-25% |
| 25 | 95-100%, continuous | 80-100% | 20-50% |
| 40+ | 100% | 100% | 50-90% |

B1.5 Early spots on an arris before they join: 2-10 mm long, 10-40 mm apart. (C. Not found in any source.)

B1.6 Width of the rust band from the arris onto each face: 0.5-2 mm at onset; 2-5 mm at 15-25 years. At 40+ years the bands from the two arrises of one face can each reach 20-35% of the face width. That leaves a grey middle strip, as in the user's "Decayed" sketch. (C. The spreading itself is S [1].)

B1.7 Film trigger: edge film under about 50 µm rusts fast; over about 90 µm much slower. (S [1], A system.)

---

## 2. Which faces fail first

### Findings

2.1 BRANZ, Positional corrosion #2. Test house at Judgeford, NZ (semi-rural, between C2 and C3). Bare mild-steel plates, 1 year, mounted horizontal, 45° and vertical. [16] (R)
- In almost every case horizontal corroded most, then 45°, then vertical.
- BRANZ's sentence: the inclined (45°) plates could corrode 2-3x faster than the vertical ones.
- From its Table 1 (my arithmetic): horizontal/vertical 1.6-3.9 on the building (median 2.3). 45°/vertical 1.4-3.4 (median 2.0). On the open rack, horizontal/vertical 1.35-1.96.
- Exposed vs sheltered, south wall: exposed corroded more at every angle (horizontal 1.73x, 45° 1.52x, vertical 2.45x). North wall: horizontal exposed 1.51x; vertical about equal; 45° sheltered higher.
- Sheltered areas had about 1,400 fewer hours of wetness per year than the other areas.

2.2 BRANZ, Positional corrosion #3. Building in Auckland within 500 m of the sea (map says C4; measured C2-C3). This report splits the skyward (S) and groundward (G) faces of horizontal plates. From its Table 2 (my arithmetic): [17] (R)
- On the building: skyward/vertical 1.45-3.30 (median 2.2). Groundward/skyward 0.36-0.78.
- On the open rack: skyward/vertical 2.2-2.9. Groundward/skyward 0.85-1.33. In open salty air the unwashed underside corroded as fast as the top, or faster.
- BRANZ says horizontal plates corrode most because moisture or rainwater may sit on them.
- Sheltered spots under eaves collected 3-8x more salt, yet usually corroded less. Sometimes about half.
- Time of wetness at the site: about 3,251 h per year. Rainfall 1,323 mm.

2.3 BRANZ Facts, Metal corrosion #3 (2021). [18] (R)
- Lower positions on a wall got up to 3-5x more wind-driven rain than higher ones. Eaves keep rain off the area just below.
- Rain washing can remove loose corrosion products and expose fresh metal. It can also wash off dust and salt.
- NZS 3604 rule of thumb: an area above a 45° line from the lower edge of a projecting floor, deck or roof is "sheltered"; below it, "exposed".

2.4 Kreislova et al. (2009). Weathering-steel bridges in the Czech Republic, 25-30 years old. Rust-layer thickness: [20] (R)
- Vertical faces: 145-150 µm.
- Vertical strip about 5-15 cm above the bottom flange: 240-250 µm.
- Horizontal top face of the bottom flange: 335-400 µm.
- Undersides: bottom flange 140 µm, top flange 230 µm.
- The critical zones are the horizontal flange top and the strip about 15 cm above it. There, wetness lasts longer and loose rust, dust and dirt settle.
- In polluted test sites, sheltered steel lost 1.2-3.1x more than open steel after 8-12 years.
- Note: weathering steel, and these flanges sit under the deck. Still, horizontal tops collected the thickest rust.

2.5 Moroishi and Satake (1973). Two-year outdoor exposure (the abstract does not name the site), plates at 0°, 30°, 60°, 90°. Groundward faces corroded faster than skyward ones. The groundward rate fell as the plate got steeper. Skyward faces corroded more when horizontal or vertical than at the angles between. Sulphate in the rust and the water the rust held after rain explain the trends. [19] (R, abstract only; the paper is a scanned image)

2.6 Dunn-Edwards technical bulletin (2019). One coating, 12 months, Phoenix and Los Angeles. North vertical: good colour. South vertical: good or slight shift. South 45°: some cracking and colour shift. Horizontal: poor colour retention and early chalking. The bulletin says a horizontal face can weather faster because it holds moisture, dirt and debris longer. South faces degrade before north faces. [21] (R)

2.7 Dew. The cooling power that forms dew is largest on a horizontal surface and smallest on a vertical one. The zenith sky is the coldest part of the sky. [22] (R) A field study on cars found clearly less dew on steep side panels than on horizontal ones. [22] (Sn)

2.8 UV. In Valencia, the yearly UV dose on a horizontal plane was about twice that on a south-facing vertical plane, the best vertical orientation. Near noon in winter, tilted or vertical planes can beat horizontal (ratios up to 1.4-1.7 in Bavaria). [23] (Sn)

2.9 ISO 12944-3:1998, clause 5.3. Avoid shapes where water can be trapped, because with dirt they raise the corrosive load. Use sloped or chamfered surfaces. Avoid sections open at the top. [3] (R)

2.10 Hand wear on the top. No measured data found. Handrail coating guides note the top rail gets the most hand contact (weak web sources). [Sn] In Japan, futons are commonly draped over balcony railings to air. [24] (Sn)

2.11 Paint thickness on the top face. No source found that says the top face of a rail gets the thickest film. Not found.

2.12 Verdict on the dispute. The evidence supports the user. A skyward horizontal face has the longest wetness (rain sits, dew forms), the highest UV dose, and collects dust. Bare steel there corrodes about 2-3x a vertical face. The one coating ranking found puts horizontal first. Rain washing mainly removes salt. Its benefit shows up as "the top beats the underside" only on buildings, not in open salty air. [16][17][20][21][22] (I from R sources)

### Proposed bands

B2.1 Breakdown-rate multiplier by face, relative to the outward vertical face = 1.0. For bare steel these are S. Using them for paint breakdown is I, backed by the ranking in [21].
- Top face of top rail (skyward, open sky): 2.0-3.0. (S: 1.45-3.9 on buildings, median about 2.2-2.3 [16][17].)
- 45° surfaces (e.g. sloped caps): 1.5-2.0. (S [16])
- Outward vertical faces: 1.0.
- Inward vertical faces (sheltered by the balcony slab above): 0.4-1.0. (I: inverse of exposed/sheltered 0.95-2.45 for vertical plates [16][17].)
- Underside of top rail, inland urban: 0.7-1.2. (S: building groundward/vertical 0.73-1.68 [17].)
- Underside of top rail, coastal open air: 2.2-3.1, same as the top. (S: rack groundward/vertical [17].)

B2.2 Lowest 10-15 cm of each baluster, just above the bottom rail: 1.6-1.7x the rust build of mid-height. (S, analogy with the strip above the flange in [20].)

B2.3 Rust-layer thickness on top faces: 2.3-2.7x vertical faces at 25-30 years. (S [20])

B2.4 Outward (weather) face vs inward face: 1.2-2.5x faster. A few cases run the other way, down to 0.73x (a 45° plate on a north wall). (S [16][17])

B2.5 Order of failure, inland: top face of top rail; outward arrises of balusters; outward face and upper corners of top rail; outward faces of balusters; inward arrises; inward faces; underside of top rail. At coastal sites, move the top-rail underside up beside the outward faces. (I from [1][16][17][20])

B2.6 UV dose on the top face: 2x the outward face over a year. (S, snippet [23]) Dew: the top face stays wet longest after clear nights. (S, qualitative [22])

B2.7 Wear patches from hands and futons during the occupied years: 5-20% of the top-rail top face and the upper outward face. After 25 vacant years these patches carry thin dark rust. (C. No data found.)

---

## 3. Paint lost, then exposed steel, then rust

### Findings

3.1 Speed of first rust. Industry sources say flash rust forms within minutes to a few hours after bare steel gets wet. A hobbyist reported it about 2 h after grinding, on a humid coastal summer day. [34] (Sn, low quality) No peer-reviewed day count was found.

3.2 Antunes, Costa and de Faria (2003). Bare carbon and weathering steel, 1-3 months outdoors at three Brazilian sites. Coupons showed three coloured regions: red (lepidocrocite), yellow (lepidocrocite plus goethite) and black (magnetite with the others). The phases did not change between 1 and 3 months. [25] (R)

3.3 Rate. BRANZ first-year mass loss, bare mild steel: vertical 33-168 g/m² per year; skyward horizontal 127-346 g/m² per year. [16][17] (R) That is about 4-21 µm of steel per year on vertical faces and 16-44 µm on horizontal tops. (I: divide by 7.87 g/cm³.)

3.4 Rust layers. One-year marine carbon steel: an outer orange layer, mainly lepidocrocite, over an inner greyish layer, mainly goethite and magnetite. Magnetite forms near the steel, where oxygen is low. In very salty air thick rust flakes off easily. [30] (Sn)

3.5 Mill scale. Primary mill scale is bluish black (wüstite, magnetite and hematite layers). Secondary scale is blue and under 0.1 mm thick. Paint over mill scale comes off with the scale once moist air gets under it. Any break in the scale speeds corrosion at the break. [31] (R) Many older bridge jobs used lead-based alkyds over mill scale. [32] (Sn)

3.6 Texture by exposure. Steel sheltered from sun and rain grows loose, non-compact rust. Steel open to sun and rain grows strongly adherent layers. [44] (Sn) Loose rust, dust and dirt settle on horizontal flange tops and the strip above them. [20] (R) Rain washing removes loose corrosion products. [18] (R)

3.7 Where thick rust builds:
- Horizontal tops: 335-400 µm vs 145-150 µm on vertical faces after 25-30 years. [20] (R)
- Crevices that let water in but do not drain (gaps of about 0.1-3 mm): pack rust that pushes parts apart. [42] (Sn)
- Edges: rust starts there and spreads onto faces. [1][4][11] (R)
- Post bases: Japanese balcony-railing repair products target post bases damaged by rain entering them. [43] (Sn)
- Baluster joints: in August 2006 a baluster came off a balcony railing at a prefectural housing estate in Nishio, Aichi, and a person was hurt in a fall. MLIT then ordered urgent railing surveys of apartment blocks over 1,000 m². It told owners to check railings for corrosion, deformation and missing parts in periodic inspections. [38] (R)

3.8 Colours of iron oxides (Scheinost and Schwertmann 1999, powders, Munsell medians): [26] (R)
- Lepidocrocite: 6.8YR 5.5/8.2 (orange).
- Goethite: 0.4Y 6.0/6.9 (yellow-brown).
- Hematite: 1.2YR 3.6/5.2 (red-brown).
- Ferrihydrite: 6.6YR 4.9/6.3.
- Akaganéite: 5.2YR 3.8/5.8.
- Maghemite: 8.3YR 3.1/3.2 (dark brown).
- Magnetite: black (not in the Munsell table).
- CIELAB values for rust on steel: not found.

3.9 Weathering-steel rust, appearance classes:
- Young, thin rust (under 200 µm) is bright, orange to yellow-brown. Rust under 400 µm is dark brown and uneven. Protective rust ends chocolate brown. Non-protective oxides tend to look dull grey or black in typical US environments. [27] (R)
- Japanese bridge inspection score: 5, under about 200 µm; 4, under 400 µm with particles up to 1 mm; 3, 400 µm or more with 1-5 mm particles; 2, under 800 µm with 5-25 mm flakes; 1, 800 µm or more with layered peeling. [29] (Sn)
- NILIM: orange and brown rust is classed as immature; dark brown and tan-brown as protective. [28] (R)

3.10 Primer colours. Red lead is a bright red-orange pigment (Pb3O4). [33] (Sn) The Japanese A system in [1] used lead-based rust-preventive primer. [1] (R) So orange patches on a railing may be primer, not rust (I). Colour of lead-suboxide primer: not found.

3.11 Why grey "bare metal" sits beside thick orange rust. Sourced explanations, most likely first for a 1960s railing:
- Mill scale left under the paint. It is blue-black, and paint lifts off with it. [31] (R)
- Thin dark rust rich in magnetite (the inner layer), seen where the loose orange outer rust is washed away or flakes off. [25] (R) [30] (Sn)
- Thin, adherent rust on faces that rain washes and sun dries. [44] (Sn) [18] (R)
- Polished or abraded metal from hands or futons: no source found.

### Proposed bands

B3.1 Delay from paint loss to visible rust on the bare spot: 1-7 days in the wet season. (C. The sources say hours after wetting [34].)

B3.2 Bare spots on rain-washed outward vertical faces: thin dark rust, grey-brown to near black. Only 0-30% of such a spot reads orange at any time. (C)

B3.3 Rust thickness classes:
- Thin haze in the first months: under 10 µm. (C)
- Adherent dark layer on vertical faces after decades: 50-150 µm. (S, analogy [20]: 145-150 µm at 25-30 years.)
- Thick, flaky rust on horizontal tops, joints and the lowest 10-15 cm of balusters: 300-800 µm. (S, analogy [20][29].)

B3.4 Share of a bare area that reads grey rather than orange: vertical mid-face 60-90%; top face 20-50%; joints and crevices 0-10%. (C)

B3.5 Colour anchors. Munsell is S [26]. The CIELAB values are I: Munsell value converted with the ASTM D1535 polynomial; a* and b* estimated roughly from hue and chroma, about ±5.
- Fresh orange rust (lepidocrocite): Munsell 6.8YR 5.5/8.2, about L* 57, a* 19, b* 37.
- Yellow-brown rust (goethite): 0.4Y 6.0/6.9, about L* 62, a* 8, b* 33.
- Red-brown rust (hematite): 1.2YR 3.6/5.2, about L* 37, a* 18, b* 18.
- Old dark-brown rust (maghemite): 8.3YR 3.1/3.2, about L* 32, a* 6, b* 15.
- Blue-black mill scale and black magnetite: about L* 25-40, a* 0-3, b* -3 to 4. (C. Only the words "bluish black" and "black" are sourced [31][25].)

---

## 4. Amounts on neglected railings at 15, 25 and 40+ years

### Findings

4.1 ISO 4628-3 rust grades, share of area rusted: Ri 0 = 0%, Ri 1 = 0.05%, Ri 2 = 0.5%, Ri 3 = 1%, Ri 4 = 8%, Ri 5 = 40-50%. The same values appear in the 1982 and 2016 editions. [35] (Sn)

4.2 ASTM D610 rust grades, share of surface rusted: 10 ≤ 0.01%; 9, 0.01-0.03%; 8, 0.03-0.1%; 7, 0.1-0.3%; 6, 0.3-1%; 5, 1-3%; 4, 3-10%; 3, 10-16%; 2, 16-33%; 1, 33-50%; 0, over 50%. A letter adds the pattern (S spot, G general, P pinpoint, H hybrid). [36] (Sn)

4.3 ISO 12944-5:2018 durability classes (time to first major maintenance): Low up to 7 years; Medium 7-15; High 15-25; Very high over 25. First major maintenance is taken at Ri 3 (1% rusted). [37] (Sn)

4.4 Teknos alkyd system, two coats, 160 µm, on blast-cleaned Sa 2½ steel: rated High in C2, Medium in C3, Low in C4. [37] (R)

4.5 Shimizu et al., A system (lead primer plus alkyd, blasted, 213 µm on flats). After about 20 marine-equivalent years the sharp corners were 99% rusted along their length. The paper reports rust starting at corners and general yellowing; it gives no rusted share for the flats. [1] (R)

4.6 PWRC 2023. At a coastal site, a power-tool repaint showed clear rust on flat areas by 7 years. A "rust-surface paint" repaint at a harsh coastal site had heavy corrosion over the whole bridge, webs included, by 6 years. [11] (R)

4.7 Japanese long-term repair plans for apartment steel parts (repaint cycle): not verified. My search failed to reach the MLIT guideline text.

4.8 Survey data on balcony railings, fences or guardrails (share of paint left, rusted or bare by age): not found. The 2006 MLIT notice ordered surveys but gives no results. [38] (R)

4.9 Japanese bridges painted with the A system needed repainting sooner after each repaint. A study blamed changes in surface preparation. [Sn, Japanese regional bridge reports]

### Proposed bands

B4.1 First rust on a danchi railing (alkyd over lead primer, hand-tool cleaning, C3-C4): Ri 1-2 at 3-6 years; Ri 3 (1%) at 5-10 years. (I: a modern blasted alkyd rates Medium in C3 and Low in C4 [37]; hand cleaning and mill scale [31] make it worse.)

B4.2 Whole-railing surface shares by years since the last repaint. (C, anchored on the Ri and D610 scales [35][36] and the face and edge orders above.) "Dark bare" means exposed metal with thin dark rust; raters would count it as rusted.

| Years since repaint | Paint intact | Dark bare | Orange-brown rust | ISO 4628-3 | ASTM D610 |
|---|---|---|---|---|---|
| 5 | 95-99% | 0-2% | 0.5-3% | Ri 2-3 | 6-5 |
| 15 | 65-90% | 3-12% | 5-20% | Ri 4-5 | 4-2 |
| 25 | 35-65% | 10-25% | 20-40% | Ri 5 | 2-1 |
| 40+ | 5-30% | 20-40% | 35-60% | beyond Ri 5 | 1-0 |
| "Decayed" (70 y old, 25+ y vacant) | 5-15%, small remnants | 30-45% | 40-60% | beyond Ri 5 | 0 |

B4.3 The same shares on the worst face, the top-rail top face: reach each row about one row earlier (for example, the 25-year row at 15 years). (I from B2.1.)

B4.4 On a baluster's outward face at "Decayed": rust bands along both arrises, each 20-35% of the face width; dark grey metal down the middle; paint remnants 5-15% as islands. (C, matching the user's sketch.)

---

## 5. Rust runoff staining

### Findings

5.1 KTA-Tator bridge case (field visit 2010). Rain carried iron oxide from small bare-steel areas and left it on the topcoat. [39] (R)
- The stains were spots and streaks, always aligned vertically.
- Long iridescent streaks started at bare steel and ran straight down. Others started at a crack in the paint over rust scale, at the gap between steel and deck, and on or just below rivets.
- On one face the staining covered up to 50% of the surface.
- Where deposits sat, the surface looked lighter and less glossy.
- The paint underneath was sound. The consultant judged the stain cosmetic only.
- A wet cloth did not remove it.

5.2 Thornton (1975), Arkansas bridge piers. Deck runoff was the main cause of pier stains. About three quarters of stains washed off. Rust stains needed chemical cleaning or sandblasting. [40] (R)

5.3 ISO 12944-3:1998, clause 5.3: designers should allow for runoff, for example rust from mild steel running onto stainless steel and corroding it under the deposit. [3] (R)

5.4 Rain washing removes loose corrosion products. [18] (R)

5.5 Runoff as a share of the metal corroded: copper about 20% or less; zinc about 60-80%. [41] (Sn) For iron from carbon steel: not found.

5.6 Stain width relative to the source, stain length, opacity and measured colour: not found.

### Proposed bands

B5.1 Direction: straight down from the source along the face; never upward or sideways on a vertical bar. (S [39])

B5.2 Source: a rusting joint, or a rust spot at least 3-5 mm across. (C)

B5.3 Length: 3-10x the source height; most under 6 cm, the longest 10-15 cm below a heavy joint. A run stops at the next horizontal member or drip edge. (C. This keeps runs smaller, as the user asked.)

B5.4 Width: 0.6-1.0x the source width at the top, tapering to 0.3-0.6x within the first third of its length. On a 16 mm baluster face: 3-10 mm. (C)

B5.5 Opacity: 15-40%. A thin film, not a crust. (C. "Thin deposit, lighter and less glossy" is S [39].)

B5.6 Colour: the hue of fresh rust (orange-brown), lower chroma and higher L* than the source rust. Older runs darker. They do not wash off, so they build up over the years. (C; S for "does not wash off" [39][40].)

B5.7 How to tell runoff from direct corrosion:
- Runoff is flat. It has no relief. Paint texture and gloss stay under it. It has a sharp top at the source and fades downward. (S in part [39]; rest C.)
- Direct corrosion has relief (blisters, flakes, lifted paint edges), ragged outlines, and sits at edges, joints and bare spots. (S in part [1][11]; rest C.)

---

## 6. What the generator took

- **The coat's own clock along the arrises** (B1.2-B1.4): one onset per T, bottom joint and foot, sparse late breaches
  along every upright, the front spreading down, up and across at the bar's wetness; the failed share of the uprights'
  length by rust amount: 5 / 55 / 88 / 95 / 99 / 100 % at 0.25 / 0.5 / 0.61 / 0.75 / 1.0 / 1.25 (Derelict is 0.614: B1.4's
  25-year column for outward arrises, 95-100 %, at the 50 px/m pixel that holds both arrises of a bar); round L's builds
  measured 5 / 54 / 87 / 94 / 98 / 99 %.
- **Steel before rust** (§3, B4.2, B4.4): where the coat has failed, a share of the member's width with the coat gone
  (widening with the time since the front passed, capped at 90 % so paint stays as islands) and rust's share of it
  (growing behind a rust front that lags the failure front: 62 % of the failed length at Derelict). Over the uprights
  at Derelict 48 % paint, 30 % exposed steel, 26 % rust (round L's build; the measures overlap where a pixel holds
  two); at the rust control's 1.25, Decayed's rust, 7 / 38 / 64 %, against B4.2's 5-15 / 30-45 / 40-60 % (Decayed itself
  was built but held back in round L: decayed-preset-evaluation.md action 3).
- **The top rail's top** (B2.1, B2.3, B4.3): a second coat-failure domain on the rail's top row with its own clock,
  wetness 2.2x a vertical face (§2's median), failing along 50 / 88 / 99 % of its length at 0.5 / 0.61 / 1.0 (rusted
  along 36 / 68 / 84 % of the top row on round L's builds, R10); at the player's view a band from the top arris down,
  30-40 % of the rail's height at Derelict.
- **Runs** (B5.3-B5.5): narrower (0.16-0.38 of the bar against round K's 0.40-0.75), read by their opacity.
- **R10's "top last"**: removed; §2 found no support for it (item 6 of the key answers).

## 7. Sources

1. Shimizu Y., Itoh Y., Kim I.-T. (2007). 角部形状が鋼橋防食性能に与える影響に関する基礎的研究 (Influence of edge treatment of base steel plates on corrosion resistance of coated steel bridges). Journal of Structural Engineering (JSCE) Vol. 53A, pp. 825-833. https://www.jstage.jst.go.jp/article/structcivil/53A/0/53A_0_825/_article/-char/ja/ (R, full PDF)
2. Itoh Y., Shimizu Y., Kitane Y. 複合サイクル環境促進実験を用いた異なる鋼板角部形状の塗装防食耐久性に関する研究 (Corrosion resistance of painted steel plate edges prepared with different corner geometries examined by combined cyclic corrosion test). Nagoya University repository, posted 2013. https://nagoya.repo.nii.ac.jp/record/16806/files/A-143.pdf (Sn; server returned 503)
3. ISO 12944-3:1998, Paints and varnishes, corrosion protection of steel structures by protective paint systems, Part 3: Design considerations. ISO. Preview sample: https://cdn.standards.iteh.ai/samples/22405/6b91cb0f9e954ea0bb4eade90fbc0543/ISO-12944-3-1998.pdf (R, clauses 5.3 and 5.4). The 2017 edition (figure radius change): https://standards.iteh.ai/catalog/standards/iso/ebee9f3f-ac46-4b5a-9383-f81d62715cc2/iso-12944-3-2017 (Sn). A secondary description of the figure: MM Science Journal, Nov 2024, "Impact of edge preparation on surface finishing properties", https://www.mmscience.eu/journal/issues/november-2024/articles/impact-of-edge-preparation-on-surface-finishing-properties/download (Sn; HTTP 403)
4. ISO 8501-3:2001, Preparation of steel substrates before application of paints, Part 3: Preparation grades of welds, cut edges and other areas with surface imperfections. ISO. Preview sample: https://cdn.standards.iteh.ai/samples/21193/41cdde59c8bd4202bf3eec715cd6f4a3/ISO-8501-3-2001.pdf (R*). Later editions: 2006 and 2025.
5. Reardon D. (KTA-Tator), "Preparation of Edges for Coating Performance", undated web article. https://kta.com/preparation-edges-coating-performance/ (R)
6. Seo S.S., Chung M.K., Park C.S., Lee C.H., Baek K.K. (Hyundai Heavy Industries) (2007). Effect of edge preparation methods on edge retention rate of epoxy coatings. ISST 2007 slides. https://sambuz.com/doc/effect-of-edge-preparation-methods-on-effect-of-edge-ppt-presentation-224576 (R; chart values not legible)
7. Osawa N., Furujo A., Nagahori M., Onishi T., Yajima H., Miyamoto T. Development of plasma cutting machines with automatic edge preparation capability. JASNAOE proceedings (about 2009). https://www.jstra.jp/html/PDF/JASNAOE_proc_09_1_NCWG.pdf (R*)
8. 永和工芸 (Eiwa Kogei), product pages on edge film thickness, ipros. https://pr.mono.ipros.com/en/kinzokutoso/product/detail/2001654398/ (R) and https://pr.mono.ipros.com/en/kinzokutoso/product/detail/2001656969/ (Sn). Undated.
9. Open Exam Prep, "AMPP CIP1, 5.2 Stripe Coating and Critical Areas" (study guide). https://open-exam-prep.com/study-guides/ampp-cip1/ampp-cip1-ch5-application-methods/stripe-coating-and-critical-areas (R; secondary, no source for its numbers)
10. MiniFIBERS Inc., "SHORT STUFF, impact on edge retention in 2K epoxy systems" (vendor bulletin). https://www.minifibers.com/files/literature/Short-Stuff-in-2K-Epoxy-2pg.pdf (R)
11. Miura M., Nakajima K., Takayanagi H. (PWRC) (2023). 鋼橋の塗替え後の早期劣化事例の紹介 (Examples of accelerated degradation after repainting of steel bridges). 土木技術資料 65-6, pp. 54-57. https://pwrc.or.jp/thesis_shouroku/thesis_pdf/2306-P054-057pwrc_miura.pdf (R)
12. Knudsen O.Ø. et al. (SINTEF/NTNU). Root causes for corrosion on painted steel structures in marine environments, Materials and Corrosion (2023), https://sintef.brage.unit.no/sintef-xmlui/handle/11250/3125983 ; and an OMAE session abstract, https://omae.secure-platform.com/a/solicitations/165/sessiongallery/11178/application/87377 (Sn)
13. Momber A.W., Buchbach S., Plagemann P., Marquardt T. (2017). Effects of edge treatment parameters on the protection performance of organic coating systems in a wave chamber. Progress in Organic Coatings 102, 167-177. Also Buchbach S., Plagemann P., Momber A.W. (2011), Stahlbau 80(1), 30-38. (Sn; abstracts only)
14. EN 10059:2003 hot-rolled square steel bars, corner-radius table as copied on a vendor page. https://tubingchina.com/Tolerances-to-EN-10059-for-Hot-Rolled-Square-Stainless-Steel-Bar.htm (R, vendor copy)
15. EN 10219-2, cold-formed welded structural hollow sections, outer corner radius, as summarised by Parker Steel and Nippon Steel Metal Products. https://parkersteel.co.uk/sharedupgrade/media/pdf/standards/JPSBS0010.pdf ; https://ns-kenzai.co.jp/english/021hollow_section_EN.html (Sn)
16. BRANZ (2018). Research Now: Positional corrosion #2, How different micro-environments around a building envelope affect material corrosion. August 2018. https://www.branz.co.nz/documents/1173/BRANZ-RN-Positional-Corrosion-2.pdf (R)
17. BRANZ (2019). Research Now: Positional corrosion #3, Positional material deterioration over the building envelope of a coastal building. November 2019. https://www.branz.co.nz/documents/1170/BRANZ-RN-Positional_Corrosion_3.pdf (R)
18. BRANZ (2021). BRANZ Facts: Metal corrosion in New Zealand buildings #3, Corrosion over the building envelope, v2, June 2021. https://www.branz.co.nz/documents/1209/FS_Metal_Corrosion_3_v2.pdf (R)
19. Moroishi T., Satake J. (1973). The influence of the inclination and direction of specimen surface on atmospheric corrosion of steels. Tetsu-to-Hagane 59(1), 125-130. https://www.jstage.jst.go.jp/article/tetsutohagane1955/59/1/59_1_125/_article (R, abstract only)
20. Kreislova K., Knotkova D., Krivy V., Podjuklova J. (2009). The effect of differentiated exposure conditions on corrosion behaviour of weathering steel on bridges. Conference paper and poster. https://www.atmofix.cz/resources/diffexpconditions2009.pdf ; https://www.atmofix.cz/resources/effcorrexpos2009.pdf (R)
21. Dunn-Edwards Corporation (2019). Technical Bulletin: Factors Influencing the Life of a Coating. https://www.dunnedwards.com/wp-content/uploads/2021/06/TB-Factors-Influencing-Life-of-Coating-080119.pdf (R)
22. Encyclopédie de l'environnement, "Cooling comes from the sky" (dew focus; author and date not shown). https://www.encyclopedie-environnement.org/en/zoom/cooling-comes-from-the-sky/ (R). The car dew study was seen only in a search summary. (Sn)
23. Annual erythemal UV on horizontal and vertical planes, Valencia: International Journal of Climatology, DOI 10.1002/joc.2423 (Sn). Inclined-surface UV in Bavaria: Meteorologische Zeitschrift (2005), https://doaj.org/article/1010b8297374438bbaf6aed082df63a5 (Sn)
24. Japan Times (26 July 2020), balcony gardens article; Wikipedia, "Futon". https://japantimes.co.jp/life/2020/07/26/lifestyle/japanese-balcony-plants-garden (Sn)
25. Antunes R.A., Costa I., de Faria D.L.A. (2003). Characterization of corrosion products formed on steels in the first months of atmospheric exposure. Materials Research 6(3). https://doi.org/10.1590/S1516-14392003000300015 (R, web article)
26. Scheinost A.C., Schwertmann U. (1999). Color identification of iron oxides and hydroxysulfates: use and limitations. Soil Science Society of America Journal 63, 1463-1471. Copy: https://literature.wolkersdorfer.info/literature/Color%20Identification%20of%20Iron%20Oxides%20and%20Hydroxysulfates%20Use%20and%20Limitation.pdf (R, Table 3)
27. Ebrahimi N., Roshanfar M., Momeni M., Naboka O. (2025). Corrosion performance of atmospheric corrosion resistant steel bridges in the current climate: a performance review. Materials 18(15), 3510. https://pmc.ncbi.nlm.nih.gov/articles/PMC12347768 (R, first 100,000 characters)
28. Temamoto K., Yoshinobu H., Shirato M. (NILIM) (2024). AIによる耐候性鋼材のさびの特徴分析 (AI analysis of rust features on weathering steel). NILIM annual report 2024. https://www.nilim.go.jp/lab/bcg/siryou/2024report/ar2024hp022.pdf (R)
29. Japanese road-bridge appearance scores for weathering-steel rust (外観評点) with thickness bands, from search summaries of MLIT and NILIM documents, e.g. https://www.kkr.mlit.go.jp/road/shintoshikenkyukai/2019shiryo/20191015-1.pdf (Sn)
30. Morcillo M. et al., Revista de Metalurgia (CSIC), "Marine atmospheric corrosion of carbon steels" and related review. https://revistademetalurgia.revistas.csic.es/index.php/revistademetalurgia/article/download/1356/1461 (Sn; certificate error blocked reading)
31. IspatGuru, "Mill Scale". https://www.ispatguru.com/mill-scale/ (R)
32. National Academies of Sciences, Engineering, and Medicine (2018). Spot Painting to Extend Highway Bridge Coating Life, Volume 1: Guidance. DOI 10.17226/25089. https://nap.nationalacademies.org/read/25089/chapter/3 (Sn; the page I reached had no body text)
33. Kotobank, 鉛丹 (red lead), dictionary entry. https://kotobank.jp/word/鉛丹 (Sn)
34. Flash-rust timing from an industrial-coatings retailer page and hobbyist forums, e.g. https://industrialcoatingsltd.com/pages/how-to-prevent-flash-rusting-on-steel (Sn, low quality)
35. ISO 4628-3 (1982, 2016, 2024). Paints and varnishes, evaluation of degradation of coatings, Part 3: Assessment of degree of rusting. https://standards.iteh.ai/catalog/standards/iso/d7c3aa71-8e7e-49fa-bbbd-a607b78d8c2f/iso-4628-3-2016 (Sn; the sample PDF was too large to fetch)
36. ASTM D610-08 (reapproved 2019). Standard practice for evaluating degree of rusting on painted steel surfaces. https://standards.iteh.ai/catalog/standards/astm/a4a35e6b-407e-4f1a-8df4-a8e2d8e4cf1c/astm-d610-082019 (Sn)
37. ISO 12944-5:2018 durability classes, as given by the Axalta (Spencer) specifier guide and Teknos pages (Sn); Teknos, TEKNOLAC PRIMER 0168-00 paint systems 160 µm, system sheet (2018), https://www.teknos.com/contentassets/b53436a246104cd29606181546a6c688/c4.01-low-160-m-teknolac-primer-0168-00.pdf (R)
38. MLIT Housing Bureau (11 August 2006). 国住指第1251号, 共同住宅における転落事故防止対策について (Measures to prevent falls in apartment buildings). https://www.mlit.go.jp/kisha/kisha06/07/070811_2/01.pdf (R)
39. KTA-Tator staff (C. O'Malley), "Investigating Failure: Considerations for Reconstruction of a Bridge Exhibiting Staining", undated (field visit 2010). https://kta.com/considerations-reconstruction-bridge-exhibiting-staining/ (R)
40. Thornton S.I. (1975). Bridge pier staining. Transportation Research Record 547. https://onlinepubs.trb.org/Onlinepubs/trr/1975/547/547-007.pdf (R, first page)
41. Odnevall Wallinder group runoff studies (copper, zinc, stainless iron release), seen in search summaries, e.g. https://pubs.rsc.org/en/content/articlehtml/2007/em/b612041e (Sn)
42. Pack-rust reports, Purdue University / Indiana DOT, e.g. https://rosap.ntl.bts.gov/view/dot/38689 (Sn)
43. Japanese balcony-railing post-base repair product (SNS method), ipros. https://mono.ipros.com/product/detail/2000504372 (Sn)
44. Weathering-steel review (Scribd copy, "Weathering Steels"): sheltered steel grows loose rust, exposed steel grows adherent layers. https://www.scribd.com/document/536248863/Weathering-Steels-1 (Sn)
## 8. Actions

| # | Action | Status |
|---|---|---|
| 1 | The coat's failure along the uprights' arrises as its own clock and layer, its failed length by rust amount from B1.4 | done (`examples/danchi/weathering/generator/rust_flow.py` `edge_T`, `edge_cuts`, `edge_maps`, EDGE_SHARE; rule R12, rulebook 1.9) |
| 2 | Exposed steel inward of the rust: the rust front lagging the failure front, widths capped so paint stays as islands at Decayed (B4.2, B4.4) | done (`examples/danchi/weathering/generator/rust_flow.py` EDGE_LAG, EDGE_LOSS, EDGE_LOSS_MAX, EDGE_RS; R12's areas by preset, R7's exposed-steel bands) |
| 3 | At the player's view: rust at the arris, exposed steel inward, paint in the middle, ragged boundaries | done (`examples/danchi/weathering/generator/wx_hires.py` `_edge_member`; rule R12c) |
| 4 | The top rail's top face as a second coat-failure domain (B2.1, B2.3, B4.3), its band held down the rail at the fine grid | done (`examples/danchi/weathering/generator/rust_flow.py` TOPFACE, TOPF_*; `examples/danchi/weathering/generator/wx_hires.py` RAIL_TOPHOLD, RAIL_WIDE; R10's top row) |
| 5 | R10's "top last" and its origin's claim (thickest film, rain-washed) replaced | done (rulebook 1.9 R10 and its revision; `scripts/skill_lint.py` entry) |
| 6 | Runs narrower and judged by opacity (B5.3-B5.5) | done (`examples/danchi/weathering/generator/rust_flow.py` RUN_W0_L, RUN_WMIN_L; R8's opacity clause) |
| 7 | The lowest 10-15 cm of each baluster (B2.2) and the bottom joints fail early | done (`examples/danchi/weathering/generator/rust_flow.py` edge onsets at the bottom joints and feet, C_EDGE) |
| 8 | Old edge rust dark, fresh at its front (B3.2-B3.5) | done (`examples/danchi/weathering/generator/rust_flow.py` EDGE_DARK, EDGE_FRESH; R9 judges the water rust, R12c the exposed steel's colour) |
| 9 | Inward arrises and inward faces (B1.4, B2.1: sheltered, 0.4-1.0x) | parked (the elevation shows the outward faces only; revisit with the member export, member-rust-and-geometry-aware-wear action 6) |
| 10 | Wear patches from hands and futons on the top rail (B2.7) | parked (a craft estimate with no data; revisit when a review asks for the hand zone) |
