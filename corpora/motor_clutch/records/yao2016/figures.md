# Figures of yao2016

Every reading is made by this record's own code (`figures/*.py`), from the page rendered at 1200 dpi.
Shared readers: `_hist.py` (bar charts and histograms in a framed axis), `_points.py` (open circles
with same-colour error bars), `_common.py` (axis lines, ticks, rings, thick lines). Check images are in
`figwork/` (not committed). Supplementary pages 12-14 are raster images: their intervals are wider.

## Read

- **Fig. 2b, upper (p. 3)**: `fig2b_force` -> datum `hist_fig2b_force` (measured). Unfolding force histogram
  of the FL-talin rod at 3.8 pN/s, all 23 bins (3-25 pN, 1 pN wide). x from the frame lines (0, 30) and the
  ticks at 10, 20 (misfit 0.15 px); y from the bottom frame (0), the tick at 100 and the top frame (200)
  (misfit 0.33 px). Bin tops are the centre of each bar's outline, voting over the bin's columns so the dashed
  group boundaries at ~7, 15 and 20 pN do not count. No model in the record predicts the histogram itself
  (bell_force_peak checks only the peaks against the printed ranges).
- **Fig. 2b, lower (p. 3)**: `fig2b_contour` -> `hist_fig2b_contour` (measured). Unfolded contour length
  histogram, 22 bins of 5 nm (35-140 nm); calibration as above (ticks 50, 100, 200; frame 0, 150, 400; misfit
  0.15 px). The bar at 145 nm (about 3 counts) is too low to tell from the frame line.
- **Fig. 3c, lower (p. 4)**: `fig3c_hist` -> `hist_fig3c_R8` (measured). R8 unfolding force histogram, 6 bars
  (3-8 pN). x ticks 5, 10, 15 and frame 0, 20 (misfit 0.4 px); y ticks 50, 100 (misfit 0.17 px).
- **Fig. 5c (p. 6)**: earlier pass's readings, kept: `fig5c_unfold_pts` (31 blue circles) and `fig5c_fold_pts`
  (28 red circles) -> `ku_R3_pts_fig5c`, `kf_R3_pts_fig5c` (measured); `fig5c_unfold_line` and
  `fig5c_fold_line` -> `ku_R3_line_fig5c`, `kf_R3_line_fig5c` (the fitted lines). Axis ticks 4-7 and 0-5 (ln k)
  (misfit 0.3 px). `fig5c_fold_line` failed at 3.6 pN, where the line runs through circles of its own colour;
  its positions are now 4.0-6.2 pN (3.6 replaced by 4.2). Runs: Bell's law (Table 1 group I) and both Arrhenius
  forms (Table 2 domain 3) swept over the lines (reproduction) and the points (fit_quality). See q_fig5c_lines.
- **Fig. 5d (p. 6)**: `fig5d_1pN` ... `fig5d_5pN` -> `Nfold_fig5d_<f>pN` (measured, SEM bars from the caption).
  R9-R12 refolded number against holding time. x: log axis, ticks matched to 1-10 and 100 (minor ticks of the
  first decade, misfit 1.2 px); y: ticks 1-4 (the 0 tick is under a circle; misfit 1.25 px). Rings of radius
  16 px; circles of other series drawn over a ring leave it out (q_hidden_points): 3, 6, 8, 7 and 8 points read
  at 1-5 pN. Runs: refolded_count and its kBT variant with Table 2 R9-R12 (fit_quality, q_refolded_count_model).
- **Fig. 5e (p. 6)**: the seven fitted lines, `fig5e_line_<domain>` -> `kf_line_fig5e_<domain>` (predicted),
  each read between the measured forces (1.5-6.5 pN, where no cross or bar of its colour is in the column).
  y log axis with ticks 10^-5 and 10^0 only (two points, no misfit), x ticks 2, 4, 6 (misfit 0.33 px). Runs: both
  Arrhenius forms with Table 2 (reproduction) and, for R7-R8, the code's contour length. **This settles
  q_arrhenius_kT**: the plotted lines follow the exponent divided by kBT (q_fig5e_arrhenius_form), and the
  R7-R8 line was drawn with 91.6 nm, not Supplementary Table 1's 118.4 nm (q_fig5e_r7r8_contour).
