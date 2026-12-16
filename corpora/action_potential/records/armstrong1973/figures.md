# Figures of armstrong1973

All the measured figures are oscilloscope traces with calibration bars and no axes. Each is read
by the record's own code (`figures/_ab.py`, search boxes in `figures/_specs.py`). The code
calibrates each panel from marks it finds in the image:
- current: the length of the panel's vertical calibration bar, against its printed label;
- time: the length of the 0.4 ms bar;
- time zero: the column of the left window arrow, so x is the time after the window opened;
- zero current: the thin line drawn across the panel, fitted as a straight line so a slight
  tilt of the print is followed. Fig. 1d has no thin line, so its zero is the level of the trace
  before the window opened.

Up is outward. The scan is coarse: one scan pixel is about 5 px at 1200 dpi. Each bar end is
therefore taken as uncertain by 3 px, which gives a relative error of about 2-4 % per panel. The
thin-line fits have a sub-pixel to 2 px misfit. Each value's interval also includes the trace's
thickness and the local slope times the timing uncertainty, as described in `_ab.py`.

- **Fig. 1a-c (p. 1)**: left out. They are a block diagram of the apparatus and drawings of the
  pulse and window protocol, with no measured values.
- **Fig. 1d, upper trace (p. 1)**: read as `fig1d_sum` (datum `rc_sum_fig1d_curve`, measured). It is
  the averaged and summed current of the passive RC test circuit. The 0.05 pA/um^2 bar is 483 px and
  the 0.4 ms bar 797 px (1200 dpi). The first point after the arrow is the misplaced point the text
  describes; after it the trace stays flat. No model in the record predicts it. It records the
  apparatus test that the text calls zero.
- **Fig. 1d, lower traces (p. 1)**: read as `fig1d_rc_pos` (upper branch, positive pulse) and
  `fig1d_rc_neg` (lower, dashed branch, negative pulse). Data `rc_pos_fig1d_curve` and
  `rc_neg_fig1d_curve`. The 2.5 pA/um^2 bar is 529 px. The two branches run together after about
  0.25 ms. Past that point both readings give the same merged line.
- **Fig. 2, upper trace (p. 2)**: read as `fig2_gating` (datum `gating_fig2_curve`), the presumed
  gating current at -70 mV holding with +/-70 mV pulses and 3.5 degC. The 0.05 pA/um^2 bar is 273 px,
  the 0.4 ms bar 513 px and the thin-line misfit under 1 px (1200 dpi). The averaged points fall at
  the 20 us spacing, 25.6 px on the bar, starting right after the left arrow. The gating_peak model
  takes its peak and peak time, which are compared with the printed 0.13 pA/um^2 (`cmp_peak_fig2_read`)
  and the printed 80 us rise of four points (`cmp_rise_fig2_read`). The 4th and 5th points are equal
  within their intervals, so the peak time rests on which of the two is higher.
- **Fig. 2, lower trace (p. 2)**: read as `fig2_na` (datum `na_fig2_curve`), the sodium current for a
  +70 mV step. The 10 pA/um^2 bar is 251 px, and the zero is the lower thin line. Time zero is the
  same left arrow as the upper trace, which the figure aligns with it. The na_peak and peak_ratio
  models compare the ratio of the two peaks with the printed "about 300" (`cmp_ratio_fig2_read`).
  That comparison gets no verdict because the printed ratio is approximate.
- **Fig. 3a (p. 2)**: read as `fig3a` (datum `gating_fig3a_curve`), -70 mV holding, +/-70 mV pulses,
  2 degC. The 0.02 pA/um^2 bar is 270 px, and the 0.4 ms bar (under panel d, shared by the figure) is
  469 px at 800 dpi. The reading starts at 60 us: the first points after the arrow are artefacts (one
  far above, two below the line). See `q_fig3_dot_timing`.
- **Fig. 3b (p. 2)**: read as `fig3b` (datum `gating_fig3b_curve`), -50 mV holding, +/-80 mV. The bar
  is 268 px. The reading shows the inward transient (below the thin line) for the first ~100 us, then
  a small outward current. One point of the steep inward phase falls between two readings and is not
  read (`q_fig3_dot_timing`).
- **Fig. 3c (p. 2)**: read as `fig3c` (datum `gating_fig3c_curve`), -100 mV holding, +/-100 mV. The
  0.05 pA/um^2 bar is 269 px. The record starts at its peak, with no rising phase. The charge_integral
  model (reconstructed: the paper's integration is unstated) integrates it and compares the area with
  the printed net charge of about 300 e/um^2 (`cmp_charge_fig3c_read`, no verdict because the value is
  approximate). See `q_charge_from_fig3c` for what the area leaves out.
- **Fig. 3d (p. 2)**: read as `fig3d` (datum `gating_off_fig3d_curve`), the off current after +/-70 mV
  pulses from -70 mV in another axon. The 0.05 pA/um^2 bar is 256 px. The current is inward and
  decays to the thin line by about 0.8 ms. No printed number in the record pairs with it: the
  on/off charge differences of 2 % and 8 % are for experiments not shown.
- **Fig. 2 on p. 1**: left out. It belongs to the preceding letter by Landowne (a drawing of one ion
  moving through a medium).

What the figures settle:
- `q_figures_unread`: the traces are now read (`q_figures_now_read`).
- `q_audit_fig2_window_arrow`: in Fig. 2 the averaged points start just after the left arrow, so the
  caption's arrow is the right one and the text's "arrow on the right" is the slip
  (`q_fig2_arrow_settled`).
- The holding-potential dependence that the text describes only in words (Fig. 3a-c) is now in
  numbers, for later models to match.
