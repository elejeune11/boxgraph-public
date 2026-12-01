# Figures of harland2011

All plotted panels are gnuplot vector graphics in black ink, rendered at 1200 dpi. One shared reading
module, `figures/_gp.py`, reads them; each reading's stub names only the panel's printed axis labels and
the series. A second pass added the triangles of Fig. 4 (bottom) that overlap each other or the frame,
read by `figures/_tri.py` (axes still calibrated by `_gp.py`, unchanged), and the low-modulus end of
Fig. 5 (bottom); the first pass's readings, data, runs and comparisons are unchanged. Calibration, for every panel: the plot frame is found as the longest unbroken dark lines, and
gnuplot's inward major ticks are found on both opposite sides of the frame and matched to the printed
labels. Labels printed at the frame itself are put on the frame line. The axis misfit (largest residual
of the straight-line fit) is 0.5 px (the floor) on every axis except Fig. 3 (bottom) x, at 0.7 px.
Powers of ten in axis titles (10^-4 in Fig. 3 top, 10^-3 in Fig. 4 bottom) are applied in the code, so
values are in plain units. Each reading was checked with `boxgraph figure check`, and the overlays
(`figwork/<id>.png`) were inspected: every cross sits on the curve or symbol meant.

The paper has no measurements: every plotted value is a model result (origin `predicted`).

- **Fig. 1(A)** (p. 2): a fluorescence micrograph and a sketch of the linkages. Left out: no values.
- **Fig. 1(B)** (p. 2): a schematic force-velocity curve (Eq. 1) with no numbers on either axis. Left out:
  no scale to calibrate.
- **Fig. 2(A)** (p. 6): a drawing of the model cell. Left out: no values.
- **Fig. 2(B)** (p. 6): one trajectory (position against time) and the running mean of <v_x>, <v_y>
  against the number of simulations. Neither axis has a scale except "0" and the simulation count, so the
  values cannot be read. Left out: a single random trajectory and an unscaled convergence trace.
- **Fig. 3 (top)** (p. 6): read as `fig3t_ksf` (the one curve, k_sf against E, at 15 moduli from 1 to
  17 kPa). The curve is traced column by column. Where it runs within a tick length of the frame (low E
  near the bottom line, the plateau near the top line), the column between the frame lines is searched
  for a run touching neither line, and x positions on tick columns near the top were moved off them (13
  and 17 kPa rather than 12 and 18). Datum `ksf_fig3`; run `run_ksf_fig3` (Eqs. 13-14 as printed) and
  comparison `cmp_ksf_fig3`. The reading settles the shape asked about in q_gamma and q_ksf_half: see
  q_fig3_ksf_shape (the plotted curve is Eq. 14's k_ac with gamma near 1 kPa^-1).
- **Fig. 3 (bottom)** (p. 6): read as `fig3b_Nsf` (<N_sf> against E, at the corners of the polyline,
  2 to 18 kPa). At 2 and 2.5 kPa the curve lies inside the bottom frame line and is reported as 0 with the
  line's thickness as interval; at 3 kPa it touches the line (about 0.3). Datum `Nsf_fig3`; model 2 is
  swept over it with no gradient (`run_model2_fig3`, `cmp_Nsf_fig3`). Bears on q_threshold_consistency and
  on the printed "≈ 30 fibers" at 6 kPa: see q_fig3_Nsf_6kPa.
- **Fig. 4 (top)** (p. 7): read as `fig4t_E0p1`, `fig4t_E0p5`, `fig4t_E1`, `fig4t_E5` and `fig4t_E10`, one per
  modulus (the symbols at grad E = 2.5 to 15 Pa/um; the E = 0.1 kPa square only at 2.5, its one point off
  zero). Each symbol is found by sliding a template cut from its own legend entry (fill checked for the
  half-filled circle) and is read at the centroid of its filled shape, i.e. the centre of squares and
  circles. The point at grad E = 0, where all five series overlap at zero, is left out. The E = 10 kPa
  circles are drawn over the E = 5 kPa circles at every x (q_fig4_E5_E10_overlap); the E = 5 kPa point at
  15 Pa/um is left out because the right frame line runs through it and no match clears the threshold.
  Data `v_fig4_*`; model 1 is swept over each (`run_model1_fig4_*`, `cmp_v_fig4_*`).
- **Fig. 4 (bottom)** (p. 7): three readings. `fig4b_cell_line` (the solid Cell Model line) and
  `fig4b_sf_line` (the dashed Single SF line), read between the symbols by separating the two lines in
  y; `fig4b_sf_points`, the downward triangles on the dashed line (the single-fibre results at E = 1 kPa,
  grad E = 2.5 to 15 Pa/um). Their template is the triangle at 0.0075 on the solid line, with the plot
  line through it removed. The first pass left out the upward triangles (E = 0.5 kPa) at 0.01 and 0.02,
  because one overlaps a downward triangle and the other sits on the right frame line. The second pass
  reads them (below). The circles and squares crowded near the
  origin are left out: they overlap each other and are the top panel's points. The cell-model triangles
  repeat the top panel's E = 1 kPa points. The dashed line's slope is the printed 0.68 kPa um^2 s^-1.
  Eq. 11 (printed and corrected Lambda, added <l>) is swept over the single-fibre points and line, written
  in the plotted variable grad E / E^2 (`sf_drift_eq11_g`, `sf_drift_eq11_g_corrected`). Model 1 at
  E = 1 kPa is swept over the Cell Model line (`cell_model1_g`, an added choice of modulus).
  *Second pass*: the triangles the first pass left out, and the Cell Model triangles as points, three
  readings by `figures/_tri.py`. A triangle is found from its horizontal base, which survives stars and
  frame lines: a row through the x column whose dark run ends at a base vertex (x +- w/2) and spans the
  base. Upward and downward triangles are told apart by which side of the base their sides lie on. The
  data point sits at 0.314 h from the base's outer edge, measured on the one triangle clear of every
  line (the downward one at 0.0125 on the dashed line, 75 x 60 px), from the tiny dot gnuplot draws at
  its data point. Axes are calibrated by `_gp.calibrate`, with a misfit of 0.5 px on both. Intervals are
  about +-1.3 x 10^-4 um/s.
  `fig4b_sf_up`: the upward triangles (E = 0.5 kPa) on the dashed line at 0.01 (in a star) and 0.02 (on
  the right frame line). Datum `v_fig4_sf_points_E0p5`; Eq. 11 printed and corrected is swept over it
  (`cmp_eq11_sf_up`, `cmp_eq11_corrected_sf_up`). They lie on the same line as the E = 1 kPa points: at
  0.01, 0.0070 (E = 0.5) against 0.0073 (E = 1, `fig4b_sf_points`). The single-fibre drift thus depends on
  grad E / E^2 alone, as Eq. 11 says.
  `fig4b_cell_up`: the upward triangles on the solid line at 0.01 (in a star) and 0.02 (centred on the
  top-right frame corner). Datum `v_fig4_cell_E0p5`; model 1 at E = 0.5 kPa (`cmp_v_fig4_cell_E0p5`).
  `fig4b_cell_points`: the downward triangles on the solid line, 0.0025 to 0.015. Datum
  `v_fig4_cell_points_E1`; model 1 at E = 1 kPa (`cmp_v_fig4_cell_points_E1`). These are the top panel's
  E = 0.5 and 1 kPa points replotted, and the two panels agree. Bottom against top (`fig4t_E1`): 0.0064 /
  0.0059, 0.0122 / 0.0118, 0.0194 / 0.0189, 0.0251 / 0.0246, 0.0307 / 0.0302, 0.0374 / 0.0368 um/s. For
  E = 0.5 kPa (`fig4t_E0p5`): 0.0251 / 0.0255 and 0.0497 / 0.0502. Every pair is inside the top panel's
  intervals (+-0.0017). The bottom values lie about 0.0005 higher, less than 3 px of the top panel's axis.
  No comparison is written between the panels because their x quantities differ.
  The circles and squares crowded near the origin stay out: they overlap each other and are the top
  panel's points. The overlays (`figwork/fig4b_*_up.png`, `fig4b_cell_points.png`, zoomed in
  `figwork/z_*.png`) show each cross at the centre of the triangle meant.
