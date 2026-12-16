# Figures of rota2023

All figures are raster images (MATLAB and GraphPad exports) embedded in the PDF. Each reading below is
the record's own code (`figures/`), run by every build on the page region rendered at the reading's dpi
(1200, or 1500 for Fig. 5). Shared code: `_rota.py` (frame lines, inward ticks, filled markers, outline
markers), `_hist.py` (two-series translucent histograms, mean markers), `_box.py` (box plots), `_f4d.py`
(stacked bars), `_s2.py` (lines). Calibration misfits are the largest distance (px at the reading's dpi)
of a matched tick from the fitted axis line, and are added to every interval.

## Figure 1 (p. 3; the caption's panel letters do not match the panels, q_fig_caption_letters)

- **(a)** skeleton images: left out (micrographs, no values).
- **(b)** cumulative length vs branch length, single image: read, `fig1b_muves` (blue), `fig1b_manual`
  (orange), `fig1b_reaver` (green horizontal line), every 25 um. Calibrated on the frame lines and inward
  ticks (0-500 um, 0-16 mm; misfit x 2.4, y 4.0 px). At a step's riser the line's column run is tall, and
  the interval shows it. The REAVER line reads 13.84 mm [13.77, 13.92], the text's 13.9 mm. The muVES curve
  reaches 14.0-14.2 mm at its last riser near 450 um (text 14.4 mm). The manual curve leaves the plot at
  500 um at 15.4 mm (text 15.7 mm). Not compared: an end value is not a point the readings give.
- **(c)** radius histogram, single image: read bar by bar, `fig1c_muves` (blue) and `fig1c_manual`
  (orange). The overlapping translucent bars are separated by colour: the taller series' face, and the
  lower one's outline seen through it. The mean markers are read in `fig1c_mean` (muVES, manual, REAVER,
  by legend order) and their error-bar ends in `fig1c_bar_lo` / `fig1c_bar_hi`. This panel has no usable
  ticks, so it is calibrated on the frame and the solid grid lines (misfit x 2.6, y 6.9 px). Against the
  text (`cmp_fig1c_means`): muVES 32.5 vs 32.6 and REAVER 27.7 vs 27.8 um reproduce, but manual 28.1 vs 29.6
  um does not (q_fig_means_vs_text).
- **(d)** total length, muVES2D vs REAVER, 30 images: read, `fig1d_length`. Every filled marker is found:
  overlapping groups are split by fitting a union of discs to the group's outline, and a marker drawn
  exactly over another is found by the darker overlap colour. 30 points (`cmp_fig1d_n` reproduces the
  text's 30). Misfit x 1.6, y 1.8 px. The Bland-Altman statistics recomputed from the points (model
  `ba_points_total_length`): the SD 1.44 mm matches 1.43. The bias and limits match the printed ones only
  with the difference reversed (REAVER - muVES), q_fig1d_bias_order. The RMSE 1.457 mm does not match the
  title's 1.1596 mm (q_fig_rmse_titles).
- **(e)** mean radius, muVES2D vs REAVER, three series: read, `fig1e_weighted` (orange triangles),
  `fig1e_rp3` (green circles), `fig1e_rp1` (blue crosses). The open markers are found by matching their
  strokes to the series' own legend marker (misfit x 1.4, y 3.5 px; the y tick at 20 is under markers, so y
  is matched from 60 down). Many markers lie exactly over others: 21, 24 and 17 of the 30 are found. The 2D
  radius Bland-Altman test (1.94 / 0.88 um) is therefore not recomputed (q_fig1e_hidden).

## Figure 2 (p. 4), Figure 3 (p. 5)

- Fig. 2, Preview column: network reconstructions, left out (renderings).
- Fig. 2, Radius and Length columns: six single-series histograms (2D, 3D downsampled, 3D), read bar by
  bar: `fig2_{radius,length}_{2d,3dds,3d}`. The mean markers are read in `..._mean` and their error-bar
  ends in `..._bar_lo` / `..._bar_hi`. The grid lines hide the ticks, so each panel is calibrated on its
  frame and grid lines, as in `_f2.py`. The y axis is labelled "Occurrences (%)" but its values (0-0.4) are
  fractions; they are recorded as fractions (`occurrence_fraction`). The 2D and 3D mean radii reproduce the
  text's 41.3 and 28.5 um (read 41.5 and 28.3 um; bar half-widths 22.7 and 13.4 against the SDs 22.1 and
  13.0). Bars thinner than their outline (tails) are left out. The total lengths printed in the text
  (17.6, 19.0 mm) are not in the figure.
- Fig. 3: flow chart: left out (drawing).

## Figure 4 (p. 6; caption letters (b)/(c) swapped, q_fig_caption_letters)

