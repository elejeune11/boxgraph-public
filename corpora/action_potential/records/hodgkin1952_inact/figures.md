# Figures of hodgkin1952_inact

Every plotted figure is read with calibrated code (`figures/*.py`), rendered at 900 dpi from the PDF;
each reading was checked on its overlay in `figwork/`. Error bars: none in any figure.

- Figs. 1, 2 (p. 2, 3): membrane current records with the voltage protocol drawn beside them. No
  values to read beyond the current calibrations in the captions, which are text. Left out.
- Fig. 3 (p. 4): relative sodium current in the test pulse against the conditioning-step duration,
  four curves (V1 = +31, +16, -8, -29 mV, axon 38). Read: `fig3_V31_points`, `fig3_V16_points`,
  `fig3_Vm8_points`, `fig3_Vm29_points` (the open circles, 6 + 5 + 5 + 4) and `fig3_V31_curve`,
  `fig3_V16_curve`, `fig3_Vm8_curve`, `fig3_Vm29_curve` (the smooth curves at 5-7 durations each
  clear of circles, arrows, labels and ticks). Calibration (`figures/_fig3.py`): both axes located as
  sheared lines through their run middles; y from the abscissa (0) and the ticks 0.5, 1.0, 1.5, 2.0,
  misfit 10.1 px (= 0.009; the printed ticks are unevenly spaced, 574-603 px per 0.5), carried into
  every interval; x from the axes' crossing (0) and the ticks 5-25 msec, misfit 3.8 px. Circles are
  the white holes of their rings, assigned to the curve passing nearest in their column; curves are
  identified by their order at 18 msec (top to bottom +31, +16, -8, -29, as labelled). Left out: the
  circle at t = 0 shared by all four curves (the normalization) and the four 't = infinity' circles
  in a column right of the axis, which have no abscissa; the inset (a drawing). Compared with the
  caption's expression with Table 1's h and tau_h for axon 38 (model `time_course_fig3`, y_inf =
  h(V1)/h(0)): the +31 and -29 mV curves are reproduced; the -8 mV curve is not (end level 0.61
  against 0.74; question `q_fig3_m8_end_level`), nor the +16 mV curve after 6 msec (0.01-0.03 above;
  `q_fig3_p16_curve`). The circles are compared as fit quality.
- Fig. 4 (p. 4): membrane potential and current records for nine conditioning potentials. No values
  beyond the caption's calibrations. Left out; Fig. 5 is the plot made from these records.
- Fig. 5 (p. 5): steady-state h against V, axon 38. Read: `fig5_points` (the nine circles, right-hand
  h scale) and `fig5_curve` (the Eq. 1 curve at ten potentials clear of the circles and dashed
  lines); calibration in `figures/_fig5.py` against the abscissa (h = 0), the right-hand h ticks
  0.1-0.9 and the eleven V ticks -50 to +50 mV, h-scale misfit 4.3 px. Compared with Eq. 1 at the caption's V_h = -2.5 mV: the curve
  as reproduction, the circles as fit quality. The circles agree with Table 1's h* row for axon 38
  within 0.01, except the one at +0.7 mV (0.61 against the printed 0.59 at 0 mV; noted in
  `q_figures_now_read`).
- Fig. 5 (p. 5), second reading `fig5_points_second` (request of the same name; it measures the reading
  band and has no datum): the nine open circles again, on the h scale, with its own crop and code
  (`figures/fig5_points_second.py`). Each circle is the centroid of its white hole. h from the nine
  right-hand ticks 0.1-0.9, misfit 0.0010 (1.8 px); the abscissa (0) and the upper dashed line (1.0),
  not fitted, fall within 0.0012 (about 2 px) of the scale. V from the eleven ticks -50 to +50 mV,
  misfit 0.27 mV (4.8 px; the ticks are unevenly spaced). Circles are carried to the axes along the
  measured slopes of the drawn horizontals and verticals. Intervals about 0.002 in h, 0.3 mV in V.
  Its reader did not open the first reading's code, values or overlay, but while reading this file for
  its layout saw part of the bullet above (which ticks were fitted, their misfit, and the circle at
  +0.7 mV, 0.61); none of it was used.
- Fig. 6 (p. 7): current records of the two-pulse experiment (axon 31). No values beyond the caption's
  calibration. Left out; Fig. 7 is the plot made from these records.
- Fig. 7 (p. 8): sodium current in the second pulse against the interval, axon 31 at 4.5 degC. Read:
  `fig7_points` (six open circles; the reference circle on the dashed 1.0 line, at an arbitrary
  abscissa, left out) and `fig7_curve` (the curve 1 - 0.63 exp(-t/12 msec) at six intervals); axes
  fitted as sheared lines in `figures/_fig7.py`, y misfit 5.1 px. Compared with the caption's
  expression (model `recovery_fig7`): the curve as reproduction, the circles as fit quality.

The earlier question `q_figures_not_read` (figures not digitized) is answered by these readings; see
`q_figures_now_read`.
