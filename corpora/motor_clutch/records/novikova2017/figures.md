# Figures of novikova2017

Every panel that plots values was read with calibrated code (`figures/*.py`, `figures.yaml`) and
checked on its overlay (`figwork/<reading id>.png`, magenta marks on the curve or point meant). The
paper has no measured data in its figures: all plotted values are the paper's own model results
(origin `predicted`). The earlier pass read nothing (see `q_figures_not_read`); this pass reads the
panels it listed.

Figs. 1(d), 3 and 4 are 300 dpi raster images in the PDF (each pixel a 4 x 4 block when rendered at
1200 dpi); the Erratum's figure is finer. Shared calibration code is in `figures/_axes.py`: frame
lines from the longest dark runs, tick marks as runs standing inward from the frame's anti-aliased
edge, matched to the printed labels, fitted by least squares; the misfit (largest distance of a mark
from the fit) is added to every interval.

## Letter

- **Fig. 1(a)-(c)** (p. 2): left out. 25 single simulated trajectories per panel on a colour
  background: random realisations, no averaged value to read.
- **Fig. 1(d)** (p. 2): read, `fig1d_g90`, `fig1d_g18`, `fig1d_g9`, `fig1d_g4p5`, `fig1d_g1p8`
  (`figures/_fig1d.py`): <x>(t) in um for the five gradients, identified by their order (caption:
  top to bottom 90 ... 1.8 h/mm; the curves never cross; the top two leave the plot at about 6.5 and
  9.3 h). x calibrated on the four inner ticks (2...10) and the frame lines at 0 and 12 (misfit
  1.1 px); y on the ticks 20, 40, 60 and the top frame line at 80 (misfit 1.2 px; the label 0 stands
  above the bottom frame line, so that line is not used). Read at whole hours from where each curve
  is apart from its neighbours (t = 2 h for the top three, 3 h for the lowest two) to where it
  leaves the plot. Compared with `prw_gradient_2d` swept over t (`run_fig1d_*`, `cmp_fig1d_*`).
- **Fig. 2(a)-(d)** (p. 3): left out. 50 single trajectories at four times: random realisations.
- **Fig. 2(e)** (p. 3): left out. P(x, y) at 4 h as a rainbow colour map rescaled to a maximum of 1:
  a value can be recovered only by inverting a non-monotonic hue scale on a 300 dpi raster, and the
  record's 2D model returns moments, not P(x, y). Its shape (a diffusive peak on the soft side, a
  front on the stiff side) is a qualitative statement.
- **Fig. 3, main panel** (p. 3): read, `fig3_di_const` (black line with dots, v_c = 50 um/h),
  `fig3_di_rise` (red dashed, 20 -> 80 um/h), `fig3_di_fall` (blue dashed, 80 -> 20 um/h)
  (`figures/_fig3.py`): DI_x(t) at t = 1 ... 12 h, each curve isolated by colour, the inset and its
  labels masked. x on the ticks 2 ... 10 and the frame lines at 0 and 12 (misfit 0.4 px); y on the
  ticks 0, 0.05, 0.1 and the top frame at 0.15 (misfit below 1 px; the 4 px pixel blocks set the
  interval). Compared with `prw_gradient_2d` at 5 x 10^4 walkers swept over t (`run_fig3_*_curve`,
  `cmp_fig3_*`). These readings also allow the text's shape claim (DI_x rises, peaks at a few times
  tau_p, then drops; `q_audit_di_shape_claims`) to be judged from the comparison over 1 ... 12 h:
  the black curve peaks near 8 h and falls slowly to 12 h, the blue one near 6-7 h, the red one
  still rises to 11 h.
