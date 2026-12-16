# Figures of secomb2004

- **Fig. 1** (p. 4): r0 F(s) against s/r0, two black curves. **Read** with code, at 1200 dpi
  (crop [1200, 800, 4840, 3600], plot box about 3150 x 2100 px), at s/r0 = -2.5 ... -0.1
  (12 positions, left half only: the curves are even in s and the right half carries the
  "circumference" arrow across the curves). Calibration from the image: the axis lines are the
  longest dark column and row; the tick marks just outside them are matched to the printed labels
  0.0-0.6 (y) and -6...6 step 2 (x) and fitted with a line; misfit 0.0004 in y and 0.005 in s/r0.
  In each column the dark runs inside the box are taken from the bottom: the lowest is the
  circumference curve, the next the centerline curve (labels and arrows lie above both at the
  positions read). Intervals: the run's vertical extent (line thickness, widening where the line
  is steep) plus the calibration misfits.
  - `fig1_centerline` (datum `kernel_centerline_fig1`): the centerline-source curve, compared with
    Eq. 14 through `kernel_profile` (`cmp_kernel_centerline_fig1`).
  - `fig1_ring` (datum `kernel_ring_fig1`): the circumference-source curve, i.e. the distributed
    term of Eq. 13 (the delta function of weight 1/2 is not drawn, per the caption), compared through
    `kernel_profile` (`cmp_kernel_ring_fig1`).
  - Left out: s/r0 <= -3, where the two curves touch within a line width and cannot be told apart;
    the cusp of the circumference curve at s = 0 (a logarithmic singularity truncated near 0.4 by the
    plotting).
  - These readings settle question `q_fig1_not_read`: Fig. 1 is now read and compared with the
    model. Checked by hand against the readings: Eq. 14 gives 0.0256, 0.177, 0.400, 0.493 at
    s/r0 = -2.5, -1, -0.4, -0.1 (read 0.0257, 0.178, 0.401, 0.493), and the distributed term of
    Eq. 13 gives 0.0182, 0.0768, 0.155, 0.269 (read 0.0183, 0.0765, 0.156, 0.276).
- **Fig. 2** (p. 7): drawings of the three network geometries. No values to read.
- **Fig. 3** (p. 9): contour maps of PO2 in single planar slices (panels A-H), from the network
  simulations. Left out: each panel is a two-dimensional field shown as colour bands 5 mmHg wide,
  so a position gives only a band, not a value with an interval; no curve or point series to read,
  and the network geometries needed to produce these fields are not printed (`greens_network` is
  not runnable, `q_network_not_runnable`).
