# The wrap round Point Loma: the ray method against a wave-resolving model

Written by `python -m forecast.wrapwave --write` (handoff item 27f). **Report only: nothing here is fitted or shipped, and it is model against model.** It can clear or name the ray method as the stage of the wrap's size; only the beach log can say whether the headline is right.

The model: `forecast.parabolic`, Berkhoff's mild-slope equation one way along a march axis, the square root by a 16-term rotated Padé approximant exact in the local depth, energy-flux variable, run backward from each start point by its exact adjoint; on the chain's own seabed and islands, read at the chain's own start points (module docstrings for the full design).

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

