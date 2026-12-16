# Figures of hodgkin1952_hhk

Every figure that plots values is read with the record's own code (`figures/*.py`, `mode: code`),
calibrated from the page image. Each reading was checked with `boxgraph figure check`; the marks
sit on the intended curve or point. Two passes did the work. The first (Figs. 10, 13, 16) is kept
unchanged. The second (2026-12-10) added Figs. 8, 9, 11, 14, 15 and 17. The paper has no error
bars. The sign conventions are the paper's: V is the displacement from rest with depolarization
negative, and inward current is positive (drawn upward). The exception is Figs. 8 and 9, which are
read as drawn, with depolarization upward (quantity `shock_depolarization`).

## Read

- **Fig. 8 (p. 10), both panels**: `fig8_displacement` → datum `fig8_dV`. This is the initial
  displacement after a short shock against the shock charge, axon 18, 23 °C, for the ten labelled
  curves (153, 115, 77, 57, 38, −9.6, −19, −38, −77, −115 nC/cm²). The x value is each curve's label,
  matched to its dashed leader by order. The y value is the curve's starting tip: the stroke end
  nearest the leader's end, taken half a line width inside the edge. The scale comes from the two
  110 mV bars (cap rows; 1226 and 1244 px at 1200 dpi). Zero is the resting baseline beside "0",
  5.5 px from the bar cap. The interval adds the gap between leader end and tip (0–73 px). The seven
  unlabelled curves (charges listed in the caption) are left out because their tips overlap.
  The run `run_fig8_dV_09` computes dV = Q/C_M with the text's "about 0.9" µF/cm²
  (`cmp_fig8_dV_09`).
- **Fig. 9 (p. 11), both panels**: `fig9_displacement` → `fig9_dV`, the same reading for axon 17
  at 6 °C, with 120 mV bars (1310 and 1331 px). Read: 30, 11.8 (the leader labelled "11.8 to 12"),
  −5, −10, −20, −39, −79, −118. Left out: the 157 curve, whose tip the caption says "cannot be seen".
  The cap-to-baseline gap is 8.5 px (upper panel) and 23.5 px (lower), both in the interval. Runs
  with 0.9 (`cmp_fig9_dV_09`) and with axon 17's 0.74 from the Fig. 10 legend (`cmp_fig9_dV_074`).
  Finding: the apparent capacity rises with shock strength (q_fig9_dV_proportionality).
- **Fig. 10 (p. 13), main panel and inset** (first pass): `fig10_points`, `fig10_inset_points` →
  `fig10_iv`, `fig10_inset_iv`, the open circles. Calibration uses the shared oblique-axis code
  `_fig13.py`, with ticks every 10 mV and every 100 µA/cm². The abscissa misfit is 3.7 px
  (0.11 mV/px). The two lower ordinate labels are printed in inverted order; the tick lattice is
  used instead (q_fig10_axis). No model in the record predicts these points.
- **Fig. 11 (p. 14), record B**: `fig11_B_trace` → `fig11_B_iv`, current after a 65 mV
  depolarization, axon 41, 3.8 °C, read from 0.25 to 13 ms. The drawing is slightly rotated, so
  each dotted +1/0/−1 mA/cm² line is a straight-line fit through its dots, evaluated in the column
  being read. Dot scatter about those lines is up to 23 px. Time comes from the bottom row of
  0.5 ms dots, with t = 0 at the vertical bar under "0". The dots are hand-placed (25.7 px misfit;
  1 ms ≈ 225 px). The extremes are produced (`run_fig11B_extrema`) but not compared; the printed
  +600 and −1300 µA/cm² lie inside the read intervals (q_fig11_extrema).
- **Fig. 11 (p. 14), record A**: `fig11_A_trace` → `fig11_A_iv`, the 65 mV hyperpolarization. Zero
  is midway between its ±1 lines, and the 10 px gap to the trace's own pre-step level is added to
  every interval. It reads 0.04–0.07 mA/cm² ± 0.08 (the text: "about 30 µA/cm²").
- **Fig. 13 (p. 16), main panel** (first pass): `fig13_A_points` (open circles, 0.63 ms) and
  `fig13_B_points` (filled circles, steady state) → `fig13_A_iv`, `fig13_B_iv`, axon 41. The oblique
  axes are fitted from the scan, with an abscissa misfit of 1.2 px (0.17 mV/px). The local tick
  misfit is 2.5–3.4 px.
- **Fig. 13, inset** (first pass): `fig13_inset_A_points`, `fig13_inset_B_points` →
  `fig13_inset_A_iv`, `fig13_inset_B_iv`, the tenfold vertical scale near the origin. Points merged
  with the axes or with each other are left out.
