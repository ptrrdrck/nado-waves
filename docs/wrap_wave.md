# The wrap round Point Loma: the ray method against a wave-resolving model

Written by `python -m forecast.wrapwave --write` (handoff item 27f). **Report only: nothing here is fitted or shipped, and it is model against model.** It can clear or name the ray method as the stage of the wrap's size; only the beach log can say whether the headline is right.

The model: `forecast.parabolic`, Berkhoff's mild-slope equation one way along a march axis, the square root by a 16-term rotated Padé approximant exact in the local depth, energy-flux variable, run backward from each start point by its exact adjoint; on the chain's own seabed and islands, read at the chain's own start points (module docstrings for the full design).

**Result.** At Imperial Beach, against CDIP 155, the model-fed chain is 1.018 of observed on big W-WNW hours (shipped 1.03) and 1.040 on all (1.06): the gate passed, and model over shipped there is 0.996. At Center and South the median headline, model over rays, is 0.955 and 0.943 (0.951 and 0.918 with the flagged frames on the rays); wrap energy 0.81 / 0.83, direct window 1.17 / 1.06. **The falsifier: not decided.** A noise found in the model's readings afterwards is worth 0.1-0.2% of that headline (step 1's last section).

## Step 1: the model's own controls

### Known answers

- **Exactness.** The adjoint against the forward march, worst relative difference over three headings and three readouts behind a headland: 7.0e-12. Energy flux kept over 2,000 steps at 45° to the axis: 9.5e-13 unrotated, 5.0e-05 with the 1° rotation that damps evanescent waves.

**Sommerfeld's semi-infinite breakwater**, flat deep bottom, 10 s, points 5-16 wavelengths behind the tip from 30° into the lit side to 60° into the shadow. The pass line stated before running: median |ΔKd²| <= 0.01, and <= 3% wherever Kd² > 0.1, against Sommerfeld's black edge (the absorbing headland the model and the rays both assume). Beside it, the exact one-way field of an absorbing aperture (Rayleigh-Sommerfeld), which is what a one-way model with a cut screen solves exactly: the model against it is the solver's own error, it against Sommerfeld the absorbing screen's physics.

| incidence to the axis | screen | model vs Sommerfeld: median, worst, worst relative (Kd² > 0.1) | worst relative at 5 / 8 / 12 / 16 λ | model vs one-way exact: median, worst | one-way vs Sommerfeld: median, worst | chain's edge factor vs Sommerfeld: median, worst | line met? |
|---|---|---|---|---|---|---|---|
| 0° | cut | 0.0034, 0.030, 0.045 | 0.045 / 0.036 / 0.030 / 0.021 | 0.0006, 0.022 | 0.0020, 0.023 | 0.0007, 0.128 | no |
| 0° | damped | 0.0078, 0.104, 0.188 | 0.188 / 0.157 / 0.136 / 0.095 | 0.0052, 0.107 | 0.0020, 0.023 | 0.0007, 0.128 | no |
| 30° | cut | 0.0030, 0.081, 0.078 | 0.078 / 0.074 / 0.072 / 0.058 | 0.0002, 0.033 | 0.0030, 0.071 | 0.0027, 0.345 | no |
| 30° | damped | 0.0084, 0.101, 0.210 | 0.210 / 0.169 / 0.139 / 0.088 | 0.0114, 0.134 | 0.0030, 0.071 | 0.0027, 0.345 | no |
| 45° | cut | 0.0065, 0.134, 0.186 | 0.186 / 0.174 / 0.167 / 0.128 | 0.0007, 0.047 | 0.0059, 0.119 | 0.0052, 0.538 | no |
| 45° | damped | 0.0063, 0.097, 0.193 | 0.193 / 0.147 / 0.111 / 0.055 | 0.0108, 0.153 | 0.0059, 0.119 | 0.0052, 0.538 | no |

