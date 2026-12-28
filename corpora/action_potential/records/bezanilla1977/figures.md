# Figures of bezanilla1977

39 readings, all by the record's own code (`figures/_fig*.py`, helpers in `figures/_lib.py`) from 1200-dpi renderings. The
scan holds about 300 dpi, so one scanned pixel is 4 px of a crop. Axes are least-squares lines through the tick marks;
the misfit is the largest tick residual. Markers are refined by template from seeds set by eye, curves are followed
column by column. Overlays are in `figwork/<reading id>.png`. No figure has error bars. Potentials are absolute, inside
minus outside, not corrected for junction potentials (p. 4); the size of the junction potentials is not printed.

- **Fig. 1 (p. 3)**: left out. A block diagram and a pulse diagram, no values.
- **Fig. 2a (p. 6)**: read. `fig2a_A` (control), `fig2a_B` (after pronase, as drawn, that is times 1.3), `fig2a_AB` (A - B, from
  its own zero line), at 14 times from 0.3 to 4.5 ms. Holding -70 mV, step to 0 mV, 10 degC, 44 mM Na outside.
  - Calibrated by the 0.2 mA/cm2 and 1 ms bars; half a stroke of doubt on a bar (2%) is in every interval.
  - No time zero is marked. It is taken at the foot of the outward gating current, +-0.03 ms, so the intervals are wide on
    the steep limb. A and B still contain gating current at 0.3 to 0.4 ms (`q_fig2_time_zero`).
  - The peak of A is 0.30 mA/cm2 and B levels off at 0.37 to 0.39, so the peak is a little under 80% of B, within the "70%
    or 80%" of p. 13.
- **Fig. 2b (p. 6)**: read. `fig2b_x1`, `fig2b_x1k0`, `fig2b_diff`. x1 is drawn over trace A: the value is the middle of the
  joint stroke and the interval all of it. All three curves are reproduced from Table III. The final level of x1 (kappa = 0)
  reads 0.405 against Ibar = 0.42, and m3 of Fig. 2c reads 0.518 against 0.53: 2 to 4% low in both panels.
- **Fig. 2c (p. 6)**: read. `fig2c_m3h` (drawn over trace A, as x1), `fig2c_m3`, `fig2c_diff`. All reproduced from Table III.
  Against trace B the coupled model is about a tenth too large and m3 about two fifths (`q_fig2_pronase_level`).
- **Fig. 3 (p. 7)**: read frame by frame. Pulse diagram: from -100, conditioning pulse to -20, -30 or -35 mV, test pulse to 0
  mV; no gap between the pulses is printed; 9 degC, artificial seawater, *Dosidicus*.
  - `fig3_test_m20` (13 peaks), `fig3_test_m30` (17), `fig3_test_m35` (19): peak test currents in mA/cm2, not normalized.
    Zero is the middle of the zero band at the same column. The band is many superposed lines, thicker to the right, and
    its half height sets most of the interval (0.01 to 0.03 mA/cm2).
  - `fig3_cond_m20` (10 dots), `fig3_cond_m30` (10), `fig3_cond_m35` (5): the heavy dots, current at the end of each
    conditioning pulse.
  - Time is set by the peaks labelled 0 to 1.2 ms, one scale for the three frames, misfit 5 px (0.02 ms). Later durations are
    not printed; the readings look 2 to 5% long (`q_fig3_durations`).
  - Peaks and dots hidden in the tangle are left out and asked for in `reading_requests.yaml`.
  - No comparison: the paper prints no rates for this axon or temperature.
- **Fig. 4 (p. 8)**: read. `fig4_circles` (starting from -55 mV) and `fig4_squares` (from -140 mV), 6 points each, misfit 3.0 px.
  Holding -65 mV, 10 ms at the starting potential, conditioning pulse to -30 mV, 2 degC, ASW; normalized to the control with
  no prepulse. Compared with the coupled model at the -30 mV row of Table IV, fitted to another axon: the model
  inactivates far less in 1.2 ms (`q_fig4_model`).
