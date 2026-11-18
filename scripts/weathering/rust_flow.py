"""Rust on steel rails by water flow (round I; docs/redesign/research/weathering-rust-water.md §7.1).

Rust starts where water stays (post feet, rail-upright joints, the top rail's upper face, the bottom
rail) and spreads ALONG the members by first-arrival time, fastest down the uprights, slowest upward:
each step of the control adds the next band of arrival time (longer segments along the rails, runs
further down the uprights), never rings around old rust. Below the rusted feet, stains run down the
slab edge (a wide head narrowing to a tail), and a drip curtain hangs under rusted rails.
numpy only.
"""
import numpy as np

import wx_noise as nz

F32 = np.float32

# research rule 2: wetness by part, the top rail's face = 1
W_FOOT, W_JOINT, W_BOTTOM = 3.0, 2.0, 1.8     # K14: bottom rail at the research's 1.8 (round I's 1.5): fed by a
                                               # joint every 11 cm, its rust spreads along it (R4: segments grow)
W_TOP = (1.2, 1.0, 0.9)              # top rail: upper row, middle, lower row (the lower arris)
W_UP = (0.8, 0.15, 0.35)             # uprights: 0.8 x exp(-d / 0.15 m) below a rail joint, at least 0.35
# research rule 3 (softened again: top quarter / bottom quarter 1.8 rather than 2.7)
EXPO = (0.75, 1.35, 1.25, 1.15, 0.85)   # bottom quarter, top quarter, end bays, windward, lee
# research rule 4: onset c / w; seeds at feet and joints, sparse along the rails and faces
# calibrated on the real south front to the research's per-part order (rule 7), _calib_rust.py; the
# research's own c (0.10, 0.20, 0.30, 0.35, 0.50, 0.85) left the top rail at 1-50 % of its targets
C_FOOT, C_JOINT, C_TOP, C_BOTTOM, C_LOWER, C_FACE = 0.050, 0.078, 0.036, 1.0, 0.50, 0.50   # feet 0.068 -> 0.05 (round I: R3 feet at 0.5)
SEED_DX = {"top": (0.2, 0.4), "bottom": (0.3, 0.6), "lower": (0.5, 1.0), "face": (0.8, 1.6)}   # m between seeds
SIG_SEED, SIG_PLACE, SIG_BAY = 0.35, 0.40, 0.20   # lognormal spread: per seed, smooth over the facade (1.5 m), per bay
SIG_PLACE, SIG_BAY = 0.25, 0.12                    # K5: halved, so most balconies show the Ts at Typical (TrTrTr): at 0.40/0.20
                                                   # the lowest tenth of balconies had 32 % of their Ts rusted (50 % now)
# research rule 5: speed factors k
K_ALONG, K_DOWN, K_UP, K_ACROSS = 1.0, 2.5, 0.3, 3.0
V_SPREAD = 1.8                       # speed of spread against onset (calibrated, round I)
N_SWEEP = 8
FOOT_MIN_RUN, FOOT_MAX_W = 0.4, 0.10  # feet: on uprights 0.4 m or taller, 0.1 m wide or less (posts)
# flat steel panels (doors, pipe-shaft doors, meter boxes; round I: the north front's steel is 74 % panels):
# water sits on the bottom edge and in the lower corners, the edges' paint is thin, the face sheds water,
# and most hang under a corridor slab (shelter)
PANEL_FILL, PANEL_WIN = 0.75, 0.20   # a panel: the steel fills 75 % or more of a 0.2 m window
W_PANEL = (1.6, 2.0, 0.6, 0.25)      # wetness: bottom edge, lower corners, other edges, face
C_PANEL = (0.12, 0.08, 0.35, 0.85)   # onsets c for the same parts
K_PANEL = (0.8, 1.0, 0.3)            # spread on a panel: sideways, down, up (rust creeps up slowly)
SHELTER_K = 0.6                      # panels: wetness x (1 - this x shelter)
# research rule 10: colour by age u = (T* - T) / T* (CIELAB D65 targets; converted below)
LAB_FRESH, LAB_MID, LAB_OLD, LAB_WET = (53.0, 20.0, 34.0), (40.0, 16.5, 24.0), (31.0, 12.5, 18.5), (24.0, 8.5, 11.5)   # round I: C* +10 % (R6 steel C* sat on its floor)
LAB_HEAD, LAB_TAIL = (38.0, 19.0, 24.0), (51.0, 11.0, 25.5)   # stains on paint: hue ~52 deg head, ~67 deg tail (round I: over
# Typical's yellower grime film the thin tails composited at 80 deg, the heads at 61.5; research photos: heads 52-56, tails 68-75)
# research rule 9: stains below the feet and the drip curtain
FOOT_HEAD = (0.05, 0.05, 0.20)       # head width 2 x (a0 + a1 u) m, at most this
FOOT_TAIL = (0.3, 0.7)               # tail width / head width
FOOT_LEN = (0.08, 0.60)              # length a0 + a1 u (m)
FOOT_OP = (0.45, 0.45)               # opacity a0 + a1 u
# round N (B5; decayed-facade-evidence.md §4): with years vacant V > 0 a stain's head darkens and reddens with its rust's
# age (more mass, more hematite and maghemite [S 30, 31]): toward LAB_HEAD_OLD by w = (1 - exp(-V / HEAD_TAU)) x u
# (u the source's rust age 0-1), and the head (its top quarter) gains opacity x (1 + HEAD_OP_OLD w). V = 0: unchanged.
LAB_HEAD_OLD = (36.0, 12.5, 17.5)    # [C] research §4 old heads L* 30-45, hue 45-60, C* 12-25: L* 36, hue 54.5, C* 21.5
                                     # (round N looks: was L* 32, hue 47.7; the user: brown, hue 50-60, never pink)
STAIN_SOAK = (1.0, 8.0, 0.15)        # round N (looks), V > 0: on the wall a stain soaks in (weather_fields.composite,
                                     # wx_hires.replay): its colour multiplies the wall under it, x (1 + (C / clean - 1) s),
                                     # s = a (1 + 1.0 a): the head near opaque, the tail still a film (a 0.6 -> 0.96, 0.15 ->
                                     # 0.17); in with 1 - exp(-V / 8 years) (HEAD_TAU); at the fine stage a smooth film
                                     # (detail x (1 +- 0.15)), not cover spots. [C]; research §4: compact brown at the source
HEAD_TAU = 8.0                       # years [C]: ferrihydrite turns to hematite within ~3 years at pH 7-8 [S 31 (A)],
                                     # the head's mass builds over decades [I]; between the two
HEAD_OP_OLD = 0.30                   # [C] the compact brown head [S 30]: its opacity up to x 1.3 (capped at 0.92)
CURTAIN_DX = (0.15, 0.25)            # m between drips under rusted rails
CURTAIN_W = (0.02, 0.08)
CURTAIN_K = 0.45                     # cover at the top of the face = this x the rails' rusted share there
CURTAIN_HALF = (0.35, 0.50)          # the cover halves every this far down (m)
PARAPET_MAX = (0.30, 0.20)           # parapet plates: share with an outer-face stain, longest stain (m)
PARAPET_Q = 0.20                     # the share stained (a quota, the most rusted first; under the 30 % limit)
PARAPET_LEN = 0.16                   # their longest stain (m; under the 0.2 m limit, fingers included)
CURTAIN_POST_M = 0.12                # no drip point this close to a post: the water runs down the post


def lab_to_lin(lab):
    L, a, b = lab
    fy = (L + 16.0) / 116.0
    fx, fz = fy + a / 500.0, fy - b / 200.0
    f = lambda t: t ** 3 if t ** 3 > 0.008856 else (t - 16.0 / 116.0) / 7.787  # noqa: E731
    X, Y, Z = 0.95047 * f(fx), 1.0 * f(fy), 1.08883 * f(fz)
    M = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
    return np.clip(M @ np.array([X, Y, Z]), 0.0, 1.0).astype(F32)