**Planar beach** (the chain's own test seabed, slope 0.03): 102 cases, 8 / 12 / 16 s, offshore headings to ±60° of the normal, read at 10 m and 5 m, the march axis along the normal and turned ±30°. Pass line stated before running: within 1.5% of Ks²·Kr² and 1° of Snell. Worst energy 1.0044 (16 s, axis -30°, 10 m, +25°); worst direction +0.26° (16 s, axis -30°, 10 m, -45°): met. The chain's own rays on the same beach (`raytrace.trace`, a 2° beam per heading): worst 0.9986 of Ks²·Kr² over 42 cases.

### What step 1 says

- **The planar beach meets its line** (worst 0.44% and 0.26°), as the chain's own rays do on it.
- **Sommerfeld meets the median line and not the strict one**: median |ΔKd²| 0.0030-0.0065 (line 0.01), worst relative 4.5-18.6% (line 3%), the worst points within 5-12 wavelengths of the tip and in the lit-side ripple 45-75° off the axis. Against the exact one-way answer for an absorbing screen the model's median error is 0.0002-0.0007; that answer differs from Sommerfeld's black edge by up to 0.12 in Kd². Most of the miss is the absorbing screen, which the rays assume too, not the solver. A damped knife edge (three cells of land) sits one or two cells into the water (median 0.0063-0.0084); the real headland is km wide and the absorber control moves it below.
- **On the real seabed every control moves Center's and South's 255-290° transfer by at most 2.2%** at both periods (sub-sectors up to 4.2%): grid, absorber depth, sub-frequencies, the λ/2 disc, the curvature term, the march axis ±20° and wider margins.
- **The stated check that under 0.1% of the receivers' sensitivity sits in the start line's taper and sides failed**: 1.2% at 14.3 s, 26.5% at 11.1 s. Margins half as wide again cut it and moved the readouts by 0.08%, 0.15%: the share belongs to headings outside the sector read, not to the readouts.
- **For scale only, not a verdict** (two bins, one sector, before friction, no carry, no Imperial Beach): the base runs against the chain's rays are in the first rows below.

### On the real seabed

Center and South, offshore headings 255-290° (the core of the big-westerly wrap), the middle axis (65°). Each control's sector transfer (∫K²dθ0) over the base run's; the base run against the chain's own rays for scale.

**0.07 Hz (14.3 s)**: grid 6 m, start line 27 km upwave in water >= 555 m (needed 191), 4571 × 16677 cells; share of the receivers' sensitivity in the taper and sides 1.2e-02, over a start line shallower than needed 0.0e+00.

| control | Center 255-270 / 270-290 / 255-290 | South 255-270 / 270-290 / 255-290 |
|---|---|---|
| base, model over rays (the table, bin centre) | 0.473 / 0.849 / 0.654 | 0.728 / 0.646 / 0.690 |
| rays at the model's sub-frequencies over the table | 1.176 / 1.016 / 1.099 | 0.938 / 0.909 / 0.924 |
| grid Δ/√2 | 1.004 / 1.004 / 1.004 | 0.995 / 1.009 / 1.001 |
| absorber 1 m | 0.981 / 0.997 / 0.991 | 1.000 / 0.977 / 0.989 |
| absorber 3 m | 0.971 / 0.991 / 0.983 | 0.996 / 0.988 / 0.993 |
| 3 sub-frequencies | 0.988 / 1.001 / 0.996 | 1.003 / 1.003 / 1.003 |
| 9 sub-frequencies | 0.998 / 0.999 / 0.998 | 1.001 / 1.003 / 1.002 |
| λ/2 disc | 1.016 / 0.989 / 0.999 | 1.009 / 1.009 / 1.009 |
| curvature term on | 1.025 / 1.012 / 1.017 | 1.003 / 1.003 / 1.003 |
| axis 45° (−20°) | 1.000 / 0.998 / 0.998 | 0.986 / 0.967 / 0.978 |
| axis 85° (+20°) | 1.037 / 0.979 / 1.001 | 0.989 / 0.990 / 0.990 |
| margins 6 Fresnel widths | 0.999 / 1.000 / 1.000 | 1.001 / 1.000 / 1.001 |

**0.09 Hz (11.1 s)**: grid 5 m, start line 23 km upwave in water >= 151 m (needed 116), 4859 × 14133 cells; share of the receivers' sensitivity in the taper and sides 2.7e-01, over a start line shallower than needed 2.0e-03.

| control | Center 255-270 / 270-290 / 255-290 | South 255-270 / 270-290 / 255-290 |
|---|---|---|
| base, model over rays (the table, bin centre) | 0.662 / 1.079 / 0.821 | 0.733 / 1.199 / 0.942 |
| rays at the model's sub-frequencies over the table | 0.974 / 0.900 / 0.946 | 0.881 / 0.944 / 0.909 |
| grid Δ/√2 | 0.990 / 1.011 / 1.000 | 0.996 / 0.994 / 0.995 |
| absorber 1 m | 1.002 / 0.958 / 0.980 | 0.993 / 0.989 / 0.991 |
| absorber 3 m | 0.971 / 1.035 / 1.003 | 1.004 / 0.996 / 1.000 |
| 3 sub-frequencies | 0.997 / 1.001 / 0.999 | 0.999 / 1.000 / 1.000 |
| 9 sub-frequencies | 0.999 / 0.999 / 0.999 | 1.000 / 0.999 / 0.999 |
| λ/2 disc | 0.986 / 0.997 / 0.992 | 0.997 / 1.015 / 1.008 |
| curvature term on | 0.997 / 1.019 / 1.008 | 0.998 / 1.011 / 1.006 |
| axis 45° (−20°) | 0.977 / 0.995 / 0.986 | 0.981 / 0.992 / 0.987 |
| axis 85° (+20°) | 1.000 / 0.977 / 0.988 | 1.017 / 0.989 / 1.001 |
| margins 6 Fresnel widths | 1.000 / 1.000 / 1.000 | 1.001 / 1.002 / 1.002 |

### The noise in one reading

Found on 2026-12-26, after the runs in this report. The quarter powers that read a start point were solved from their series, too ill-conditioned at 16 terms for double precision, so they, and with them a frame's energy, depended on the processor. They are now the exact Gauss-Jacobi form, the same on all six processor types tried (OpenBLAS's kernels, forced on one machine). Waves that travel were not affected (to about 1e-3); only components too short to travel, which the model should lose at once and does not quite. **Every number in this report was computed with the earlier coefficients.**

