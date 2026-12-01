# cao2015: figures

Figure pass of 2026-11-30. Every panel that plots values now has a calibrated reading in `figures.yaml`, read by its
own code in `figures/<reading id>.py`, which loads the shared method in `figures/_fig.py` (pinned by hash). Crops are
rendered at 1200 dpi for the article (pp. 6-9, vector figures) and 600 dpi for the Supporting Material (pp. 16-23,
mostly raster figures). Every reading was checked with `boxgraph figure check`; the overlays
(`figwork/<reading id>.png`) put every magenta mark on the intended curve or bar.

How the axes are calibrated (details in `_fig.py`): the box lines are the outermost long dark strokes; tick marks are
short dark strokes perpendicular to an axis. For axes whose end labels sit on the box lines and whose ticks are all of
one length, the end lines are anchored to their labels and every tick is matched to its step value ("lines + ticks");
otherwise the longer ticks are matched in order to the printed labels ("labelled ticks"). Misfit is the largest
residual of the fitted line, in pixels of the rendered crop. Intervals (95%) add half the line width, the misfit,
one pixel, the slope times the x misfit and half of any bridged gap. Where a curve crosses the black y = 0 line its
coloured run is partly hidden; the interval still covers half the line width there.

The eye reads of the first pass (`*_eye` data, with their runs and comparisons) are kept unchanged.

## Read