C_FRESH, C_MID, C_OLD, C_WET = (lab_to_lin(c) for c in (LAB_FRESH, LAB_MID, LAB_OLD, LAB_WET))
# round J: runs down the uprights, colour variation, bare steel (each switchable)
RUNUP = True                   # rust carried down the bars by the water (J15: on by default)
RUNUP_L = (0.12, 0.55)         # decay length a0 + a1 x amount (m), per bar x exp(RUNUP_VAR x N) (before J9)
RUNUP_LEXP = (0.05, 5.4)       # J9: decay length L0 x G^((a - 0.5) / 0.5): 0.05 / 0.12 / 0.27 m at 0.5 / 0.75 / 1.0
RUNUP_COLLAR = (0.05, 0.6)     # J9: the film pools above the bottom rail: reach (m) and opacity x the run's source
RUNUP_VAR = 0.60                # round J2: more spread between bars (some reach the bottom rail)
RUNUP_OP = (0.25, 0.40)        # opacity at the source a0 + a1 x its rust age (J2: streaks, not a tint)
RUNUP_STREAK = 0.30            # streaky along the bar
COLOUR_VAR = True              # dark intense patches and bright fresh wet rust (J15: on by default)
VAR_AGE, VAR_SCALE_M = 0.50, 0.05     # age offset amplitude, patch scale (m)
LAB_RUN_HEAD, LAB_RUN_TAIL = (50.0, 22.0, 40.0), (66.0, 14.0, 34.0)   # J4: a thin iron-oxide film over white: orange (hue 61-68 deg, C* 36-46)
LAB_DARK = (25.0, 10.0, 11.0)         # J2: thick old scale, dark brown-black (darker than LAB_WET's hue)
DARK_NV = (-0.6, 0.4)                 # K11: the old-scale patches' noise threshold (was inline)
DARK_K = 0.90                         # its weight where the age offset is high on old rust (J12: R9)
DARK_WET, DARK_WET_SCALE_M = 1.0, 0.03    # J13: dark scale in patches at feet, joints, the bottom rail, rail tops
DARK_WET_NV = (-2.5, -1.5)            # J17-J22: most wet-part rust (J14's (-1.0, 0.0) gave R9 dark 13.8 %)
DARK_OPAQUE = True                    # J13: thick old scale hides the paint (opacity toward 1 where dark)
LAB_BRIGHT = (56.0, 24.0, 40.0)       # fresh wet rust: brighter, more chroma (hue ~59 deg)
LAB_BRIGHT = (52.0, 20.0, 34.0)       # K: C* 47 read as orange paint at 1:1; fresh lepidocrocite is 50-56, 18-22, 30-38
BRIGHT_K, BRIGHT_SCALE_M = 1.0, 0.03     # J18: 0.8 gave R9 bright 7.2 % once dark grew
BARE = True                    # bare steel where the paint flaked (J15: on by default)
BARE_HALO = (0.0, 0.50)        # the ring around the rust: alpha a0 + a1 x amount (2 cm pixels, partly bare; J25)
CHIP_P = (0.0, 0.006)           # chips: per-pixel chance on steel a0 + a1 x amount, x3 on top-rail tops and joints (J25)
LAB_BARE = (55.0, 0.0, 2.5)    # bare steel: dull grey, a trace of flash rust (J2: 60 read as paint)
# round K (the user, round J: "the underside corners, like the corners of the T should be where rust gathers
# first from water pooling, rather than the top. The top would probably advance more with advanced wearing ...
# TrTrTr"; "The rust for derelict should be running all the way down or almost all the way down. Also, needs
# more horizontal rusting on the horizontal rails"; bare metal "a little darker, tarnished/worn")
TJOINT = True                  # K1: the T (joint under the top rail and the rail's underside corners) starts first
C_TJOINT, W_TJOINT = 0.020, 2.4    # its onset c and wetness: water held in the crevice and on the weld
SIG_TJOINT = 0.25              # K6: the Ts start closer together (lowest tenth of balconies 57 -> 65 % of Ts at Typical)
C_BJOINT = 0.060               # joints above the bottom rail: the bars' water collects on it
C_TOP_K = 0.12                 # the top rail's upper face: late (the top advances with advanced wear)
C_LOWER_K = 0.06               # K: seeds along every rail's drip line (rails with no bars below have no Ts)
W_TOP_K = (0.8, 1.0, 1.7)      # top rail rows: upper, middle, lower (the drip line holds water longest)
K_RAIL_DOWN, K_RAIL_UP = 1.5, 0.25   # K2: on a rail rust reaches the drip line fast and climbs to the top slowly
RUN_K = True                   # K3: runs by length (a share of the bar below the source), not by decay
RUN_FRAC = ((0.0, 0.0), (0.25, 0.08), (0.4, 0.30), (0.5, 0.50), (0.6, 0.82), (0.75, 0.95), (1.0, 1.0))
RUN_AGEK = (0.60, 0.60)        # x (a0 + a1 x the source's rust age): older sources run further
RUN_VAR_K = 0.35               # lognormal spread per bar
RUN_OPH = (0.75, 0.15)         # opacity at the head: a0 + a1 x the source's rust age (a stain line, not a wash:
RUN_OPT = 0.75                 # at the tail, x the head's                   the run fades by narrowing)
RUN_WMIN = 0.40                # the stripe's width at the tail, x the bar (the head covers the bar)
RUN_FADE = 0.15                # the last share of a run fades out (a drip end)
RUN_HEAD_M = 0.03              # K: the run covers the bar for its first 3 cm (research member-rust: 2-5 cm), then a stripe
RUN_W0 = 0.75                  # of this share of the bar, narrowing to RUN_WMIN
LAB_RUN_HEAD_K, LAB_RUN_TAIL_K = (40.0, 20.0, 30.0), (52.0, 15.0, 33.0)   # K3: an iron-oxide stain, orange-brown
BRIGHT_UV = (0.10, 0.35)       # K: fresh bright rust only at the fronts (young rust); the T, oldest, stays dark
LAB_BARE_K = (43.0, 1.5, 4.5)  # K4: tarnished steel, darker than the old grey (was L* 55)
if RUN_K:
    LAB_RUN_HEAD, LAB_RUN_TAIL = LAB_RUN_HEAD_K, LAB_RUN_TAIL_K
LAB_BARE = LAB_BARE_K
DARK_SHARE = ((0.4, 0.0, 0.3), (0.5, 0.13), (0.75, 0.18), (1.0, 0.22))
# K11: opaque dark scale's share of the rusted steel by rust amount, (amount, share[, min weight]): R9 wants 15-40 %
# dark (L* <= 32), and plain old rust over the darker paints adds about 16 points; none below 0.4, weights under 0.3
# never become scale
DARK_SUB_MAX = 0.40           # weights under the cut darken the colour up to this weight, short of opaque scale
SHEEN_ON = True                # K7: the sheen on dense dark scale (an F0/roughness mask for the engine, never albedo)
SHEEN_SHARE = ((0.5, 0.0), (0.55, 0.01), (0.75, 0.05), (1.0, 0.10))   # its share of the rusted steel (R10: none below
SHEEN_DARK = (0.70, 0.90)      # K9: only the darkest scale (a dark weight under 0.7 over white paint reads L* 33-37)
SHEEN_PLACE = (1.0, 1.3, 0.4)  # 0.5, <= 2 % at 0.5, 2-8 % at 0.75, 4-15 % at 1.0); weight: wet parts, the hand zone, else
# round L (the user, round K, the rails at arm's length: "the rusting should be more substantial, and especially on the
# edges of each bar facing the outside. Also, still needs more exposed. The metal gets exposed before the rust can build";
# their sketch of the extreme: little paint left, rust along both edges, exposed steel down the middle). The coat fails
# along the bars' arrises, where the film is thinnest, creeping from the wet joints: a front per bar from the T down, from
# the bottom joint and the foot up; the steel shows at the front and rust builds on it behind (research roundL A).
EDGE_ON = True
C_EDGE = (0.030, 0.060, 0.050)   # onset c at the T, the bottom joint, the foot (x 1 / wetness, as the rust seeds)
SIG_EDGE_SEED = 0.30
K_EDGE = (2.0, 0.8, 1.5)         # the front's speed down the bar, up it, across a post
W_EDGE = 1.0                     # the arrises' wetness along the bar, x the exposure
SIG_EDGE_BAR, SIG_EDGE_AL, EDGE_CELL_M = 0.35, 0.45, 0.06   # spread per bar, and along it in cells of this length (m)
EDGE_SHARE = ((0.2, 0.0), (0.25, 0.04), (0.5, 0.28), (0.61, 0.48), (0.75, 0.65), (1.0, 0.88), (1.25, 0.97), (1.5, 1.0))
EDGE_SHARE = ((0.2, 0.0), (0.25, 0.05), (0.5, 0.40), (0.61, 0.62), (0.75, 0.78), (1.0, 0.93), (1.25, 0.99), (1.5, 1.0))   # L2
C_EDGE_BREACH, SEED_DX_BREACH = 0.16, (0.30, 0.60)   # L2: late breaches along every upright (film defects, knocks), m apart
# ^ the share of the uprights' length whose coat has failed at the arrises, by rust amount
EDGE_LAG = ((0.25, 0.45), (0.61, 0.55), (1.0, 0.65), (1.25, 0.75))   # the rust front's share of the failed length
EDGE_LAG = ((0.25, 0.50), (0.61, 0.62), (1.0, 0.72), (1.25, 0.80))   # L2
EDGE_LOSS = (0.18, 0.82, 0.8)    # the share of the member's width with the coat gone: a0 + a1 x (time since the front / T1) ** g
EDGE_RS = (0.30, 0.55, 0.8)      # rust's share of that width: a0 + a1 x (time since the rust front / T1) ** g
EDGE_LOSS, EDGE_RS = (0.22, 0.78, 0.8), (0.40, 0.50, 0.8)   # L2: the edge lines wider, rust their outer part from the front
EDGE_FRESH = (0.0, 0.30, 0.85)   # L2: the edge rust fresh (bright) near its front: weight up to a2, fading out by rust age a1
EDGE_DARK = (0.35, 0.75, 0.55)   # old edge rust darkens toward the dark scale: from rust age a0 to a1, at most a2
# the top rail's top: water stands on it longest (the user, round K); it rusts along its length from Derelict on
TOPBAND = False                  # L2: the top's failure is the coat's own clock (TOPFACE below), not the water rust's
W_TOP_L = (1.5, 1.0, 1.7)        # top rail rows: upper (the top face and its arris), middle, lower (the drip line)
C_TOP_L = 0.070                  # the top's seeds: onset c (K: 0.12)
SEED_DX_TOP_L = (0.10, 0.25)     # m between them (K: 0.2-0.4)
K_TOP_ALONG = 1.6                # rust's speed along the top (K: 1.0, as every rail)
# L2: the top rail's top face: a skyward face, wet longest (rain, dew), the most UV: its coat breaks down along its length
TOPFACE = True
TOPF_SHARE = ((0.2, 0.0), (0.25, 0.06), (0.5, 0.32), (0.61, 0.58), (0.75, 0.74), (1.0, 0.92), (1.25, 0.99), (1.5, 1.0))
TOPF_LAG = ((0.25, 0.55), (0.61, 0.70), (1.0, 0.80), (1.25, 0.85))   # thick rust builds on tops (only 20-50 % reads grey)
C_TOPF, SEED_DX_TOPF = 0.030, (0.12, 0.35)   # its breaches: onset c (x 1 / its wetness), m apart along the row
W_TOPF, K_TOPF = 2.2, 2.0                     # its wetness (skyward / vertical, BRANZ median) and its speed along the row
# the runs: a stain carried down by the water, narrower than the bar (the user, round K: smaller)
RUN_W0_L, RUN_WMIN_L = 0.38, 0.16   # the stripe's width below the head, narrowing to the tail, x the bar (K: 0.75, 0.40)
# L3 (the user, round K: Derelict's bars "more substantial ... still needs more exposed. The metal gets exposed before
# the rust can build"; research roundL A B1.4: 25 years after a repaint 95-100 % of the outward arrises have failed,
# B4.2: the railing 35-65 % paint, 10-25 % dark bare, 20-40 % rust): the coat fails along nearly all of Derelict's
# arrises, wider; the rust holds the outer part, the steel shows inward of it
EDGE_SHARE = ((0.2, 0.0), (0.25, 0.05), (0.5, 0.55), (0.61, 0.88), (0.75, 0.95), (1.0, 0.99), (1.25, 1.0), (1.5, 1.0))
EDGE_T1_Q = 0.90                 # the widening's time scale: the failure front's time at this quantile (L2: the share at
#                                  rust 1.0, so raising that share narrowed every loss)
EDGE_LOSS, EDGE_RS = (0.28, 0.80, 0.75), (0.45, 0.45, 0.75)
# L3: the top rail's top (the user's drawing: rust nearly continuous along the top, 30-50 % of the rail's height down;
# research A B4.3: the top face one ten-year row ahead of the bars; B3.4: 50-80 % of a bare top reads as rust)
TOPF_SHARE = ((0.2, 0.0), (0.25, 0.06), (0.5, 0.50), (0.61, 0.88), (0.75, 0.95), (1.0, 0.99), (1.25, 1.0), (1.5, 1.0))
TOPF_LAG = ((0.25, 0.55), (0.61, 0.78), (1.0, 0.85), (1.25, 0.90))
TOPF_LOSS, TOPF_RS = (0.50, 0.60, 0.70), (0.55, 0.40, 0.70)
# L3b (tuned over the dumped clock): the bars' widening on the 0.99 quantile, capped (5-15 % paint islands at Decayed,
# research A B4.4), slower; the rust front later at Decayed (B4.2: 40-60 % rust, 30-45 % bare); the top on the 0.90
EDGE_T1_Q, TOPF_T1_Q = 0.99, 0.90
EDGE_LOSS, EDGE_LOSS_MAX, EDGE_RS = (0.30, 0.80, 0.90), 0.90, (0.48, 0.55, 0.90)
TOPF_LOSS_MAX = 1.0
EDGE_LAG = ((0.25, 0.50), (0.61, 0.62), (1.0, 0.75), (1.25, 0.88))
# L3: the rooftop tank's stand (research roundL B2.9-B2.10: HDZ35 red rust on 30-70 % at 45 years; a painted stand has
# missed 6-9 repaints): seeds along its members, as early as the feet
ROOF_SEEDS = True
C_ROOF, SEED_DX_ROOF = 0.05, (0.15, 0.35)
C_ROOF, SEED_DX_ROOF, W_ROOF = 0.04, (0.10, 0.25), 2.0   # L3b: closer seeds; wetter (no shelter, every face wet)
C_BRIGHT, C_BARE, C_DARK = lab_to_lin(LAB_BRIGHT), lab_to_lin(LAB_BARE), lab_to_lin(LAB_DARK)
C_RUN_HEAD, C_RUN_TAIL = lab_to_lin(LAB_RUN_HEAD), lab_to_lin(LAB_RUN_TAIL)
C_HEAD, C_TAIL = lab_to_lin(LAB_HEAD), lab_to_lin(LAB_TAIL)
C_HEAD_OLD = lab_to_lin(LAB_HEAD_OLD)   # round N (B5)