- **Fig. 5 (top)** (p. 7): read as `fig5t_dkdE` (the one curve, dk/dE against E, 1 to 12 kPa; at 12 kPa
  the curve lies inside the bottom frame line). Datum `dkdE_fig5`; run `run_dkdE_fig5`, comparison
  `cmp_dkdE_fig5`. Bears on q_dkdE_axis: see q_fig5_dkdE_scale.
- **Fig. 5 (bottom)** (p. 7): read as `fig5b_g0`, `fig5b_g5`, `fig5b_g10` and `fig5b_g15`. The four
  curves (solid, dashed, coarse and fine dotted) are told apart by their order in y, the legend blanked,
  at the simulated moduli 4 to 10 kPa. Left out: up to 2.5 kPa all four lie on zero, one over another; at 3 and 3.5 kPa the
  steep dotted rises break into too many pieces to group; above 10 kPa the curves touch. Data
  `v_fig5_g*`; model 2 is swept over each at its legend gradient (`run_model2_fig5_g*`, `cmp_v_fig5_g*`).
  *Second pass*: `fig5b_low`, the solid line (grad E = 0) at 1, 1.5 and 2 kPa. It is the only line visible
  below 2.5 kPa and is read as a single curve (`_gp.read_ranked` with n = 1). Misfit 0.5 px on both axes;
  the value is 0 within +-1.8 x 10^-4 um/s. Datum `v_fig5_low_g0`; model 2 without a gradient is swept over
  it (`run_model2_fig5_low_g0`, `cmp_v_fig5_low_g0`). The first pass's statement that all four curves lie
  on zero there cannot be checked from the image. The three gradient curves visibly begin at 2.5 kPa, at
  zero, and whether they are also drawn hidden under the solid line cannot be seen, so they get no datum
  below 2.5 kPa. Their start at 2.5 kPa bears on q_threshold_birth_death: see q_fig5_low_start. At 3 and
  3.5 kPa the steep rises still break into too many pieces to group, and above 10 kPa the curves touch;
  both stay out.
- **Fig. 4 (top), not read in either pass**: the point at grad E = 0, where all five series overlap at zero,
  and the E = 5 kPa point at 15 Pa/um, which lies under both an E = 10 kPa circle and the right frame line.
  The part of the symbol left visible cannot be told from the circle drawn over it.
