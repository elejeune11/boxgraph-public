# Figures of Connor & Stevens (1971c)

Every reading is made by the record's own code in `figures/` (calibrated on the image, checked with
`boxgraph figure check`; the overlays are in `figwork/`). Shared helpers: `_cs.py` (tick-based
calibration and line following, Figs. 1-5 and 8), `_marks.py` (open and filled markers),
`_fig7.py` (log axis of Fig. 7), `_fig6.py` and `_fig10.py` (scale-bar figures), `_atsym.py`
(a curve read at the times of symbols drawn over it). Misfits below are the largest tick misfit in
pixels at 1000 dpi (about 1/40 of a 1 mV step on Figs. 1-5).

## Read

- **Fig. 1A (p. 6), tau_BI.** Line: `fig1a_tauBI` (first pass). Measured points (open circles,
  6): `fig1a_points` -> `tauBI_meas_fig1a`. Ticks -40...+30 mV and 20...80 msec; misfit 3.2 px (x),
  0.8 px (y). The circle on the y axis is split by the axis; its two halves are merged.
- **Fig. 1B (p. 6), tau_AI.** Line: `fig1b_tauAI`. Points (7 open circles): `fig1b_points` ->
  `tauAI_meas_fig1b`. Misfit 4.7 px (x), 2.5 px (y).
- **Fig. 2 (p. 8), B_I and A_I^3.** Lines: `fig2_BI`, `fig2_AI3`. Points: open circles (11)
  `fig2_BI_points` -> `BI_meas_fig2`; filled circles (16, two touching near -20 mV are separated)
  `fig2_AI3_points` -> `AI3_meas_fig2`. Misfit 12.1 px (x; 0.25 mV), 4.7 px (y). The leftmost filled
  circle, half hidden by the x axis, gets an interval of a full marker radius.
- **Fig. 3A (p. 9), B_A.** Line: `fig3a_BA`. Points (10 open circles; the first, on the y axis, with
  a marker-radius interval): `fig3a_points` -> `BA_meas_fig3a`. Misfit 3.2 px (x), 1.1 px (y).
- **Fig. 3B (p. 9), gbar_A A_A^4.** Line: `fig3b_gAA4`. Points (8 open circles): `fig3b_points` ->
  `gAA4_meas_fig3b`. Misfit 3.1 px (x), 4.5 px (y).
- **Fig. 4 (p. 12), tau_AK and tau_BK.** Lines: `fig4_tauAK`, `fig4_tauBK`. Points: open circles
  (post-spike clamp data) on each line, `fig4_tauAK_open` -> `tauAK_postspike_fig4` (4) and
  `fig4_tauBK_open` -> `tauBK_postspike_fig4` (4); filled squares on tau_AK, `fig4_tauAK_squares` ->
  `tauAK_meas_fig4` (5); filled circles on tau_BK, `fig4_tauBK_filled` -> `tauBK_meas_fig4` (3).
  Misfit 3.4 px (x), 4.1 px (y).
- **Fig. 5 (p. 12), gbar_K A_K^2 and B_K.** Lines: `fig5_gKA2`, `fig5_BK`. Points: filled squares
  (post-spike data) `fig5_gKA2_filled` -> `gKA2_postspike_fig5` (4); open squares
  `fig5_gKA2_open` -> `gKA2_meas_fig5` (5); open circles `fig5_BK_points` -> `BK_meas_fig5` (6; the
  0 mV marker is shared with the open squares, the two functions being equal there by the legend).
  Misfit 5.1 px (x), 1.7 px (y).
- **Fig. 6 (p. 13), g_K during steps from -40 to -10 and to -18 mV.** Scale bars only (0.25 umho,
  50 msec): calibrated on the bars (scale uncertain by 3.6 %), with g_K = 0 at the bottom frame line
  and t = 0 at the left frame line, both fitted as straight lines (scan rotated by about 0.15 deg);
  the origins are assumptions (q_fig6_origin), though the symbols falling every 50 msec support the
  time origin. Measured traces: `fig6_gK_m10` -> `gK_step_m10_fig6`, `fig6_gK_m18` ->
  `gK_step_m18_fig6`. The paper's predictions: open squares `fig6_fit2_m10`, open circles
  `fig6_fit4_m10`, filled squares `fig6_fit2_m18`, filled circles `fig6_fit4_m18` (at 200 and 250
  msec the filled circle and square merge into one blob, read as the square). Each trace is also read
  at its symbols' times (`fig6_m10_at_fit2`, `fig6_m10_at_fit4`, `fig6_m18_at_fit2`,
  `fig6_m18_at_fit4`) and compared with the symbols as `fit_quality`.
