# Figures of morris2021

Figure pass of 2026-12-02. The first reading digitized no figure (page rendering was refused then;
q_figures_not_read). This pass reads every figure that plots data with calibrated code (`mode: code`, shared code in
`figures/_fig3.py` and `figures/_fig4.py`, one small wrapper per reading naming its tick labels), and records the
printed numbers shown inside the Fig. 1 and Fig. 5 screenshots. Figs. 3 and 4 are rasters embedded at about 150 dpi:
rendered at 1200 dpi one source pixel is 8 page pixels, so a higher dpi adds no detail; every interval is at least
half a source pixel wide. Calibration is from the tick marks found in the image, fitted by a straight line; the
misfit is 0 px on every axis except Fig. 3B/3D x (2.4 px) and Fig. 4B and 4E y (1.6 and 2.0 px).

- **Graphical abstract (p. 2), Fig. 2 (p. 4)**: drawings and photographs, no values: left out.
- **Fig. 1 (p. 4)**: a diagram, but its pressure-wire display prints Pd 91, Pa 125, Pd/Pa 0.73, FFR 0.73 (HR 72),
  read on a 600 dpi render (figwork/f1.png) and recorded as printed values (`f1_*`), not as a figure reading.
  FFR and Pd/Pa from models `ffr` and `pd_pa` (91/125 = 0.728) reproduce both (cmp_f1_*). This settles q_fig1_values.
- **Fig. 3A-D (p. 5)**, Bland-Altman plots (A: Q_CFD all flows, B: Q_CFD Re <= 500, C: Q_Dop all, D: Q_Dop Re <= 500):
  - lines: `fig3a_lines` ... `fig3d_lines`, the three horizontal lines (rows covering over 35% of the plot width),
    indexed -1 (lower limit), 0 (bias), +1 (upper limit). Model `ba_line_level` (bias + k x half-width, from the
    captions' bias and ±half-width) reproduces all twelve lines (cmp_fig3*_lines): e.g. A read -4.64 / 2.08 / 8.81
    against 2.08 ± 6.75; D read -36.19 / -8.33 / 20.00 against -8.34 ± 28.1.
  - points: `fig3a_points` ... `fig3d_points`, every dot (lines removed by a vertical opening just longer than the
    thickest line; fused dots split by size; a dot touching a line placed half a dot in from its outer edge). Found
    63 / 70 (A), 34 / 35 (B), 65 / 70 (C), 34 / 35 (D): the missing ones overlap other dots. The same points are
    printed in Tables S2-S3 (s2_*, s3_*), so the readings are recorded as data (`fig3*_points_read`, origin derived)
    without a comparison: several dots share an x within a dot width, and matching a dot to a table row would need
    the table's own y. Checked on the overlays: every magenta mark is on a dot.
- **Fig. 4A-E (p. 6)**, pressure drop against flow, models 1-5. Each point is an "I" error bar on a polyline; the
  black experimental points (mean of three, bars max-min) are drawn first and the grey CFD points over them.
  Points are found where the curve's ink is taller than the local line (the caps widen it); a point's value is
  where the joining line crosses its column; bar ends are the cap centres. Table S4 (p. 18, now recorded as
  `s4_m*_exp` and `s4_m*_cfd`) prints the plotted data, so each reading is compared with it, through the lookup
  models `s4_exp_at` / `s4_cfd_at` at the positions read:
  - `fig4*_exp` (datum `fig4*_exp_dp`, measured, error_bars range): pressure drop at the nominal flows. Found 14, 14,
    10, 12, 9 of 14 (A-E); the others (bar no taller than the line, or under the grey ink) are left out of `at`.
    All reproduce Table S4 within the plotted bars (cmp_fig4*_exp_vs_s4).
  - `fig4*_cfd` (datum `fig4*_cfd_q`, origin run): the flow of the grey point at each Table S4 CFD pressure (x is
    that pressure, y the flow read on the image's x axis). Found 12, 14, 11, 11, 5 of 14. Reproduced except three
    points that come out close (model 2 at 19.0, model 4 at 16.7, model 5 at 13.7 mmHg; q_fig4_reading_gaps). In
    panel E the grey glyphs lie on the black ones and are mostly lost with the black rims; three matches there
    (6.0, 7.3, 10.3 mmHg) fell on the bare line between glyphs on the overlay and were removed from `at`.
  - `fig4*_re500` (datum `fig4*_re500_q`): the flow of the vertical dashed line, which the caption puts at
    Re = 500 (indexed by Re = 500): 117.1, 110.1, 89.3, 145.9, 125.1 mL/min. Model `flow_at_reynolds` (Re = rho V D /
    mu solved for Q, Table S1 diameters, Fig. 2 fluid) gives 103.7, 97.6, 89.9, 129.6, 126.5: models 3 and 5
    reproduced, 1, 2 and 4 not, all three about 13% high. This bears out q_re_shading and is q_fig4_re_lines.
  - The R2 0.999 of the caption, tested on Table S4 as q_r2_table_s4 proposed (`r2_s4`): reproduced for models
    1, 2, 5 and close for 3, 4 (q_r2_table_s4_tested).
- **Fig. 5 (p. 8)**: a software screenshot whose results display prints, for one artery, Flow 33.9 / 87.3 mL/min,
  Pd/Pa 0.97, FFR 0.86, MVR 2.22 / 0.70, SR 0.07 / 0.12, CFR 2.58 (baseline / hyperaemia), read on a 1200 dpi
  render (figwork/f5.png) and recorded as printed values (`f5_*`). CFR = Q_Hyp/Q_BL (model `cfr`) and SR = MVR
  (1 - Pd/Pa)/(Pd/Pa) (model `sr_from_mvr`, from MVR = Pd/Q and SR = (Pa - Pd)/Q) reproduce (cmp_f5_*). The
  implied Pd = MVR x Q is a coronary pressure only if MVR is in mmHg·min/mL (q_fig5_mvr_unit, supporting
  q_mvr_sr_unit). The vessel dimensions box (inlet, outlet and minimum diameter, length) is too blurred to read
  digit by digit: left out. The colour-mapped artery and FFR colour bar are a drawing: left out.
- **Supplementary Fig. S1 (p. 15)**: a single transient flow trace of one patient: left out (single trajectory).
