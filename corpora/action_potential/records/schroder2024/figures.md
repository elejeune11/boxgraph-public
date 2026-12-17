# Figures of schroder2024: what was read and what was left out

Figure pass of 2026-12-16. Every reading is made by the record's own code (`figures/*.py`, helpers in
`figures/sbmi_lib.py`) on a crop rendered at 1200 dpi; the only values typed in are the printed tick labels.
Axes are calibrated on the tick marks found in the crop (y ticks left of the spine, x ticks below it,
decade ticks for log axes checked against the minor ticks). Misfits are given per reading in its notes;
they are 0.0-0.35 px on y and up to 0.6 px on log x. Overlays with the read points are in `figwork/<id>.png`.
The earlier record had no eye-read figure data ("~" values) and no `figures.yaml`; everything below is new.

## Main paper

- **Fig. 1, Fig. 2** (pp. 2-3): left out. Schemes of the method and of the network, with no values.
- **Fig. 3a** (p. 5): left out. A drawing of the prior graph, with edge widths only, no values (q_additive_prior_weights).
- **Fig. 3b** (p. 5): read. `fig3b_prior` (grey), `fig3b_sbmi` (blue) and `fig3b_ref` (red) are the 30 models'
  prior, SBMI posterior and reference posterior. Columns 1-30 are matched to the x ticks, and the components of each
  column are taken from the binary image (the Σ row checks them). Grey markers covered by the posterior markers are
  centred from their whole top cap. Columns 29-30 are hidden under the red markers and read as at most the marker
  radius (+-0.016). Misfit 0.2 px. The plotted priors sum to about 0.98 plus the two hidden ones.
- **Fig. 3c** (p. 5): left out. Posterior marginals with no y axis. The parameter axes are tiny (about 150 px at
  1200 dpi) and carry two ticks each; the ground-truth values they mark are not printed elsewhere.
- **Fig. 3d** (p. 5): left out. A single noisy observation x_o with posterior predictive bands. The two functions are
  printed in the panel (f_MAP, f_gt) and the trace is one random draw.
- **Fig. 4a** (p. 6): read. `fig4a_mogr` and `fig4a_cat` are the KL against the number of training samples (log x,
  decades 10^4 and 10^5, checked on the minor ticks with a misfit of 0.6 px), with the SD bars over 5 training runs
  read at both ends (error_bars: sd, caption). Bars hidden in their marker are reported as at most the marker. A
  marker partly covered by another series is centred by fitting a circle to its free edge.
- **Fig. 4b** (p. 6): read. `fig4b_mogr`, `fig4b_cat` and the red gt-samples line `fig4b_gt` (6.86 +- 0.05). The line
  agrees with Table S3's Reference RMSE 6.87 (cmp_gt_line_value_fig4b) and with the record's additive_gt_rmse
  (cmp_gt_line_fig4b). The MoGr point at 500k (6.86) differs from Table S3's SBMI RMSE 7.05 (q_fig_rmse_500k).
- **Fig. 4c** (p. 6): read. `fig4c_hist` is the c2st histogram read bar by bar (bins of width 0.030 found from the
  height steps, baseline checked against the y = 0 line). The bars integrate to 1.0. The printed percentiles
  0.48 / 0.61 are reproduced, but the modal bin is centred at 0.556 against the printed mode 0.54 (q_fig_c2st_mode).
- **Fig. 4d** (p. 6): read. `fig4d_all` and `fig4d_top100` are read bar by bar. The two translucent series are told
  apart by their own colour and their overlap colour (the overlap counts for both). The printed modes and
  percentiles 0.52 (0.43/0.62) and 0.53 (0.48/0.61) are reproduced or close.
- **Fig. 5a, 5b** (p. 7): left out. A scheme of a DDM trajectory and the prior graph (drawings).
- **Fig. 5c** (p. 7): left out. Posterior marginals with no y axis and tiny parameter axes. The posterior means and
  SDs of this example are printed in Table S9, and the record keeps those.
- **Fig. 5d** (p. 7): left out. The grey histogram of the synthetic observation lies under two translucent posterior
  predictive bands and three curves, so most bar tops cannot be located. The data are one simulated observation.
- **Fig. 6** (p. 8): left out, although it is a measurement (Roitman & Shadlen 2002, monkey N, 400 trials per
  coherence). In all four panels the grey histogram bars of correct and error decision times are covered by the
  translucent SBMI band (mean +- 2 SD) and crossed by the black data KDE, the blue SBMI mean and the red dashed pyDDM
  curve. A bar top is visible above the band in only a few bins per panel, and an occluded top cannot be told from
  the band's own edge. The data are public (URL on p. 22); a data record would carry them better than a reading.
- **Fig. 7a, 7b** (p. 8): left out. Single voltage traces (synthetic, and Allen recordings: measured) at a scale bar
  only (40 mV, 500 ms), with no axes. Their spikes are packed too closely to count reliably. Ten of their summary
  statistics are read from Fig. S10c-d instead.

## Appendix

- **Fig. S1a** (p. 25): a table (printed values, not a plot). The MADE column is not compared, as in the earlier pass.
- **Fig. S1b** (p. 25): read. `figS1b_prior`, `figS1b_made` and `figS1b_ref` use the same code as Fig. 3b. The reference
  posterior and the prior equal those of Fig. 3b (the same observation).
- **Fig. S1c** (p. 25): read. `figS1c_prior`, `figS1c_ref` and `figS1c_made` are the component marginals (y ticks
  0-1.00, misfit 0). They agree with the marginals summed from Fig. S1b (`component_marginal`, cmp_marg_*_S1c:
  posteriors reproduced, prior close: the hidden prior markers of columns 29-30 are read low).
