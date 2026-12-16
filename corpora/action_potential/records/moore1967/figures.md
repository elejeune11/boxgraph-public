# Figures of moore1967

Figure pass of 2026-12-10. Every panel that plots data is read with code in `figures/` (see each
module's docstring); `figwork/<reading id>.png` is the overlay from `boxgraph figure check`. The
scans are line drawings; axes are fitted as tilted lines (`_common.TiltedAxes`) and ticks are found
in the image and numbered from the axis origin by their spacing (`_common.label_ticks`). Misfits
below are the largest residual at the ticks. Intervals add the marker or line half-width, 2-4 px,
and the misfit. No figure has error bars. No model in the record predicts these curves (the paper
states none); they are recorded as measurements for paired TTX contrasts with other papers' models.

- **Fig. 1, top (p. 3), 1200 dpi.** Read: `fig1_ctrl` (the lowest trace, before TTX, as the
  caption says: lower envelope, 0.5-2.8 ms), `fig1_ttx_last` (uppermost trace early, the most
  blocked record after 2 min: upper envelope, 0.3-1.6 ms) and `fig1_late` (the late level where all
  traces coincide, 3.5-6 ms). Time from the lower panel's ticks (0-6 ms, shared y axis line), misfit
  0.006 ms; current from the upper panel's ticks matched in order to the labels 2, 1, 0, -1, misfit
  0.016 mA/cm2. Envelope reading takes the outermost edge over a 49-px window (the traces are dotted
  and dashed) and fits a line through that trace's columns. The falling phase before 0.5 ms is left
  out: the traces overlap there. The control trough is about -1.0 mA/cm2 and the most blocked trough
  about +0.43; their difference (about 1.45) is the "about 1.5 ma/cm2" of the text, which settles
  q_peak_current_baseline as a reading of the size removed by TTX, not a depth below zero (new
  question q_fig1_baseline_reading; comparison cmp_fig1_reduction through model transient_reduction).
- **Fig. 1, bottom (p. 3).** Left out: four recovery traces during the 7 min wash, none identified
  in the caption (which record is which time cannot be told), and the late level repeats the top.
- **Fig. 2 (p. 4), 600 dpi.** Read all four series as markers: `fig2_iss_li` and `fig2_ip_li`
  (filled circles: late steady Iss and peak transient Ip in Li sea water), `fig2_iss_li_ttx` and
  `fig2_ip_li_ttx` (open circles, after 100 nM TTX). Current: ticks 6, 4, 2, -2 to the right of the
  y axis, numbered from the x axis, misfit 0.006 mA/cm2. Potential: the y axis (0 mV, midway between
  the printed -50 and +50 labels) and the +50 mV tick; with two marks the misfit is taken as 3 px
  (0.23 mV). Markers sit on 5 mV steps; upper/lower in a column gives Iss/Ip. The two filled markers
  overlapping at -50 mV are split from one blob; the single open circle at -40 mV, where both TTX
  branches meet, is given to both; open circles hidden under filled ones (Iss with TTX at -50, -35,
  -20, -10 mV; Ip with TTX at -50, -35 mV) are not read. The legend markers are excluded.
- **Fig. 3 (p. 4), upper and lower, 1200 dpi.** Read: the six traces of each panel, +110 to +10 mV
  (`fig3_cs_110` ... `fig3_cs_10`, `fig3_cs_ttx_110` ... `fig3_cs_ttx_10`) at 0.25-3 ms, as the
  k-th of exactly six separate traces in a column (they never cross after 0.2 ms). Time from the long
  ticks 0-3 ms (half-step ticks excluded by length), misfit 0.004 / 0.002 ms; current from the ticks
  0-8, misfit 0.019 / 0.042 mA/cm2 (in the lower panel the x axis lies about 0.1 mA/cm2 above where
  the ticks extrapolate zero; the misfit carries it). Fig. 4 is said to be replotted from these
  traces; comparing the two would need the time at which Iss was taken, which is not printed.
- **Fig. 4 (p. 5), 1200 dpi.** Read all four series as markers: `fig4_iss_cs` (open triangles),
  `fig4_ina_cs` (open circles), `fig4_iss_cs_ttx` (filled dots, upper dashed line) and
  `fig4_ina_cs_ttx` (filled triangles, lower dashed line). The scan is turned by about 0.8 degrees;
  potential from ticks -20 ... 100 mV numbered from the axis crossing (misfit 0.23 mV), current from
  ticks 2-8 (misfit 0.016 mA/cm2). Markers grouped on the 10 mV grid; open markers classed by order in
  the column or, when alone, by interior size (circles larger than triangles); filled markers must be
  compact blobs centred within 2 mV of a step. Below 0 mV the two TTX curves meet and a lone filled
  marker is given to both TTX series; merged blobs carry half their height as interval. Not read:
  markers hidden under others (INa at -30, -20, 0, 20 mV; Iss at 90, 110 mV; several Iss-with-TTX
  dots) and the filled triangle at -40 mV (its series cannot be told). INa stays outward down to
  -10 mV, so its reversal lies below -10 mV (question q_fig4_ina_sign, bearing on q_shift_from_fig4).
- **Fig. 5 (p. 6), 1200 dpi.** Read: `fig5_140_peak` (the 140 mV control trace's early outward
  transient, uppermost, 0.2-0.8 ms), `fig5_140_ttx_late` and `fig5_140_ctrl_late` (the 140 mV pair
  late: dashed TTX trace slightly above the solid control), `fig5_120_late` and `fig5_90_late` (pairs
  that coincide late). Time ticks 0-4 ms (long ticks only), misfit 0.006 ms; current ticks 1-5, misfit
  0.009 mA/cm2. Each is an envelope inside a band of current values chosen so only the named trace or
  pair is in it. The caption says the base line drifted, so absolute levels are uncertain beyond the
  reading interval. The early parts of the 120 and 90 mV traces and the TTX traces' early parts lie
  inside the bundle and are not read.
- **Fig. 6, upper (p. 7), 1200 dpi.** Read: the three late levels, `fig6a_90`, `fig6a_75`,
  `fig6a_60` (k-th of three traces below the zero line, 7.5-9.5 ms, before the labels). Time ticks 5,
  10 ms standing on the zero line, misfit 0.009 ms; current ticks 2 ... -2, misfit 0.008 mA/cm2. The
  early crossing part is left out (traces cross).
- **Fig. 6, centre (p. 7).** Read: `fig6b_55`, `fig6b_85`, `fig6b_65` (k-th of three, 10.5-12 ms) and
  `fig6b_75` (the trace that ends above its label near 8.5 ms: lowest trace in a band, 6.5-7.5 ms).
  Misfits 0.004 ms and 0.015 mA/cm2. TTX concentration 100 nM (as in Fig. 5), not 150 nM
  (q_ttx_per_figure).
- **Fig. 6, lower (p. 7).** Read: `fig6c_m35` (the only trace above 0.1 mA/cm2 after 20 ms),
  `fig6c_m55` and `fig6c_m45` (the two inward traces, 30-60 ms). Ticks 20, 40, 60 ms hanging below the
  zero line, misfit 0.023 ms; current ticks 0.8 ... -0.8, misfit 0.012 mA/cm2. Left out: the -65 mV
  trace, which runs within about 0.05 mA/cm2 of the zero line late and cannot be separated from it.
- **Fig. 7 (p. 7), 1200 dpi.** Read: `fig7_ctrl_early` and `fig7_ctrl_late` (the lowest trace, before
  TTX, as the caption says: trough about -2.0 mA/cm2 near 0.7 ms; late about -0.35), `fig7_ttx_early`
  (uppermost trace 1-3 ms, the most blocked record) and `fig7_ttx_late` (uppermost late trace, about
  -0.20). Time ticks 5, 10 ms standing on the zero line (only runs at least 60 px tall count, because
  the traces cross the axis at the 5 ms tick), misfit 0.02 ms; the y ticks are evenly spaced at
  half the label step (labels 0, -1, -2 on every other tick), misfit 0.006 mA/cm2. The intermediate
  records cannot be told apart and are not read. The late reduction from about -0.35 to -0.20 is
  what the authors attribute to a drift of the node area (q_fig7_late_drift); the figure cannot test it.
