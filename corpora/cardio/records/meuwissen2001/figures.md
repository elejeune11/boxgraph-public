# Figures of meuwissen2001

All four panels are scanned rasters (Circulation 2001), rendered at 1200 dpi and read by the record's own code
(`figures/`). Every reading calibrates its axes from the tick marks it finds and matches to the printed labels
(straight-line fit; the largest misfit, in pixels, is added to every interval). Each reading was checked with
`boxgraph figure check` and its overlay (`figwork/<id>.png`, not committed): every magenta mark sits on the dot,
marker, bar top, curve or line it means.

- **Fig. 1A** (p. 2), scatterplot of FFR (x) against CFR (y), one dot per lesion (n = 150): read as
  `fig1a_points` → datum `fig1a_ffr_cfr_points` (measured). Calibration: 11 x ticks (0.0 to 1.0 by 0.1) and
  13 y ticks (0 to 6 by 0.5); misfit 2.8 px (about 0.001 in FFR and 0.007 in CFR). The frame and the cut-off
  lines are removed and bridged across dots; blobs thicker than letters are dots; a blob of k dot-areas is split
  into k dots by k-means. **141 of the 150 dots are found**: dots drawn on top of one another are found once.
  Run `run_fig1a_scatter` (model `scatter_ffr_cfr`) counts the quadrants and computes r, compared with the
  printed 150, 26, 15, 36, 73 and r = 0.60 (consistency): r = 0.588 (close); the counts are 141, 25, 17, 35, 64,
  limited by the hidden dots and by dots on the cut-off lines (q_fig1a_hidden). This partly answers q_r_values:
  the plotted data agree with r = 0.60 within what the hidden dots allow.
- **Fig. 1B** (p. 2), average pressure gradient (mmHg) against distal APV (cm/s), baseline and hyperemia, four
  groups: read marker by marker (shared code `figures/_fig1b.py`): `fig1b_lowlow` (open squares, FFR < 0.75 and
  CFR < 2.0), `fig1b_highhigh` (open triangles, both above), `fig1b_A_base`, `fig1b_A_hyp` (filled triangles,
  group A), `fig1b_B_base`, `fig1b_B_hyp` (filled squares, group B); and the group A and B markers again with the
  axes swapped (`fig1b_*_apv`: x = gradient, y = APV) so that their APV is checked with its own interval.
  Calibration: 9 x ticks (0 to 40 by 5), 13 y ticks (0 to 60 by 5); misfit 2.2 px (0.03 cm/s, 0.05 mmHg).
  Filled markers survive a 13 px opening (lines do not), open markers are found as enclosed holes; square or
  triangle by fill of the bounding box; the point is the bounding-box centre, a triangle's interval widened by a
  sixth of its height. Compared (consistency) with the Table: the hyperemic gradients h-MAP - h-MDP (29.9 and
  16.4 mmHg; runs `run_fig1b_grad_*`, model `pressure_gradient`) and the baseline and hyperemic APVs (14.5, 36.7,
  22.4, 36.9; runs `run_fig1b_apv_*`). Only group B's hyperemic APV agrees; group A is plotted at 14.0 / 36.0 cm/s
  and 29.1 mmHg, group B at 22.0 cm/s and 16.0 mmHg (q_fig1b_vs_table). The two other groups have no Table values
  and are recorded as measurements only. The lines (quadratic fits y = ax + bx^2, coefficients not printed) are
  not read: through the origin and a group's two markers such a fit is exactly determined, so the line carries
  nothing the markers do not.
- **Fig. 2A** (p. 3), histogram of h-MRv over the 150 target vessels, bins 0.5 wide: read as `fig2a_bars` →
  datum `fig2a_hmrv_hist` (measured), at the 10 bin centres. Calibration: 21 x ticks (0 to 5 by 0.25), 9 y ticks
  (0 to 40 by 5); misfit 3.3 px (0.09 vessels). A bar top is a run flat across the bin with ink down both sides
  to the axis. Bars 0, 6, 23, 33, 29, 29, 11, 10, 7, 1: their sum, 149, is compared with n = 150 (`run_fig2a_stats`,
  close; q_fig2a_total). The range 0.65-4.64 (hmrv_min_all, hmrv_max_all) falls in the first and last non-empty
  bins. The **curve** over the bars is read as `fig2a_normal` → `fig2a_normal_curve` (origin fitted), traced
  column by column, at 18 positions from 0.125 to 4.375 (beyond 4.5 it runs on the last bar's top); compared
  (approximation, `run_fig2a_normal`) with a normal curve having the bars' n, mean (2.31) and SD (0.90): within
  about one count, 0.9 below the drawn peak (q_fig2a_curve). The **inset** (electrical analog) is a drawing with no
  values; it is recorded as the model `series_stenosis_microvascular`.
- **Fig. 2B** (p. 3), relative frequency of h-MRv in group A (open) and group B (black), bins 0.5 wide: read as
  `fig2b_A` and `fig2b_B` → `fig2b_A_relfreq`, `fig2b_B_relfreq` (measured), at the bin centres; each black bar
  hides the left part of its bin's open bar, so A is read in the bin's right fifth and B in its left fifth.
  Calibration: 11 x ticks (0 to 5 by 0.5), 9 y ticks (0 to 0.4 by 0.05); misfit 2.7 px (0.0007). The legend is
  removed before reading. Group A reads 1, 7, 8, 5, 3, 1, 1 of 26 and group B 1, 1, 2, 4, 4, 2, 1 of 15 (as
  fractions); `run_fig2b_*_stats` (model `relfreq_stats`) checks that 26 and 15 times the fractions add to the
  Table's n (reproduced) and compares the binned mean and SD with the Table's h-MRv mean ± SD (approximation:
  A 1.92 vs 1.91 close, SD 0.71 vs 0.70 close; B 2.39 vs 2.42 and 0.79 vs 0.77, not reproduced within the printed
  digits, as binning allows; q_fig2b_binned). The **median lines** are read as `fig2b_medians` →
  `fig2b_medians_read` (x = 1 dashed, group A: 1.76; x = 2 solid, group B: 2.46) and compared (approximation) with
  the grouped medians of the bars (1.81, 2.44).

Open questions this pass bears on: q_figures_unread (answered: all four panels now read), q_r_values (Fig. 1A gives
r = 0.588 from 141 dots), q_ratio_of_means (not settled: the figures give no per-lesion pairs of pressure and APV).