- **Fig. S1d** (p. 25): left out, for the same reasons as Fig. 3d.
- **Fig. S2a, S2c** (p. 26): left out. Smoothed 2-D marginal images and parameter marginals with no y axis.
- **Fig. S2b** (p. 26): read. `figS2b_prior`, `figS2b_ref` and `figS2b_sbmi` agree with the marginals summed from Fig. 3b
  (cmp_marg_*_S2b): reference and SBMI reproduced, prior close.
- **Fig. S3** (p. 26): left out. It is a scatter of 100 examples, but dozens of markers coincide near (1, 1) and in
  clusters along the diagonal. The individual points cannot be separated, so neither the points nor the printed
  correlation 0.85 can be checked.
- **Fig. S4a** (p. 27): read. `figS4a_cat`, `figS4a_mogr3` (the dark-blue series, centred from its free edge where
  MoGr 6 / MoGr 12 cover it) and the gt-samples line `figS4a_gt` (6.70; the record's additive_gt_rmse with the
  same noise terms reproduces it). MoGr 6 and MoGr 12 are left out: they coincide with each other and with MoGr 3
  at every point beyond 10^4. The bars are read but the caption does not say what they are (unstated).
- **Fig. S4b** (p. 27): read. `figS4b_mogr3`, the gt-samples line `figS4b_gt` (15.80) and the dashed prior line
  `figS4b_prior` (30.61, read on four dashes). No model in the record covers the 20-component model's five
  noise terms.
- **Fig. S5a, S5b** (p. 27); **Fig. S12b** (p. 33): left out. SBC empirical CDFs, with one curve per model
  combination drawn on top of each other (curves indistinguishable). The grey 99% bands are reference regions
  computed from an unstated number of samples.
- **Fig. S6a** (p. 28): left out. Smoothed 2-D marginal images of the binary model vector, with no values.
- **Fig. S6b** (p. 28): read. `figS6b_prior` and `figS6b_post` (columns from the binary image: (dl, bexp, ndt),
  (dc, bc, ndt), (dc, bexp, ndt), (dl, bc, ndt)). The posteriors 0.747 / 0.252 confirm the printed 0.75 / 0.25. The
  plotted prior is not the stated rule's prior (cmp_ddm_prior_figS6b, not reproduced), and with it the Bayes factor
  is 2.35, which reproduces the printed 2.32 (cmp_bf_ddm_figprior). **This settles the reading of q_bf_ddm_prior:
  the printed B uses the plotted, empirical prior** (q_fig_ddm_plotted_prior).
- **Fig. S6c** (p. 28): left out, for the same reasons as Fig. 5d.
- **Fig. S7** (p. 29): left out. The posterior marginals have no y axis. The ten pyDDM fits are vertical red lines
  that overlap in every panel, so they cannot be counted or separated.
- **Fig. S8** (p. 29): left out. A drawing of the prior graph. Its weights are printed in A7.4 and modelled in
  hh_prior_column.
- **Fig. S9a, S9b** (p. 30): left out. Single voltage traces, rotated, with a scale bar only. Their spikes merge into
  solid blocks at this size.
- **Fig. S10a, S10b** (p. 31): left out, for the same reasons as Fig. 7.
- **Fig. S10c** (p. 31): read. `figS10c_xo` (red, synthetic x_o), and `figS10c_pp` and `figS10c_full` (blue / purple,
  mean +- SD over ten posterior predictive samples). The ten statistics are matched to the ten x ticks. Where the
  black SD bar covers a bar's end, the value is taken at the middle of the black bar.
- **Fig. S10d** (p. 31): read. `figS10d_xo` holds the normalized summary statistics of the Allen recording, a
  **measurement** (origin measured; the normalization is not printed). `figS10d_pp` and `figS10d_full` are the
  posterior predictives. No model in the record produces these statistics.
- **Fig. S11a1** (p. 32): read. `figS11a1_<param>` are the modes of the 8 one-dimensional marginals and
  `figS11a1_<param>_gt` the red ground-truth lines. Each is read on its panel's normalized axis (the axis bar's end
  ticks are 0 and 1). Where the red line covers the curve's top, the mode's interval is widened over the line. Each
  ground-truth value lies within its marginal's half-maximum range, except noise θ1 (truth 0.652, range 0.667-0.800).
  The 2-D contour panels are left out (contours with no values to read).
- **Fig. S11a2** (p. 32): read. `figS11a2_prior` and `figS11a2_post`. The plotted prior is close to the stated graph's
  0.375 / 0.375 / 0.25 (q_fig_hh_plotted_prior), and the posterior of the true model is 0.98.
- **Fig. S11b1** (p. 32): read. `figS11b1_<param>` are the modes of the 9 one-dimensional marginals for the Allen
  recording (normalized axes; the half-max ranges are in the notes). 2-D panels are left out.
- **Fig. S11b2** (p. 32): read. `figS11b2_prior` and `figS11b2_post`: the full model (with CaL) gets 0.99.
- **Fig. S12a** (p. 33): read. `figS12a_hist` is the HH c2st histogram, bar by bar (bins of width 0.050). The bars
  integrate to 1.0. No value is printed for it.

## Open questions the figures bear on
- q_bf_ddm_prior / q_ddm_rule_name: answered in part by Fig. S6b (above). The plotted prior, not the rule's, gives B = 2.32.
- q_figures_not_read: this pass reads the figures it lists, except the SBC CDFs and the posterior predictive
  densities, for the reasons above.
- q_additive_prior_weights: Fig. 3b plots the empirical prior of all 30 models. It gives p(n1) = 0.49 and
  p(n2) = 0.51 (Fig. S2b), against the added 1/2.
