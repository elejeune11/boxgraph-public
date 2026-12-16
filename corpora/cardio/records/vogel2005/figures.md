# Figures of vogel2005

A first pass left Figs. 2, 4, 5 and 6 out because page rendering was refused in its session
(`q_figures_not_digitized`, kept unchanged). This pass (2026-12-03) reads every panel that holds
values, with calibrated reading code (`mode: code`, `figures/`). Every panel is a scanned raster
rendered at 1200 dpi. Axes are calibrated from the tick marks found in the image, matched to the
printed labels, with a straight-line fit whose largest misfit is reported in each value's note.
Shared code: `figures/_scatter.py` (Figs. 2, 4, 5, 6) and `figures/_fig3.py` (Fig. 3). Every
reading was checked on its overlay (`figwork/<reading id>.png`): each mark sits on the marker,
triangle or line it was meant for.

- **Fig. 1** (p. 3): echocardiographic images with regions of interest. No values; left out.
- **Fig. 2 A1, A2** (p. 4): beta against pump flow, filters one and two. Read as `fig2a1_pts`
  (42 markers) and `fig2a2_pts` (17), data `fig2a1_beta`, `fig2a2_beta` (measured). The x ticks
  0-250 and y ticks 0-140 fit with a misfit of at most 1.9 px. Filled markers are found by
  opening the ink (which removes the regression line and the text) and placing disks greedily
  in fused blobs. Interval: an eighth of the marker diameter for a lone marker, a quarter in a
  fused blob, plus the misfit. Markers drawn almost exactly on top of each other are not
  separated (`q_fig_hidden_markers`). No model predicts beta from pump flow: Eq. B1 would need
  the filter cross-section (`q_csa_filter_unstated`).
- **Fig. 2 B1, B2** (p. 4): rBV against pump flow. Read as `fig2b1_pts` (41) and `fig2b2_pts`
  (22), data `fig2b1_rbv`, `fig2b2_rbv`. Misfit at most 2.1 px. The model `rbv_filter_mean`
  recomputes the printed means 0.284 and 0.219 (`cmp_rbv_filter1_mean`, `cmp_rbv_filter2_mean`).
  For filter one it leaves out the three very-low-flow outliers, which this figure identifies
  (`q_fig2b_excluded_points`).
- **Fig. 2 C1, C2** (p. 4): Q_MCE against pump flow. Read as `fig2c1_pts` (40) and `fig2c2_pts`
  (19), data `fig2c1_qmce`, `fig2c2_qmce`. Misfit at most 3.8 px. Validated point by point
  against the paper's claim Q_MCE = Q_pump (`flow_identity`; `val_q_filter1`, `val_q_filter2`).
- **Fig. 3** (p. 6): six segment panels, each with a broken y axis. The lower segment is
  calibrated from its only two ticks, 0 and 1 (no misfit check, so 1 px is added to every
  interval). The upper segment is matched to ticks 3-8 (3-12 in the inferior basal panel); the
  label "2" sits at the axis break and has no tick. The time axis is matched to ticks 0-14 s,
  misfit at most 2.6 px. Per panel (`ia`, `aa`, `im`, `am`, `ib`, `ab`), four readings:
  - `fig3_<p>_refill`: the solid circles from t = 3 s on (14 per panel), data
    `fig3_<p>_refill_pts`. A marker overlapping the x axis (inferior basal, t = 4.4 s) is kept
    whole: the axis line is erased only where no marker crosses it.
  - `fig3_<p>_pre`: the two circles before microbubble destruction, data `fig3_<p>_pre_pts`.
    Recorded only; no model gives them.
  - `fig3_<p>_lv`: the LV triangles (15 per panel), data `fig3_<p>_lv_pts`. The value is the
    centre of the triangle's bounding box (`q_fig3_triangle_centre`). `lv_mean` compares their
    mean with the printed A_LV (`cmp_alv_<p>`).
  - `fig3_<p>_fit`: the drawn fit line at 10 times per panel where it is clear of markers, data
    `fig3_<p>_fit_curve`. The printed equation y = a(1 - e^(-beta t)) + c (`refill_fig3`, with
    the panel's printed a, beta, c) is compared with the drawn line (`cmp_refill_<p>_line`,
    reproduction) and with the refill points (`fit_refill_<p>_pts`, fit_quality).