- **(a)** TP/FP/FN segmentation maps: left out (images).
- **(b)** single-image histograms of radius (left) and length (right), DL (blue) and AC (orange): read bar
  by bar, `fig4b_radius_dl`, `fig4b_radius_ac`, `fig4b_length_dl`, `fig4b_length_ac`. The bars cover the
  bottom ticks, so x is calibrated on the top frame's ticks and y from the highest tick down (misfit radius
  x 0.8, y 1.7 px; length x 1.2, y 1.6 px). Length bins beyond about 330 um, and the radius bin 65-70 um,
  are thinner than their own outline and are left out. Mean markers: `fig4b_radius_mean`,
  `fig4b_length_mean`; error-bar ends: `fig4b_radius_bar_lo/hi`, `fig4b_length_bar_lo/hi`. Against the
  text: DL length 72.7 vs 72.13 um reproduces, AC radius 28.8 vs 28.98 um is close, DL radius 27.5 vs 28.12
  um is not reproduced, and AC length 61.0 vs 70.32 um is not reproduced (q_fig_means_vs_text). The bar
  half-widths (11.9, 12.6, 67.0, 67.6 um) are near the printed SDs (11.29, 11.83, 66.67, 66.95 um).
- **(c)** network mean radius and length, DL vs AC, validation set: read, `fig4c_radius`, `fig4c_length`,
  30 points each (filled markers as in Fig. 1d, including one hidden marker per panel; misfit at most 1.6
  px). Recomputed Bland-Altman statistics (`ba_points_mean_radius`, `ba_points_mean_vessel_length`): the
  SDs reproduce (3.65 vs 3.64, 12.67 vs 12.7 um). The radius limits reproduce as DL - AC with a negative
  bias. The length bias reproduces as DL - AC, but its printed limits are AC - DL. This **settles
  q_badl_bias_sign** (q_badl_bias_sign_figure). The title RMSEs are not reproduced (q_fig_rmse_titles).
- **(d)** computation times, stacked bars: read, segment ends of each bar by colour, `fig4d_{ac,dl}_{seg,
  morph,total}` at DF = 1 and 2. Calibrated on 29 ticks every 50 s (misfit 5.0 px = 1.2 s). The
  deep-learning totals (812, 70 s) reproduce the text's 13.53 and 1.17 min (`cmp_fig4d_dl_total_vs_text`).
  The segmentation changes from the bars (-85.3%, -41.2%, model `seg_time_reduction`) do not reproduce the
  printed -78.47% and -46.12% (q_fig4d_segmentation_change).

## Figure 5 (p. 8)

- **(a)** raw image, **(b)-(d)** flow rate, velocity and WSS maps: left out (images, colour maps).
- **(e)** velocity box plots, experimental (black) and computational (grey) at 100, 200, 400 Pa: read
  every box (`fig5e_{exp,comp}_{whisker_lo,q1,median,q3,whisker_hi}`). Log y calibrated on the outward
  decade ticks (misfit 2.2 px). The computed 100 Pa lower whisker runs into the x axis (clipped) and is
  left out. The printed medians of both series reproduce from the boxes (`cmp_fig5e_comp_median`,
  `cmp_fig5e_exp_median`). As validation, the computed medians, quartiles and whiskers against the
  bead-tracking ones (`val_fig5e_median`, `val_fig5e_q1`, `val_fig5e_q3`): the computed distribution is about
  four times wider on each side of the median (q_fig5_spread).
- **(f)** computed WSS box plots: read every box (`fig5f_*`; misfit 1.9 px). The printed medians 1.7, 3.5
  and 7.0 x 10^-2 Pa reproduce (`cmp_fig5f_median`; read 0.0176, 0.0345, 0.0688 Pa, each +/- 8%). The
  reading cannot settle q_wss_linearity: its intervals are wider than the rounding in question.

## Supplementary Figure S1 (p. 13)

- Maps and drawings of eccentricity and cross-sections: left out (images and drawings, no axes).

## Supplementary Figure S2 (p. 14)

- **(a), (b)** single vessel and eight-vessel network: left out (drawings).
- **(c)-(e), left column** (radius distributions): read, `figs2c_radius`, `figs2d_radius`, `figs2e_radius`,
  at 0.25 um steps where the line is above the axis (misfit up to 5.8 px). From S2(c) the model
  `curve_moments_radius` gives mean 15.0 um and SD 1.57 um, reproducing the caption's 15 and 1.6 um
  (`cmp_s2c_mean`, `cmp_s2c_sd`). The plotted probabilities themselves need the unstated bin width
  (q_s2_bin_width), and no model is run on S2(d), (e) (the eight-vessel network's lengths and boundary
  conditions are not given).
- **(c)-(e), middle and right columns** (velocity and WSS distributions): left out. They have no y tick
  labels, so the probability scale cannot be calibrated. The x positions alone (peaks near 500 um/s and
  0.13 Pa) would be values read by eye.
