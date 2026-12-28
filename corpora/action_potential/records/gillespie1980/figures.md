# Figures of gillespie1980

All 14 figures were read on 2026-12-23 by the record's own code: one file per reading in `figures/`, on
`_common.py` (method) and `_panels.py` (crops, tick labels, seeds). Pages are rendered at 1200 dpi from
600-dpi bilevel scans.

- **Axes.** The axis line is fitted to the ink, ticks are the strokes that leave it, and each axis is a
  least-squares line (on the logarithm for log ordinates) through tick position and printed label. A point is
  carried to each axis parallel to the other one, which allows for slightly rotated panels. "Misfit" below is
  the largest tick residual, ordinate / abscissa, in px (1 px = 0.02 mm on the page). An axis with two ticks
  shows no misfit and is given 3 px.
- **Points.** Circles are found by a ring, disc or half-disc template, and the circles of a cluster are then
  moved together until they reproduce the ink. Abscissae are as read, so a point at zero may read slightly
  negative. Seeds from the page image say only where overlapping circles are looked for.
- **Intervals** (95%): centring 3 px (5 or 8 px where circles overlap) plus the ordinate misfit, combined with
  the abscissa error times the local slope.
- **Sign.** Ordinates are printed with a minus sign. They are read as magnitudes for `peak_sodium_current` and
  `current_above_final` (as the legends print them) and with their sign for the current records.
- No plotted point carries an error bar.
- Potentials are as printed. The paper does not say whether a junction potential was corrected.

## Panel by panel

- **Fig. 1 (p. 3)**: read. `fig1A_trace`, `fig1B_trace`, `fig1C_trace` (during the pulse) and `fig1A_tail`,
  `fig1B_tail`, `fig1C_tail` (after it), at the centre of the stroke. Each trace has its own 3-msec bar, whose
  left end is taken as the start of the pulse; the ordinate serves all three (misfit 4.3). Not read before
  0.4 msec, where the trace is almost vertical. The peaks read about 441, 434 and 421 uA/cm2 against the
  printed 459.5, 451.9 and 441.7 (`q_fig1_scale`).
- **Fig. 2A, B (p. 3)**: read. `fig2A_points` (11 circles, misfit 1.5 / 1.4) and `fig2B_points` (10 circles;
  two ordinate ticks). 5 msec gap.
- **Fig. 2C, D (p. 3)**: read. `fig2C_points` (11, misfit 1.5 / 2.3) and `fig2D_points` (10, misfit 0.3 / 0.4).
  No gap. In D the points at 0 and 200 usec read 423.9 and 424.3, against 424.2 in the text for both.
- **Fig. 3A (p. 4)**: read in part. `fig3A_points` (8 circles, misfit 1.8 / 0.7): the first, the one at 2 msec and
  all later ones. The circles between them merge into one black band. Their number cannot be seen, so they are
  left out, and a second reading of this scan would not recover them.
- **Fig. 3B (p. 4)**: read. `fig3B_points` (11, misfit 2.1 / 0.8). The first five overlap. The text's "additional
  points" at 100 to 400 usec are not plotted.
- **Fig. 3C, D (p. 4)**: read. `fig3C_points` (19, misfit 2.6 / 0.8) and `fig3D_points` (21, misfit 1.2 / 2.4): the
  calculated points. The early ones overlap; in D those between 0.2 and 1 msec show only slivers of their interiors.
- **Fig. 4A (p. 5)**: read. `fig4A_a`, `fig4A_b` (records during the test pulse) and `fig4A_tail`, by a line
  through the dots in a short window (misfit 1.8 / 2.2). Not read from 1.0 to 1.7 msec, where a and b cross, and
  the part of b before the test pulse is not read. b peaks at 399 (printed 398.1). The peak of a lies in the
  unread part. a and b cannot be told apart in the tail.
- **Fig. 4B (p. 5)**: read. `fig4B_a`, `fig4B_b`, `fig4B_tail` (misfit 1.8 / 4.4). The peaks read 447 and 467, as
  printed (448, 467). The conditioning part of b is not read. No model of the record gives the tail.
- **Fig. 5A (p. 6)**: read. `fig5A_filled`, `fig5A_open` (7 each, misfit 1.4 / 0.0).
- **Fig. 5B (p. 6)**: read. `fig5B_filled`, `fig5B_open` (7 each, misfit 1.6 / 0.0).
- **Fig. 5C (p. 6)**: read. `fig5C_filled`, `fig5C_open` (8 each, misfit 1.4 / 1.3). It answers what
  `q_fig5C_scale` asks of the reading; see `q_fig5C_read`.