- **Fig. 6a, right (p. 7)**: `fig6a` -> `ext_dist_fig6a` (measured, from ref. 15). 15 cylinder bars,
  10-290 nm. No y axis: calibrated on the "150 counts" scale bar's two caps; x on the tick marks under the bars
  (misfit 2.6 px). The interval spans each cylinder's elliptical cap and the bars' foot offset.
- **Fig. 6c (p. 7)**: `fig6c_force` -> `F_vs_ext_fig6c`, `fig6c_unfolded` -> `Nunf_vs_ext_fig6c` (predicted,
  s.d. bars). Line vertices found by their error-bar caps; the value is the midpoint of the two caps, or, where
  one cap is hidden in the line, the line's centre in that column with the hidden end mirrored. x ticks
  100-600, left blue axis ticks 10-60 with the bottom line as 0, right orange ticks 2-10 (all misfits 0.0 px).
  Read: force at 150-350, 450, 600, 650 nm; unfolded number at 150-500 nm. Vertices whose caps lie inside the
  lines are not read (q_hidden_points). The protocol is still unstated (q_fig6c_protocol), so no run; the reading
  gives 6.0-7.1 pN at 150-350 nm and 10.5 pN at 450 nm, consistent with the "<10 pN" plateau the text claims up
  to ~400 nm, and 6.2 pN at 250 nm against the 5.6 ± 0.6 pN printed for the Fig. 6b hold at 250 nm.
- **Supplementary Fig. 2 (p. 12)**: `si2a_<construct>`, `si2b_<construct>` for FL, R1-R3, R4-R6, R7-R9, R9-R12
  -> `hist_si2a_*`, `hist_si2b_*` (measured). Each stacked subpanel cropped between its own frame lines; x from
  the frame (0, 30 pN; 0, 150 nm) and the subpanel's top-frame ticks (misfit 0.2-1.3 px); y from the bottom frame
  and the left-frame ticks matched to the labels beside them (and the top frame for the FL subpanels). Bars lower
  than about 0.4 line widths (2-4 counts) cannot be told from the frame line in the raster. The FL-talin
  subpanels agree with Fig. 2b bin by bin, as the same data should: forces within 1.5 counts, contour lengths
  within 3 counts except the 100 nm bin (6 counts in Fig. 2b, no bar visible in the raster).
- **Supplementary Fig. 3 (p. 13)**: `si3<panel>_<f>pN` for panels a (R1-R2), b (R4-R6), c (R7-R8), d (R9-R12)
  and 1-5 pN -> `Nfold_si3<panel>_<f>pN` (measured, SEM). Only left and bottom axes; y ticks matched panel by
  panel (misfit 0-2.4 px; ticks under circles or the green line are not used), x the two ticks 10^0 and 10^2.
  Ring radius 21 px, positions good to 3 px (half a raster pixel). Panel d repeats Fig. 5d and agrees with it
  within 0.03. Runs only for panel c (single exponent, Table 2 R7-R8); a and b need two exponents
  (q_refolded_count_model).
- **Supplementary Fig. 4b (p. 14)**: `si4b` -> `hist_si4b_sim` (predicted). Simulated unfolding force histogram
  (250 traces, 4 pN/s), 30 bins of 0.76 pN; x ticks 5-25 (misfit 1.95 px), y ticks 100-500 and the top frame 600
  (misfit 1.1 px). Not run: talin_rod_sim drives the extension, while this protocol ramps the force.

## Left out

- Fig. 1, Fig. 3a, Fig. 7b, Supplementary Fig. 1: drawings and structures, no values.
- Fig. 2a, Fig. 3b-d (traces), Fig. 4, Fig. 7a, Supplementary Fig. 4a: single force-extension trajectories.
- Fig. 5b, Fig. 6b, d, e: single time traces (their printed means are data); Fig. 6d,e heat maps.
- Fig. 5a: four curves per colour pair (3.8 pN/s data dashed and fit solid, black; 0.4 pN/s, red) cross and
  overlap over most of the range, and a dashed line cannot be told from the solid one of its colour where they
  coincide; not read in this pass. Their peaks are summarized by the group ranges recorded on p. 3.
- Fig. 5e crosses (measured refolding rates with 95 % CI): the six sub-segment series stand at the same five
  forces, drawn over each other, over their error bars and over the lines; not read in this pass (a cross
  detector separating them is the next step). The R3 crosses are the Fig. 5c refolding points, read there.
