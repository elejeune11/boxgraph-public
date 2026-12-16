# Figures of gupta2009

- **Fig. 1** (p. 4): drawings of the seven column configurations. No values; left out.
- **Fig. 2, left panel** (p. 6): deflected shapes, amplitude a/r (horizontal) against xi = x/L (vertical),
  for H-H, C-C and C-H at a maximum deflection a/r = 5. Read with code at 700 dpi, crop
  [933, 2403, 2870, 4713]. Calibrated from the image: `find_axes` gives the axis lines and tick
  candidates; candidates on the regular grid counted from each axis line are matched to the printed
  labels (0.0-5.0 by 1.0, 0.0-1.0 by 0.1); misfit 1.7 px on a/r (one a/r unit = 340 px), 2.5 px on xi
  (0.1 = 204 px). Each curve is picked at seed rows by its order from the right and followed row by
  row; each requested xi (0.05 to 0.95 by 0.05) is read on the track of the nearest seed. Readings:
  - `fig2_HH`: open triangles with the solid ANSYS line (seeds xi = 0.3, 0.75).
  - `fig2_CC`: crosses with the ANSYS line and small diamonds (seeds xi = 0.3, 0.75).
  - `fig2_CH`: bold line with open circles and the dotted ANSYS line with filled triangles (seeds xi = 0.3, 0.75).
  The interval is half the crossing's width (line or marker) plus the calibration misfit. Below
  xi = 0.1, C-C and C-H share one run, and so do H-H and C-H at xi = 0.95. All three meet near a/r = 5
  for xi 0.45-0.6. There the reading takes the merged run, and its interval spans it (question
  q_fig2_overlap). Overlays: every cross sits on the intended curve.
- **Fig. 2, right panel** (p. 6): the same for H-G1, H-G2, C-G1 and C-G2. Same method, crop
  [3010, 2427, 5133, 4714]; misfit 1.2 px on a/r (1.0 = 364 px), 0.8 px on xi (0.1 = 200 px). The
  legend box is found as long horizontal runs inside the plot, and crossings inside it are ignored.
  Readings:
  - `fig2_HG1`: open squares with the asterisk Present line (seeds xi = 0.3, 0.75).
  - `fig2_HG2`: open circles with the dotted ANSYS line (seeds xi = 0.3, 0.6, 0.75, so that no track
    passes its crossing with H-G1 near xi = 0.67).
  - `fig2_CG1`: green filled triangles with the plus-sign Present line (seed xi = 0.3). xi = 0.45 is not
    read because the curve passes behind the legend there.
  - `fig2_CG2`: purple crosses with the diamond Present line (seed xi = 0.3). At xi = 0.7 it is merged
    with H-G1, which is flagged and given a wide interval.
  C-G1 and C-G2 share one run below xi = 0.1, and so do H-G2 and C-G2 above xi = 0.85.
- **What the figure checks.** Each reading is a datum (`shape_*_fig2`, origin predicted). Each is
  swept through `fe_mode_shape`: the paper's FE linear buckling eigenvector (the fe_slender code,
  32 elements) scaled so that max w/r = 5. Which eigenvector is plotted is a choice (q_fig2_shape).
  The Present and ANSYS curves of a pair cannot be told apart, so each reading is of the pair. The
  paper's "excellent match" with ANSYS is confirmed only to the drawn width, about 0.05 in a/r.
- **Open questions.** The figure settles none of the existing questions. In particular, the C-G1 curve
  is the plain linear mode of the printed boundary conditions, as fe_mode_shape computes it, and does
  not bear on the oscillation of the C-G1 iteration (q_cg1_oscillation).
