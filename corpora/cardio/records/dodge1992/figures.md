# Figures of dodge1992

Figure pass of 2026-12-02. The first reading could not render figures (q_figures_not_read); this pass
reads every figure that plots values with calibrated reading code (`figures/`), checked on the
overlays in `figwork/` (every magenta cross sits on the bar end, marker or line meant).

- **Fig. 1 (p. 2), Fig. 2 (p. 3), Fig. 3 (p. 3)**: left out. Diagrams of the artery nomenclature and
  measurement sites; no values.
- **Fig. 4 (p. 4)**: left out. Photographs of the LAD tortuosity grades; no values.
- **Fig. 5 (p. 6)**: read as `fig5_rca_bars` (datum `fig5_rca_bars_data`), all 36 hatched bars
  (R1p ... C3d) with their SD error bars, at 600 dpi. The scan is tilted about 0.16 degree and is first
  straightened. Calibration: the y axis line (diameter 0) and the 10 ticks under the x axis (0.5 to 5.0,
  every 0.5 mm), straight-line fit, largest misfit 3.3 px (about 0.009 mm). A bar's value is the centre of
  its right outline, found as the last run of columns that are nearly all ink over the bar's inner rows
  and within the reach of its top and bottom outlines (this skips the dashed grid lines and the
  frame). The SD bar's right end is the centre of its cap; its left half is hidden inside the bar and
  is taken as the mirror of the right. Compared with Table 6 (RCA dominant, `t6_rca`) in
  `cmp_fig5_t6_rca`: the same data plotted.
- **Fig. 6 (p. 8), three panels**: read at 900 dpi as `fig6_women`, `fig6_lvh`, `fig6_dcm` (data
  `fig6_*_pts`), the 12 filled square markers of each panel (BSA-normalized segment area relative to
  normal men, against the normal men's diameter). The fitted solid lines are not read: no equation or
  value is printed for them. Calibration in each panel: the frame lines, the x ticks under the axis
  (1.0 to 5.0) and the y ticks outside the right frame (0.0 to 2.0, every 0.2; the middle panel has no
  y labels but shares the frame and tick spacing, as do the labelled outer panels). Misfit 3.7-5.3 px
  in x and 5.1-6.1 px in y (at most about 0.01 in ratio). Markers are found by opening the ink with a
  25 px square. A marker on the left axis (first point in every panel) or on the top frame (the
  DCM point at 2.0) is centred from its free edge and gets a wider interval. The DCM top point may be
  clipped by the axis maximum. Run through `fig6_mean_ratio` (the mean of the plotted ratios, a
  reconstructed definition) against the text's 15.3%, 36.8% and 30.5%: none reproduces
  (q_fig6_percentages).
- **Fig. 7 (p. 9)**: read at 900 dpi as `fig7_points` (datum `fig7_pts`), every patient marker of the
  four groups together, and `fig7_dashed` (datum `fig7_line_read`), the dashed best-fit line at ages
  15-65. Calibration: x ticks under the axis (10 to 70), y ticks outside both the left axis and the
  right frame (0 to 30, every 5), misfit 5.3 px in x (0.14 year) and 3.7 px in y (0.05 mm2/m2). Markers:
  the ink with holes filled (open circles become discs) and opened with a 15 px square. Separate
  markers are read at their box centres. The 8 blobs of overlapping markers are split by placing
  square, disc or triangle templates sized from the separate markers, one by one. The reading
  finds 49 markers, the caption's 20 + 9 + 10 + 10. The dashed line is read from the dash pieces
  left when the markers are removed, with a local straight fit. Runs: `fig7_tca_stats` (mean, SD,
  least-squares line of the points) against the printed 15.2±3.6 and y = 15.7 - 0.01 Age, and
  `fig7_line` (the caption's equation) swept over the drawn line. These settle the caption's slope:
  0.01 per year, as the page image shows, not the text layer's 0.1 (q_fig_pass_settles).