- **Fig. 5D (p. 6)**: read. `fig5D_filled`, `fig5D_open` (8 each, misfit 0.5 / 0.0). See `q_fig5D_read`.
- **Fig. 6 (p. 7)**: read. `fig6_lower` (10 dots, lower scale, misfit 3.4 / 2.5) and `fig6_upper` (12 dots, upper
  scale, misfit 3.4 / 1.5). The first dot is shared by the two series.
- **Fig. 7A, B (p. 9)**: read. `fig7A_points` (17, misfit 1.3 / 1.5) and `fig7B_points` (16, misfit 0.7 / 1.9). The
  abscissa is broken after 15 msec: the last point is given the label under it, 45. In A the points lie below
  the drawn curve from 0.6 to 10 msec, by up to 14% at 3 to 4 msec.
- **Fig. 8A, B (p. 10)**: read. `fig8A_points` (22, misfit 2.3 / 1.3) and `fig8B_points` (17, misfit 1.3 / 1.5). The last
  point is given the label under it, 30, beyond the axis break. These settle `q_fig8_sign`; see `q_fig8_read`.
- **Fig. 9 (p. 11)**: read. `fig9_trace` (the 1 msec pulse) and `fig9_tail`, by a line through the dots (misfit
  2.3 / 4.9). The dotted zero line is kept out. Just before 1 msec and up to 1.3 msec the dots are too few and
  steep. The tail reads -73 at 1.3 msec and -31 uA/cm2 at 3 msec, 2.0 msec after the pulse; the text gives -70
  and half of it.
- **Fig. 10A, B (p. 12)**: peaks read. `fig10A_peaks`, `fig10A_last` (the last control) and `fig10B_peaks`: the
  lowest point of a parabola through the dots about each peak (misfit 0.7 and 1.8, ordinate), at the duration
  printed under each record. The control falls from 154.5 to 151.2 over the series. The time courses are left
  out: the figure has no time bar, and the legend gives the length of a record only as "3.5-4.5 msec".
- **Fig. 11 (p. 13)**: read record by record, `fig11_trace1` to `fig11_trace7` (ordinate misfit 2.8). There is no
  time bar: zero and scale come from the legend (`q_fig11_time`). The peaks are printed and were already in the
  record; the traces read 1 to 6 uA/cm2 larger from the zero of the ordinate.
- **Fig. 12A (p. 13)**: read. `fig12A_points` (8 circles, misfit 2.5 / 1.2). The circle at 50 usec is hidden between
  those at 0 and 100 usec and is left out. The points at 100 and 250 usec read 0.714 and 0.708 (text 0.713, 0.705).
- **Fig. 12B (p. 13)**: read. `fig12B_points` (9 circles, misfit 2.0 / 1.4). The first three overlap almost fully.
- **Fig. 13A (p. 15)**: read. `fig13A_trace` at 24 times (misfit 2.0 / 5.9). No fitted curve is drawn in it.
- **Fig. 13B (p. 15)**: read. `fig13B_points` (47 dots, 0 to 1000 usec) and `fig13B_baseline` (8 dots before the
  pulse), misfit 2.0 / 5.1. The dots at 0 and 50 usec are strays of the capacity transient. From 72 to 160 usec
  the current stays at or above the baseline (-1 to -5 uA/cm2), as the text says of 50 to 100 usec (p. 18); it
  leaves the baseline for good near 260 usec.
- **Fig. 14 (p. 16)**: read. `fig14_200us` (8 open circles), `fig14_1ms` (10 filled), `fig14_7ms` (10 half-filled),
  misfit 2.9 / 2.4. The last point of each is given the label under it, 30, beyond the axis break. Four of the
  values the text prints lie within the intervals (0.987, 0.978, 0.184 at 100 usec; 0.830 at 1 msec), and 0.994 at
  30 msec lies just outside (0.991, up to 0.9936). The open circle at 1 msec, which overlaps its neighbour, reads 0.982
  against 0.979. The points at 0.1 and 0.3 msec after 1 and 7 msec pulses lie well above the drawn curves: the
  "dip" of p. 17.
- **Pulse diagrams** (insets of Figs. 2 to 10, 12 and 14): no values to read beyond the printed potentials.

## What the readings test

- The straight lines of Figs. 2, 3 and 6 are tested through `semilog_line`. The legends print the slope only, so
  the intercept is fitted and the verdict is on the shape.
- The calculations of Figs. 3C, D, 4B and 5C are tested point by point (`hh_above_final`, `hh_two_pulse_trace`,
  `hh_two_pulse`). All miss by a scale factor (`q_scale_by_panel`).
- The eye-read values (ids ending in `_eye`) are kept. The readings replace them.
