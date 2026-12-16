# Figures in wahl2026

All plotted figures are vector graphics; each panel was rendered at 600-2400 dpi and read by
code in `figures/` (shared helpers in `figures/_wahl.py`). Every reading finds the axis lines
and tick marks in the image and matches the ticks, in order, to the printed tick labels; with
vector rendering the tick positions fit a straight line to within a pixel (the misfit, at
least half a pixel, is added to every interval). Every
reading was checked with `boxgraph figure check` and its overlay in `figwork/`.

- **Fig. 1** (p. 2): overview drawing. Left out: no values.
- **Fig. 2** (p. 6), median share of the target model per iteration, five target models:
  read as `fig2_t0`, `fig2_t4`, `fig2_t9`, `fig2_t14`, `fig2_t19` (one per colour; 1200 dpi;
  ticks 0-20 and 0.0-0.8). Markers are found by sliding a disk of the marker radius (measured
  from the isolated marker at iteration 0) along the iteration column: the centre is where the
  disk holds the most of the colour with no paper inside, other line colours ignored (they may
  lie on top). Markers buried under others are left out of `at` (target 0: 13 of 21
  iterations read; 4: 12; 9: 16; 14: 16; 19, drawn on top: all 21). Intervals about ±0.003.
  `fig2_t19_start` (iterations 0 and 1, where all lines meet) is compared with the new model
  `target_share_start` (1/20 at the start, 0.81 after the first resampling, App. F.1.2 and
  G.1): **reproduced** (0.050 and 0.814). This settles the part of `q_figures_not_read` that
  concerns Fig. 2. The shaded bands are the "100% CI" of `q_fig2_ci`; they overlap too much
  to separate by colour and are not read.
- **Fig. 3(a)** (p. 7): code snippets. Left out: no values.
- **Fig. 3(b)** (p. 7), kidney data and posterior predictive, four diet panels (2400 dpi,
  one crop per panel; x ticks 0-300 min, y ticks 5 and 0; the right panels' ticks matched to
  the labels of the left panel in the same row, the top panels' x ticks to the labels printed
  under the panel below, as the axes are shared). **Measurements** (origin measured, Dluhy et
  al. 1972): `fig3b_<panel>_aldo` (navy circles) and `fig3b_<panel>_k` (light blue squares)
  at 0, 30, 90, 120, 300 min, with both error-bar ends. The point is the midpoint of the two
  caps of its error bar (caps are the only centred horizontal segments wider than a marker);
  where a cap lies under the other variable's marker or the line, the marker centre is found
  with the disk method and the bar is not read (noted per value). High K / High Na aldosterone
  at 0 min is not read (its lower cap and most of the marker are under the black axis mark
  and the line). Error bars of unstated kind (`q_fig3b_units`); the y axes have no unit.
  **Model lines**: `fig3b_<panel>_<var>_model`, read at 15, 60, 150, 200, 250 min, between
  the data, where no marker or bar lies on the line (a line run is one that continues 25 px to
  both sides). No model in this record predicts these; they are recorded for later records.
- **Fig. 4(a)** (p. 8), HH convergence (1600 dpi; ticks 0-10 and 280/260/240): `fig4a_mean`
  (mean line), `fig4a_band_lo`, `fig4a_band_hi` (95% percentile band edges; upper edge not at
  10, where converging ancestry lines cover it). Ancestry markers sit on every iteration
  column, so each value is the straight segments 50-180 px to either side, fitted and
  extrapolated to the column. No comparison: the axis stops at 10 of K = 15 iterations and the
  statistic is a mean, not the Table 1 median (`q_fig4a_iterations`). The ancestry overlay of
  one run is a single random trajectory: left out.
- **Fig. 4(b)** (p. 8): presence crosses of channel types per iteration of one run. Left out:
  categorical marks, no values on a scale.
- **Fig. 4(c)** (p. 8): voltage traces without axes or scale bars. Left out: cannot be
  calibrated.
- **Fig. 5** (p. 9), violins of -log p(xo|m) per subtype (1200 dpi; ticks 400-250):
  `fig5_median` (white bar), `fig5_q1`, `fig5_q3` (inner box ends) for the eight subtypes,
  numbered 1-8 in tick order. The base model has the lowest median of all subtypes, which
  bears on `q_base_consistently_outperformed` (new question `q_fig5_base_lowest`). Violin
  outlines (kernel densities) and whisker ends are not read.
- **Fig. D-1** (p. 21): prompting example. Left out: text.
- **Fig. F-2** (p. 28): rank heat map whose cells print their ranks as numbers; recorded as
  the table `rank_IM_per_seed` in the earlier pass. The colours repeat those numbers, so no
  colour reading.
- **Fig. G-3(a)** (p. 30), log normalized weights, target x candidate (600 dpi): rows of
  target models 0, 4, 9, 14, 19 (`figG3a_t0` ... `figG3a_t19`, the targets of Fig. 2) and the
  pale column of candidate 9 (`figG3a_c9`). A cell's colour is matched to the colour bar
  (ticks 0 to -1e5 matched on the bar's frame); intervals ±1000-2000 from colour resolution,
  and the diagonal cells (about 0) reach the bar's top frame. Rows and column agree where they
  cross (e.g. target 0 / candidate 9: -44860 in both). The other 15 rows are not read (same
  method; nothing in the record uses them).
- **Fig. G-3(b)** (p. 30), single-run share (1600 dpi): `figG3b_share` (all 21 iterations;
  every value lands within 0.002 of a multiple of 0.01, as a share of N = 100 must) and
  `figG3b_start` (iterations 0, 1), compared with `target_share_start`: **reproduced**.
- **Fig. G-3(c)** (p. 30): `figG3c_ess` (iterations 0-19) and `figG3c_tau` (the threshold
  line, 50.0). The resampling rule is borne out by (b) and (c) together (`q_tau_ess_value`).
- **Fig. G-4** (p. 32), running-best median against tokens, three panels (900 dpi; x ticks
  times the printed 1e6): `figG4_<task>_<method>` (40 points along each stepped line, x found
  in the image) and `figG4_<task>_<method>_end` (the line's last point). The new processing
  model `curve_final_value` takes the end value and is compared with Table 1: **not
  reproduced in all eight cells** (`q_figG4_end_vs_table1`). The 90% CI bands overlap and
  blend across methods; they are not read.
