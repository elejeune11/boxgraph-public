# Figures of armstrong1977

Each plotted figure is read by the record's own code (`figures/*.py`) from a 1200-dpi rendering.
Axes are calibrated from the image: the axis lines are the longest dark runs, tick marks are short
strokes leaving them, and each axis is a least-squares line through (tick pixel, printed label). The
misfit (largest tick residual, px) is added to each point's centring error (3 px) in its 95% interval.
Markers are found by template matching (ring, square outline or triangle outline, with interior size
and stroke measured on the clean markers) or, for filled dots, by a morphological opening. Overlays
are in `figwork/<reading id>.png`. None of the plotted points carries error bars.

- **Fig. 1 (p. 4), Fig. 2 (p. 5), Fig. 5 (p. 7), Fig. 7 (p. 10), Fig. 9a (p. 12), Fig. 11 (p. 15)**:
  left out. These are current records (I_Na and I_g traces) with scale bars and no axes. Their fitted
  time constants are printed in Tables II, IV and V, which the record uses.
- **Fig. 3 (p. 6)**: read. `fig3_squares` (9 squares, +10 mV) and `fig3_circles` (7 circles, +50 mV):
  OFF:ON against pulse duration, return to -70 mV. The y axis uses ticks 1.0 and 0.5 and the abscissa
  as 0, with a misfit of 1.3 px. The x axis uses ticks 1-10 ms. Squares and circles are told apart by the
  shape of their enclosed interior. Data `offon_fig3_p10`, `offon_fig3_p50`. The mean at 5 ms or more is
  0.30 and 0.29, against the text's "about one-third" (`cmp_long_fig3_*`, no verdict).
- **Fig. 4a, dots (p. 7)**: left out. The OFF:ON dots sit on a time axis that has only a 2-ms scale bar, with
  no origin marked. The caption says Fig. 4b replots "the same data" on calibrated axes, and 4b is read.
- **Fig. 4a, trace (p. 7)**: read. `fig4a_INa` (datum `INa_fig4a`): the I_Na trace at 18 times from 0.4 to
  12 ms, as a fraction of its peak.
  - Ordinate: the zero tick and the ticks at -40, -120, -160 and -200, with a misfit of 2.8 px (0.2 uA/cm2);
    the -80 tick has no stroke inside the axis. The peak is 131 uA/cm2. A dot covers its lower side, so its
    row is taken from the stroke's upper edge (6 px allowed).
  - Time: the 2-ms bar gives 158 px/ms. Zero is where the trace before the step ends, since the figure
    marks none. Matching 13 of the dots to the squares of Fig. 4b puts zero within 2 px of that place, but
    gives 163 px/ms. The bar and Fig. 4b's time axis therefore differ by 3%. The reading keeps the bar and
    allows 4% of the time in each interval, plus 5 px for the zero.
  - Dots are blanked and the trace is interpolated across them. Below 0.8 ms the trace is so steep that the
    intervals are wide (about 0.4 ms: 0.25 to 0.49). Before about 0.3 ms no trace is drawn.
  - Against `fig4b_INa`: the trace peaks at 1.07 ms, the triangles at 1.09 ms. The triangles are higher than
    the trace before the peak (54 against 32 uA/cm2 at 0.35 ms). They agree with it within about 6% from 0.9
    to 1.9 ms, then fall below it by about 7 to 10 uA/cm2 from 2.3 ms on (18 against 27 at 6 ms). The trace
    levels off at 12 uA/cm2 (0.09 of the peak) at 12.5 ms. At the triangles' times from 1 ms on, a semilog fit
    of the trace gives 2.9 ms, or 2.3 ms after that level is subtracted, against 2.36 ms from the triangles.
    The triangles look like the trace less a steady level, which the paper does not say.
  - No run or comparison: `fig4b_semilog_decay` takes Fig. 4b's two curves in their own units, and no other
    model here gives a sodium current.
- **Fig. 4b (p. 7)**: read. `fig4b_INa` (16 triangles, -I_Na, left log axis) and `fig4b_offon`
  (13 squares, OFF/ON - OFF/ON(inf), right log axis). Neither log axis is consistent with its labels:
  the misfit is 102 px on the left (ticks 80 and 40 are misplaced) and 48 px on the right. The
  intervals are therefore wide (about ±12% and ±5%). See `q_fig4b_axes`. Triangles are read at the
  centre of their bounding box, with 8 px extra error for the centroid offset. Semilog fits for
  t >= 1 ms give tau_h = 2.36 ms, which agrees with Table V A's 0-mV rows. They give tau_OFF:ON = 3.5 ms,
  which agrees with neither row (`cmp_fig4b_*`, `q_fig4b_tmin`).
