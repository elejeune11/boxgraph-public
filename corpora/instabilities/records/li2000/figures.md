# Figures of li2000

Every plotted result of the paper (Figs. 2-6) is read by the record's own code
(`figures/_li.py`, one small file per curve) from 1200 dpi crops of the page. No figure
shows measurements: all curves are the paper's own numerical solutions, so every
comparison is `reproduction`.

How the panels are read (details in the docstring of `figures/_li.py`): the axis and
frame lines are fitted in every column/row, and the scan's tilt (up to 27 px per panel) is
removed by skew-corrected coordinates. The inward tick marks are found along both axes,
matched to the tick step of the printed labels, and fitted by least squares; the
calibration uncertainty of an axis is the larger of the tick misfit and the offset of the
axis/frame lines from where the fit puts their labels. Each curve is picked by a seed
point clear of the other curves and labels, then traced column by column (dash gaps and
crossings bridged by a straight-line prediction). A value is the centre of the stroke from
a straight line fitted to the traced points within +-15 px. The 95% interval combines half
the stroke thickness, the y calibration uncertainty and the x calibration uncertainty
times the local slope. Every overlay (`figwork/<reading id>.png`) was checked: the crosses
sit on the intended curve.

- **Fig. 1 (p. 2)**: sketch of the rod; no values. Left out.
- **Fig. 2(a) (p. 6)**, buckled shapes W(xi) of the simply supported rod, lambda = 120:
  `fig2a_tau27_40`, `fig2a_tau80_20`, `fig2a_tau168_9` (the three curves, at xi = 0.1 ...
  0.9). x: 9 ticks, misfit 3.7 px (frame at xi = 0.996, so 9 px of x uncertainty); y: 9
  ticks, misfit 3.2 px. Run with `shape_tau` (simply supported) at the printed tau
  labels: all 27 points reproduced.
- **Fig. 2(b) (p. 6)**, buckled shapes of the clamped rod, lambda = 160: `fig2b_tau80_02`,
  `fig2b_tau203_7`, `fig2b_tau417_2`. x: 8 ticks, misfit 3.8 px; y: 5 ticks, misfit
  1.2 px. All 27 points reproduced at the printed tau labels. **This settles question
  `q_fig2b_tau_labels`**: the labels are the tau at which the shapes were drawn, not
  misprinted Table 2 values (see `q_fig2b_labels_read`).
- **Fig. 3 (p. 7)**, f against tau, solid and dashed lines for lambda = 120, 160, 200: all
  six curves read (`fig3_dashed_l120`, `fig3_solid_l120`, `fig3_dashed_l160`,
  `fig3_solid_l160`, `fig3_dashed_l200`, `fig3_solid_l200`), at tau = 100 ... 375 (from 150
  where solid lambda = 160 crosses dashed lambda = 200 near tau = 100; the dashed lambda =
  120 curve leaves the box after 350). x: 7 ticks, misfit 2.7 px; y: 8 ticks, misfit
  2.2 px (y uncertainty 5.4 px from the frame offset). Below tau = 100 the solid and dashed
  families cross and bunch; not read there.
- **Fig. 4 (p. 7)**, delta against tau, same six curves: `fig4_*`, at tau = 100 ... 375
  (lambda = 120 up to 275 and 250, where they leave the box; from 150 for the crossing pair).
  x: 5 ticks, misfit 1.3 px (the y axis line sits at tau = 1.2, giving 7 px of x
  uncertainty); y: 3 ticks, misfit 2.0 px (6 px with the frame offset).
  **Figs. 3 and 4 settle which line style is which end condition**: every dashed curve is
  reproduced by the simply supported solution and every solid curve by the clamped one,
  while the legend (solid m = 0, dashed beta = 0) is not reproduced anywhere; the dashed
  curves also start at tau_cr = 9.87 and the solid ones at 39.48. Both comparisons are kept
  for each curve; the legend appears swapped (question `q_fig34_legend`).
- **Fig. 5 (p. 7)**, beta against tau for the simply supported rod, lambda = 100, 120, 160,
  200: `fig5_l100` (tau = 50 ... 300; it leaves the box near 320), `fig5_l120`,
  `fig5_l160`, `fig5_l200` (tau = 50 ... 375). x: 7 ticks, misfit 2.7 px; y: 8 ticks,
  misfit 3.9 px (one tick candidate where the curves leave the axis was dropped).
  Reproduced by `response_ss_tau` at all 30 points; lambda = 100 and 200 are checked
  nowhere else in the paper.
- **Fig. 6 (p. 7)**, m against tau for the clamped rod, same four lambda: `fig6_l100` (tau =
  100 ... 250; at 300 the curve runs into the top frame), `fig6_l120`, `fig6_l160`,
  `fig6_l200` (tau = 100 ... 375). x: 6 ticks, misfit 3.7 px; y: 7 ticks, misfit 2.5 px.
  Reproduced by `response_clamped_tau` at all 25 points. Near the onset (tau < 100 in
  Figs. 4-6, tau < 50 in Fig. 5) the curves are steep and bunched and were not read.

What the figures cannot settle: question `q_f_offset` (computed f about 0.05-0.1 % above
Table 1 and 2) is far below the reading precision (about 1 % of f), so the figures neither
confirm nor remove it. The eye-read approximate data mentioned in earlier notes do not
exist in this record (no datum was entered from the figures before this pass).
