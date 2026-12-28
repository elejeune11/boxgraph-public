# Figures of clay1986

The PDF is a 1-bit scan at 300 dpi. All crops are rendered at 1200 dpi, so one scanned pixel is 4 pixels; misfits below
are in rendered pixels. No figure has error bars. Every panel is the paper's own data. Potentials are absolute
and not corrected for liquid junction potentials (at most 3 mV, p. 1). Axes were fitted to tick marks found in the image; each
reading's code is in `figures/`, with the shared calibration in the `_*.py` files.

- **Fig. 1 A** (C83.13, 50 mM K+, pulses to +20 mV, holding and tail -100 mV, 8 degC): read. `fig1A_step` (the superimposed
  currents during the pulses), `fig1A_tail4`, `fig1A_tail10`, `fig1A_tail20`, `fig1A_tail60` (each tail, only where it is
  separate from the others), `fig1A_tail_start` (first drawn point of each tail) and `fig1A_step_end` (current where each
  tail begins). Ordinate from four ticks (4 to -8 mA/cm^2), abscissa from the four ticks under panel B, which serve both
  panels; misfits of a few pixels. The axis zero is not the pulse start: the drawn baseline ends a little over 2 ms later, and
  measured from there the tails begin at the printed 4, 10, 20 and 60 ms, which confirms the time scale. Left out: the dotted rise
  of the current and the merged ends of the first tails. Records are uncorrected for leakage and capacitance.
- **Fig. 1 B** (same axon, 300 mM K+, pulses to 0 mV): read, the same way. `fig1B_step`, `fig1B_tail4`, `fig1B_tail10`,
  `fig1B_tail20`, `fig1B_tail60`, `fig1B_tail_start`. Three ordinate ticks (0, -4, -8).
- **Figs. 1 A and 1 B, insets** (the pulse protocol): left out, drawings of the voltage steps with the potentials printed beside them.
- **Fig. 2 A** (tails of Fig. 1 A, semilogarithmic): read. `fig2A_a` to `fig2A_d`. Time from the six ticks (0 to 10 ms), ordinate from the
  bar of one natural log unit. No zero is printed, so each record is read relative to its value at 0.5 ms. The late, dotted
  parts are read as the mean of the dots, with wider intervals, and given up where the rows of dots of two records merge.
- **Fig. 2 B** (tails of Fig. 1 B): read, the same way. `fig2B_a` to `fig2B_d`.
- **Fig. 3** (inverse time constant against K_o at -100 mV): read. `fig3_C8312` (open triangles), `fig3_C8313` (filled circles),
  `fig3_C8314` (open circles, both of the overlapping pair at the arrow), `fig3_C8119` (filled squares), `fig3_C8167` (open
  diamonds) and `fig3_curve` (the drawn fit, between the markers). Abscissa from six ticks (0 to 500 mM), ordinate from the ticks at 0.6
  and 0.3 and the axis line as zero. Markers are placed by sliding a shape of their own size over the ink. The abscissa
  is drawn slightly tilted, which is added to the intervals. The rates are those plotted, after the scaling the caption gives.
  Not told apart: a fourth triangle, possibly under the open circle near 100 mM (q_fig3_hidden_point).
- **Fig. 4 A** (C81.18, tails at -60, -80, -100 and -120 mV in 300 and 100 mM K+): read. `fig4A_m60a`, `fig4A_m60b`, `fig4A_m80a`,
  `fig4A_m80b`, `fig4A_m100a`, `fig4A_m100b`, `fig4A_m120a`, `fig4A_m120b`. Scales from the 2 ms bar and the bar of one-half natural
  log unit; time runs from the left end of the drawn records, and each record is relative to its value at 0.5 ms. The
  caption does not print the holding potential or the pulse before the tails. The printed scales give strikingly slow closing (q_fig4_bar).
- **Fig. 4 B** (ratio of time constants against potential): read. `fig4B_C8118` (filled triangles, four) and `fig4B_C8167` (open
  triangles, seven, from -80 to -200 mV; the text says from -60, but no open triangle is drawn there). Abscissa from four ticks, ordinate from
  0.6, 0.4, 0.2 and the axis line. Each is read at the centre of its bounding box, with the distance to the centroid in the
  interval; where two overlap, the filled one is placed by its top and the open one by its base.

## What the figures say about the open questions

- **q_ghk_tail_range**: each pulse's own currents are now read, and Eq. 1 is checked pulse by pulse (`cmp_ghk_tail_by_duration`, q_ghk_by_duration).
- **q_ghk_tail_4ms**: the printed range 5-8 mA/cm^2 does not hold for the 4-ms tail (q_fig1_tail_range); the miss is smaller, not gone.
- **q_fit_one_axon**: the constants are refitted to the points of all five axons (`run_fit_all_axons`) and come near the printed ones.
- **q_tau_235**: the time constant printed for that point is not what its record shows, in Fig. 2 A or in Fig. 1 A (q_fig2_tau_a).
- **q_fig4_protocol** and **q_scale_factors** are not settled by the figures. The level of the ratios is a new question (q_fig4_ratio_level).
