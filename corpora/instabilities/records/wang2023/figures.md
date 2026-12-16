# Figures of wang2023: what is read and what is left out

Read (figures.yaml, code in figures/; every reading checked on its overlay in figwork/):

- Fig. 2(b): measured lambda_c (mm) against oil viscosity, four indentation rates (no error bars drawn).
- Fig. 3(a), 3(b): Airy deflection profile and its curvature (red lines).
- Fig. 4(b): compressive force against time, Theory (red) and Num (blue, where it is not under the red line).
- Fig. 4(c) (second pass): `fig4c_US` (red U_S) and `fig4c_UB` (blue U_B), stretching and bending
  energy of the Fig. 4 simulation, read with `_common.curve` at chosen t. Calibration: x ticks
  125, 250, 375 (all ticks found, the bottom ones are drawn shorter), y ticks 1-6 x 10^-8; misfit
  0.67 px in x, 0.98 px in y. The steep rise of U_S before t_c (t = 20-55) gives wide intervals.
  No model in the record outputs the energies, so they are recorded data without a comparison.
- Fig. 4(d): wavelength against time, Theory (black line).
- Fig. 4(d) Num (second pass): `fig4d_num`, the blue dots and bars read level by level
  (`_bars.staircase`: colour mask opened with a 12 px square, which removes the blue inset
  profiles; one point per level at the middle of the level, y = the circle centre line).
  Calibration as Fig. 4(d) Theory (two y ticks only, 0.12 and 0.16, so the y misfit is 0 by
  construction; x misfit 0.20 px). The levels read are 1/11 ... 1/5 as drawn; two small pieces
  split off by the Theory line are flagged "partly hidden" with a wider interval, and the 0.20
  bar, cut by the Theory line, is read twice. Compared with `simulation_mol_evolution` (reproduction)
  and `theory_eq26_evolution` (approximation, the caption's "excellent agreement").
  The x of a plateau is where it was sampled, not a printed time.
- Fig. 5(a), 5(b): t_c from Eq. (32) (black line; the red dashed scaling line coincides) and Num dots.
- Fig. 6(a), Fig. 8: lambda_c, Num / Theory / Exp markers. Markers hidden under others are read from
  their visible part with a wider interval, or missed when nothing shows.
- Fig. 9(a), 9(b): theoretical lambda_c for five substrate stiffnesses (circles; where the series
  overlap near the scaling line only the top circle is whole).
- Fig. 10(a), (b), (c) (second pass; code `_fig10.py`). The panels are raster images in the PDF,
  rendered at 1200 dpi. Calibration with `_common.Cal`: (a) x 50-500, y 0.05-0.25, misfit 0.00 /
  1.60 px; (b) x 0-5000, y 0.10-0.25, misfit 1.87 / 0.90 px; (c) x 200-1000, y 0.15 and 0.20 only
  (the 0.10 tick is hidden on one side), misfit 1.80 / 0 px. Colours dark green, light blue, orange.
  - Theory lines: `fig10a_theory_eta4e3`, `_eta4e2`, `_eta4e1`; `fig10b_theory_V1e5`, `_V1e4`;
    `fig10c_theory_K69e4`, `_K35e3`. The thin line of a colour is the mask without its bars and
    filled circles (`_bars.thin_line`), read at t chosen where the line is clear of the bars of its
    colour. Each is swept with `theory_eq26_evolution` (reproduction). The orange line of (b)
    (V = 1 x 10^-3) is not read: it is nearly vertical over t = 0-50 (about 35 px wide) and runs
    through a stack of open circles of its colour, so no y can be given at a t.
  - Numerical circles: `fig10{a,b,c}_num_*`, one point per level (`_bars.staircase`: rings filled,
    25 px opening; a bar is read at its middle; a stack of open circles at nearly one t is read ring
    by ring from the inside of each ring, with an interval of half a circle). The orange staircase of
    (a) (eta = 4 x 10^-1) has touching bars and is read column by column at the middle of each
    plateau (t = 125, 160, 210, 285, 340, 430). Open circles overlapped by circles of another colour
    (the starts of the light-blue series in (a) and (b)) are partly missed: only levels whose ring or
    bar survives the opening are read. Each series is swept with `simulation_mol_evolution`
    (reproduction), u_a = 0.05 in (a, b) and 0.1 in (c) as the caption says.
  - Results: `theory_eq26_evolution` reproduces every theory point read in all seven lines. The
    simulation gives the same levels but steps between them at other times in places (cmp_10*_sim
    partly not reproduced; q_fig10_num_timing).
  - These readings bear on q_fig10_claims (see q_fig10_claims_read): the K = 6.9 x 10^-4 theory line of (c) reads 0.219 at
    t = 950 (below lambda_eq = 0.25) and the K = 3.5 x 10^-3 line 0.162 at t = 800 (near 0.17); the
    numerical K = 6.9 x 10^-4 series ends at 0.20, the K = 3.5 x 10^-3 series reaches 1/6 = 0.167.
    In (a) the eta = 4 x 10^-3 series reaches 0.25 and the eta = 4 x 10^-1 series ends at 0.125; in
    (b) V = 1 x 10^-5 reaches 0.25.
- Fig. 11(a), (b) (second pass; code `_fig11.py`): lambda/lambda_c against t/t_c (log-log),
  numerical circles of the same runs as Fig. 10(a, b), `fig11a_eta4e3`, `_eta4e2`, `_eta4e1`,
  `fig11b_V1e5`, `_V1e4`, `_V1e3`. y calibrated on the major ticks ((a) 1-1.75, (b) 1-2; log), x
  fitted in log through every tick on both sides including the short minor ones (0.8 ... 20 in (a),
  0.9 ... 10 in (b)); misfit (a) 1.96 / 0.31 px, (b) 0.78 / 0.82 px. Read as for Fig. 10. The small
  open circles at t/t_c = 1.0-1.3, drawn over one another in three colours, are mostly not read
  (their rings are broken by the other colours); the bars are. No model in the record gives
  lambda/lambda_c against t/t_c (it would need lambda_c and t_c of the same run to normalize), so
  these are recorded without a comparison. The dashed line lambda ~ t^(1/4) is a guide without a
  prefactor and is not read.

Left out:

- Fig. 1, Fig. 3(c), 3(d): drawings.
- Fig. 2(a): photographs.
- Fig. 4(a), 6(b), 6(c): space-time maps of a single random simulation.
- Fig. 4(d) insets: profile drawings of the sheet without axes.
- Fig. 7: single-simulation profiles against the equilibrium deflection, whose amplitude A = sqrt(2 Delta lambda_eq)/pi
  needs Delta from the same simulation.
