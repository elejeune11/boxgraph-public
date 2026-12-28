# Figures of gouwens2018

Figure pass of 2026-12-10. This supersedes the table of the first reading, which read no figure
(`q_figures_not_read`: rendering was refused in that session; that question's text is kept as it was).
Every reading below is made by the record's own code in `figures/` (helpers start with `_`), from the
page rendered at 1200 dpi, and was checked with `boxgraph figure check` against its overlay in
`figwork/`. Misfits are those printed by the code (in data units unless stated).

## Article (PDF pp. 1-13)

- **Fig. 1** (p. 2): left out. Workflow schematic, code structure and a website screenshot; no values.
- **Fig. 2a** (p. 4): left out. One example trace (experiment) with the passive fit drawn over it. The
  two curves overlap along their whole length (cannot be told apart), and no printed value depends on them.
- **Fig. 2b** (p. 4): read, `fig2b_ri` (datum `fig2b_ri_hist`, origin fitted). Black histogram, 30 bins
  of about 33 ohm cm. Count axis from the centres of the labels 0, 25, 50, averaged with a calibration
  that puts 0 at the axis line (the label centres sit about 5 px off it; both are covered by the
  interval). Misfit 0.12 cells; x misfit 5.5 ohm cm. The bins add up to 170 (`cmp_fig2b_total`, reproduced).
- **Fig. 2c** (p. 4): read, `fig2c_spiny`, `fig2c_aspiny`. Two translucent histograms, 30 bins of
  0.22 uF cm-2; where they overlap the colour is teal, so each bin's taller count is the top of the ink
  and the shorter one the top of the teal. x from the only two labels (2.5, 5.0). Spiny 100, aspiny 68:
  168, not 170 (`cmp_fig2c_total`, not reproduced; `q_fig2c_168_models`).
- **Fig. 2d** (p. 4): left out. Voltage traces with scale bars only (no axes).
- **Fig. 2e** (p. 4): read, `fig2e_stage2` (all twelve red dots) and `fig2e_stage1` (the lavender dots not
  hidden behind a red one: features 2, 3, 4, 8-12). y from the four grey grid lines and the axis line;
  x is the feature's position 1-12 (no labels are printed). Dot centres from their top row plus the dot
  radius, since the axis hides the lower half of dots at 0. The mean of the red dots (0.69) is set beside
  the end of the red trajectory of Fig. 2f (0.66, interval 0.63-0.69) in `cmp_fig2e_mean_vs_fig2f`; both
  sides are derived by runs, so the build gives it no verdict.
- **Fig. 2f** (p. 4): read, `fig2f_median`, `fig2f_q1`, `fig2f_q3` (black median line, edges of the grey
  interquartile band), `fig2f_cell_stage1` (purple) and `fig2f_cell_stage2` (red). Log y axis from the
  grid lines 10^2, 10^1, 10^0 and the axis line 10^-1 (misfit 0.2 px); x from the label centres
  0-1000 (misfit 0.35 generations). Where a grid line or the purple line lies on the band edge, the
  interval covers that line's thickness. At generation 995 the median is 0.60, the band 0.42-0.91,
  against the printed final median 0.59 and quartiles 0.42-0.89 (`cmp_fig2f_*`): close, reproduced and
  not reproduced (0.91 vs 0.89; Fig. 2f is drawn over all models, the caption does not say whether the
  excluded ones are among them).
- **Fig. 3a, b, d** (p. 6): left out. Single action potentials and voltage-clamp current families with
  scale bars only (no time axis, and 3d has no current axis).
- **Fig. 3c** (p. 6): read, partly. `fig3c_set_a` (red points, both shades) and `fig3c_set_b` (blue,
  both shades); no tick marks, so the label centres are used (`_fi.calibrate`), and the legend is masked.
  Isolated markers are placed to +-3 px; the dense core (several dozen overlapping markers) is split by
  k-means and is approximate, and some markers there are not counted. Not used for any count or
  statistic; the two shades (both fits made or not) are not told apart.
- **Fig. 4a** (p. 7): left out. Voltage traces at 130 and 230 pA; the time axis is a scale bar.
- **Fig. 4b** (p. 7): read, `fig4b_experiment` (black), `fig4b_without_check` (red), `fig4b_with_check`
  (blue). y from the six grid lines 10-60 and the axis line (misfit 0.04 spikes/s; the label centres
  sit about 7 px off the grid lines); x from the label centres 0, 100, 200. Markers found by eroding the
  colour mask (the lines vanish, the markers remain); a marker on the axis line is read as 0 with an
  interval up to half a marker. The x calibration drifts by up to 2 pA at 230 pA (label-centre bias),
  which the notes show; the steps are taken at their nominal values. Markers hidden under another
  curve's markers are not requested (red at 10, 30, 50, 70 pA; black below 70 and at 130 pA). The red
  curve peaks at 160 pA (48 spikes/s) and falls to 5 at 170 pA: `block_onset` gives 170 pA as the first
  blocked step, reproducing the caption's 170 pA (`cmp_fig4b_block_onset`). The blue curve is compared
  with the experiment as validation (`cmp_fig4b_with_check`, not reproduced: the model is up to 9
  spikes/s off at the high steps). The highest experimental step is 230 pA (see `q_fig4b_check_step`).
- **Fig. 4c** (p. 7): left out. 2400 points (1200 models x 2) that merge into two solid clouds; single
  points cannot be told apart.
- **Fig. 5a** (p. 8): left out. Example traces and morphology drawings; time axes are scale bars.
- **Fig. 5b** (p. 8): read, `fig5b_errors`: all 170 bars, top to bottom. x calibration from the label
  centres 0, 2, 4, averaged with the y axis line as 0 (interval covers both). `error_summary` gives min
  0.15, max 2.97, median 0.58, quartiles 0.41 and 0.88, n = 170, against the printed 0.16, 3.01, 0.59,
  0.42-0.89 and 170 (`cmp_fig5b_*`: close, not reproduced for the maximum, close, close, close,
  reproduced). No bar exceeds 3 (`q_fig5b_largest_error`, bearing on `q_error_above_threshold`).
- **Fig. 5c** (p. 8): left out in this pass. A heat map of 12 features x 170 models (each cell a few
  pixels wide at print size), colour coded; the models are ordered differently from Fig. 5b, so no value
  in the record could be checked against it. It could be read with the colour-bar method of
  `_confusion.py` in a later pass.
- **Fig. 6a, d** (p. 9): left out. Single example traces of one cell (noise and ramp responses).
- **Fig. 6b** (p. 9): read, `fig6b_ev` (red curve, 15 windows from 1 to 19 ms). Tick-mark calibration
  (misfit 0.003 ms, 0.0002). EV at the printed 10 ms window (`ev_window_summary`) is 0.78 by
  interpolation (`ev_at_window`); the red dot of Fig. 6c is at 0.758 (`cmp_ev_10ms`, not reproduced;
  `q_fig6c_ev_window`).
- **Fig. 6c, e, f** (p. 9): read. The red dots (the example cell): `fig6c_red_ev`, `fig6c_red_error`,
  `fig6e_red_experiment`, `fig6e_red_model`, `fig6f_red_experiment`, `fig6f_red_model` (tick-mark
  calibration; the dot centre from the bounding box of its colour, as the grey identity line may cross
  it). The slate-teal points of all models: `fig6c_points`, `fig6e_points`, `fig6f_points`, partial
  (isolated points to +-3 px; the dense cores split approximately and not completely; not used for
  any statistic).
- **Fig. 6c, second reading** (p. 9, 2026-12-22): read, `fig6c_points_second` (`second_of: fig6c_points`),
  made without looking at the first; no datum. 160 slate-teal points, of at most 170 (the paper has 170
  models; how many are in this panel was not found). The points are a 300 dpi raster of equal discs, 80%
  opaque, so the panel is explained by as few equal discs as its darkness needs, all centres fitted
  together. Calibrated on the centres of the 4 x and 5 y tick marks: misfit below 0.01 px in x and 0.28 px
  in y at 2400 dpi (0.0001 in explained variance); it takes the raster to be aligned with the axes drawn
  over it. Intervals are about 0.0015 in y and 0.004 in x for a point in the open, wider in the core.
  Uncertain: 14 points lie almost wholly under others (each says so); two pairs, at (0.27, 0.93) and
  (0.62, 0.86), are told from single points only by their darkness; the point at (0.37, 0.76) lies under
  the red dot, centred on it, and is probably the example cell itself. Tried on three synthetic panels
  drawn the same way (160, 169 and 169 points, saved as JPEG), the code found 158, 168 and 170, with 92 to
  95% of the true points within one raster pixel (0.010 in x, 0.0034 in y) and 93 to 96% of the matched
  points inside their y interval; a few points of the core may therefore be missing, extra or misplaced.
- **Fig. 6i, second reading** (p. 9, 2026-12-22): read, `fig6i_points_second` (`second_of: fig6i_points`),
  made without looking at the first; no datum. 85 slate-teal points at 61 positions, of at most 168 (170
  models less the red and the purple dot; how many are in this panel is not stated), so about half of the
  cells are found and the reading is partial. The missing ones lie in the dense core, mostly below about
  100 pA on both axes, where four or more discs overlap and one more no longer changes the printed colour:
  statistics over these points are biased towards high rheobases. The points are a 300 dpi raster of equal
  discs, 80% opaque, on a 20 pA lattice (the caption's increment; its phase was measured on the two discs
  that stand alone, which agree with it to 0.05 pA). The panel is redrawn from discs on that lattice, repeats
  allowed; the pixels under the axes, the identity line and the red and purple dots are not used. The best
  set (96 discs at 70 positions, the same from four search orders) redraws the rest to within rounding or
  edge sharpness. A disc is returned only if no other arrangement around it does as well without it; 11 of
  the 96 failed that. Coincident discs, counted from the darkness, are returned once each (16 positions
  hold 2 to 4). Calibrated on the centres of the 3 x and 5 y tick marks: misfit at most 0.17 pA. All values
  read 1.5 to 1.9 pA below 10, 30, 50, ... pA, about half a raster pixel, probably how the raster is placed
  against the axes; they are given as read, with an interval of 3.5 pA either way.
- **Fig. 6j, second reading** (p. 9, 2026-12-22): read, `fig6j_points_second` (`second_of: fig6j_points`),
  made without looking at the first; no datum. 78 slate-teal points, of at most 168 (170 models less the red
  and the purple dot; how many are in this panel is not stated), so the reading is partial. The missing ones
  lie in the dense core along the identity line, below about 0.6 on both axes, where four or more discs
  overlap and one more no longer changes the printed colour: statistics over these points are biased towards
  high slopes. The points are a 300 dpi raster of equal discs, 80% opaque. The panel is redrawn from as few
  discs as it needs, with the disc's edge measured on 7 discs that stand alone; the pixels under the axes,
  the identity line and the red and purple dots are not used. Four searches in different orders each redraw
  it to about rounding and edge sharpness, with 87 or 88 discs; only the 78 that all four place within one
  raster pixel of each other, and that the picture cannot do without, are returned. Calibrated on the centres
  of the 3 x and 5 y tick marks: misfit at most 0.4 px at 2400 dpi (0.0004 in slope); it takes the raster to
  be aligned with the axes drawn over it. Intervals are about 0.003 for a point in the open, up to 0.022 in
  the core. Tried on three synthetic panels of 168 known points drawn much the same way, the code returned
  97, 96 and 81 points, of which 87, 93 and 75 lie within one raster pixel (0.007) of a true one and all but
  one have its y inside their interval: a few points of the core may be misplaced.
- **Fig. 6g, h** (p. 9): read, `fig6g_experiment`, `fig6g_model`, `fig6h_experiment`, `fig6h_model`
  (markers at the 20 pA steps). Tick-mark calibration (misfits 0.04 pA and 0.01 spikes/s in g; 0.08 pA
  in h). Black markers of g below 130 pA and at 210 pA lie under the red ones, and the black marker of
  h at 370 pA under the purple line: not requested. `fi_features` recomputes rheobase (first non-zero
  step) and slope (straight line through the non-zero steps) for each curve.
- **Fig. 6i, j** (p. 9): read. The red (1) and purple (2) dots: `fig6i_dots_experiment`,
  `fig6i_dots_model`, `fig6j_dots_experiment`, `fig6j_dots_model`. Compared with the rheobases and
  slopes recomputed from Fig. 6g, h (`cmp_rheo_*`, `cmp_slope_*`): the red cell agrees (rheobase 130
  and 150 pA; slopes 0.19 and 0.18); the purple cell's model rheobase agrees (130 pA), its experimental
  rheobase is 330 from the curve against 307 at the dot (`q_fig6_pvalb_experiment_rheobase`), and its
  model slope is 0.38 from the curve against 0.64 at the dot (`q_fig6j_pvalb_model_slope`). The
  slate-teal points: `fig6i_points`, `fig6j_points`, partial as above.
- **Fig. 7a, b** (p. 10): read, `fig7a_expfeat`, `fig7a_modfeat`, `fig7a_modpar`, `fig7a_modmorph`,
  `fig7b_expfeat`, `fig7b_modfeat`, `fig7b_modpar`, `fig7b_modmorph`: every cell of every heat map
  (16 or 100), row-major. Colour bar calibrated by its six label centres; a cell's colour matched to the
  nearest colour-bar row. Rows sum to 0.99-1.01 in 7a and 1.00-1.03 in 7b (zero cells read about 0.004).
  The diagonals of 7a against the per-class accuracies of the text (`cmp_diag_7a_*`): model features and
  model parameters agree; with experimental features the text's Sst (59%) and Htr3a (50%) are the
  heat map's Htr3a and Sst (`q_fig7a_htr3a_sst_swapped`).

## Supplementary Information (PDF pp. 14-28)

- **Supplementary Fig. 1a** (p. 21): left out. A morphology drawing; its two Cm values are printed in
  the figure and the caption.
- **Supplementary Fig. 1b, c** (p. 21): read, six panels, each with `_median` (the solid coloured line)
  and `_bars` (the histogram): `sfig1b_z1`, `sfig1b_z2`, `sfig1b_z3`, `sfig1c_noaxon`, `sfig1c_axon`,
  `sfig1c_axon_z3`. A blurred embedded bitmap with labels but no ticks: label-centre calibration
  (Cm misfit up to 0.04); bins found by a comb search over the bar-edge jumps (0.40 uF cm-2). Medians
  2.84, 2.10, 1.87, 2.46, 1.06, 0.80 against the printed 2.8, (2x not printed), 1.9, 2.4, 1.1, 0.8
  (`cmp_sfig1*_median`: all reproduced or close). The histograms add up to 65, 64, 65 (n = 66 printed:
  close, not reproduced, close) and 22, 22, 22 (n = 22: reproduced).
- **Supplementary Fig. 2a** (p. 22): read, `sfig2a_errors`: all 26 points (four overlapping pairs split
  by area). Tick-mark calibration. Median relative difference +110% against the printed +106%
  (`cmp_sfig2a_difference`, not reproduced at the printed precision), n = 26 reproduced. The top point
  sits on the axis edge at 5 and may be clipped (it does not move the median). See `q_sfig2_points`.
- **Supplementary Fig. 2b** (p. 22): read, partly, `sfig2b_runtime`: 20 of the 26 points; about 16
  markers pile up near (0.15 s, 0.07 s) and only about 10 can be separated. The printed -53% is
  therefore not recomputed (`ball_stick_runtime_difference` is recorded but not compared).
- **Supplementary Fig. 3** (p. 23) and **Supplementary Fig. 4** (p. 24): left out. Box plots of the 12
  features by class (4 classes, 10 clusters), experiment and model. They are blurred embedded bitmaps in
  which the box outlines, median lines and whiskers are drawn in the same dark grey as the overlaid
  jittered points, which cover the boxes; a reader that tells the median line from the points reliably
  was not achieved in this pass. They hold measured feature distributions worth reading later.
- **Supplementary Fig. 3, experiment boxes** (p. 23, 2026-12-22): read, for the request
  `sfig3_experiment_medians`; this supersedes the line above for the black boxes of this figure (the red
  model boxes and Supplementary Fig. 4 are still not read). Twelve readings, one per panel, since a reading
  holds one quantity: `sfig3_experiment_medians` (ISI CV) and `sfig3_experiment_medians_` + `adaptation_index`,
  `baseline_vm`, `first_isi`, `fast_trough`, `ap_peak`, `slow_trough`, `slow_trough_time`, `average_isi`,
  `latency`, `average_rate`, `ap_width`; data `sfig3_*_experiment`, indexed by class (1 Pyr, 2 Htr3a, 3 Sst,
  4 Pvalb). Enlarged, the bitmap (about 220 dpi) shows that the median line is drawn over the dots, so it is
  the run of columns that keep the line's grey in every row of the box outside the whiskers; the box ends are the outer
  edges of the box's top outline, which no dot reaches, less half the line width (23.7 px at 1200 dpi, one
  value for the figure). Calibrated on the centres of the tick marks. Only AP peak and latency have three
  ticks: misfit 0.04 mV and 0.12 ms, about 1 px. The other ten panels have two, so their misfit cannot be
  measured; the interval of 0.8 bitmap pixel either way (0.5 ms in average ISI, 0.09 mV in baseline Vm)
  allows for it. One median could not be told from its box: Pvalb, adaptation index, where the box is as
  narrow as its lines; the value is the box's middle, the interval the whole box. The box ends are entered as
  the bar (`error_bars: unstated`: the caption does not say what they are; usually the quartiles). Check
  inside the figure: median average rate times median average ISI is 0.98, 1.00, 1.01 and 0.96 for the four
  classes, as it should be about 1. The overlay of `figure check` marks the medians only; the box ends were
  checked on drawings made for it (`figwork/s3_marks0.png` to `s3_marks2.png`). No model of the record
  produces these features, so there is no run and no comparison.
- **Supplementary Fig. 5** (p. 25): read, `sfig5a_lines` (4 x 4) and `sfig5b_clusters` (10 x 10), every
  cell, with the figure's own colour bar (same method as Fig. 7). Diagonal of 5a: 0.82, 0.65, 0.46, 0.96.
  Nothing printed to compare the cells with (the overall 76% and 74% need the class sizes).

## Open questions the figures bear on

- `q_error_above_threshold`: Fig. 5b shows no model above 3 (`q_fig5b_largest_error`).
- `q_check_step_230_vs_240`: the highest experimental step in Fig. 4b is 230 pA (`q_fig4b_check_step`).
- `q_overall_vs_class_accuracy`: the per-class accuracies are now checked against Fig. 7a, which finds a
  swap in the text (`q_fig7a_htr3a_sst_swapped`); the overall accuracies still need the class sizes.
- `q_ev_eq1_misprint`: Fig. 6b, c show EVs between 0 and 1, as the intended var(PSTH1 - PSTH2) would give.
