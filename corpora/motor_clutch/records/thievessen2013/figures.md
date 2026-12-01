# Figures of thievessen2013

Figure pass of 2026-11-28. Every plot of data is now read with calibrated code (`figures.yaml`, code in
`figures/`), except where a bullet below says why not. The printed box-plot means recorded by the first
reading and the audit (Figs. 1 C, E, G; 2 E; 4 C-E; 5 C, D, F, G, I; 6 C, D; 7 B-E; 8 B, C, F; S1 D, F; S4 C)
are kept unchanged; the readings add what only the figures show.

All panels are raster images embedded in the PDF at about 300 dpi; they are rendered at 1500 dpi (one source
pixel = 5 px), and every interval includes one source pixel plus the calibration misfit.

## Shared reading code

- `_box.py` (box plots): y axis = the longest dark vertical line; its outward ticks matched to the printed
  labels by their spacing (a faint tick leaves a gap, it does not shift the labels); straight-line fit, misfit
  = worst tick residual. Boxes = groups of horizontal lines with dark sides; top band = upper quartile, bottom
  band = lower quartile, a band between = centre line; a box whose bottom lies on the x axis takes the axis as
  its lower edge. Whiskers = the dark (not red) stem followed out from the box, to its cap or last row. Each
  box is one reading with x = statistic (1 lower whisker end, 2 lower quartile, 3 centre line, 4 upper
  quartile, 5 upper whisker end). Only Fig. S2 B's legend says the centre line is the median (q_box_center);
  the printed means are not drawn.
- `_bind.py` (Fig. 3 C): both axes calibrated from their ticks; points = colour blobs that survive an
  opening with a disk larger than a line, SEM ends followed in the bar's own colour to their caps (a hidden
  end is mirrored, and the note says so); curves read column by column in the curve's colour, away from the
  anti-aliased edges of the black and red lines.
- `_bars.py` (Fig. 3 E, G): y axis as `_box.py`; a bar = columns of its fill colour that reach the x axis
  (legend swatches do not); top read at 25% and 75% of its width; error bar = dark stem above, to its cap;
  the lower end, hidden in the bar, is mirrored.
- `_line.py` (Fig. 8 B, E): both axes from ticks; scatter markers removed by an opening; the regression line
  found by a seeded RANSAC line fit and then read column by column.

## Panels

- Fig. 1 A, B, D, F; 2 A, B; 3 A, B, D, F; 4 A, B; 5 A, E, H; 6 A; 7 A; 8 A, D, G; S1 A-C; S2 A; S3; S4 A;
  S5 A images: left out, micrographs, kymographs, flow/speed and traction maps, blots/gels and drawings, no
  values to read.
- Fig. 1 C: read, `fig1c_lp_ctrl`, `fig1c_lp_ko`, `fig1c_lm_ctrl`, `fig1c_lm_ko` (four boxes, y misfit
  0.005 um/min).
- Fig. 1 E: read, `fig1e_nasc_ctrl`, `_nasc_ko`, `_mature_ko`, `_lp_out_ctrl`, `_lp_out_ko`,
  `_lm_out_ctrl`, `_lm_out_ko` (labels every 0.5 um/min; misfit 0.004). The control "mature FA" box is about
  2 source pixels between its edges and is not found as a box: not read. Several lower whiskers run to the
  axis (about 0).
- Fig. 1 G: read, `fig1g_ctrl`, `fig1g_ko` (traction stress in AU; misfit 0.2 AU).
- Fig. 2 C, D: left out. Mean line-scan intensities in arbitrary units, normalised per curve: 2 C has four
  noisy curves that cross repeatedly; 2 D is a schematic-like pair of curves whose only quantitative content,
  the width at half maximum, is what Fig. 2 E plots and is read there.
- Fig. 2 E: read, `fig2e_ctrl`, `fig2e_ko` (the 5.5 tick is faint and matched by spacing; misfit 0.01 um).
- Fig. 3 C: read. Points with SEM bars: `fig3c_wt_ipaa_pts` (7 points), `fig3c_dab_ipaa_pts`, `fig3c_wt_pts`,
  `fig3c_dab_pts` (4 points each; the points at 0 uM lie on the axes and are not read). Fitted curves:
  `fig3c_wt_ipaa_fit`, `fig3c_dab_ipaa_fit`, `fig3c_wt_fit`, `fig3c_dab_fit` at 10 actin concentrations
  between the markers. Misfit 0.09% (y), 0.08 uM (x). Caveat: for the WT + IpaA points at 1 and 2.5 uM the
  steep fitted curve crosses the SEM bar, so the lower end at 1 uM (19.1%) and the upper end at 2.5 uM (31.8%)
  run on into the curve and overstate the bar by about 1-2%.
  **What it settles (q_kd_swapped, q_kd_curve_check):** refitting B = Bmax A/(Kd + A) to the drawn curves
  (model kd_from_curve, tested directly on the readings) gives Kd 1.16 uM (Bmax 46%) for the WT + IpaA curve
  and 10.7 uM (Bmax 46%) for the dAB + IpaA curve. The text prints 12 ± 2 uM for WT and 1.4 ± 0.2 uM for dAB:
  each curve is near the value the text assigns to the other construct, and far from its own (factor 10).
  The build's verdicts are in cmp_kd_fit_*_swapped and cmp_kd_fit_*_as_printed. A fit to the read WT + IpaA
  points gives 1.17 uM too. The dAB + IpaA points
  alone do not support the drawn red curve: they plateau at about 27% from 10 uM on, a fit to them gives
  Kd about 2.7 uM, and the curve runs 7% above the 30 uM point and 6% below the 10 uM point; how the drawn
  dAB fit was obtained (more data, a shared Bmax?) is not stated.