def _runs(m, axis):
    """Length of the run of True through each pixel along an axis."""
    a = np.moveaxis(m, axis, -1)
    out = np.zeros(a.shape, np.int32)
    for idx in np.ndindex(a.shape[:-1]):
        row = a[idx]
        if not row.any():
            continue
        d = np.diff(np.concatenate([[0], row.astype(np.int8), [0]]))
        st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        o = out[idx]
        for s, e in zip(st, en):
            o[s:e] = e - s
    return np.moveaxis(out, -1, axis)


def closed(metal, gap=2):
    """The steel with vertical gaps of up to `gap` px closed (thin balusters alias into dashes)."""
    m = metal.copy()
    for g in range(1, gap + 1):
        for a in range(1, g + 1):
            b = g + 1 - a
            fill = np.zeros_like(metal)
            fill[a:-b if b else None] = metal[:-a - b] & metal[a + b:]
            m |= fill
    return m


def panels(metal, ppm):
    """Flat steel panels: where the steel fills PANEL_FILL or more of a PANEL_WIN window."""
    k = max(3, int(round(PANEL_WIN * ppm)))
    H, W = metal.shape
    c = np.pad(metal.astype(np.float32), ((k // 2 + 1, k), (k // 2 + 1, k)))
    cs = c.cumsum(0).cumsum(1)
    box = (cs[k:k + H, k:k + W] - cs[:H, k:k + W] - cs[k:k + H, :W] + cs[:H, :W]) / float(k * k)
    return metal & (box >= PANEL_FILL)


def members(plane, metal):
    """Split the steel into rails (top / bottom, upper / lower rows), uprights, joints and feet, on the
    gap-closed steel. Returns a dict of boolean masks plus 'depth' (m below the nearest rail above,
    on uprights)."""
    ppm = plane["ppm"]
    H, W = metal.shape
    mask, cls = plane["mask"], plane.get("cls")
    metal = closed(metal)                    # topology on the gap-closed steel: 0.8 px balusters alternate
    panel = panels(metal, ppm)
    full = metal
    metal = metal & ~panel                   # the railing classes below are on the railing steel only
    hrun = _runs(metal, 1)
    rail = metal & (hrun >= int(0.30 * ppm))
    rail &= _runs(rail, 0) <= max(2, int(round(0.07 * ppm)) + 1)          # rails are at most 7 cm tall
    vrun = _runs(metal, 0)
    upr = metal & ~rail & (vrun >= int(0.15 * ppm))
    other = metal & ~rail & ~upr
    # top or bottom rail, per rail component: uprights standing on it (bottom) or hanging below it (top)
    from weather_measure import label
    lab, n = label(rail)
    top = np.zeros((H, W), bool)
    bottom = np.zeros((H, W), bool)
    if n:
        ab = np.zeros((H, W), bool)          # an upright pixel directly above (1-3 px)
        be = np.zeros((H, W), bool)          # and directly below
        for k in range(1, 4):
            ab[k:] |= upr[:-k]
            be[:-k] |= upr[k:]
        ys, xs = np.nonzero(lab)
        ll = lab[ys, xs]
        na = np.bincount(ll, weights=(ab[ys, xs] & ~rail[np.maximum(ys - 1, 0), xs]).astype(float), minlength=n + 1)
        nb = np.bincount(ll, weights=(be[ys, xs] & ~rail[np.minimum(ys + 1, H - 1), xs]).astype(float), minlength=n + 1)
        is_bot = na > 0.5 * nb
        bottom[ys, xs] = is_bot[ll]
        top[ys, xs] = ~is_bot[ll]
    upper = rail.copy()
    upper[1:] &= ~rail[:-1]
    lower = rail.copy()
    lower[:-1] &= ~rail[1:]
    # joints: upright pixels within 0.04 m of a rail in their column
    j = max(1, int(round(0.04 * ppm)))
    near = np.zeros((H, W), bool)
    for k in range(1, j + 1):
        near[k:] |= rail[:-k]
        near[:-k] |= rail[k:]
    joint = upr & near
    # K1: joints under a top rail (the T) and above a bottom rail; the top rail's underside corners: its lower
    # row within a pixel sideways of a bar hanging below it
    near_t = np.zeros((H, W), bool)
    near_b = np.zeros((H, W), bool)
    for k in range(1, j + 1):
        near_t[k:] |= top[:-k]
        near_b[:-k] |= bottom[k:]
    tjoint = joint & near_t
    bjoint = joint & near_b & ~tjoint
    below_up = np.zeros((H, W), bool)
    below_up[:-1] = tjoint[1:]
    side = below_up.copy()
    side[:, 1:] |= below_up[:, :-1]
    side[:, :-1] |= below_up[:, 1:]
    tcorner = top & lower & side
    # feet: the lowest 0.1 m of an upright run that stands on paint
    paint = mask & (np.isin(cls, (1, 2)) if cls is not None else True)
    end = np.zeros((H, W), bool)
    end[:-1] = metal[:-1] & ~metal[1:] & paint[1:]
    end &= upr & (vrun >= int(FOOT_MIN_RUN * ppm))                      # posts, not brackets or spouts
    foot = np.zeros((H, W), bool)
    kf = max(1, int(round(0.10 * ppm)))
    for k in range(kf):
        foot[:H - k] |= end[k:]
    foot &= upr
    lab_f, nf = label(foot)                                             # post-like: at most 0.1 m wide
    if nf:
        ys, xs = np.nonzero(lab_f)
        ll = lab_f[ys, xs]
        x0 = np.full(nf + 1, W)
        x1 = np.full(nf + 1, -1)
        np.minimum.at(x0, ll, xs)
        np.maximum.at(x1, ll, xs)
        wide = (x1 - x0 + 1) > FOOT_MAX_W * ppm
        foot[ys[wide[ll]], xs[wide[ll]]] = False
    parapet = np.zeros((H, W), bool)                                     # feet on copings: parapet plates
    if cls is not None:
        on_cop = np.zeros((H, W), bool)
        on_cop[:-1] = end[:-1] & (cls[1:] == 2)
        for k in range(kf):
            parapet[:H - k] |= on_cop[k:]
        parapet &= foot
    # depth below the nearest rail above, through continuous steel
    depth = np.full((H, W), np.inf, F32)
    last = np.full(W, -10 ** 6)
    for y in range(H):
        last = np.where(rail[y], y, np.where(metal[y], last, -10 ** 6))
        ok = upr[y] & (last >= 0)
        depth[y, ok] = (y - last[ok]) / ppm
    # panel parts: bottom edge (2 px), lower corners (bottom 0.1 m within 0.06 m of a side), other edges, face
    pb = panel.copy()
    pb[:-1] &= ~panel[1:]
    kb = max(1, int(round(0.04 * ppm)))
    p_bot = np.zeros((H, W), bool)
    for k in range(kb):
        p_bot[:H - k] |= pb[k:]
    p_bot &= panel
    inner = panel.copy()
    inner[:, 1:] &= panel[:, :-1]
    inner[:, :-1] &= panel[:, 1:]
    side = panel & ~inner                                         # left or right perimeter
    ks = max(1, int(round(0.06 * ppm)))
    near_side = side.copy()
    for k in range(1, ks + 1):
        near_side[:, k:] |= side[:, :-k]
        near_side[:, :-k] |= side[:, k:]
    low = np.zeros((H, W), bool)
    for k in range(max(1, int(round(0.10 * ppm)))):
        low[:H - k] |= pb[k:]
    p_corner = panel & low & near_side
    top_e = panel.copy()
    top_e[1:] &= ~panel[:-1]
    p_edge = panel & (side | top_e) & ~p_bot & ~p_corner
    p_face = panel & ~p_bot & ~p_corner & ~p_edge
    return {"rail": rail, "top": top, "bottom": bottom, "upper": upper, "lower": lower, "upright": upr,
            "other": other, "joint": joint, "foot": foot, "parapet": parapet, "depth": depth, "closed": full,
            "panel": panel, "p_bot": p_bot, "p_corner": p_corner, "p_edge": p_edge, "p_face": p_face,
            "tjoint": tjoint, "bjoint": bjoint, "tcorner": tcorner}


def wetness(plane, metal, M):
    """Research rules 2-3: wetness by part times the exposure (storey, end bays, wind)."""
    ppm = plane["ppm"]
    H, W = metal.shape
    w = np.zeros((H, W), F32)
    w[M["upright"] | M["other"]] = W_UP[2]
    d = np.where(np.isfinite(M["depth"]), M["depth"], 9.0)
    w = np.where(M["upright"], np.maximum(W_UP[2], W_UP[0] * np.exp(-d / W_UP[1])), w)
    wt = W_TOP_L if TOPBAND else W_TOP_K if TJOINT else W_TOP
    w = np.where(M["top"], wt[1], w)
    w = np.where(M["top"] & M["upper"], wt[0], w)
    w = np.where(M["top"] & M["lower"] & ~M["upper"], wt[2], w)
    w = np.where(M["bottom"], W_BOTTOM, w)
    w = np.where(M["joint"], W_JOINT, w)
    if TJOINT and "tjoint" in M:                     # K1: the T holds water longest
        w = np.where(M["tjoint"] | M["tcorner"], W_TJOINT, w)
    w = np.where(M["foot"], W_FOOT, w)
    if M["panel"].any():
        sh = plane.get("shelter")
        sf = (1.0 - SHELTER_K * np.clip(sh, 0, 1)) if sh is not None else 1.0
        wp = np.where(M["p_corner"], W_PANEL[1], np.where(M["p_bot"], W_PANEL[0],
                                                          np.where(M["p_edge"], W_PANEL[2], W_PANEL[3])))
        w = np.where(M["panel"], wp * sf, w)
    return (w * expo_field(plane, (H, W)) * metal).astype(F32)


def expo_field(plane, shape):
    """Research rule 3: the exposure (storey, end bays, wind), 0.5-2."""
    H, W = shape
    E = np.ones((H, W), F32)
    tr, gr = plane.get("top_row"), plane.get("ground_row")
    if tr is not None and gr is not None and gr > tr:
        hf = (gr - np.arange(H, dtype=F32)) / float(gr - tr)
        E *= np.interp(hf, [0.25, 0.75], [EXPO[0], EXPO[1]]).astype(F32)[:, None]
    bc = sorted(plane.get("bay_cols") or [])
    if len(bc) >= 3:
        xx = np.arange(W)
        endb = ((xx >= min(bc[0], bc[1])) & (xx < max(bc[0], bc[1]))) | ((xx >= min(bc[-2], bc[-1])) & (xx < max(bc[-2], bc[-1])))
        E *= np.where(endb, EXPO[2], 1.0).astype(F32)[None, :]
    o = plane.get("orient")
    E *= EXPO[3] if o == "S" else EXPO[4] if o == "N" else 1.0
    return np.clip(E, 0.5, 2.0).astype(F32)


def _place(plane, metal, key):
    """Spread of onset over the facade: smooth (balconies, 1.5 m) times per bay."""
    ppm = plane["ppm"]
    H, W = metal.shape
    g = nz.gfield((H, W), 1.5 * ppm, key + ("rplace",))
    f = np.exp(SIG_PLACE * g)
    bc = sorted(plane.get("bay_cols") or [])
    if len(bc) >= 2:
        r = nz.rng(*key, "rbay")
        fb = np.ones(W, F32)
        for i in range(len(bc) - 1):
            fb[max(0, bc[i]):max(0, bc[i + 1])] = np.exp(SIG_BAY * r.normal())
        f = f * fb[None, :]
    return f.astype(F32)


def seeds(plane, metal, M, w, key):
    """Research rule 4: onset times T0 (inf where no seed). Every foot and joint is a seed (one onset
    per joint), the rails and faces get sparse seeds."""
    ppm = plane["ppm"]
    H, W = metal.shape
    T0 = np.full((H, W), np.inf, F32)
    place = _place(plane, metal, key)
    r = nz.rng(*key, "rseeds")
    from weather_measure import label

    def put(m, c, sig=None):
        lab, n = label(m)
        if not n:
            return
        u = np.exp((SIG_SEED if sig is None else sig) * r.normal(size=n + 1)).astype(F32)
        ys, xs = np.nonzero(lab)
        ll = lab[ys, xs]
        t = c / np.maximum(w[ys, xs], 1e-3) * u[ll] * place[ys, xs]
        T0[ys, xs] = np.minimum(T0[ys, xs], t)

    put(M["foot"], C_FOOT)
    if TJOINT and "tjoint" in M:                     # K1: one onset per T (the joint and its two underside corners),
        put(M["tjoint"] | M["tcorner"], C_TJOINT, SIG_TJOINT)   # then the bottom joints; other joints as before
        put(M["bjoint"], C_BJOINT)
        put(M["joint"] & ~M["tjoint"] & ~M["bjoint"], C_JOINT)
    else:
        put(M["joint"], C_JOINT)

    def sparse(m, c, dx, along_rows=True):
        ys, xs = np.nonzero(m)
        if not ys.size:
            return
        if along_rows:                                   # along each row run
            order = np.lexsort((xs, ys))
        else:
            order = np.lexsort((ys, xs))
        ys, xs = ys[order], xs[order]
        pos = (xs if along_rows else ys).astype(np.float64)
        line = (ys if along_rows else xs)
        brk = np.flatnonzero((np.diff(line) != 0) | (np.diff(pos) > 1)) + 1
        for seg in np.split(np.arange(ys.size), brk):
            if seg.size == 0:
                continue
            s = r.uniform(0, dx[1] * ppm)
            while s < seg.size:
                i = seg[int(s)]
                t = c / max(float(w[ys[i], xs[i]]), 1e-3) * np.exp(SIG_SEED * r.normal()) * place[ys[i], xs[i]]
                T0[ys[i], xs[i]] = min(T0[ys[i], xs[i]], t)
                s += r.uniform(dx[0], dx[1]) * ppm

    if ROOF_SEEDS and plane.get("top_row") is not None:   # L3: the steel above the roof (the tank's stand): rain and sun on
        roof = metal & (np.arange(H)[:, None] < int(plane["top_row"]))   # every face, its zinc gone by about 40 years
        if roof.any():
            sparse(roof & M["rail"], C_ROOF, SEED_DX_ROOF)
            sparse(roof & ~M["rail"], C_ROOF, SEED_DX_ROOF, along_rows=False)
    if M["panel"].any():
        put(M["p_corner"], C_PANEL[1])                                   # each lower corner: one onset
        sparse(M["p_bot"], C_PANEL[0], (0.15, 0.30))
        sparse(M["p_edge"], C_PANEL[2], (0.4, 0.8))
        sparse(M["p_face"], C_PANEL[3], (0.8, 1.6))
    if TOPBAND:                                          # L: the top holds water longest: denser, earlier seeds
        sparse(M["top"] & M["upper"], C_TOP_L, SEED_DX_TOP_L)
    else:
        sparse(M["top"] & M["upper"], C_TOP_K if TJOINT else C_TOP, SEED_DX["top"])
    sparse(M["bottom"] & M["upper"], C_BOTTOM, SEED_DX["bottom"])
    sparse(M["rail"] & M["lower"], C_LOWER_K if TJOINT else C_LOWER, SEED_DX["lower"])
    sparse(M["upright"] & ~M["joint"] & ~M["foot"], C_FACE, SEED_DX["face"], along_rows=False)
    return T0


def arrival(metal, M, w, T0, ppm):
    """Research rule 5: T = min over seeds of T0 + sum dl / (w k), by min-plus sweeps on the steel.
    k: along a rail 1, down an upright 2.5, up 0.3, across a member 3."""
    dl = 1.0 / ppm
    inf = np.float32(np.inf)
    ww = np.maximum(w, 1e-3)
    rail, pan = M["rail"], M["panel"]
    kh = np.where(rail, K_ALONG, np.where(pan, K_PANEL[0], K_ACROSS))
    if TOPBAND and "top" in M:                           # L: along the top rail's top, faster
        kh = np.where(M["top"] & M["upper"], K_TOP_ALONG, kh)
    kd = np.where(rail, K_RAIL_DOWN if TJOINT else K_ACROSS, np.where(pan, K_PANEL[1], K_DOWN))
    ku = np.where(rail, K_RAIL_UP if TJOINT else K_ACROSS, np.where(pan, K_PANEL[2], K_UP))
    ch = np.where(metal, dl / (V_SPREAD * ww * kh), inf).astype(F32)   # cost to enter a pixel sideways
    cd = np.where(metal, dl / (V_SPREAD * ww * kd), inf).astype(F32)   # entering from above (moving down)
    cu = np.where(metal, dl / (V_SPREAD * ww * ku), inf).astype(F32)   # entering from below (moving up)
    T = np.where(metal, T0, inf).astype(F32)
    H, W = T.shape
    Tt, cht = T.T, ch.T
    for _ in range(N_SWEEP):
        prev = T.copy()
        for y in range(1, H):
            np.minimum(T[y], T[y - 1] + cd[y], out=T[y])
        for y in range(H - 2, -1, -1):
            np.minimum(T[y], T[y + 1] + cu[y], out=T[y])
        for x in range(1, W):
            np.minimum(Tt[x], Tt[x - 1] + cht[x], out=Tt[x])
        for x in range(W - 2, -1, -1):
            np.minimum(Tt[x], Tt[x + 1] + cht[x], out=Tt[x])
        if np.array_equal(prev, T):
            break
    return T


def arrival_T(plane, metal, key):
    """Members, wetness and the tie-broken arrival time of the plane's steel: (M, w, Tn). Independent
    of the amount, so a building computes it once and cuts every plane at one time (one clock)."""
    ppm = plane["ppm"]
    M = members(plane, metal)
    mc = M["closed"]                                     # spread over the gap-closed steel, rust on the steel
    w = wetness(plane, mc, M)
    if ROOF_SEEDS and plane.get("top_row") is not None and globals().get("W_ROOF"):   # L3b: the roof's steel wetter
        w = np.where(np.arange(w.shape[0])[:, None] < int(plane["top_row"]), w * W_ROOF, w).astype(F32)
    T0 = seeds(plane, mc, M, w, key)
    T = arrival(mc, M, w, T0, ppm)
    fin = metal & np.isfinite(T)
    if not fin.any():
        return M, w, np.full(metal.shape, np.inf, F32)
    tie = 0.03 * float(np.median(T[fin])) * nz.gfield(metal.shape, 0.03 * ppm, key + ("rtie",))   # break ties
    return M, w, np.where(fin, T + tie, np.inf).astype(F32)


def edge_domain(M):
    """Round L: the uprights (bars and posts, their joints and feet), not the panels."""
    return (M["upright"] | M["joint"]) & ~M["panel"]


def top_domain(M):
    """Round L2: the top rail's top row (its top face and outer arris), not the panels."""
    return M["top"] & M["upper"] & ~M["panel"] & ~edge_domain(M)


def edge_T(plane, metal, M, w, key):
    """Round L: the first-arrival time of the coat's failure along the uprights' arrises: one onset per T (the joint
    under the top rail), per bottom joint and per foot (c / wetness, as the rust seeds), then down the bar at K_EDGE[0],
    up at K_EDGE[1], across a post at K_EDGE[2], at W_EDGE x the exposure, faster or slower per bar and along it
    (lognormal, cells of EDGE_CELL_M). Independent of the amount. Returns (T, domain); inf off the domain."""
    ppm = plane["ppm"]
    H, W = metal.shape
    metal = M.get("closed", metal)                       # L2: on the gap-closed steel, as the members (0.8 px bars alias
    dom = edge_domain(M) & metal                         # into dashes: on the raw mask a fifth of the bars had no seed)
    T = np.full((H, W), np.inf, F32)
    if not dom.any():
        return T, dom
    from weather_measure import label
    place = _place(plane, metal, key)
    r = nz.rng(*key, "edge_seeds")

    def put(m, c):
        lab, n = label(m & dom)
        if not n:
            return
        u = np.exp(SIG_EDGE_SEED * r.normal(size=n + 1)).astype(F32)
        ys, xs = np.nonzero(lab)
        ll = lab[ys, xs]
        t = c / np.maximum(w[ys, xs], 1e-3) * u[ll] * place[ys, xs]
        T[ys, xs] = np.minimum(T[ys, xs], t)

    put(M["tjoint"], C_EDGE[0])
    put(M["bjoint"], C_EDGE[1])
    put(M["foot"], C_EDGE[2])
    dom_t = top_domain(M) & metal if TOPFACE else np.zeros_like(dom)
    if dom_t.any():                                      # L2: breaches along the top row (rows of pixels)
        ys, xs = np.nonzero(dom_t)
        order = np.lexsort((xs, ys))
        ys, xs = ys[order], xs[order]
        brk = np.flatnonzero((np.diff(ys) != 0) | (np.diff(xs) > 1)) + 1
        for seg in np.split(np.arange(ys.size), brk):
            if seg.size == 0:
                continue
            s_ = r.uniform(0, SEED_DX_TOPF[1] * ppm)
            while s_ < seg.size:
                i = seg[int(s_)]
                t = C_TOPF / W_TOPF * np.exp(SIG_EDGE_SEED * r.normal()) * place[ys[i], xs[i]]
                T[ys[i], xs[i]] = min(T[ys[i], xs[i]], t)
                s_ += r.uniform(*SEED_DX_TOPF) * ppm
    if C_EDGE_BREACH:                                    # L2: sparse late breaches along every upright
        ys, xs = np.nonzero(dom)
        order = np.lexsort((ys, xs))
        ys, xs = ys[order], xs[order]
        brk = np.flatnonzero((np.diff(xs) != 0) | (np.diff(ys) > 1)) + 1
        for seg in np.split(np.arange(ys.size), brk):
            if seg.size == 0:
                continue
            s_ = r.uniform(0, SEED_DX_BREACH[1] * ppm)
            while s_ < seg.size:
                i = seg[int(s_)]
                t = C_EDGE_BREACH / max(float(w[ys[i], xs[i]]), 1e-3) * np.exp(SIG_EDGE_SEED * r.normal()) * place[ys[i], xs[i]]
                T[ys[i], xs[i]] = min(T[ys[i], xs[i]], t)
                s_ += r.uniform(*SEED_DX_BREACH) * ppm
    lab, n = label(dom)
    rb = nz.rng(*key, "edge_bar")
    fb = np.exp(SIG_EDGE_BAR * rb.normal(size=n + 1)).astype(F32)[lab]
    fa = np.exp(SIG_EDGE_AL * nz.gfield((H, W), EDGE_CELL_M * ppm, key + ("edge_al",), aniso=(1.0, 0.15))).astype(F32)
    we = (W_EDGE * expo_field(plane, (H, W)) * fb * fa).astype(F32)
    if dom_t.any():                                      # L2: the top row: its own wetness, along the row (cells across it)
        ft = np.exp(SIG_EDGE_AL * nz.gfield((H, W), EDGE_CELL_M * ppm, key + ("topf_al",), aniso=(0.15, 1.0))).astype(F32)
        we = np.where(dom_t, W_TOPF * expo_field(plane, (H, W)) * ft, we).astype(F32)
    dl = 1.0 / ppm
    inf = np.float32(np.inf)
    cd = np.where(dom, dl / (V_SPREAD * we * K_EDGE[0]), inf).astype(F32)
    cu = np.where(dom, dl / (V_SPREAD * we * K_EDGE[1]), inf).astype(F32)
    ch = np.where(dom | dom_t, dl / (V_SPREAD * we * np.where(dom_t, K_TOPF, K_EDGE[2])), inf).astype(F32)
    cd = np.where(dom_t, inf, cd).astype(F32)             # the top row and the bars do not cross
    cu = np.where(dom_t, inf, cu).astype(F32)
    dom = dom | dom_t
    T = np.where(dom, T, inf).astype(F32)
    Tt, cht = T.T, ch.T
    for _ in range(N_SWEEP):
        prev = T.copy()
        for y in range(1, H):
            np.minimum(T[y], T[y - 1] + cd[y], out=T[y])
        for y in range(H - 2, -1, -1):
            np.minimum(T[y], T[y + 1] + cu[y], out=T[y])
        for x in range(1, W):
            np.minimum(Tt[x], Tt[x - 1] + cht[x], out=Tt[x])
        for x in range(W - 2, -1, -1):
            np.minimum(Tt[x], Tt[x + 1] + cht[x], out=Tt[x])
        if np.array_equal(prev, T):
            break
    return T, dom


def _interp(a, table):
    return float(np.interp(a, [p_[0] for p_ in table], [p_[1] for p_ in table]))


def edge_cuts(estates, a, M_of=None):
    """Round L: the building's coat clocks for rust amount a over [(T, domain)] of every plane: the coat's failure
    front (EDGE_SHARE of the uprights' length), the rust front (EDGE_LAG of that share) and T1, the failure front at
    rust 1.0 (the widening's time scale); L2: the same for the top rail's top row (TOPF_SHARE, TOPF_LAG), given each
    plane's members in M_of (a list parallel to estates). None below the first share."""
    def cuts(vals, table, lag, t1q=None):
        sh = _interp(a, table) if a > table[0][0] else 0.0
        if vals.size == 0 or sh <= 0:
            return None
        q = lambda f: float(np.quantile(vals, min(1.0, max(f, 1e-6))))  # noqa: E731
        t1 = t1q if t1q else _interp(1.0, table)                                 # L3: a fixed quantile per domain
        return q(sh), q(sh * _interp(a, lag)), max(q(t1), 1e-6)
    vb, vt = [], []
    for i, (T, d) in enumerate(estates):
        Mi = M_of[i] if M_of is not None else None
        dt = (top_domain(Mi) & d) if (Mi is not None and TOPFACE) else np.zeros_like(d)
        vb.append(T[d & ~dt & np.isfinite(T)])
        vt.append(T[dt & np.isfinite(T)])
    cb = cuts(np.concatenate(vb) if vb else np.zeros(0), EDGE_SHARE, EDGE_LAG, globals().get("EDGE_T1_Q"))
    ct = cuts(np.concatenate(vt) if vt else np.zeros(0), TOPF_SHARE, TOPF_LAG, globals().get("TOPF_T1_Q"))
    if cb is None and ct is None:
        return None
    return {"bars": cb, "top": ct}


def edge_maps(T, dom, cuts, M=None, laws=None):
    """Round L: per pixel of the uprights (and, L2, the top rail's top row): the share of the member's width with the
    coat gone (loss: the arrises first, widening with the time since the front passed), the share rusted (rs <= loss:
    rust builds on the exposed steel behind the rust front) and the edge rust's age (0-1). cuts: edge_cuts' dict."""
    H, W = T.shape
    z = np.zeros((H, W), F32)
    if cuts is None:
        return z, z.copy(), z.copy()
    if isinstance(cuts, dict):                           # L2: per domain
        dt = (top_domain(M) & dom) if (M is not None and TOPFACE) else np.zeros_like(dom)
        out = [z.copy(), z.copy(), z.copy()]
        tl = (globals().get("TOPF_LOSS", EDGE_LOSS), globals().get("TOPF_RS", EDGE_RS), globals().get("TOPF_LOSS_MAX", 1.0))
        bl = (EDGE_LOSS, EDGE_RS, globals().get("EDGE_LOSS_MAX", 1.0))                  # L3: each domain's own law
        for sub, c, lw in ((dom & ~dt, cuts.get("bars"), bl), (dt, cuts.get("top"), tl)):
            if c is None or not sub.any():
                continue
            parts = edge_maps(T, sub, c, laws=lw)
            for k in range(3):
                out[k] = np.where(sub, parts[k], out[k]).astype(F32)
        return tuple(out)
    T_pl, T_r, T_1 = cuts
    fin = dom & np.isfinite(T)
    fail = fin & (T <= T_pl)
    v = np.clip((T_pl - T) / T_1, 0, None)
    lo_, rs_, mx_ = laws if laws is not None else (EDGE_LOSS, EDGE_RS, globals().get("EDGE_LOSS_MAX", 1.0))
    loss = np.where(fail, np.clip(lo_[0] + lo_[1] * v ** lo_[2], 0, mx_), 0.0)
    rv = np.clip((T_r - T) / T_1, 0, None)
    rus = fin & (T <= T_r)
    rf = np.where(rus, np.clip(rs_[0] + rs_[1] * rv ** rs_[2], 0, 0.95), 0.0)
    ue = np.where(rus, np.clip(rv / max(T_r / T_1, 1e-6), 0, 1), 0.0)
    return loss.astype(F32), (loss * rf).astype(F32), ue.astype(F32)


def cut(states, share):
    """The building's rust time for a rusted share of its railing steel (rails, posts, balusters;
    panels rust by the same clock but are not part of the share). states: [(metal, (M, w, Tn))]."""
    vals = [Tn[metal & ~M["panel"] & np.isfinite(Tn)] for metal, (M, w, Tn) in states]
    vals = np.concatenate(vals) if vals else np.zeros(0)
    if vals.size == 0 or share <= 0:
        return 0.0
    return float(np.quantile(vals, min(0.95, share)))


def rust_state(plane, metal, share, key, pre=None, Ts=None):
    """Members, wetness, arrival time and the cut for a rusted share (this plane's railing steel, or
    the building's time Ts when given). Returns a dict."""
    M, w, Tn = pre if pre is not None else arrival_T(plane, metal, key)
    fin = metal & np.isfinite(Tn)
    if not fin.any() or share <= 0:
        return {"M": M, "w": w, "T": Tn, "Ts": 0.0, "rust": np.zeros_like(metal), "u": np.zeros(metal.shape, F32)}
    if Ts is None:
        Ts = cut([(metal, (M, w, Tn))], share)
    rust = fin & (Tn <= Ts)
    u = np.where(rust, np.clip((Ts - Tn) / max(Ts, 1e-6), 0, 1), 0).astype(F32)
    return {"M": M, "w": w, "T": Tn, "Ts": Ts, "rust": rust, "u": u}


def rust_colour(u, w):
    """Research rule 10: fresh orange at the front, mid, old dark brown; old and wet darker still."""
    u = u[..., None]
    c = C_FRESH + (C_MID - C_FRESH) * np.clip(u / 0.3, 0, 1)
    c = c + (C_OLD - c) * np.clip((u - 0.3) / 0.4, 0, 1)
    wet = (np.clip((w - 1.6) / 0.6, 0, 1)[..., None] * np.clip((u - 0.4) / 0.3, 0, 1))
    return (c + (C_WET - c) * wet).astype(F32)


def _over_col(acc, col, ya, yb, xa, xb, a, c):
    """'over' a layer of alpha a and colour c (h, w, 3) into acc and its colour."""
    a0 = acc[ya:yb, xa:xb]
    na = a0 + a * (1.0 - a0)
    keep = a0 * (1.0 - a)
    col[ya:yb, xa:xb] = ((col[ya:yb, xa:xb] * keep[..., None] + c * a[..., None]) / np.maximum(na, 1e-6)[..., None])
    acc[ya:yb, xa:xb] = na


def stain(acc, col, mask, ppm, x0, y0, length_m, head_m, tail_m, op, key, confine=True, age=0.0):
    """A rust stain hanging from (x0, y0): a dark red head over its top quarter narrowing to a
    yellower tail in fingers (research §3-4: runs narrow, they do not fan out). Clipped to the
    paint segment it starts on. age (round N, B5, V > 0 only): the head's age weight 0-1."""
    H, W = acc.shape
    L = max(2, int(length_m * ppm))
    half = 0.5 * max(head_m, tail_m) * ppm + 3
    xa, xb = int(max(0, x0 - half)), int(min(W, x0 + half + 1))
    ya, yb = int(max(0, y0)), int(min(H, y0 + L))
    if xb <= xa or yb <= ya:
        return None
    r = nz.rng(*key)
    yy = np.arange(ya, yb)[:, None]
    xx = np.arange(xa, xb)[None, :]
    t = np.clip((yy - y0) / L, 0, 1)
    hw = 0.5 * ppm * (head_m + (tail_m - head_m) * np.clip(t / 0.25, 0, 1) ** 0.8)   # the head fills the top quarter
    nw = max(4, (yb - ya) // max(1, int(0.1 * ppm)) + 3)
    wob = np.interp(np.arange(ya, yb), np.linspace(ya, yb, nw), r.normal(0, 0.3, nw))[:, None]
    fing = np.interp(np.arange(xa, xb), np.linspace(xa, xb, max(3, (xb - xa) // 2)), r.normal(0, 1, max(3, (xb - xa) // 2)))[None, :]
    dx = np.abs(xx - x0 - wob) / np.maximum(hw, 0.8)
    across = np.clip(1.0 - dx ** 2, 0, 1) ** 0.6
    along = np.clip(1.0 - t ** np.maximum(0.6 + 0.25 * fing, 0.25), 0, 1)        # fingers end at different heights
    a = op * across * along * (0.85 + 0.15 * nz.smoothstep(-1, 1, fing))
    if age > 0:                                                                     # round N (B5): the old head's mass
        a = a * (1.0 + HEAD_OP_OLD * age * (1.0 - np.clip(t / 0.25, 0, 1)))
    m = mask[ya:yb, xa:xb]
    if confine:                                                                     # never across a frame or a pipe
        brk = np.cumsum(~m, axis=1)
        c0 = int(np.clip(x0 - xa, 0, xb - xa - 1))
        a = a * (brk == brk[:, c0:c0 + 1])
    a = np.clip(a * m, 0, 0.92).astype(F32)
    if a.max() < 0.01:
        return None
    ch_ = C_HEAD if age <= 0 else C_HEAD + (C_HEAD_OLD - C_HEAD) * float(min(age, 1.0))   # round N (B5)
    c = (ch_[None, None, :] + (C_TAIL - ch_)[None, None, :] * np.clip(t / 0.6, 0, 1)[..., None]).astype(F32)
    c = np.broadcast_to(c, a.shape + (3,))
    _over_col(acc, col, ya, yb, xa, xb, a, c)
    return {"x": int(x0), "y": int(y0), "L_m": (yb - ya) / ppm, "w_m": head_m, "peak": float(a.max()), "kind": "rust_foot"}


def face_below(plane, M, gap_m=0.12):
    """(rows, cols) of the first paint pixel below the lowest rail pixel of each column with a rail,
    looking down at most gap_m through non-paint pixels (the gap under a bottom rail). Sorted by x."""
    mask, ppm = plane["mask"], plane["ppm"]
    rail = M["rail"]
    H, W = rail.shape
    g = max(1, int(gap_m * ppm))
    low = np.zeros((H, W), bool)                    # a rail pixel with no rail pixel below it
    low[:-1] = rail[:-1] & ~rail[1:]
    ys, xs = np.nonzero(low)
    oy, ox = [], []
    for y, x in zip(ys, xs):
        for d in range(1, g + 1):
            yy = y + d
            if yy >= H:
                break
            if mask[yy, x]:
                oy.append(yy)
                ox.append(x)
                break
            if rail[yy, x]:
                break
    oy, ox = np.array(oy, int), np.array(ox, int)
    o = np.argsort(ox, kind="stable")
    return oy[o], ox[o]


def coping_below(cls, row, col, ppm, max_px, skip=2):
    """Rows from row down to the first coping row (class 2 within 0.1 m sideways), skipping the first
    `skip` rows: a stain stops there (the coping separates the wall behind a rail from the parapet face)."""
    if cls is None:
        return max_px
    H = cls.shape[0]
    cx = max(1, int(0.10 * ppm))
    ya, yb = row + skip, min(H, row + max_px)
    if ya >= yb:
        return max_px
    k = np.flatnonzero((cls[ya:yb, max(0, col - cx):col + cx + 1] == 2).any(axis=1))
    return int(k[0] + skip) if k.size else max_px


def region_below(mask, row, col, max_px):
    H = mask.shape[0]
    n = 0
    while row + n < H and n < max_px and mask[row + n, col]:
        n += 1
    return n


SHEEN_ACC = (0.97, 0.99)       # K11: only on opaque scale (the rust's alpha), so it reads dark over any paint


def _sheen(M, rust, uv, dark, bright, a, acc=None):
    """K7: where dense dark scale carries the sky-reflecting sheen: the darkest old scale (dark weight over 0.5, rust age
    over 0.55), at the wet parts (feet, joints, the bottom rail, rail tops) most, the top rail's upper row (the hand
    zone) a little more, elsewhere less, never on bright fresh rust; the most likely pixels up to SHEEN_SHARE of the
    rust (0 below rust 0.5). 0-1, the engine's F0/roughness mask."""
    share = float(np.interp(a, [p_[0] for p_ in SHEEN_SHARE], [p_[1] for p_ in SHEEN_SHARE])) if a > SHEEN_SHARE[0][0] else 0.0
    H, W = rust.shape
    if share <= 0 or not rust.any():
        return np.zeros((H, W), F32)
    wet = M["foot"] | M["joint"] | M["bottom"] | (M["rail"] & M["upper"])
    hand = M["top"] & M["upper"]
    place = np.where(hand, SHEEN_PLACE[1], np.where(wet, SHEEN_PLACE[0], SHEEN_PLACE[2]))
    cand = (nz.smoothstep(SHEEN_DARK[0], SHEEN_DARK[1], dark) * nz.smoothstep(0.55, 0.8, uv) * place
            * (1.0 - np.clip(bright, 0, 1)) * rust).astype(F32)
    if acc is not None:
        cand = (cand * nz.smoothstep(SHEEN_ACC[0], SHEEN_ACC[1], acc)).astype(F32)
    ppm_ = float(M.get("_ppm", 50.0))
    cand = (cand * (1.0 + 0.25 * nz.gfield((H, W), 0.03 * ppm_ + 0.5, ("sheen", H, W)))).astype(F32)   # ties: patches
    base_ = rust & ~M["panel"] if "panel" in M else rust      # K11: the share of the railing's rust, as R11 counts it
    if acc is not None:
        base_ = base_ & (acc >= 0.25)                          # (R1's rusted: dE 8 or more)
    v = cand[base_] if base_.any() else cand[rust]
    if not (v > 0).any():
        return np.zeros((H, W), F32)
    thr = float(np.quantile(v, 1.0 - share))
    thr = max(thr, 1e-4)
    return np.where(rust, np.clip((cand - thr) / max(0.15 * thr, 1e-4) + 0.5, 0, 1), 0.0).astype(F32)


def run_frac(a):
    """K3: a run's length as a share of the bar below its source, at rust amount a (before the per-bar spread
    and the source's age)."""
    return float(np.interp(a, [p_[0] for p_ in RUN_FRAC], [p_[1] for p_ in RUN_FRAC]))


def _runs_k(S, M, rust, u, a, ppm, key):
    """Round K: rust runs down the bars (the user, rounds I and J). From the lowest rusted pixel of a bar's
    source (its joint, the rail above it, rust on its face) a run reaches run_frac(a) x (RUN_AGEK by the
    source's rust age) x a per-bar spread of the bar's length below; the whole bar at Derelict for most bars.
    Written as two maps so the fine stage can draw it as a stripe on the bar: run_a = opacity x width
    (the bar's coverage at 50 px/m) and run_pk = opacity; run_t the distance along the run as a share of its
    length (colour from the head to the tail), run_len the run's length (m) on its pixels."""
    H, W = rust.shape
    updn = M["upright"] | M["joint"]
    rail = M["rail"]
    from weather_measure import label
    lab, n = label(updn)
    rv = nz.rng(*key, "runk")
    var = np.exp(RUN_VAR_K * rv.normal(size=n + 1)).astype(F32)
    vpx = var[lab]
    rem = np.zeros((H, W), np.int32)                     # bar pixels from here down (this one included)
    rem[H - 1] = updn[H - 1].astype(np.int32)
    for y in range(H - 2, -1, -1):
        rem[y] = np.where(updn[y], rem[y + 1] + 1, 0)
    frac = run_frac(a)
    y0 = np.full(W, -1, np.int32)
    L = np.zeros(W, F32)
    oph = np.zeros(W, F32)
    run_a = np.zeros((H, W), F32)
    run_pk = np.zeros((H, W), F32)
    run_t = np.zeros((H, W), F32)
    run_len = np.zeros((H, W), F32)
    for y in range(H):
        on = updn[y]
        src = on & (rust[y] | ((rail[y - 1] & rust[y - 1]) if y > 0 else False))
        if src.any():
            us = np.where(rust[y], u[y], u[y - 1] if y > 0 else 0.0)
            Ln = (rem[y] - 1) * frac * (RUN_AGEK[0] + RUN_AGEK[1] * us) * vpx[y]
            Ln = np.minimum(Ln, rem[y] - 1).astype(F32)
            end_new = y + Ln
            end_old = np.where(y0 >= 0, y0 + L, -1.0)
            take = src & (end_new >= end_old)
            y0 = np.where(take, y, y0)
            L = np.where(take, Ln, L)
            oph = np.where(take, RUN_OPH[0] + RUN_OPH[1] * us, oph).astype(F32)
        y0 = np.where(on, y0, -1)
        act = on & (y0 >= 0) & (L >= 1.0)
        if not act.any():
            continue
        s = (y - y0).astype(F32)
        t = np.where(act, s / np.maximum(L, 1.0), 2.0)
        ok = act & (t <= 1.0)
        op = oph * (1.0 - (1.0 - RUN_OPT) * t)
        sm = s / ppm                                  # m below the source
        w0_, wm_ = (RUN_W0_L, RUN_WMIN_L) if TOPBAND else (RUN_W0, RUN_WMIN)
        wd = np.where(sm <= RUN_HEAD_M, 1.0, w0_ - (w0_ - wm_) * np.clip(t, 0, 1) ** 0.8)
        fade = np.clip((1.0 - t) / RUN_FADE, 0, 1)
        run_pk[y] = np.where(ok, op, 0.0)
        run_a[y] = np.where(ok, op * wd * fade, 0.0)
        run_t[y] = np.where(ok, t, 0.0)
        run_len[y] = np.where(ok, L / ppm, 0.0)
    if RUNUP_COLLAR and M.get("bottom") is not None:     # the film pools on the bottom rail (J9)
        bot = M["bottom"]
        k_c = max(1, int(round(RUNUP_COLLAR[0] * ppm)))
        near_bot = np.zeros((H, W), bool)
        for s_ in range(1, k_c + 1):
            near_bot[:-s_] |= bot[s_:]
        rr_ = run_a > 0.05                                # K: only where a run comes down to it (within 0.12 m
        reach_run = np.zeros((H, W), bool)               # above); round J tested the whole plane column, so every
        for s_ in range(1, max(1, int(round(0.12 * ppm))) + 1):   # bar under a rusted bar on another storey had one
            reach_run[s_:] |= rr_[:-s_]
        reach = near_bot & updn & reach_run
        cv = RUNUP_COLLAR[1] * (RUNUP_OP[0] + RUNUP_OP[1] * 0.5)
        run_pk = np.where(reach, np.maximum(run_pk, cv), run_pk).astype(F32)
        run_a = np.where(reach, np.maximum(run_a, cv), run_a).astype(F32)
    S["run_a"], S["run_pk"], S["run_len"] = np.clip(run_a, 0, 0.92).astype(F32), np.clip(run_pk, 0, 0.92).astype(F32), run_len
    tt = np.clip(run_t / 0.8, 0, 1)[..., None]
    S["run_c"] = (C_RUN_HEAD + (C_RUN_TAIL - C_RUN_HEAD) * tt).astype(F32)


def layer(plane, metal, a, share, key, pre=None, Ts=None, edge=None):
    """The rust layer on the steel and the stains it drops on the paint below. pre: arrival_T's result;
    Ts: the building's rust time (cut); edge (round L): (T, domain, cuts) of the coat's failure along the
    uprights. Returns alpha (H, W), colour (H, W, 3), marks, state."""
    mask, ppm = plane["mask"], plane["ppm"]
    H, W = mask.shape
    acc = np.zeros((H, W), F32)
    col = np.zeros((H, W, 3), F32)
    marks = []
    S = rust_state(plane, metal, share, key, pre=pre, Ts=Ts)
    rust, u, w = S["rust"], S["u"], S["w"]
    eT = None
    if EDGE_ON and edge is not None and a > 0:            # round L: the coat's failure along the arrises
        eT, edom, ecuts = edge
        el, er, eu = edge_maps(eT, edom, ecuts, S["M"])
        el, er, eu = el * metal, er * metal, eu * metal
        S["edge_l"], S["edge_r"], S["edge_u"] = el.astype(F32), er.astype(F32), eu.astype(F32)
        S["edge_top"] = ((top_domain(S["M"]) & edom) * metal).astype(F32) if TOPFACE else np.zeros((H, W), F32)   # L3
    if not rust.any() and (eT is None or not (S["edge_l"] > 0).any()):
        return acc, col, marks, S
    sp = nz.gfield((H, W), 0.012 * ppm + 0.5, key + ("rspk",))
    front = nz.smoothstep(0.0, 0.12, u)                                 # speckled at the front, dense behind it
    ra = 0.30 + 0.62 * nz.smoothstep(0.0, 0.5, u)                       # opacity 0.3 at the front to 0.9 (rule 8)
    ra = ra * np.where(front < 1, np.clip(0.55 + 0.45 * front + 0.35 * sp, 0.2, 1.0), 1.0)
    acc = np.where(rust, np.clip(ra, 0, 0.92), 0).astype(F32)
    col = np.where(rust[..., None], rust_colour(u, w), 0).astype(F32)
    M = S["M"]
    if COLOUR_VAR:                                      # round J: dark intense patches, bright fresh wet rust
        nv = nz.gfield((H, W), VAR_SCALE_M * ppm + 0.5, key + ("rvar",))
        nb = nz.gfield((H, W), BRIGHT_SCALE_M * ppm + 0.5, key + ("rbri",))
        uv = np.clip(u + VAR_AGE * nv, 0, 1).astype(F32)
        cv = rust_colour(uv, w)
        wet_ = 0.5 + 0.5 * nz.smoothstep(0.8, 2.0, w)
        bu_ = BRIGHT_UV if TJOINT else (0.25, 0.75)
        bright = (BRIGHT_K * nz.smoothstep(0.0, 1.0, nb) * (1.0 - nz.smoothstep(bu_[0], bu_[1], uv)) * wet_)[..., None]
        cv = cv + (C_BRIGHT - cv) * bright
        dark = (DARK_K * nz.smoothstep(DARK_NV[0], DARK_NV[1], nv) * nz.smoothstep(0.25, 0.55, uv))[..., None]   # J2, J3, J12, J20, J22
        if DARK_WET > 0:                                # J13: water stays at feet, joints, bottom rail, rail tops
            wetp = (M["foot"] | M["joint"] | M["bottom"] | (M["rail"] & M["upper"])).astype(F32)
            nd = nz.gfield((H, W), DARK_WET_SCALE_M * ppm + 0.5, key + ("rdkw",))
            dw = DARK_WET * wetp * nz.smoothstep(DARK_WET_NV[0], DARK_WET_NV[1], nd) * nz.smoothstep(0.05, 0.25, uv)
            dark = np.maximum(dark, dw[..., None])
        dark = dark * (1.0 - bright / max(BRIGHT_K, 1e-6))        # J18: dark old scale does not cover fresh fronts
        if DARK_SHARE is not None:                      # K11: opaque scale's coverage held to a share of the railing's
            dw_ = dark[..., 0]                          # rust (R9: 15-40 %); weaker weights stay colour, not scale
            sc_ = dw_ * (1.0 + 0.25 * nz.gfield((H, W), 0.03 * ppm + 0.5, key + ("dkq",)))
            share_d = float(np.interp(a, [p_[0] for p_ in DARK_SHARE], [p_[1] for p_ in DARK_SHARE]))
            base_d = rust & (acc >= 0.25)                # R9's rusted steel (dE 8 or more), panels too
            thr_d = np.inf
            if share_d > 0 and base_d.any():
                thr_d = max(float(np.quantile(sc_[base_d], 1.0 - share_d)), DARK_SHARE[0][2])
            keep_ = nz.smoothstep(0.92 * thr_d, 1.08 * thr_d, sc_) if np.isfinite(thr_d) else np.zeros((H, W), F32)
            dark = np.where(keep_[..., None] > 0, dark * np.maximum(keep_, np.minimum(1.0, DARK_SUB_MAX / np.maximum(dw_, 1e-6)))[..., None],
                            np.minimum(dark, DARK_SUB_MAX)).astype(F32)
        cv = cv + (C_DARK - cv) * dark
        if DARK_OPAQUE:
            acc = np.where(rust, acc + (1.0 - acc) * dark[..., 0], acc).astype(F32)
        S["sheen"] = _sheen(M, rust, uv, dark[..., 0], bright[..., 0], a, acc) if SHEEN_ON else np.zeros((H, W), F32)
        col = np.where(rust[..., None], cv, 0).astype(F32)
    acc_steel = acc.copy()                              # K11: the steel's own rust alpha (opaque where dark scale is)
    S["run_a"], S["run_c"] = np.zeros((H, W), F32), np.zeros((H, W, 3), F32)
    if RUN_K and a > 0:                                 # round K: runs by length, as a stripe on each bar
        _runs_k(S, M, rust, u, a, ppm, key)
    elif RUNUP and a > 0:                               # round J: rust carried down the bars by the water
        updn = M["upright"] | M["joint"]
        path = updn | M["rail"]                         # through rail crossings
        src = np.where(rust & updn, RUNUP_OP[0] + RUNUP_OP[1] * u, 0.0).astype(F32)
        s_r = np.where(rust & M["rail"], RUNUP_OP[0] + RUNUP_OP[1] * u, 0.0).astype(F32)
        src[1:] = np.maximum(src[1:], s_r[:-1] * updn[1:])          # from the rail into the bar below it
        colf = np.exp(RUNUP_VAR * nz.gfield((8, W), 0.8, key + ("rufac",))[4]).astype(F32)
        Lrun = RUNUP_LEXP[0] * RUNUP_LEXP[1] ** ((a - 0.5) / 0.5) if RUNUP_LEXP else RUNUP_L[0] + RUNUP_L[1] * a
        dec = np.exp(-1.0 / np.maximum(Lrun * ppm * colf, 1.0)).astype(F32)
        carry = np.zeros(W, F32)
        dist = np.zeros(W, F32)
        run_a = np.zeros((H, W), F32)
        run_t = np.zeros((H, W), F32)
        for y in range(H):
            on = path[y]
            cp = np.where(on, carry * dec, 0.0)
            sy = src[y]
            take = sy >= cp
            carry = np.where(on, np.maximum(sy, cp), 0.0).astype(F32)
            dist = np.where(take, 0.0, dist + 1.0 / ppm).astype(F32)
            run_a[y] = np.where(updn[y], carry, 0.0)
            run_t[y] = dist
        streak = np.clip(1.0 + RUNUP_STREAK * nz.gfield((H, W), 0.08 * ppm + 0.5, key + ("rustr",)), 0.3, 1.6)
        run_a = np.clip(run_a * streak, 0, 0.85).astype(F32)
        if RUNUP_COLLAR and M.get("bottom") is not None:   # J9: a collar where the film pools on the bottom rail
            bot = M["bottom"]
            k_c = max(1, int(round(RUNUP_COLLAR[0] * ppm)))
            near_bot = np.zeros((H, W), bool)
            for s_ in range(1, k_c + 1):
                near_bot[:-s_] |= bot[s_:]
            has_run = (np.where(updn, run_a, 0.0) > 0.05).any(axis=0)       # a bar that carries a run
            reach = near_bot & updn & has_run[None, :]
            run_a = np.where(reach, np.maximum(run_a, RUNUP_COLLAR[1] * (RUNUP_OP[0] + RUNUP_OP[1] * 0.5)), run_a).astype(F32)
        Lm_ = Lrun * colf[None, :]
        tt = np.clip(run_t / np.maximum(0.6 * Lm_, 1e-3), 0, 1)[..., None]
        S["run_a"] = run_a
        S["run_c"] = (C_RUN_HEAD + (C_RUN_TAIL - C_RUN_HEAD) * tt).astype(F32)
    S["bare_a"], S["bare_c"] = np.zeros((H, W), F32), np.broadcast_to(C_BARE.astype(F32), (H, W, 3))
    if BARE and a > 0:                                  # round J: the paint flakes around the rust; chips
        ring = np.zeros((H, W), bool)
        ring[1:] |= rust[:-1]
        ring[:-1] |= rust[1:]
        ring[:, 1:] |= rust[:, :-1]
        ring[:, :-1] |= rust[:, 1:]
        ring &= metal & ~rust
        rb = nz.rng(*key, "rbare")
        expo = 1.0 + 2.0 * ((M["top"] & M["upper"]) | M["joint"])
        chip = metal & ~rust & (rb.random((H, W)) < (CHIP_P[0] + CHIP_P[1] * a) * expo)
        ba = np.where(ring, BARE_HALO[0] + BARE_HALO[1] * a, 0.0)
        ba = np.maximum(ba, np.where(chip, rb.uniform(0.3, 0.7, (H, W)), 0.0))
        S["bare_a"] = ba.astype(F32)
    # stains below the rusted feet (rule 9)
    M = S["M"]
    V_ = float(plane.get("_V", 0.0) or 0.0)             # round N (B5): years vacant (unset at V = 0)
    fV = float(1.0 - np.exp(-V_ / HEAD_TAU)) if V_ > 0 else 0.0
    from weather_measure import label
    lab, n = label(M["foot"] & rust)
    if n:
        ys, xs = np.nonzero(lab)
        ll = lab[ys, xs]
        yb = np.full(n + 1, -1)
        np.maximum.at(yb, ll, ys)
        x0 = np.full(n + 1, W)
        x1 = np.full(n + 1, -1)
        np.minimum.at(x0, ll, xs)
        np.maximum.at(x1, ll, xs)
        uf = np.zeros(n + 1)
        np.maximum.at(uf, ll, u[ys, xs])
        par = np.zeros(n + 1, bool)
        np.logical_or.at(par, ll, M["parapet"][ys, xs])
        r = nz.rng(*key, "rfeet")
        pids = [i for i in range(1, n + 1) if par[i]]
        pids.sort(key=lambda i: -float(uf[i]))
        par_ok = set(pids[:int(PARAPET_Q * len(pids))])          # parapet plates: a quota, the most rusted first
        for i in range(1, n + 1):
            xc, y0 = int((x0[i] + x1[i]) // 2), int(yb[i]) + 1
            if y0 >= H or not mask[y0, xc]:
                continue
            ui = float(uf[i])
            room = region_below(mask, y0, xc, int(1.5 * ppm))
            room = min(room, coping_below(plane.get("cls"), y0, xc, ppm, int(1.5 * ppm)))   # not over a coping
            ln = FOOT_LEN[0] + FOOT_LEN[1] * ui
            if par[i]:
                if i not in par_ok:
                    continue
                ln = min(ln, PARAPET_LEN)
            ln = min(ln, max(0.0, room / ppm - 0.03 * (room < 1.5 * ppm)))
            if ln < 0.04:
                continue
            post_w = (x1[i] - x0[i] + 1) / ppm
            head = min(FOOT_HEAD[2], 2.0 * (FOOT_HEAD[0] + FOOT_HEAD[1] * ui), max(1.5 * post_w, 0.0) + 0.1)
            head = max(head, 1.6 * post_w)
            tail = head * r.uniform(*FOOT_TAIL)
            info = stain(acc, col, mask, ppm, xc, y0, ln, head, tail, FOOT_OP[0] + FOOT_OP[1] * ui,
                         key + ("rf", i), age=fV * ui)
            if info:
                info["u"] = round(ui, 3)
                marks.append(info)
    # drip curtain under rusted rails over paint (rule 9): the slab-edge face below each rail, found
    # through the gap under the bottom rail (0.12 m at most)
    rail_r = M["rail"] & rust
    fy, fx = face_below(plane, M)
    if fy.size:
        r = nz.rng(*key, "rcurtain")
        up = int(1.3 * ppm)
        rows_ = []                       # [row, last x] per slab-edge row: each storey keeps its own spacing
        tol = max(2, int(0.3 * ppm))     # (faces come sorted by x; one shared last x let only the top storey drip)
        cls_c = plane.get("cls")
        fw_c = max(1, int(CURTAIN_POST_M * ppm))
        cop_x, cop_y = max(1, int(0.10 * ppm)), max(1, int(0.06 * ppm))   # the coping line is drawn as sparse pixels
        for y0, x in zip(fy, fx):
            ri = next((i_ for i_, rw in enumerate(rows_) if abs(rw[0] - int(y0)) <= tol), None)
            if ri is None:
                rows_.append([int(y0), -10 ** 6])
                ri = len(rows_) - 1
            if x - rows_[ri][1] < r.uniform(*CURTAIN_DX) * ppm:
                continue
            if cls_c is not None and (cls_c[max(0, int(y0) - cop_y):int(y0) + cop_y + 1,
                                            max(0, int(x) - cop_x):int(x) + cop_x + 1] == 2).any():
                continue                                                # a parapet top: slopes inward (research section 4)
            if M["foot"][max(0, int(y0) - int(0.3 * ppm)):int(y0) + 1, max(0, int(x) - fw_c):int(x) + fw_c + 1].any():
                continue                                                # at a post: its own foot stain
            ya = max(0, y0 - up)
            xa_, xb_ = max(0, x - int(0.1 * ppm)), min(W, x + int(0.1 * ppm) + 1)
            rr = M["rail"][ya:y0, xa_:xb_]
            if rr.sum() < 3:
                continue
            rows_[ri][1] = x
            sh = float(rail_r[ya:y0, xa_:xb_].sum()) / float(rr.sum())
            if sh <= 0 or r.random() > min(1.0, CURTAIN_K * sh * (sum(CURTAIN_DX) / sum(CURTAIN_W))):
                continue
            room = region_below(mask, int(y0), int(x), int(1.5 * ppm))
            room = min(room, coping_below(cls_c, int(y0), int(x), ppm, int(1.5 * ppm)))      # not over a coping
            half_m = r.uniform(*CURTAIN_HALF)
            ln = min(room / ppm, half_m * 2.0)
            if ln < 0.04:
                continue
            wd = r.uniform(*CURTAIN_W)
            ur_ = 0.0
            if fV > 0:                                                  # round N (B5): the rails' rust age above
                rr_u = rail_r[ya:y0, xa_:xb_]
                ur_ = float(u[ya:y0, xa_:xb_][rr_u].mean()) if rr_u.any() else 0.0
            info = stain(acc, col, mask, ppm, int(x), int(y0), ln, wd, wd * r.uniform(0.5, 0.9),
                         min(0.85, 0.35 + 0.6 * sh), key + ("rc", int(y0), int(x)), age=fV * ur_)
            if info:
                info["kind"] = "rust_curtain"
                marks.append(info)
    cap = np.where(rust, np.maximum(acc_steel, 0.92), 0.92) if DARK_OPAQUE else 0.92   # K11: dark scale stays opaque
    acc = np.clip(acc, 0, cap).astype(F32)
    S["rwat"] = rust.copy()                             # L: the water rust (R3 reads it), before the edges join
    S["alpha_w"] = acc.copy()                           # the fine stage refines these; it places the edges itself
    S["bare_w"] = S["bare_a"].copy()
    if eT is not None and (S["edge_l"] > 0).any():      # round L: the edges' rust over the rust layer's alpha and colour,
        el, er, eu = S["edge_l"], S["edge_r"], S["edge_u"]   # the exposed steel over the bare layer's (coverages)
        ce = rust_colour(np.clip(eu, 0, 1), np.maximum(w, 1.0))
        fr_ = (EDGE_FRESH[2] * (1.0 - nz.smoothstep(EDGE_FRESH[0], EDGE_FRESH[1], eu))
               * nz.smoothstep(-0.6, 0.8, nz.gfield((H, W), 0.03 * ppm + 0.5, key + ("efr",))))[..., None]
        ce = ce + (C_BRIGHT - ce) * fr_                   # L2: fresh at the front (lepidocrocite), dark behind
        dk = (EDGE_DARK[2] * nz.smoothstep(EDGE_DARK[0], EDGE_DARK[1], eu)
              * nz.smoothstep(-0.8, 0.6, nz.gfield((H, W), 0.03 * ppm + 0.5, key + ("edk",))))[..., None]
        ce = ce + (C_DARK - ce) * dk
        take = er > acc
        col = np.where(take[..., None], ce, col).astype(F32)
        acc = np.where(take, er, acc).astype(F32)
        eb = np.clip((el - er) / np.maximum(1.0 - er, 1e-3), 0, 1)
        S["bare_a"] = np.maximum(S["bare_a"], eb).astype(F32)
        S["bcov"] = np.maximum(S["bare_a"] * (1.0 - acc), np.maximum(el - er, 0.0)).astype(F32)
    else:
        S["bcov"] = (S["bare_a"] * (1.0 - acc)).astype(F32)
    S["rcov"] = np.maximum(rust.astype(F32), S.get("edge_r", np.zeros((H, W), F32))).astype(F32)
    return acc, col, marks, S