- **Fig. 5 (p. 9)**: read. `fig5_open` (10 points), `fig5_filled` (9), `fig5_opentri` (5), `fig5_filledtri` (3), misfit 3.4 px. 8 degC,
  40 mM Na; holding -70 mV (circles) and -100 mV (triangles).
  - Where circles overlap, only the half that shows is matched (4 px more doubt). At +30 and +40 mV one half-filled circle
    stands for both axons and is read for both.
  - Triangles are read at their centroid. They fall on Table II: 9.00, 6.98 and 5.31 ms against the printed 9.0, 6.9 and
    5.3, and 8.29, 6.49 and 4.87 ms against 8.3, 6.5 and 4.9. That confirms the 8 degC rows are the axon of the triangles.
  - The open triangle at -20 mV shows only its base; its centroid is placed from the others' (12 px of doubt).
- **Fig. 6a (p. 10)**: read. `fig6a_p80`, `fig6a_m40`, `fig6a_m30`, `fig6a_m20`, up to 7 ms. 2 degC, 325 mM Na outside; the holding
  potential is not printed.
  - Calibrated by the 0.25 mA/cm2 and 1 ms bars between the panels (3% of doubt) and the drawn, slightly tilted zero line.
  - Time zero is the notch at the start of the sweeps, +-0.05 ms. A trace is read only where it has left the zero line. The
    -30 and -20 mV traces join after 5 ms: the interval covers the joint stroke.
  - At +80 mV the current at 7 ms is 0.28 of the largest value read, against "approximately one-third" (p. 10).
- **Fig. 6b (p. 10)**: read. `fig6b_p80`, `fig6b_m40`, `fig6b_m30`, `fig6b_m20`, as 6a. The curves carry no labels and are taken in the
  order of 6a. They settle `q_h2_current`: the drawn curves include the current through h2 (`q_h2_fig6b`). The drawn currents
  are larger than Table IV gives, by a factor that differs between curves (`q_fig6_scale`).
- **Fig. 7 (p. 11)**: read. `fig7_I1` (11 open circles) and `fig7_I2` (13 filled circles), misfit 2.6 px. Tails at -60 mV, holding -70 mV,
  8 degC, 60 mM Na, normalized to the largest tail at peak I_Na. The x axis uses the ticks at 0, 40 and 80 mV, since a
  marker covers the one at -40. I2 at +90 mV reads 0.428, the 43% of the text. No model has rates for this axon.
- **Fig. 8 (p. 11)**: read. `fig8_points` (22 points, the filled one at -70 mV being the control), misfit 2.0 px; the ordinate is broken
  below 0.2, and the ticks from 0.2 to 1.0 are used. First pulse 40 ms, 0.7 ms at -70 mV, test pulse to +30 mV, 8 degC, 60 mM Na.
  `fig8_features` gives 79% steady inactivation ("about 80%") and a midpoint of -35 mV, halfway between 1 and the plateau
  ("about -30 mV"); the points cross 0.5 itself at about -32 mV.
- **Fig. 9 (p. 12)**: read. `fig9_m70` (6 circles) and `fig9_m130` (7 squares), misfit 4.8 px. Prepulse 10 ms to +10 mV, test pulse to +10
  mV, 8 degC, 88 mM Na, normalized to no prepulse; the holding potential is not printed. Both sets are solid; the labels on
  the curves tell them apart (`q_fig9_symbols`). A single exponential towards 1 reproduces the printed 2.7 and 0.6 ms;
  with a free final level the time constants are shorter (`q_fig9_fit`).
- **Fig. 10 (p. 16)**: read. `fig10_K500`, `fig10_K1000`, `fig10_K5000`, `fig10_hinf`, `fig10_m3`, each followed in pieces; no value is read
  where curves cross at a shallow angle.
  - The h_inf and m3_inf curves are Hodgkin and Huxley's (record hodgkin1952d), redrawn with rest at -60 mV: origin `reported`,
    from `ref-14`. They follow the 1952 rate expressions to about 0.01 and 0.03 (`q_f10_redrawn`).
  - The curves for 1,000 and 5,000 are not reproduced negative to about -54 mV, where a/b is ill determined (`q_f10_drawn`).
  - As drawn, 1,000 is the closest of the three to h_inf, as the paper says (`cmp_fig10_drawn_best`, `q_f10_range_drawn`).