- **Fig. 14 (p. 17)**: `fig14_m91`, `fig14_m104`, `fig14_m117`, `fig14_m130`, `fig14_m143` →
  `fig14_iv_m91` … `fig14_iv_m143`, five records of membrane current during large depolarizations,
  axon 41, 3.5 °C, read 0.1–3.5 ms. The scale is the 1 mA/cm² bar (320 px). Zero is the thick
  resting line at the left. The step is not marked, so t = 0 is the junction where the five records
  leave that line. That junction lies about 0.14 mA/cm² below the resting line; the zero is kept
  at the resting line. Time comes from the 4 kc/s marks (194.3 px per 0.25 ms, 32 px misfit). Each
  record is followed leftward from its labelled right end. At 0.1 ms the records still merge, and
  the intervals widen there. The readings bracket the printed −117 mV sign change of the early hump
  (q_figures_read).
- **Fig. 15 (p. 18)**: `fig15_6C_m50`, `fig15_6C_m88`, `fig15_6C_m100`, `fig15_6C_m113` (axon 17,
  6 °C, read 0.25–7 ms) and `fig15_22C_m50`, `fig15_22C_m88`, `fig15_22C_m100`, `fig15_22C_m113`
  (axon 18, 22 °C, read 0.1–1.4 ms) → `fig15_iv_*`, with uncompensated feed-back. Each column has
  its own 1 mA/cm² bar (316 px) and its own time base, from the 1 kc/s wave beneath. The narrow
  peaks belong to the 6 °C column (149.5 px/ms, 11 peaks, misfit 5.7 px); the three broad peaks to
  the 22 °C column (579.5 px/ms, misfit 5.2 px). Each record's zero is its baseline stub (a separate
  dash, or the stub drawn joined to it). t = 0 is where the record leaves that level. The late
  outward current at 22 °C is 1.5–1.8 times that at 6 °C (the text: about 1.5-fold;
  q_figures_read). The rate factor of six is not tested: it needs a fitted time course.
- **Fig. 16 (p. 19), traces and dotted curves** (first pass): `fig16_A_trace`, `fig16_B_trace`,
  `fig16_A_dots`, `fig16_B_dots` → `fig16_A_trace_iv`, `fig16_B_trace_iv`, `fig16_A_dotted`,
  `fig16_B_dotted`. The frame ticks are fitted top and bottom (the frame is skewed) and the current
  ticks per panel; tick misfit is up to 8.8 px. The legend's equation (`fig16_current`) is swept
  over the dotted curves (close) and over the traced records (not reproduced: the record carries
  the small ionic current and the peak the equation misses, q_fig16_peak).
- **Fig. 17 (p. 23), all six records**: `fig17_A_trace`, `fig17_B_trace`, `fig17_C_trace`,
  `fig17_alpha_trace`, `fig17_beta_trace`, `fig17_gamma_trace` → `fig17_A` … `fig17_gamma`, axon 34,
  4 °C, read 4.5–15 ms. There is one 20 mV bar per row. The B row's bar is about four times taller
  (1180 px against 276 and 273). Time comes from the two 0–14 ms axes (tick misfit 5.7 and 6.9 px).
  Each record's zero is its own level over 1–3 ms. The legend's C = A − 0.68B is run on the plotted
  A, B and α, β (`series_resistance_correction`, with `ratio_avg_fig17`) against the plotted C
  (close) and γ (reproduced; q_fig17_offset).

## Left out

- **Figs. 1–7** (pp. 4–9): apparatus drawings, photomicrographs and circuit diagrams, with no plotted
  values. Their dimensions (the 7 mm central channel) are recorded from the text and Fig. 1.
- **Fig. 12** (p. 15): eighteen membrane-current records of axon 41. These are the records the
  authors themselves read into Fig. 13 (at 0.63 ms and in the steady state), and Fig. 13 is read
  in full. The figure carries four current bars (0.1, 0.2, 1.0 and 2.0 mA/cm²), and neither legend
  nor text says which records each bar belongs to, so most records have no stated scale. Neighbouring
  records also overlap near their starts. The top record (+65 mV) duplicates Fig. 11 A at higher gain.

## Open questions this pass settles or adds

- q_figures_not_read: the figures it names are now read (q_figures_read).
- q_fig16_peak: the traced record A of Fig. 16 peaks higher than the equation. Both are now read
  point by point (`cmp_fig16_trace_A`).
- New: q_fig9_dV_proportionality, q_fig11_extrema, q_fig17_offset, q_figures_read.