- **Fig. 7 (p. 14), post-spike clamp currents at -29, -34.5 and -38 mV.** Log current axis
  calibrated on the 13 ticks from 1 to 40 nA (misfit 5.9 px in A, 4.4 px in B); the "50" label stands
  at about 60 nA on that scale and is not used (q_fig7_axis). Measured curves (panel A):
  `fig7a_I29`, `fig7a_I345`, `fig7a_I38`, read from 25 msec on (they meet near the axis). The two-time-
  constant fits (panel A): open squares `fig7a_fit2_29`, filled squares `fig7a_fit2_345`, diamonds
  `fig7a_fit2_38`; the fourth-power fits (panel B): open circles `fig7b_fit4_29`, and the filled and
  dotted circles together `fig7b_fit4_lower` (not told apart: q_fig7b_symbols). The curves are read
  again at the symbols' times (`fig7a_*_at_fit2`, `fig7b_I29_at_fit4`, the last on panel B's copy of
  the -29 mV curve) and compared with the fits as `fit_quality`. Panel B's curves are otherwise the
  same currents as panel A's and are not read twice.
- **Fig. 8 (p. 16), firing frequency against current.** `fig8_model` (filled circles, compared as
  reproduction) and `fig8_cell` (open circles, validation), first pass.
- **Fig. 10A and C (p. 19), the prehyperpolarization test on a second cell.** Scale bars only (15 mV,
  250 msec in A; 10 nA in C). Voltage is read as the change from the trace's own level before the
  stimulus (the drawn horizontal line is about 3 mV below it and its potential is not given), time
  from the onset of the hyperpolarizing step found in C. Recorded voltage `fig10a_V` ->
  `V_prehyp_cell2_fig10` (the steep rise after the step reversal, about 490-620 msec, is not read
  column by column); computed response (17 circles) `fig10a_model` -> `V_prehyp_model_fig10`; the
  stimulus `fig10c_I` -> `I_prehyp_stimulus_fig10` (about -4.9 nA from 0 to about 490 msec, then
  about +10.5 nA). No model in the record can be run for this cell (q_fig10_cell): its other
  parameters are not given, so the circles are not compared; the stimulus and recorded voltage are
  there for a later model.

## Left out

- **Fig. 9A and 9B (p. 17), recorded and computed action potentials.** Scale bars only, no
  potential or time origin (the horizontal line is not labelled), and the recorded and computed traces
  run within a line width of each other except around the spikes, so they cannot be told apart over
  most of their length. The text's statement about these trajectories (peak +25 mV) is compared
  instead (cmp_peak). The interspike interval in 9B could be read from the time bar alone, but
  Fig. 8 already gives the frequencies at each current.
- **Fig. 9C (p. 17), computed I_A, I_K and I_I.** Model outputs only (no measurement), the three
  curves cross and interleave with only arrow labels to tell them apart, and the time origin is
  arbitrary (B's 100 msec bar).
- **Fig. 10B (p. 19), computed g_A and g_L for the second cell.** A model output for a cell whose
  parameters are not given (q_fig10_cell), with no marked zero; nothing in the record can produce it.

## What the figures add to the open questions

- q_feet: the measured points show A_I^3's left end is itself a data point at about 0.01 (not a
  drawn extrapolation), while the feet of B_A, gbar_K A_K^2 and B_K on the axis lie beyond the last
  measured point (q_feet_points). This does not settle what the paper computed with.
- q_fig10_cell: the stimulus of Fig. 10 is now read (`I_prehyp_stimulus_fig10`), but the cell's
  parameters are still missing, so the test still cannot be recomputed.
- The Fig. 6 squares are the paper's predictions from eqns. (6)-(7) with the lines of Figs. 4 and 5
  from a holding potential of -40 mV, so a model of g_K under a voltage step could reproduce them
  (and the traces validate it) if the origin assumptions of q_fig6_origin are accepted; the Fig. 7
  fits need the post-spike initial values of eqn. (8), which are not printed.
