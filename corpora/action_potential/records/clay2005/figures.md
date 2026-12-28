# Figures of Clay (2005)

Read by the record's own code (`figures/<id>.py`, shared helpers in `figures/_lib.py` and, for the second pass, `figures/_lib2.py`),
calibrated from the ticks or bars of each panel. Readings marked (2) are from the second pass; those of the first are unchanged. Every
potential is absolute, inside minus outside, as the paper prints it. No liquid junction correction is mentioned anywhere. The temperature is
6 degC for "the experiments reviewed in this report" (p. 61); no other is printed for a figure. None of the works whose data are
replotted is a record of this corpus. "Requested" readings are in `reading_requests.yaml`.

## Panel by panel

- **Fig. 1, plot** (Clay and Shlesinger 1983; holding -80 mV): read. `fig1_points`, `fig1_curve`; axis ticks.
- **Fig. 1, inset**: read. `fig1_ik_m30` (time from the axis origin); (2) `fig1_ik_m30_onset`, the same record with time from the step, which
  starts about 2 ms after the origin (q_fig1_onset); (2) `fig1_tail_10`, `_m10`, `_m50`, `_m70`, `_m90`, `_m110` and `fig1_tail_start`, the
  records after the second step. Those at -90 and -110 mV are read only for the first ms, before they merge. Only 10 and -110 mV are
  printed; the levels between are taken from the evenly spaced lines of the protocol.
- **Fig. 2, inset** (Clay 1998; holding -70 mV, drawn only): read. `fig2_Io`, `fig2_ik_10`, `fig2_ik_m10`, `fig2_ik_m30`; 5 ms and 1 mA/cm2 bars.
- **Fig. 2, middle** (Clay 1998): read. `fig2k_points` with bars, `fig2k_modified`, `fig2k_hh` (on its dashes); (2) `fig2k_points_low`, the four
  touching circles between about -62 and -56 mV, by fitting a disc to each.
- **Fig. 2, bottom** (Oxford 1981; holding potential not printed): read. `fig2na_points` with bars, `fig2na_curve`.
- **Fig. 3A** (current clamp; source not stated): read. `fig3A_trace`, `fig3A_peak`; no voltage bar of its own, read against panel C's.
- **Fig. 3B, C, E** (simulations): read. `fig3B_trace`, `fig3B_peak` and the same for C and E; B against panel C's bar.
- **Fig. 3D**: left out: the same record as A.
- **Fig. 4, top** (Clay 1998; holding -90 mV): the calibration bars have no printed values, so no current in mA/cm2 can be read. (2) Read as
  fractions, with time from the 3 ms length of the step: `fig4_ik_50`, `fig4_ik_30`, `fig4_ik_10`, `fig4_ik_m10` (each over its own last
  value), `fig4_end_currents`, `fig4_tail_start`, `fig4_tail_50`, `fig4_tail_30` (over the last current at 50 mV). The ratio of tail to step is all
  the paper's own analysis of Ks needs (`ks_from_tail`). The tails after -10 and 10 mV beyond their start, and the enlarged record a: requested.
- **Fig. 4, bottom**: read. `fig4_measured`, `fig4_model`, `fig4_line`; (2) `fig4_ks_by_step`, `fig4_open_m10` (missed before), `fig4_open_30`,
  `fig4_open_50`. The open circle at about 1.9 uC/cm2 is hidden by the filled one.
- **Fig. 4, lower inset**: read. `fig4_ik50_shape`.
- **Fig. 5**: left out: a drawing.
- **Fig. 6** (Clay 1991; holding potential not printed): read. `fig6_300_50`, `fig6_300_300`, `fig6_curve50`, `fig6_curve300`. Circles hidden by
  squares are left out; the dashed line b cannot be told from a except at the far left.
- **Fig. 7A to D** (simulations): read. `fig7A_trace`, `fig7A_peak` and the same for B, C and D; each panel's 50 mV bar.
- **Fig. 8A** (current clamp; source not stated): read. `fig8A_peaks`; (2) `fig8A_latencies`, `fig8A_ap1` (the first action potential up to where the
  others cross it), `fig8A_sub1`, `fig8A_sub2` (the two responses that fail). 5 ms bar, 0 and -50 mV marks.
- **Fig. 8B, C, D** (simulations): read. `fig8B_peaks`, `fig8B_fires` and the same for C and D; the legend does not pair amplitudes with traces, and
  the earliest peak is given the largest pulse. (2) `fig8B_latencies`, `fig8C_latencies`, `fig8D_latencies`; bars without a label, taken as 5 ms. The
  responses that fail: requested.