What that is worth: four frames (the 45° and 65° axes at 0.06 Hz, the 65° and 85° at 0.05 Hz, the middle sub-frequency) read several ways in one march, against a reading that keeps only the travelling waves (by eigen-decomposition). Center's and South's energy over the headings each frame carries, with the earlier coefficients of two processors, off that reading by:

| axis | one frame at one sub-frequency, rms |
|---|---|
| 45° | 0.2% |
| 65° | 2.1% |
| 85° | 3.5% |

- **No bias is seen**: 0.997 and 1.002 of that reading (the two processors) and 0.993 (the exact form), each with a standard error of about 1% in energy, 0.5% in height. A smaller bias than that would not show on four frames.
- **In the headline's median the noise leaves 0.1-0.2%**, carried through the big-westerly hours' own energy shares. The exact form reads as noisily, so a re-run would be repeatable, not sharper.
- **The verdict does not turn on it.** South's as-run 0.943 is close enough to the 0.95 line for a bias that small to matter, but its second reading, 0.918, is 3 points under that line and the two must agree; and Center's 0.95 is as far from being named.
- **The known answers were re-run with the exact form and still hold.** The breakwater and the flux kept are the same at every digit printed above; the planar beach's worst energy is 0.54% (0.44% above) and its worst direction 0.22° (0.26°), against lines of 1.5% and 1°.
- Imperial Beach's frames were not re-read. Its gate has room: 1.018 against a line at 1.06, 0.996 against ±0.03.
- North is off by 2-50% on the same frames, one more reason it is in no verdict.

## Step 2: Imperial Beach against CDIP 155 (2024)

