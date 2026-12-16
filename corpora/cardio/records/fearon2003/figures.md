# Figures of fearon2003

The article (PDF pp. 1-4) has two figures, both on p. 3; both plot data and both are read with
calibrated code (`figures.yaml`, `figures/`). Both panels are raster images embedded in the PDF,
rendered at 1200 dpi (one image pixel is about 4 x 4 page pixels in Fig. 1, 8 x 8 in Fig. 2).

- **Fig. 1 (p. 3), IMR against TMR, 61 paired measurements, with the regression line**: read.
  - `fig1_points` (datum `fig1_imr_vs_tmr`, measured): every marker. Calibrated on the 11 labelled x ticks
    (0 to 2 by 0.2) and the 8 labelled y ticks (0 to 70 by 10), found as the longer ink runs outside the
    axes; misfit 5.7 px on x (0.009 mmHg min/mL) and 2.5 px on y (0.10 U), set by the raster blocks.
    Markers are the ink left after opening with a disk of a quarter of the marker diameter (removes the
    line and the r/p text); fused blobs are split by greedy placement of marker-sized disks. 58 of 61
    markers are found: three are hidden behind others in the cluster at TMR 0.35-0.55, IMR 9-15
    (q_fig1_hidden_markers). Intervals: one image pixel + misfit for a lone marker, a quarter diameter +
    misfit for one split from a fused blob. Checked on the overlay, including a zoom on the dense cluster.
  - `fig1_line` (datum `fig1_regression`, fitted): the regression line at TMR 0.05, 0.2, 1.1, 1.4, 1.85,
    1.95, where it is clear of markers and of the r/p text (1.7 was dropped: the text is in that column).
  - Checks: `run_fig1_r` recomputes Pearson r from the read markers against the text's r = 0.54
    (`cmp_fig1_r`); `run_fig1_line` fits the least-squares line to the read markers and compares it with
    the plotted line (`cmp_fig1_line`). The fitted line is expected to miss slightly because of the three
    hidden markers (q_fig1_hidden_markers). The figure answers q_figures_not_read for Fig. 1: r can now be
    recomputed. It cannot settle q_tmr_normal_total, because the markers do not show which group each
    pair belongs to.
- **Fig. 2 (p. 3), % change in IMR (black) and TMR (grey) after disruption, total group / stenosis
  absent / stenosis present, with upper SD bars**: read.
  - `fig2_imr` (datum `fig2_imr_pct`) and `fig2_tmr` (datum `fig2_tmr_pct`), both measured; x is the
    group index (1 total, 2 stenosis absent, 3 stenosis present; new quantity `group_index`). Calibrated
    on the 7 labelled y ticks (0 to 300 by 50); misfit 4.7 px (0.8 %). Bars are found as black and grey
    fill runs just above the x axis; the value is the middle of the top border. The upper error bar is
    followed up its stem to the cap; the lower end is hidden in the bar and is taken as the mirror.
    Error bars are SD (Methods: "mean±SD").
  - Checks: `run_fig2_imr` and `run_fig2_tmr` put the text's six % changes at the bar positions, compared
    with the bars (`cmp_fig2_imr`, `cmp_fig2_tmr`, consistency). The bar heights agree with the text,
    so the inconsistency in q_pct_weights (the total-group IMR % change of 147 cannot be a weighted
    mean of 166 and 141 with the weights TMR needs) is not a misprint between text and figure: the
    figure draws the same 147. The error bars, however, are all shorter than the printed SDs
    (q_fig2_sd_bars).