- **Fig. 4A** (p. 7): 187 segmental MBF_MCE against MBF_PET. Read as `fig4a_pts`: 126 markers
  are separable; the dense cluster at 0.5-1.0 hides the rest. Datum `fig4a_mbf_mce`, validated
  point by point against MBF_MCE = MBF_PET (`mbf_identity`, `val_mbf_fig4a`). The regression line
  is not read.
- **Fig. 4B** (p. 7): Bland-Altman plot. Read as `fig4b_pts` (133 markers), datum `fig4b_diff`.
  `ba_stats` recomputes the printed mean 0.005 and SD 0.118 from it (`cmp_ba_mean_points`,
  `cmp_ba_sd_points`, on the visible subset). The dashed line and the two dotted lines are read
  as `fig4b_mean`, `fig4b_upper` and `fig4b_lower` (pieces of the line grouped by row; value is
  the median row near each x) and compared with the printed 0.005 ± 0.118 through `ba_line`
  (`cons_ba_mean_line`, `cons_ba_upper_line`, `cons_ba_lower_line`).
- **Fig. 5** (p. 7): territorial MBF of group II. The solid circles (hyperemia) are read as
  `fig5_hyper` (14 of 15). The open circles (rest) are read as `fig5_rest` (12 of 15): the solid
  markers are removed, the rings filled, and the result opened with a disk too large for the
  loops of text glyphs. Overlapping rings in the 0.5-1.2 cluster cannot all be separated. Data
  `fig5_rest_mbf` and `fig5_hyper_mbf` are validated against MBF_MCE = MBF_PET
  (`val_mbf_fig5_rest`, `val_mbf_fig5_hyper`). The resting points also recompute the printed
  11.8% overestimation (`rest_overestimation`, `cmp_rest_overest`). This settles in part the open
  question `q_group2_rest_overestimation` (see `q_fig5_overestimation_definition`). The three
  regression lines are not read.
- **Fig. 6** (p. 8): MPR against CFVR in the patients. Read as `fig6_pts`: 18 markers, one per
  studied artery (18 arteries, p. 5), misfit at most 3.5 px. Datum `fig6_mpr` (measured),
  recorded but not compared: MPR and CFVR are different quantities (`q_mpr_vs_cfvr_not_compared`),
  and Table 2's n = 15 does not match the 18 points (`q_fig6_arteries_vs_patients`).

Not read anywhere: the printed regression lines and their r^2/SEE text (fits to the plotted
points, as the earlier notes say).

## What the figures settle

- Fig. 3: the printed fit of every panel reproduces its drawn line at all 10 times
  (`cmp_refill_*_line`). The printed a, beta and c are those drawn, with beta in 1/s and t from
  the start of the sequence, as the record's Eq. 2 comparisons assume. Against the refill points
  the fit is only approximate (fit_quality, mostly not reproduced): the points scatter with the
  cyclic variations of `q_cyclic_variation`. The mean of the triangles falls 1.0-1.3% below the
  printed A_LV in every panel (`q_fig3_triangle_centre`).
- Fig. 2B: the printed filter rBVs 0.284 and 0.219 are reproduced from the points, filter one
  after leaving out the three very-low-flow outliers (`q_fig2b_excluded_points`).
- Fig. 4B: the drawn mean and ± 1 SD lines agree with the printed 0.005 ± 0.118. The visible
  points give -0.005 and 0.105 (`q_fig4b_points_vs_printed_stats`).
- Fig. 5: the 11.8% resting overestimation of group II (`q_group2_rest_overestimation`) can now
  be checked. The 12 resting territories read give 10.8% (`q_fig5_overestimation_definition`).
- Figs. 2C, 4A, 5: point-by-point validation against the identity claims is mostly "not
  reproduced", as expected for scatter at the reading's precision. The paper's own summary of
  that agreement is the regression and SEE, which are not recomputed here.
- `q_figures_not_digitized` is superseded by this pass. Its text is left unchanged.