- Fig. 3 E: read, `fig3e_bars` (four bars; SD bars on the dAB bars only, n = 1 for WT; lower ends mirrored).
- Fig. 3 G: read, `fig3g_bars` (six bars at 30 uM actin; the 0 uM bars have no height; the PA - IpaA bar
  shows no error bar; SEM).
- Fig. 4 C, D, E: read, `fig4c_*`, `fig4d_*`, `fig4e_*` (five boxes each; misfits 0.004, 0.003, 0.009).
- Fig. 5 B; 6 B; S4 B; S5 A line scans: left out. Mean (or single) intensity profiles in arbitrary units with
  three or four noisy curves that cross repeatedly, no printed value they are compared with, and no
  defined point to read other than by eye.
- Fig. 5 C: read, `fig5c_ctrl`, `fig5c_ko`.
- Fig. 5 D: read, `fig5d_nasc_ctrl`, `_nasc_ko`, `_mid_ctrl`, `_mid_ko`. The two large-FA boxes (about 1 and
  2 source pixels between edges) are left out: their lines merge.
- Fig. 5 F: read, `fig5f_ctrl`, `fig5f_ko` (the 2 tick is faint and matched by spacing).
- Fig. 5 G: read, `fig5g_ko`; `fig5g_ctrl` without its centre line (the box sits on the axis, 0 to about 0.9%,
  and its centre line cannot be told from an edge).
- Fig. 5 I: read, `fig5i_ctrl`, `fig5i_ko` (the Vcl-KO box has no upper whisker: x 5 = the box top).
- Fig. 6 C: read, `fig6c_*` (six boxes).
- Fig. 6 D: read, `fig6d_nasc_*` (6), `fig6d_mid_*` (6), `fig6d_large_*` (5; the WT large-FA box is too flat to
  be found). Labels every 10% (ticks every 10, labelled every 20); misfit 0.2%.
- Fig. 7 B, D, E: read, `fig7b_*`, `fig7d_*`, `fig7e_*`.
- Fig. 7 C: read, `fig7c_*`; the WT and PA boxes sit on the x axis (lower quartile = lower whisker = 0); the WT
  centre line cannot be told from an edge and is not read.
- Fig. 8 B: read the two drawn regression lines, `fig8b_ko_line` (red) and `fig8b_ctrl_line` (black), away from
  the markers, and compared with the equations printed in the panel through growth_flow_line
  (cmp_fig8b_*_line). The 85 + 102 points overlap in a dense cluster below 0.4 um/min and are not read one by
  one.
- Fig. 8 C, F: read, `fig8c_*`, `fig8f_*`.
- Fig. 8 E: the regression line of each of the five panels read (`fig8e_*_line`) and compared with its printed
  equation (cmp_fig8e_*_line). The equations were re-read on 1200-dpi renderings: .455x + .059 (settles
  q_fig8e_ko_intercept_digit: .059), .435x + .026, .524x - 8E-05 and .530x - .030 as recorded, but the dAB
  panel prints **.445x** + .032, not .448 (q_fig8e_dab_slope; new datum slope_dab_fig8e_hires, used for the
  dAB line). The 22-41 points per panel cluster and overlap and are not read one by one.
- Fig. S1 D, F: read, `figs1d_*`, `figs1f_*`. Fig. S1 E (single cell tracks): left out, single random
  trajectories.
- Fig. S2 B: left out. Six panels of 15-17 boxes each for three representative single cells per genotype,
  each box about 20 source pixels wide with lines 1-2 source pixels apart at the bottom of the scale; the
  caption calls them representative distributions, like single trajectories, and no reading would be
  checkable against anything printed.
- Fig. S4 C: read, `figs4c_*` (15 boxes, five size classes x three conditions; the dark-filled boxes need a
  lower line contrast, 12; the two legend swatches found as boxes are skipped).
- Fig. S5 B: read, `figs5b_bars`: the top of the grey (lowest) segment of each stacked bar, where the grey
  ends (`_bars.py`, "segment"; misfit 0.2%). It gives about 93.8, 91.2, 94.2 and 95.6% against the 93.9, 91.3,
  94.4 and 95.9% printed in the caption (coloc_*_figs5b): the bars draw the printed values. The purple and
  green segments above (1-5% high, a few source pixels) are not read.
- Fig. S5 C: not read. Four scatter plots of growth rate measured in two channels, 24-31 overlapping points
  each, with printed regression equations (y = 1.001x + 0 etc.) that the record does not enter; a check of
  the paired measurements against each other would need the individual points, which overlap.