- **Fig. 3, inset** (p. 3): read, `fig3_inset_drift` (`figures/_fig3.py`): the six black points,
  <v_d> over 12 h against d tau_p/dx on a log axis. The inset has no tick marks: both axes are
  calibrated on the centres of the printed labels (y: 0 ... 10, misfit 7.8 px; x: 10^0 ... 10^3 in
  log10, misfit 2.2 px). The points' x positions (about 1.9, 4.6, 9.2, 18, 90 and 880 h/mm) are read,
  not assumed; five match the Fig. 1(d) gradients and the sixth (about 900 h/mm) is not named in any
  caption. v_c is not stated for the inset (added `vc_fig3_inset_added`, 50 um/h). Compared with
  `prw_gradient_2d` swept over the gradient (`run_fig3_inset`, `cmp_fig3_inset`). This settles the
  range behind the '2-10 um/h for typical values' claim (`q_typical_values`): the inset's points
  run from about 2 um/h at 1.8 h/mm to about 10 um/h at 90-900 h/mm.
- **Fig. 4, main panel** (p. 4): read, `fig4_t10` (brown, t = 10), `fig4_t20` (olive, t = 20),
  `fig4_t100` (red, t = 100) (`figures/_fig4.py`): P(x, t), each isolated by colour. x calibrated on
  the left frame line (-50), the drawn line at x = 0 and the ticks found at 50, 75, 100 (misfit
  1.5 px); y on the ticks 0.05, 0.1 and the frame lines at 0 and 0.15. Read away from the spikes at
  the fronts (whose height depends on the paper's grid, knots about 2 a.u. apart) and away from steep
  stretches; t = 100 only for x >= 42, where the red line is not covered by earlier curves. The
  curves for t = 30 ... 90 are left out: on the plateau they lie on top of one another within a few
  pixels in similar greens and blues, and only their spikes stand apart. Compared with both Eq. 5 as
  printed (`eq5_density`, as the caption says) and the Erratum's E2 (`e2_density`)
  (`run_fig4_*`, `cmp_fig4_*`). This bears on `q_fig4_from_eq5`: see `q_fig4_main_vs_eq5`.
- **Fig. 4, inset** (p. 4): read, `fig4_inset_logdi` (`figures/_fig4.py`): 26 black dots of log(DI)
  against log t, detected as round blobs after removing the thin t^-1/2 guide line and its triangle
  (dots fused with the guide line beyond log t = 5.65, and the dot at log t near 4.5 that touches it,
  are not read). Calibrated on the ticks 3 ... 6 and -0.8 ... -1.4 plus the frame lines at -1.6 and
  -0.6 (misfits 1.2 and 1.4 px). The dots fall at ln 10, ln 20, ln 30, ... (2.316, 2.998, 3.406,
  3.696, ...): the logarithms are natural and the dots are the times of the main panel
  (`q_log_natural`). Compared with Eq. 5, E2 and the discrete walker (`run_fig4_inset_*`,
  `cmp_fig4_inset_*`); see `q_fig4_inset_offset`.

## Erratum

- **Erratum Fig. 1** (p. 6): read, all five times, lines and dots separately (`figures/_err1.py`):
  `err1_e2_t20` ... `err1_e2_t100` (solid lines, E2) and `err1_walker_t20` ... `err1_walker_t100`
  (dots, discrete walker), colours olive, green, blue, purple, red for t = 20 ... 100. x calibrated on
  the left frame line (-50), the drawn line at x = 0 and the ticks at 25 ... 100 (misfit 2.3 px); y on
  the ticks found at 0.02 ... 0.04 and the frame lines at 0 and 0.05 (misfit 1.6 px). Dots are
  separated from lines by an opening (disk 15 px); a dot partly covered by another (the tails, where
  the five colours stack) is not read, nor are dots on the P = 0 baseline, nor the dot at each front
(x = v_c t: the walkers that never turned, whose height is set by the unstated bin width). Lines are read only where
  no dot of any colour is within 6 px and away from the fronts. Compared with `e2_density` (lines),
  `walker_density` (dots, with the added step `walker_dt_added`) and, for the Erratum's statement that
  the two agree, `e2_density` at the dots' positions (`cmp_err1_e2_vs_dots_*`, purpose
  approximation). This is the reading `q_fig4_from_eq5` asked for.
