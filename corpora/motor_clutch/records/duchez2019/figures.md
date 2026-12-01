# Figures of duchez2019

All readings are made by this record's code: `figures/_kit.py` holds the methods (axis
calibration from tick marks, outlined and filled bars, stacked bars, notched box plots, coloured
markers, grey time series); each `figures/<reading>.py` gives only the printed tick labels and
which of the things found it reads. `figures/fig3a_fmi.py` is an unused stub (superseded by
`fig3a_gradient.py` and `fig3a_uniform.py`) and can be deleted.

Read:

- Fig. 3A: FMI on the gradient and on uniform soft and stiff gels (SE).
- Fig. 4A: FMI parallel and perpendicular on the soft, medium and stiff regions (SE). The
  perpendicular medium bar's error bar is drawn on the other side of the zero line; it is not used.
- Fig. 4B: the forward (dark) part of each stacked proportion bar.
- Fig. 4D, 8C, 8D, S4: notched box plots, read as medians at the notch waist; quartiles are in
  each reading's notes. They are medians, not means.
- Fig. 4D, 8C, 8D, S4, box statistics (second pass, `figures/_boxstats.py`): for each of the eight
  panels, four readings `<panel>_q25`, `<panel>_q75`, `<panel>_whisker_lo`, `<panel>_whisker_hi`
  (32 readings, data `speed_*` / `persistence_*`). Same y-axis calibration as the medians (ticks
  matched to the printed labels; misfit 0.0002-0.0013 in the axis unit). Quartiles are read at the
  centre of the black outline just outside the coloured fill (outline thickness measured at the
  box's quarter columns, clear of the notch); whisker ends at the centre of the cap found by
  following the dark stem away from the box. Intervals: half the outline or cap thickness + 1 px,
  plus the misfit. Every mark sits on its edge or cap in the overlays. The quartiles agree with
  those in the median readings' notes (e.g. Fig. 4D soft 0.289/0.433 against 0.290/0.432). Figs. 4
  and 8 define edges as the 25th/75th percentiles and whiskers as 99.3% of the data; Fig. S4's
  caption defines neither (the data notes say so). These bound, but do not give, the mean speed that
  `q_mean_speed` asks for: they do not settle it.
- Fig. 5A: FMI of four cancer cell lines on the three regions (SE).
- Fig. 6A-B: the parallel series (dark squares) at each hour with its error bars; the
  perpendicular series (light triangles) as markers only, because its error bars run along the
  same columns as the squares' and cannot be told apart from them. Triangle centres carry half a
  triangle height of uncertainty (some bases are hidden under the blue zero line).
- Fig. 8A, 8H: control and CK-666 bars (SE).
- Fig. S1: the red stiffness points (SD), pixels of red grouped by the x tick each point sits on,
  because the black fit line and the black fluorescence error bars cut through them.
- Fig. S2A: both stiffness profiles (SEM). At low stiffness the error bars are hidden inside the
  dots and are reported as at most the dot.
- Fig. S2B, S3: FMI bars (S3 with stippled perpendicular bars).

Left out:

- Angular-displacement polar histograms (Figs. 3B-D, 4C, 5B, 8B): bin lengths have no printed
  radial scale, so they cannot be read as numbers.
- Micrographs and representative tracks (Figs. 1A-C, 2, 8E-G).
- Fig. 6A-B perpendicular series' error bars: they run along the same columns as the parallel
  series' bars and cannot be told apart (the triangles are read as markers, above).

Read in the second pass (formerly left out):

- Fig. S1 fluorescence profile (`figs1_fluorescence`, datum `fluorescence_figs1`): the black open
  circles with their black error bars, right axis (RFU), at 225-1125 um in 75 um steps (13 points).
  Calibrated on the bottom x ticks (150-1200) and the right axis ticks (1, 0.8, ..., 0; misfit
  0.0001 RFU). Each circle is located by matching a ring template (radius ~36 px at 1200 dpi) along
  the black error-bar stem; red ink (stiffness points) is excluded by colour, and the thick fit line
  crossing the rings at 1050-1125 um does not shift the match. Circle centres agree with the
  midpoints of the error-bar caps within 0.002 RFU; the interval is 5 px (0.002 RFU). Error bars
  are recorded as `unstated` (the caption gives SD only for the red points). Values lie between
  0.70 and 0.81 RFU along the whole gradient.
- Fig. 7's heat maps are not read as colours: the coefficients printed in their cells are recorded
  as printed values.
