# Figures of cole1960

Every figure with values is read by code in `figures/` (helpers `_grid.py`, `_fig2.py`,
`_fig3.py`, `_fig4.py`, `_fig5.py`, `_fig7.py`), with each reading checked on its overlay in
`figwork/`. The scans are tilted, and in Figs. 2 and 7 sheared or warped, so every calibration
follows the rules or tick marks of the image itself (see each helper's docstring). An earlier pass
read no figure (q_figures_unread); this pass answers it (q_figures_now_read).

- **Fig. 1** (p. 3): a diagram of the voltage-clamp method. No values; left out.

- **Fig. 2** (p. 4), log-log I/I_inf against t/tau, 600 dpi. Calibrated on the four vertical rules
  (frame 0.3, grid 1.0, grid 3.0, frame 10) and three horizontal rules (frame 1.0, grid 0.1,
  frame 0.01), each fitted as its own straight line because the scan is sheared; a point is
  calibrated against the rules at its own row and column, on log10 (misfit about 0.002 decade on
  both axes).
  - `fig2_points`: the filled points of the four 1956 axons (measured), found as blobs that survive
    an opening which removes the lines; touching pairs to fours are split by area. The dense band
    of overlapping points along the solid line above about 0.1 cannot be separated and is left out,
    as are points cut by the grid rules and the letters of the labels. Compared with Eq. 4
    (fit_quality, cmp_fig2_points_eq4) and with the HH fourth power, Eq. 2 (validation,
    cmp_fig2_points_eq2).
  - `fig2_hh_circles`: the open circles replotted from HH IV, Fig. 3 (measured, from_source
    ref-hh1952d), found as the holes they enclose; seven of the eight visible are read (one in the
    dense band is filled in). Compared with Eq. 4 and Eq. 2 (validation).
  - `fig2_eq4_line`, `fig2_eq2_line`: the solid (Eq. 4, power 6) and broken (Eq. 2, power 4) lines,
    followed row by row; the solid line only below 0.1, where it is clear of the points.
    Reproduction against model rise_power.

- **Fig. 3a** (p. 5), 800 dpi. Current from the five dashes left of the plot (labels 8 and 4;
  misfit about 0.03 ma/cm^2); time from the four marks under the traces (labels 1.0 and 2.0 msec;
  misfit about 0.002 msec), with the tilt the marks' tops show. `fig3a_k01` ... `fig3a_k10`: the ten
  test currents at +70 mv, counted from the left (the order of the unprinted durations,
  q_fig3a_durations), read as the time at which each crosses levels of 4.5 to 6.25 ma/cm^2, where
  all ten are apart (higher levels meet the "ma/cm^2" label). The large current during the initial
  depolarization is not read: its trace is overlaid by the starts of the test currents. Measured;
  no model in this record predicts them.

- **Fig. 3b** (p. 5), 1000 dpi, its own axes: current from five dashes (labels 8, 4; misfit about
  0.04 ma/cm^2), time from three marks under the axis (label 1.0 msec; misfit about 0.001 msec).
  - `fig3b_circles`: six of the Eq. 6 circles (t0 = 0.29, tau = 0.2 msec), found as holes; the two
    at the foot touch the records and the marks and are not found.
  - `fig3b_bundle`: the middle of the band of superposed records, circles erased, where the column
    holds one band.
  Not compared: Eq. 6 is drawn on an unprinted baseline, scale and time origin.

- **Fig. 4a** (p. 6), 1000 dpi. Current zero is the time axis; ticks are the dashes at 6, 4
  (labelled), 2 and -4 (labelled) (misfit about 0.03 ma/cm^2); time from the 2 and 3 msec marks,
  the only ones clear of the crossing traces (1.5 % of the time from 2 msec added to each interval).
  `fig4a_k01` ... `fig4a_k16`: the sixteen test currents at +46 mv, counted from the top, at 3.0 to
  3.7 msec where all sixteen are apart (earlier, near the step, the lowest ones run together at the
  foot). Their pairing with the initial potentials (-74 ... +76 mv) is presumed, not printed
  (q_fig4a_pairing). The currents during the initial depolarizations (left of 2 msec) cross one
  another and are not read. Measured.

- **Fig. 4b** (p. 6), 1000 dpi, its own axes (dashes at 4 (labelled) and 2 over the zero axis,
  misfit about 0.02 ma/cm^2; marks 0 to 4 msec, misfit about 0.003 msec). `fig4b_circles`: six of
  the Eq. 6 circles (t0 = 1.3, tau = 0.9 msec); the one on its stem at 0 is not found. Not compared,
  for the same reason as Fig. 3b. The band of superposed records is left out: the early transients
  of the shifted records and the marks for the ends of the initial steps cross it everywhere below
  3 msec.

- **Fig. 5a** (p. 7), 1000 dpi. Current from the two dashes labelled 10 and 5 ma/cm^2 (zero is not
  drawn; it follows from them); time from the 0, 0.5 and 1.0 msec marks (misfit about 0.005 msec),
  with the time axis's tilt.
  - `fig5a_m52` ... `fig5a_m212`: the seven records after 3 msec prepulses to -52 ... -212 mv, in
    the order the label leaders give, read as the time at which each crosses levels of 2.5 to 4.5
    and 7 to 7.75 ma/cm^2 (the levels between avoid the leaders). This is the Cole-Moore delay as a
    measurement; no model in this record predicts it (HH in hodgkin1952d may).
  - `fig5a_m212_half`: the time at which the -212 mv record reaches half its largest current (the
    largest current read at the end of the record). Compared with Eq. 5 for tau = 0.18 msec
    (fit_quality, cmp_fig5a_half_eq5); see q_fig5a_half_rise for how it stands against the
    0.6 x 10^-3 sec of p. 12.

- **Fig. 5b** (p. 7), 1000 dpi, one crop with panel a: panel b has no current scale and is read on
  panel a's (an allowance for the tilt across the gap is in every interval); time from its own 0.5
  and 1.0 msec marks.
  - `fig5b_circles`: thirteen Eq. 5 circles (tau = 0.18 msec). Not compared (unprinted baseline,
    I_inf and time origin).
  - `fig5b_bundle`: the middle of the band of the seven superposed records, where one band.

- **Fig. 6** (p. 8): two records at +5 mv after 10 msec prepulses to -75 and -175 mv. Left out: the
  figure has a time scale but no current scale, so no current can be read, and the shift between the
  two records cannot be stated as a quantity of the record without one.

- **Fig. 7** (p. 10), 1000 dpi, one crop for both panels (panel b shares panel a's I/I_inf axis).
  The x axis is the longest rule, followed with its tilt; panel a's y axis bows by some 30 px (the
  page is warped), so it is followed row by row and columns are shifted by its offset (a quarter of
  the shift is in every interval). y from the ticks 0.2 ... 1.0 (misfit about 0.004); x from the
  ticks 2, 4, 6, 8 (misfit about 0.006) and, in panel b, 0, 0.5, 1.0 (misfit about 0.001). Check:
  the dashed line at the 1.0 level next to panel b reads 1.0 within the misfit.
  - `fig7a_eq6_x4`, `_x6`, `_x10`, `_x15`, `_x25`: the five Eq. 6 lines, read as the t/tau at which
    each crosses I/I_inf = 0.05 ... 0.9 (levels clear of the label arrows). Reproduction against
    model eq6_time_at_level with the Table I t0/tau.
  - `fig7a_eq7_x4`, `_x6`, `_x10`, `_x15`: the Eq. 7 circles, each given to the line it lies on (a
    circle less than twice as near one line as another, at the bunched top and foot, is left out).
    Reproduction against eq7_rise with the Table I tau/tau_x.
  - `fig7b_eq8_x4`, `_x6`: the two Eq. 8 lines (circles erased) at t/tau = 0.15 ... 0.8, away from
    the labels. Reproduction against eq8_repol with the Table I n0/n_inf.
  - `fig7b_eq9_x4`, `_x6`: the Eq. 9 circles clearly nearer one line than the other; the circle at
    t = 0 (shared) and two late ones about as near both are left out. Reproduction against Eq. 9 as
    printed (eq9_repol) and with tau_x (eq9_repol_taux). **This settles q_eq9_time_constant**: the
    circles follow the printed Eq. 9, not the tau_x reading (q_fig7b_eq9_settled).