- **Fig. 5 (p. 7)**: left out. Two current traces and a pulse diagram.
- **Fig. 6 upper (p. 8)**: read. `fig6u_INa` (19 circles) and `fig6u_Q` (18 squares) against V_m during
  P1. The y ticks 1.0-0.2 have a misfit of 2.0 px; the x ticks -60 to 60 mV have 3.4 px. The legend key and
  the "Q" letter are excluded by the code. The square at -55 mV lies half hidden behind a circle and is
  found with an upper-half template (4 px extra error). The curves drawn by eye and the dashed scaled
  curve are not read: the paper says they were drawn by eye. The minima are 0.168 (I_Na) and 0.334 (Q,
  the lone square at +60 mV). The text gives about 18% and 44%; see `q_fig6_minima`.
- **Fig. 6 lower (p. 8)**: read. `fig6l_INa` (12 open circles, left ordinate) and `fig6l_Q` (7 filled
  dots, right ordinate) against the recovery interval. The two ordinates are calibrated separately, with
  misfits of 8.4 and 8.2 px because the hand-drawn broken axes are slightly non-linear. One open circle
  under a filled dot (8 ms) is found from its lower half. The two touching dots at 0.7 and 1 ms are
  split along x (6 px extra error). The run `run_recovery_same_course` maps Q onto the I_Na ordinate
  through the figure's 0.23/0.35 labels. The result is not reproduced at reading precision; see
  `q_fig6_recovery`. Neither curve is linked to a Table V B row: the axons are not named.
- **Fig. 7 (p. 10)**: left out. Current traces (see above). Its 0.7-ms slow OFF time constant is in the
  text and in the record.
- **Fig. 8 (p. 11)**: read. `fig8_slow` (10 filled dots) and `fig8_fast` (10 open circles, including the
  two overlapping circles at 10 ms) against pulse duration. The y ticks 1000-200 have a misfit of 5.0 px;
  the x ticks are 5, 10 and 15 ms. Exponential fits give 3.3 ms (slow) and 2.9 ms (fast), against the
  text's "about 2.8 ms" and Table V C's Se036A 2.8 and 2.7 ms (`q_fig8_fits`). This leaves
  `q_fig8_axon` open: the points do not tie Fig. 8 to Se036A.
- **Fig. 9a (p. 12)**: left out. Current traces.
- **Fig. 9b (p. 12)**: read. `fig9b_circles` (15 circles, from -70 mV) and `fig9b_squares` (14
  squares, from -140 mV). The y ticks 1.2, 0.8 and 0.4 have a misfit of 3.3 px; the x ticks run 0-10 ms.
  The legend markers beside the inset are excluded by the code. One circle at 0.5 ms is hidden under a
  square and is found from its lower half. The long-pulse means (5 ms or more) are 0.36 and 1.24,
  against "about one-third" and "about 1.2". The 10-ms square reads 1.28, near Table III's Se036A value
  of 1.30, which suggests Fig. 9 is Se036A (`q_fig9b_axon`).
- **Fig. 10a (p. 14)**: read. `fig10a_ON` (11 squares, left ordinate) and `fig10a_A` (12 circles, right
  ordinate, translated by an unstated amount). The markers are bold and overlap, and curves run through
  them. Each data marker was therefore seeded by eye and refined to its template maximum within 20 px
  (`q_fig10_seeds`). The ordinate misfits are 4.0 and 3.6 px. No model uses the A curve. The paper's
  claim that A is "not significantly different" from ON after translation is not tested.
- **Fig. 10b (p. 14)**: read. `fig10b_ON` (14 squares) and `fig10b_I` (12 circles; the circle at +20 mV
  overlaps a square and is refined within 8 px). Seeded as in 10a, with misfits of 2.0 and 4.4 px.
  Between -70 and +20 mV the I curve moves 0.35 of the ON charge, so 0.65 is immobilized. The text gives
  "about one-third" and "about two-thirds" (`cmp_span_fig10b`, `cmp_immobilized_fig10b`).
- **Fig. 11 (p. 15)**: left out. Current traces for the holding-potential ±T method.
- **Fig. 12 (p. 19)**: left out. A state diagram and a mechanical drawing, with no values.