- **Fig. 9A, B, C** (simulations): read. `fig9A_trace`, `fig9B_trace`, `fig9C_times`, `fig9C_peaks`; the printed 20 ms bar may be wrong (q_fig9_timebar).
- **Fig. 10** (Rakowski et al. 2002, Clay 2003a; holding potential not printed): read. `fig10_squares`, `fig10_triangles` with bars, `fig10_solid`,
  `fig10_dashed`. Where a square and a triangle share a potential, only the free end of the bar is read, and mirrored.
- **Fig. 11, top** (Clay 2003a; holding -90 mV, prepulse -55 mV, test 0 mV, no interval between them): (2) read. `fig11_peaks` (all thirteen peaks,
  from the line before the step), `fig11_ina_2ms`, `fig11_ina_2s`, `fig11_ina_50s` (time courses); 3 ms and 0.25 mA/cm2 bars. External sodium
  and leak correction are not printed. The other ten time courses, which overlap: requested.
- **Fig. 11, middle**: read. `fig11_onset`, axis tilt taken out; (2) `fig11_inf`, the point at infinite duration. The point at zero is 1 by definition.
- **Fig. 11, bottom** (holding potential not printed): read. `fig11_hh`, `fig11_true`.
- **Fig. 12** (as Fig. 10): (2) read. `fig12_squares`, `fig12_triangles` (open marks, with bars), `fig12_a`, `fig12_solid`; axis tilt taken out. The filled
  marks are those of Fig. 10. The tick labelled -20 is about 2 mV out of place and left out of the fit. No model gives curve a: the paper prints
  no equation for slow inactivation.
- **Fig. 13A** (Clay and Shrier 2001; current clamp, TTX): (2) read. `fig13A_72`, `fig13A_85`; time from the 10 ms arrow, potential from the two levels
  printed at the ends of each record, tilt from the line of the current step, whose size is not printed.
- **Fig. 13B**: left out: schematic.
- **Fig. 14A, B** (Clay and Shrier 2001; current clamp): (2) read. `fig14A_trace`, `fig14A_peak`, `fig14B_trace`, `fig14B_peak`; 5 ms and 50 mV bars.
- **Fig. 14A, B, insets**: (2) read for B: `fig14B_osc_times`, `fig14B_osc_swing`; the legend gives both scales, four times the panel's. A's is a flat
  line with no oscillation to read.
- **Fig. 14C**: read. `fig14C_times`; (2) `fig14C_peaks`, `fig14C_troughs`, `fig14C_osc_times`, `fig14C_osc_swing` (the growing oscillation).
- **Fig. 15A** (model of Clay and Shrier 2002): read. `fig15_ph85`, `fig15_ph73`; axis tilt taken out.
- **Fig. 15B**: (2) read. `fig15B_trace`, `fig15B_peak`; the pulse is not specified (q_fig15B_pulse).
- **Fig. 15C**: read. `fig15C_times`; (2) `fig15C_peaks`, `fig15C_troughs`. The oscillation before the first action potential: requested.
- **Fig. 16A** (Kaplan et al. 1996; current clamp): (2) read. `fig16A_heights`, as fractions of the first response: the bar has no printed value.
- **Fig. 16B** (HH model): read. `fig16B_times`; (2) `fig16B_heights`.
- **Fig. 16C** (FitzHugh-Nagumo model): (2) read. `fig16C_heights`; no scale is needed for fractions.
- **Fig. 17** (simulation, Clay 2003b): (2) read. `fig17_top_times`, `fig17_top_peaks`, `fig17_bottom_times`, `fig17_bottom_peaks`, `fig17_interval`; 50 ms
  and 50 mV bars. Not run: the pulse amplitude is not printed. The subthreshold responses: requested.
- **Fig. 18** (simulation): read. `fig18_heights`, `fig18_trace1`.

## Misfit

- Axes with three or more ticks: the largest misfit of a tick is part of every interval. Fig. 12 fits its six potentials without the -20 tick.
- Axes from one bar or two printed levels have no misfit to test; the placing of the ends (2 to 4 pixels) is in the interval. For the onset of a
  step or pulse, 3 to 8 pixels are allowed.

## What the second pass settles

- The unprinted pulse duration of Fig. 16C is about 1.5 time units (q_fn_duration; see q_fn_fig16c).
- The curve said to be Eq. 10 is the same in Figs. 10 and 12, so its mismatch with Eq. 10 is no slip in one drawing or reading (q_eq10_curve; see
  q_fig12_curve).
- The time course of the small currents of Fig. 4 is not why Eq. 6 misses the open circle at -10 mV (q_fig4_shape, q_ks_small; see q_fig4_own).
- New disagreements within the paper: the records and the points of Fig. 1 (q_fig1_tails), and the current left at -55 mV in two panels of Fig. 11
  (q_fig11_inf).

`fig9A_level.py`, `fig9B_level.py` and `fig16B_count.py` are unused leftovers of an earlier pass and can be deleted.
