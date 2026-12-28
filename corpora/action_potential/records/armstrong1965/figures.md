# Figures of armstrong1965

All readings are `mode: code`, at 600 dpi (the scan's own resolution: at 1200 dpi the lines are
too blurred to follow). Shared code: `figures/_ab.py` (axis lines, marker templates),
`figures/_cal.py` (tick finding, robust axis lines, marker search with competing kinds, 95%
intervals) and one `_fN.py` per figure with that figure's calibration. Each axis is found as a
fitted line (the scans are tilted about half a degree; points use skew-corrected coordinates),
its ticks are found as ink runs leaving the line, matched in order to the printed labels and
fitted linearly; the misfit below is the largest tick residual. A value's interval is a quarter
of the marker size (half where it touches another mark) and the misfit, added in quadrature.
Below-zero labels printed unsigned (axes marked OUT/IN) are read as negative (inward).

The earlier pass read no figure (rendering was refused then; `q_figures_not_read`). This pass
reads Figs. 2, 3b, 5, 7 and 8 (`q_figures_read`).

- **Fig. 1** (p. 4), voltage-clamp current records of B27: left out, raw current traces with
  only scale bars.
- **Fig. 1**, read later on request (2026-12-22; replaces the "left out" above): `fig1_records`, all
  ten records (-41 to 79 mV) in one reading, each point's note naming its record: three points on the
  falling limb, the peak, then fixed times to 30 msec (the 79 mV record from its start; 56 and 57 mV
  at the fixed times only). Each record is one connected line of ink, apart from the others.
  Calibrated on the two scale bars: 0.25 mA/cm2 = 171 px, 5 msec = 182 px. Two bars give no tick
  misfit; their length is known to about 1% (half a line width at the free end), and that is in the
  intervals. Zero current is the line before each step (the figure marks no zero); zero time is the
  step, between the end of that line and the start of the record, known to 0.1 to 0.15 msec (in each
  note with the time error, not in the current's interval). The page is turned by about 0.007
  (the step moves left down the page); this is not corrected but widens the intervals with the time
  from the step. The short outward start of the records to 39 mV is not read.
  Checked against the same axon in Fig. 2b: the peaks at -21, -11, -1, 19, 39 and 79 mV and the
  late currents at 25 msec agree within the two intervals, which supports the zero taken. The peaks
  at -41 and -31 mV do not: -0.076 and -0.249 here, -0.041 and -0.218 mA/cm2 in Fig. 2b.
  No model in the record predicts a current record, so there is no run or comparison.
- **Fig. 2a** (p. 5), axon B33 (TEA+), I-V in ASW: read. `fig2a_peak` (open circles, 11 points),
  `fig2a_late` (open squares, late 15 ms, 10), `fig2a_leak` (filled circles, 3),
  `fig2a_inst` (filled triangles, instantaneous Na+, 6). Ticks 0.8 ... -1.0 mA/cm2 and -80 ... 80
  mV; misfit 2.1 px (y), 1.7 px (x). The open circle near +52 mV under the leak circle at +55 is
  not read. Leak slope checked against Table II g_leak of B33 (`cmp_leak_slope_B33`: 1.18 vs 1.20,
  within reading precision, `q_leak_slope_precision`). The inset action potential is a single
  trace with scale bars only: left out.
- **Fig. 2b** (p. 5), axon B27 (TEA+): read. `fig2b_peak` (open circles, 11), `fig2b_late`
  (open squares, late 25 ms in ASW, 10), `fig2b_leak` (filled circles, 2 of 4). The panel has no
  labels of its own; its y ticks sit on the same rows as Fig. 2a's (shared frame), so they take
  a's values. Misfit 3.1 px (y), 0.8 px (x). Left out: the open triangles (late in 17 mM Na+)
  and two leak circles, all in the band near zero where the dashed leak line, squares and
  triangles overlap and cannot be told apart; the legend circle that sits on the peak curve near
  +35 mV. Inset action potential left out (trace).
- **Fig. 3a** (p. 6), leakage current of normal axons B25, B26: left out. Six symbol kinds
  (filled/open squares, circles, triangles for three solutions and two axons) of about 8 px
  crowd a band 0 to 0.2 mA/cm2 high, and the panel has no x ticks or labels of its own (it
  borrows 3b's abscissa), so neither the symbols nor the x calibration can be read reliably.
- **Fig. 3b** (p. 6), normal axon B42 in ASW: read. `fig3b_peak` (open circles, 12), `fig3b_late`
  (open squares, 8), `fig3b_leak` (the one filled circle), `fig3b_inst` (filled triangles, 5).
  Ticks every 0.2 from 2.2 to -2.0 mA/cm2 (22) and -100 ... 80 mV; robust x axis (a triangle sits
  on it); misfit 4.5 px (y, on a 92 px spacing), 2.0 px (x). The triangle on the x axis near
  -5 mV is not read. Inset action potential left out (trace).
- **Fig. 4a, b** (p. 7), superimposed current records in 440 mM K+: left out, raw traces.
- **Fig. 5** (p. 8), 200 us I-V curves in high K+: read, all six series. `fig5_tea_100K`
  (filled circles, B37 100 mM K+, leak subtracted, 9), `fig5_tea_440K` (filled triangles, 10),
  `fig5_tea_100K_raw` ('+', before leak subtraction, 9), `fig5_tea_440K_raw` ('x', 8),
  `fig5_b47_100K` (open circles, B47, 9), `fig5_b39_440K` (open triangles, B39, 11). Ticks
  1.2 ... -1.6 mA/cm2 and -120 ... 120 mV; misfit 1.6 px (y), 1.1 px (x). Not read: the 'x' on
  the zero line near 0 mV, and the filled circle in the cluster near +18 mV. Checked against
  Table III through the chord conductance at RP +/- 100 mV (`chord_from_iv`, `cmp_chord_*`):
  B37 440 mM close; B37 100 mM (outward 2.04 vs 2.4) and B39 440 mM (12.9/7.55 vs 13.5/7.8) not
  reproduced (`q_fig5_vs_table3`). B47's points do not reach RP +/- 100 mV.
- **Fig. 6** (p. 10), current tails of B40: left out, raw traces.
- **Fig. 7** (p. 11), steady-state gm in 100 mM K+: read, all four axons. `fig7_b41` (open
  triangles, 6), `fig7_b39` (open circles, 7), `fig7_b40` (filled circles, 7), `fig7_b44`
  (filled triangles, 6). Ticks 0 ... 12 mmho (one per unit) and -100 ... 0 mV; misfit 3.6 px (y,
  on a 145 px spacing), 2.5 px (x). Not read: the overlapping filled circle and open triangle
  near -73 mV and the filled triangle near -48 mV (on an open triangle). Measured data; no
  model in the record predicts them.
- **Fig. 8a** (p. 12), instantaneous gK of B35 against Vm: read. `fig8a_100K` (open circles,
  6), `fig8a_440K` (filled circles, 8). Ticks 0 ... 6 mmho; x calibrated on -100 (the y axis),
  -80, -60 and the axis end at 100 only, because the triangles on the axis look like ticks;
  misfit 2.3 px (y), 0.65 px (x). Not read: the circle at -100 mV on the y axis, the circles and
  all filled triangles (B27, ASW: gK about zero) lying on the x axis, and a small unidentified
  mark near (-92 mV, 1.6) that is not a legend symbol.
- **Fig. 8b** (p. 12), the same against Vm - EK: read. `fig8b_100K` (open circles, 7),
  `fig8b_440K` (filled circles, 8). The y axis is unlabelled; its ticks sit at the rows of 8a's
  (within 2 px) and take its values. Misfit 1.4 px (y), 1.3 px (x). 8a shifted by Table III's
  RP of B35 does not give 8b (`shift_to_ek`, `cmp_fig8_shift_*`): the shift read off the page
  is about +20 mV (100 mM) and -9 mV (440 mM), against RP -8 and +3 mV (`q_fig8_ek_shift`).
  This bears on `q_rp_not_nernst`: the EK the paper used for Fig. 8b is neither the Table III RP
  nor the Nernst value for [K]i = 400 mM.
- **Fig. 9** (p. 12), equivalent circuits: a drawing; model `diode_circuit_9c` (not runnable).

Caveat for every comparison computed from figure points: the build does not carry the reading
intervals through a run, so their verdicts are strict (`q_leak_slope_precision`).