- **Fig. 2A (p. 6)**: `fig2a_ks10`, `fig2a_ks25`, `fig2a_ks50` (blue, red, green curves, ks = 10, 25, 50 pN/nm),
  10 sizes from 0.1 to 2.9 um. x: lines + labelled ticks at 1, 2 (misfit 0.5 px); y: lines 0.0/2.5 + ticks every 0.1
  (15 ticks, misfit 0.8 px). Runs `run_keff_fig2a_*_cal` (Eqs. 6-7 with Table 1's kp, kc, dc) and comparisons
  `cmp_keff_fig2a_*_cal` (reproduction). Checked by hand before the build: Eq. 6-7 lies inside every one of the 30
  read intervals (e.g. 0.769 against 0.771 [0.758, 0.783] at 1 um, ks = 10), so Fig. 2A is Eqs. 6-7 with Table 1's
  values.
- **Fig. 2B (p. 6)**: `fig2b_es20`, `fig2b_es25`, `fig2b_es30` (continuum ECM, Es = 20, 25, 30 kPa), 10 sizes from 0.1
  to 2.9 um. x as Fig. 2A; y: lines 0.0/0.4 + ticks every 0.05 (misfit 0.5 px). The plateaus (about 0.269, 0.308,
  0.341 pN/nm) are recorded; no run, since the COMSOL model is not runnable (q_continuum_not_runnable). At 0.1 um the
  curves rise steeply and the intervals are wide.
- **Fig. 2C (p. 6)**: `fig2c_small`, `fig2c_mid`, `fig2c_large` (L << 4Lc, L ~ 4Lc, L >> 4Lc), at x/L from 0.05 to
  0.95. x: lines + labelled ticks 0.2-0.8 (misfit 0.5 px); y: top line 1.0 + labelled ticks 0.8-0.0 (the 0.0 tick
  merges with the dashed zero line, so majors are taken at half the longest; misfit 0.8 px). No run: the sizes are not
  stated (q_fig2c_sizes). The blue curve is not read beyond x/L = 0.9, where it meets the top line.
- **Fig. 3A (p. 7)**: `fig3a_generic` (12 sizes, L/dc 0.5-9.8) and `fig3a_at3c` (L/dc 2-9, at the positions of
  `fig3c_ks10_at3a`). x: lines 0/10 + ticks every 1 (misfit 0.7 px); y: lines -0.5/1.0 + ticks every 0.25 (misfit
  3.5 px, the largest of this pass: the 0.0 tick is hidden by the red marker). Comparison `cmp_fig3a_fig3c_ks10`
  (consistency): Fig. 3A is the ks = 10 curve of Fig. 3C (q_fig3a_is_fig3c).
- **Fig. 3B bottom (p. 7)**: `fig3b_force`, fa/f0 at 12 values of L/dc from 0.5 to 9.8. x: lines + ticks every 0.5
  (21 ticks, 0.5 px); y: lines 0.0/1.6 + ticks every 0.1 (17 ticks, 0.9 px). Run `run_fa_ratio_fig3b_cal` and
  comparison `cmp_fa_ratio_fig3b_cal` (with the same added ks and kN as the eye-read run). The reading peaks at 1.40
  near L/dc = 1 and falls to 0.90 at 9.8; Eq. 11 with Table 1's ka gives about 0.03-0.04, a factor of about 35 below,
  while the shape (peak over end value 1.56 against 1.63) is close. The calibrated reading confirms q_fig3b_force:
  the difference is not a reading error.
- **Fig. 3C (p. 7)**: `fig3c_ks10`, `fig3c_ks20`, `fig3c_ks30` (L/dc 2-29.5) and `fig3c_ks10_at3a` (L/dc 2-9). x: lines
  0/30 + ticks every 5 (0.5 px); y: lines -0.5/1.0 + ticks every 0.1 (15 ticks, 1.0 px). No run (J/D has no stated
  normalization, q_growth_rate_units). The three zero crossings, interpolated from the readings (about 8.5, 13.8, 18.9),
  do not share one threshold keff under Table 1's kp, kc, dc (q_fig3c_crossings); this settles the earlier figure
  note that their crossings could be checked against each other: they fail that check.
- **Fig. 3D (p. 7)**: `fig3d_es25` (continuum ECM, Es = 25 kPa), L/dc 1-9.8. x: lines 0/10 + ticks every 1 (0.5 px);
  y: top line 0.10 and the y = 0 line drawn across the box, with the dashed ticks every 0.01 (misfit 0.5 px). The curve
  is drawn as straight segments between computed points; it crosses zero near L/dc = 7. No run (continuum model).
- **Fig. 5A (p. 9)**: `fig5a_soft`, `fig5a_stiff`, `fig5a_n1g`, L/dc 0.5-4.95. Raster figure. x: lines 0/5 + ticks
  every 0.25 (21 ticks, 2.2 px); y: lines -0.5/1.5 + ticks every 0.25 (8 ticks, 1.5 px). No run: kN for "soft" and
  "stiff" nucleus and the other parameters are not stated (q_growth_rate_units).
- **Fig. 5B (p. 9)**: `fig5b_area`, measured mean adhesion area (um^2), miRneg (index 1) and N1G (index 2), mean ± SE
  (caption, n = 7-10 cells per group). y: outward labelled ticks 3, 2, 1 and the bottom axis line 0 (misfit 0.6 px).
  Bar tops about 2.17 and 2.55 um^2; the upper caps are read at their centre line, the lower ends are hidden (inside the
  open bar no stem is drawn below the top line; inside the filled bar it is black on black) and are taken as the mirror
  of the upper. No model in the record predicts adhesion area; recorded for later papers.
- **Fig. 5C (p. 9)**: `fig5c_count`, measured adhesions per cell, as Fig. 5B (labelled ticks 250-50 and the axis line,
  misfit 0.8 px). Bar tops about 131 and 211. No model predicts a number of adhesions.
- **Fig. 6 (p. 9)**: `fig6_control` (L/dc 0.5-9.8), `fig6_less` (0.5-7; the red curve leaves the box near 7.8).
  x: lines 0/10 + ticks every 0.5 (0.6 px); y: lines -0.5/1.5 + ticks every 0.1 (20 ticks, 0.6 px). No run: the reduced
  f0 is not stated.
- **Fig. S2 (p. 16)**: `figs2_ks10`, `figs2_ks25`, `figs2_ks50`, sizes 0.25-9.9 um. x: lines 0/10 + ticks every 1
  (0.8 px); y: lines 0/2.5 + ticks every 0.1 (26 ticks, 0.6 px). Runs `run_keff_figs2_*` and comparisons
  `cmp_keff_figs2_*` (reproduction, with the Fig. 2A legend values, which Fig. S2's legend repeats). By hand, Eq. 6-7
  lies inside all 36 intervals; at 10 um keff is still 0.11-0.42 pN/nm (cf. p. 5's "nonzero" at ~10 um).
- **Fig. S3b (p. 18)**: `figs3b_dense`, the green line of the COMSOL plaque displacement (denser mesh) at positions
  -0.4 to 0.45 um. Both axes from the light grey grid lines matched to the printed labels (x 5 lines, 0.9 px; y 14
  lines 0.5-7, 1.5 px). The blue diamonds (control mesh) lie on the same line, which is the figure's point. No run
  (COMSOL model).
- **Fig. S4 (p. 20)**: `figs4_ks10`, `figs4_ks25`, `figs4_ks50` (load spread uniformly), sizes 0.1-2.95 um. x: lines
  0/3 + ticks every 0.5 (0.5 px); y: lines 0/1.5 + ticks every 0.1 (16 ticks, 0.9 px). No run: uniform_load_s is not
  runnable (q_uniform_not_runnable). Peaks about 0.54, 0.82, 1.13 pN/nm.
- **Fig. S5a (p. 21)**: `figs5a_kp1`, `figs5a_kp10`, `figs5a_kp50`, sizes 0.5-9.9 um. Raster. x: lines + labelled ticks
  2-8 (0.5 px); y: lines -0.5/1.5 + ticks every 0.1 (21 ticks, 1.8 px). No run (q_growth_rate_units).
- **Fig. S5b (p. 21)**: `figs5b_kc5`, `figs5b_kc50` (to 3.5 um, beyond which the red curve lies under the green),
  `figs5b_kc100`, sizes 0.25-5.9 um. x: lines + labelled ticks 1-5 (0.7 px); y as S5a (0.9 px). No run.
- **Fig. S6 (p. 22)**: `figs6_dc01` (top, dc = 0.1 um, 0.25-4.95 um) and `figs6_dc1` (bottom, dc = 1 um, 2-29.5 um).
  Raster with blurred ticks: misfits 1.9/2.3 px (top) and 2.3/2.3 px (bottom). No run.
- **Fig. S7 left (p. 23)**: `figs7a_ld025`, `figs7a_ld0275`, `figs7a_ld03` (L/dc = 0.25, 0.275, 0.3), each from its
  left end to -0.01. x: lines -0.3/0 + ticks every 0.025 (0.7 px); y: lines 0/1 + ticks every 0.05 (0.7 px). The dashed
  annotation arrows have other colours and are excluded; where one crosses a curve the gap is bridged. No run
  (continuum model).
- **Fig. S7 right (p. 23)**: `figs7b_ld10` (blue, L/dc = 10), -9 to -0.1. x: lines -12/0 + ticks every 2 (0.5 px); y: top
  line 0.5 + labelled ticks 0.4-0.0 (0.6 px). The red and green curves (L/dc = 10.5, 11) lie under the blue one along
  the zero line and show only as short stubs near -10; they are not read.

## Left out

- Fig. 1, Fig. 2D, Fig. 3A (top), Fig. 3B (top), Fig. S1, Fig. S3a: drawings without values (Fig. 2D's axes have no
  numbers).
- Fig. 4A: micrographs.
- Fig. 4B and 4C bars and error bars: their means and 95% CIs are printed in the tables under the panels (already data,
  `L_*_fig4b`, `ff_*_fig4c`); the individual values are hundreds of overlapping grey symbols, which cannot be told apart.
  Fig. 4B's axis is also broken (0-6, then 20-40).
- Fig. S7 right, red and green curves: hidden under the blue curve (see above).