The verification series of handoff 24d: CDIP 155 (Imperial Beach Nearshore), primary QC flag 1, the 8782 hours `forecast.nearshoretest` scores, 46232's input (CDIP 191, MEM). The shipped chain at the buoy as 24d ran it (Madsen at the buoy's own start, MSL); the model's transfer swapped in over 0.035-0.2 Hz and offshore headings 175-330°, friction held: each 1° cell takes the shipped chain's own survival at that hour (`swap_energy`). Headings 150-175° keep the chain's own transfer (no straight start line south of the buoy is deep: Baja and the islands), so the S row and 'all' carry some of the rays; the last row is the hours the model covers.

**Gate, stated before running**: on W-WNW hours with observed Hs >= 2 m the model-fed chain within 0.06 of observed (the shipped chain: 1.03), over all hours within 0.10 (shipped 1.06). **Result: 1.018 and 1.040: PASSED.** Model over the shipped chain on those big W-WNW hours (the open-shelf baseline step 3's naming needs within ±0.03): 0.996.

**The shipped column is 24d re-run**, and reproduces it: 8782 hours (24d: 8782), W-WNW >= 2 m 377 hours at 1.03 (24d: 377 at 1.03), all hours 1.06 (1.06).

**Frames whose start line failed the deep-water criterion** (0.6 L0; the shallowest point on the line, negative on land, and the share of the adjoint's |g|² over water shallower than the criterion, all headings): 175-205° at 0.035 Hz (401 m; 2% of |g|² over it); 175-205° at 0.040 Hz (507 m; 1% of |g|² over it); 245-290° at 0.035 Hz (631 m; 12% of |g|² over it); 290-330° at 0.035 Hz (-370 m; 21% of |g|² over it); 290-330° at 0.040 Hz (-246 m; 15% of |g|² over it); 290-330° at 0.045 Hz (-76 m; 0% of |g|² over it); 290-330° at 0.050 Hz (-3 m; 0% of |g|² over it); 290-330° at 0.055 Hz (22 m; 0% of |g|² over it); 290-330° at 0.060 Hz (191 m; 0% of |g|² over it). With those frames' headings handed back to the rays the gate reads 1.018 and 1.040, model over shipped on big W-WNW 0.996.

| 46232 from | n | observed Hs | shipped / observed | **model / observed** | model / shipped | swapped part, model / rays (before friction) |
|---|---:|---|---|---|---|---|
| S | 1628 | 0.73 [0.58, 0.93] | 1.05 [0.92, 1.24] | **1.02 [0.90, 1.18]** | 0.98 [0.91, 1.00] | 0.92 [0.75, 0.99] |
| SSW-SW | 2283 | 0.76 [0.59, 0.97] | 1.07 [0.92, 1.22] | **1.03 [0.90, 1.18]** | 0.98 [0.93, 1.00] | 0.93 [0.82, 0.99] |
| WSW-W | 3097 | 0.97 [0.71, 1.61] | 1.05 [0.91, 1.21] | **1.04 [0.91, 1.19]** | 0.99 [0.96, 1.01] | 0.97 [0.90, 1.01] |
| W-WNW | 1773 | 1.38 [0.96, 2.45] | 1.07 [0.93, 1.23] | **1.06 [0.93, 1.22]** | 0.99 [0.96, 1.02] | 0.99 [0.92, 1.04] |
| NW | 1 | 1.27 [1.27, 1.27] | 0.88 [0.88, 0.88] | **0.88 [0.88, 0.88]** | 1.00 [1.00, 1.00] | 0.99 [0.99, 0.99] |
| all | 8782 | 0.88 [0.63, 1.67] | 1.06 [0.92, 1.23] | **1.04 [0.91, 1.20]** | 0.99 [0.94, 1.00] | 0.96 [0.84, 1.01] |
| from 205° (model-covered) | 7154 | 0.94 [0.66, 1.78] | 1.06 [0.92, 1.22] | **1.05 [0.91, 1.20]** | 0.99 [0.95, 1.00] | 0.96 [0.87, 1.01] |

By observed Hs (all directions; W-WNW in brackets):

| observed Hs | n (W-WNW) | shipped / observed (W-WNW) | model / observed (W-WNW) | model / shipped, W-WNW |
|---|---|---|---|---|
| 0-0.75 m | 2540 (21) | 1.08 [0.93, 1.25] (1.26) | 1.05 [0.92, 1.21] (1.24) | 0.99 [0.98, 1.01] |
| 0.75-1 m | 3018 (221) | 1.06 [0.93, 1.23] (1.16) | 1.04 [0.91, 1.20] (1.15) | 0.99 [0.97, 1.00] |
| 1-1.5 m | 2032 (761) | 1.05 [0.90, 1.20] (1.07) | 1.04 [0.89, 1.18] (1.06) | 0.99 [0.97, 1.01] |
| 1.5-2 m | 694 (393) | 1.05 [0.92, 1.20] (1.07) | 1.04 [0.92, 1.19] (1.06) | 1.00 [0.96, 1.02] |
| >= 2 m | 498 (377) | 1.02 [0.90, 1.15] (1.03) | 1.01 [0.90, 1.14] (1.02) | 1.00 [0.96, 1.04] |

### What step 2 says

- **The gate passed**: on Imperial Beach's open shelf the model-fed chain scores against CDIP 155 as well as the shipped chain, a little closer: 1.02 against 1.03 on the big W-WNW hours, 1.04 against 1.06 on all of them, with the same scatter.
- **On W-WNW the two methods agree there**: the model over the shipped chain on the big hours has a median of 0.996 (10th-90th 0.96-1.04), inside the ±0.03 step 3 needs to name the ray method, so an open-shelf difference between the methods cannot stand in for a wrap effect.
- **Where they differ is the Coronado Islands' shadow** (199-222° from the buoy, on the chain's own outlines): long-period S and SSW-SW, where the model's transfer is well under the rays' (table below), and there the model-fed chain is the closer of the two to the buoy: S 1.02 against 1.05, SSW-SW 1.03 against 1.07. That is measured against an observation, at Imperial Beach; it says nothing yet about Point Loma's wrap.
- **The flagged frames do not decide it**: handed back to the rays they move the gate to 1.018 and 1.040 (each hour's model Hs by a median 0.01%, at most 5.2%).

The transfer itself, before friction (descriptive, not part of the gate): the model's over the shipped rays' at the buoy, per period band and offshore sector (the S column from 175°), each summed over the band's bins with equal weight:

| period | S | SSW-SW | WSW-W | W-WNW | NW |
|---|---|---|---|---|---|
| 16.7-26.7 s | 0.72 | 0.44 | 0.93 | 1.03 | 0.86 |
| 13-16.7 s | 0.54 | 0.96 | 0.98 | 1.00 | 0.89 |
| 10-13 s | 1.28 | 0.76 | 0.97 | 1.04 | 0.94 |
| 8-10 s | 1.06 | 0.76 | 1.05 | 1.01 | 0.94 |
| 6.7-8 s | 0.88 | 0.92 | 1.02 | 0.99 | 0.96 |
| 5-6.7 s | 0.93 | 1.06 | 0.99 | 1.00 | 0.98 |

## Step 3: Center and South

### The transfer per period band and offshore sector, before friction

∫K²dθ0 over each sector, summed over the band's bins, model over the chain's rays. A uniform unit offshore density over the sector: the share of it each method delivers to the start point.

**coronado_center**

| band | 200-230° | 230-250° | 250-270° | 270-290° | 290-305° | 305-325° | direct | wrap | arrival at 5 m: model / rays |
|---|---|---|---|---|---|---|---|---|---|
| 16.7-26.7 s | 1.29 | 0.90 | 0.98 | 0.65 | 1.36 | 0.71 | 1.07 | 0.89 | 211° / 211° |
| 13-16.7 s | 0.47 | 1.54 | 0.66 | 0.74 | 0.71 | 1.90 | 1.14 | 0.73 | 211° / 212° |
| 10-13 s | 0.69 | 1.29 | 0.54 | 1.22 | 0.85 | 2.04 | 1.15 | 0.75 | 211° / 212° |
| 8-10 s | 0.69 | 1.36 | 0.79 | 0.74 | 0.54 | 0.16 | 1.13 | 0.69 | 212° / 213° |
| 6.7-8 s | 0.94 | 1.10 | 1.03 | 0.48 | 0.81 | — | 1.01 | 0.92 | 213° / 213° |
| 5-6.7 s | 1.07 | 1.00 | 0.73 | 1.02 | 2.04 | 0.38 | 1.03 | 0.77 | 215° / 216° |

**coronado_south**

| band | 200-230° | 230-250° | 250-270° | 270-290° | 290-305° | 305-325° | direct | wrap | arrival at 5 m: model / rays |
|---|---|---|---|---|---|---|---|---|---|
| 16.7-26.7 s | 0.79 | 2.04 | 0.88 | 0.49 | 2.51 | 1.60 | 1.17 | 0.86 | 219° / 221° |
| 13-16.7 s | 0.97 | 1.28 | 0.94 | 0.76 | 1.76 | 0.59 | 1.15 | 0.87 | 222° / 223° |
| 10-13 s | 1.46 | 1.30 | 0.81 | 0.99 | 0.89 | 0.51 | 1.02 | 0.92 | 223° / 224° |
| 8-10 s | 1.25 | 1.05 | 0.82 | 0.98 | 0.51 | 1.83 | 1.06 | 0.85 | 223° / 224° |
| 6.7-8 s | 0.95 | 1.02 | 1.03 | 0.75 | 0.44 | 0.09 | 1.05 | 0.75 | 223° / 224° |
| 5-6.7 s | 1.07 | 1.01 | 0.90 | 0.62 | 0.73 | 0.72 | 1.02 | 0.72 | 224° / 225° |

**coronado_north**

| band | 200-230° | 230-250° | 250-270° | 270-290° | 290-305° | 305-325° | direct | wrap | arrival at 5 m: model / rays |
|---|---|---|---|---|---|---|---|---|---|
| 16.7-26.7 s | 0.83 | 1.17 | 0.95 | 0.86 | 0.17 | — | 0.96 | 0.83 | 193° / 197° |
| 13-16.7 s | 1.03 | 0.78 | 0.31 | 4.56 | — | 0.18 | 0.97 | 0.58 | 193° / 197° |
| 10-13 s | 0.99 | 0.89 | 0.37 | 0.58 | 1.33 | — | 0.96 | 0.62 | 195° / 197° |
| 8-10 s | 1.03 | 0.93 | 0.23 | 1.62 | — | — | 1.06 | 0.43 | 196° / 197° |
| 6.7-8 s | 1.05 | 0.75 | 0.19 | — | — | — | 1.00 | 0.54 | 197° / 199° |
| 5-6.7 s | 1.09 | 0.67 | 0.50 | 0.76 | 0.50 | 0.16 | 1.01 | 0.39 | 202° / 204° |

Axis rotation at every bin, Center and South: where two axes 20° apart read the same headings (245-260°, 280-295°), the second's transfer over the first's: median 0.999, 10th-90th 0.962-1.023 (96 pairs).

### The carry: the big-westerly hours through the shipped chain

269 hours (`westerlygap.selected` on the archive, 8 Nov - 19 Dec 2026; §60's own were the 116 to 21 Nov). Each hour as shipped (Madsen at the measured tide, surf zone from `SURF_START_M`, no chop); with the model the 5 m energy is rebuilt from its transfer over the bins and headings it carries, friction held cell by cell, and broken at the new 5 m height with period and heading held. Control: the per-cell sum gives `carry`'s 5 m height to 1.3e-14 (worst).

| break | hours | **headline, model / rays** | 5 m height | wrap energy (before friction) | direct window | the rays' wrap share | shipped 5 m energy in flagged frames |
|---|---:|---|---|---|---|---|---|
| coronado_north (all) | 269 | **0.96 [0.89, 1.02]** | 0.96 [0.87, 1.03] | 0.82 [0.55, 1.16] | 0.96 [0.91, 1.01] | 0.52 [0.37, 0.66] | 0.01 [0.00, 0.03] |
| coronado_north (§60's) | 116 | **0.98 [0.91, 1.03]** | 0.97 [0.89, 1.04] | 0.85 [0.56, 1.23] | 0.96 [0.92, 1.01] | 0.47 [0.35, 0.60] | 0.01 [0.00, 0.03] |
| coronado_center (all) | 269 | **0.95 [0.90, 1.01]** | 0.94 [0.87, 1.01] | 0.81 [0.70, 0.98] | 1.17 [1.11, 1.27] | 0.85 [0.76, 0.93] | 0.08 [0.01, 0.21] |
| coronado_center (§60's) | 116 | **0.96 [0.91, 1.03]** | 0.95 [0.88, 1.03] | 0.82 [0.71, 1.05] | 1.16 [1.11, 1.24] | 0.85 [0.77, 0.91] | 0.12 [0.04, 0.26] |
| coronado_south (all) | 269 | **0.94 [0.84, 1.05]** | 0.93 [0.81, 1.06] | 0.83 [0.60, 1.15] | 1.06 [0.99, 1.14] | 0.90 [0.85, 0.94] | 0.08 [0.02, 0.21] |
| coronado_south (§60's) | 116 | **0.96 [0.85, 1.07]** | 0.95 [0.81, 1.09] | 0.88 [0.62, 1.24] | 1.06 [1.02, 1.13] | 0.90 [0.85, 0.94] | 0.11 [0.05, 0.26] |

By 46232's Hs (headline, model / rays, median):

| 46232 Hs | n | coronado_north | coronado_center | coronado_south |
|---|---:|---|---|---|
| 2-2.5 m | 157 | 0.97 | 0.95 | 0.95 |
| 2.5-3 m | 73 | 0.95 | 0.96 | 0.94 |
| 3-99 m | 39 | 0.96 | 0.95 | 0.93 |

17 Nov, hour by hour (headline m, rays → model):

| hour | 46232 | coronado_north | coronado_center | coronado_south |
|---|---|---|---|---|
| 00Z | 2.54 m, 272° | 1.50 → 1.39 | 1.90 → 1.94 | 1.88 → 1.67 |
| 01Z | 2.61 m, 273° | 1.10 → 1.07 | 1.57 → 1.65 | 1.83 → 1.63 |
| 02Z | 2.66 m, 272° | 1.26 → 1.03 | 2.01 → 1.67 | 2.18 → 1.72 |
| 03Z | 2.27 m, 274° | 0.94 → 0.95 | 1.64 → 1.50 | 1.80 → 1.51 |
| 04Z | 2.70 m, 268° | 1.54 → 1.42 | 2.03 → 1.84 | 2.12 → 1.99 |
| 05Z | 2.49 m, 274° | 1.10 → 1.06 | 1.74 → 1.63 | 1.96 → 1.76 |
| 06Z | 2.45 m, 276° | 1.03 → 1.00 | 1.70 → 1.54 | 1.88 → 1.65 |
| 07Z | 2.97 m, 272° | 1.39 → 1.21 | 1.91 → 1.82 | 2.09 → 1.98 |
| 08Z | 3.13 m, 277° | 1.17 → 1.10 | 1.74 → 1.67 | 2.00 → 1.90 |
| 09Z | 3.48 m, 274° | 1.20 → 1.11 | 1.82 → 1.73 | 2.04 → 1.99 |
| 10Z | 3.54 m, 280° | 1.12 → 1.10 | 1.63 → 1.73 | 1.77 → 1.87 |
| 11Z | 3.55 m, 283° | 1.32 → 1.25 | 1.89 → 1.84 | 2.10 → 2.03 |
| 12Z | 3.61 m, 282° | 1.37 → 1.33 | 1.90 → 1.75 | 2.00 → 1.92 |
| 13Z | 3.60 m, 282° | 1.18 → 1.13 | 1.88 → 1.78 | 2.11 → 1.93 |
| 14Z | 3.51 m, 281° | 1.25 → 1.22 | 1.74 → 1.70 | 1.87 → 1.84 |
| 15Z | 3.57 m, 283° | 1.19 → 1.14 | 1.73 → 1.59 | 1.99 → 2.09 |
| 16Z | 3.51 m, 284° | 1.13 → 1.17 | 1.65 → 1.57 | 2.07 → 1.77 |
| 17Z | 3.48 m, 289° | 1.12 → 1.06 | 1.62 → 1.56 | 1.83 → 1.99 |
| 18Z | 3.64 m, 283° | 1.28 → 1.26 | 1.80 → 1.72 | 2.00 → 1.94 |
| 19Z | 3.30 m, 288° | 1.06 → 1.01 | 1.60 → 1.51 | 1.98 → 2.00 |
| 20Z | 3.57 m, 284° | 1.06 → 1.03 | 1.74 → 1.65 | 1.90 → 1.91 |
| 21Z | 3.34 m, 284° | 1.10 → 1.10 | 1.68 → 1.64 | 1.90 → 1.79 |
| 22Z | 3.10 m, 284° | 1.05 → 1.03 | 1.71 → 1.52 | 1.93 → 1.75 |
| 23Z | 3.03 m, 283° | 0.93 → 0.96 | 1.65 → 1.45 | 1.84 → 1.69 |

### What step 3 says

- **Not decided.** As run the median headline, model over rays, is 0.955 at Center and 0.943 at South, against the clearing line 0.95 and the naming line 0.90; with the flagged frames on the rays 0.951 and 0.918.
- **The model moves the wrap's energy more than it removes it**: wrap energy before friction 0.81 of the rays' at Center and 0.83 at South, the direct window 1.17 and 1.06; the headline moves far less than the wrap.
- **Flat with size**: Center 0.95-0.96, South 0.93-0.95 across 46232 at 2-2.5, 2.5-3 and >= 3 m.
- **Where it arrives agrees**: the arrival direction at 5 m within 6° of the rays' at every bin; where two frames read the same headings they agree (median 0.999, 10th-90th 0.962-1.023).
- **The flagged frames** (12 of 72; start lines that fail the deep-water criterion) carry 8% and 8% of Center's and South's shipped 5 m energy (median). In their headings the model gives more than the rays: handed back to the rays, the wrap energy falls to 0.78 / 0.72. They are the least controlled part of the run: up to 51% of the receivers' sensitivity sits in their start lines' taper and sides and up to 30% over water shallower than the criterion, and step 1's controls read the 65° frame only.

### The falsifier, stated before running

Clears the ray method: the median headline ratio >= 0.95 at both Center and South (or >= 1.05: the rays under-deliver the wrap). Names it: <= 0.9 at both, with the shortfall in the wrap (wrap energy <= 0.85, the direct window within ±0.10), Imperial Beach passed with model/chain there within ±0.03, and the model's own controls moving Center and South by less than 0.03. Anything else: not decided by this test.

It is read twice: as run, and with the frames whose start line failed the deep-water criterion handed back to the rays. If the two disagree, the test does not decide (owner's rule, 2026-12-19, before step 3 ran).

- **As run**: headline Center 0.955, South 0.943; wrap energy 0.81 / 0.83; direct window 1.17 / 1.06: **not decided**.
- **Flagged frames on the rays**: headline Center 0.951, South 0.918; wrap energy 0.78 / 0.72; direct window 1.17 / 1.06: **not decided**.

Conditions for naming: Imperial Beach passed: yes; model over chain there within ±0.03: yes; controls under 0.03: yes; wrap energy <= 0.85 at both: yes; direct window within ±0.1: NO (step 1's largest control change over the full sector 2.2%, any sub-sector 4.2%).

**Verdict: not decided.** What it does and does not say is in BRIEFING §66; only the beach log can judge the headline itself.

