# Figures of teeter2018

Figure pass, 2026-12-10. Every reading is code in `figures/` (shared methods in `_lib.py`,
`_fig5.py`, `_fig4b.py`, `_ari.py`, `_boxes.py`, `_sfig16.py`, `_sfig17.py`); each calibrates its
axes from the image (tick marks matched to the printed labels, straight-line fit, misfit carried
into every interval) and was checked on its overlay in `figwork/`. The main-text figures are vector
graphics; the SI box plots and SI Fig. 16 are embedded rasters (blurred at 900 dpi), which the
intervals allow for.

## Main article

- **Fig. 1** (p. 4): left out. A schematic of the model state variables and example voltage traces
  of two cells with scale bars only (no calibrated axes).
- **Fig. 2** (p. 6): the cell-count table is printed (recorded as `n_lines_*`, `n_groups`); the
  stimulus and response traces are drawings with scale bars only: left out.
- **Fig. 3a-f** (p. 7): left out. Scatter clouds of the fitted parameters of 645 cells, overlapping,
  with 18 overlapping normalized histograms per side; individual points and lines cannot be told
  apart. Their group and cluster medians are printed in SI Tables 2-4 and recorded from there.
- **Fig. 4a** (p. 8): left out. Spike rasters of single trials of two cells (no value axis).
- **Fig. 4b** (p. 8): read, 10 panels x 3 lines (`fig4b_<cell>_g<level>_{data,pair,ratio}`, plus
  `_ratio_rest` for red vertices where the blue line is hidden). Per panel: right-frame ticks matched
  to 70-100 and the bottom frame to 60 (misfit < 1 px), x from the frame lines (0, 20 ms) and the
  bottom ticks (5, 10, 15 ms). Lines read at their vertices (1, 4, 10, 20 ms) by fitting each
  neighbouring segment by colour; vertices clipped below 60% or hidden under the thick red line are
  not read. The black line is identical in all five panels of a row (`cmp_ev4b_data_*`, reproduced).
  SI Eq. 42 (`ev_ratio`) applied to the blue and black lines misses the red line in every panel
  (`cmp_ev_ratio_*`); with the y labels taken 10 points too high (`ev_ratio_axis_offset`,
  `fig4b_label_offset`) it reproduces all Ctgf panels and comes within 0.8 point in Htr3a, where the
  blue line lies mostly under the red one and its visible edge biases the reading. The black EV_D
  reaches ~109% on the printed axis, impossible by SI Eqs. 39-40: see `q_fig4b_axis_labels`.
- **Fig. 5** (p. 9): read, all 19 lines (`fig5_all`, `fig5_inh`, `fig5_exc` thick; 16 thin lines
  `fig5_<line>`, identified by their flat colours, which match the Fig. 2 key). Left-frame ticks
  matched to 50-100 (misfit 0.5 px; the tick at 70 hidden under the black line is placed by the
  tick spacing), x from the frame lines (GLIF1, GLIF5) and bottom ticks. Vertices extrapolated from
  both segments; intervals include each segment fit's sensitivity to its window. Five vertices hidden
  under the thick black line are not read (Cux2 at GLIF1-2, Htr3a at GLIF1, Rbp4 at GLIF5). All 19
  lines reproduce the Table 3 medians (`cmp_fig5_*`). The Chat line is drawn at GLIF2, 4, 5, where
  Table 3 prints NaN: `q_fig5_chat`.
- **Fig. 6** (pp. 11-12): bottom panels read (`fig6L_{avoi,ari,avoi_rand,ari_rand}`,
  `fig6R_{avoi,ari}`): left- and right-axis ticks (outward, on the frame) matched to their labels,
  categories from the bottom ticks; legend blanked; vertices from segment fits, widened by a line
  width where another curve overlaps. The text's '~0.08', '~0.12', '~0.18' (ARI) and '~0.8', '~1.3'
  (AVOI) are recorded (`ari_text_cre`, `avoi_text_cre`); approximate values get no verdict, but the
  readings (0.074, 0.075, 0.118, 0.179; 0.73, 0.83, 1.24, 1.33) settle them. The top six dot-plot
  panels are left out: circle area encodes a fraction but no size key is printed, so no area can be
  calibrated; the dendrogram node numbers are printed percentages, not plotted values.
- **Fig. 7** (p. 13): bottom panels read (`fig7L_*`, `fig7R_*`) as Fig. 6; the categories shared
  with Fig. 6 reproduce it (`cmp_clu6_7*`). Dot-plot panels left out as in Fig. 6.

## Supplementary Information

- **SI Fig. 1** (p. 17): left out. (a, c) overlaid spike waveforms of single sweeps of two cells;
  (b, d) scatter of hundreds of overlapping pre/post-spike voltages of one cell each, with a fitted
  line whose parameters are not printed; (e, f) scatter clouds of all cells (f repeats Fig. 3b).
- **SI Fig. 2** (p. 18): left out. (a) single voltage traces with scale bars only; (b-e) scatter
  clouds of all cells, overlapping (c, e repeat Fig. 3c, d).
- **SI Fig. 3** (p. 19): (a, b) right panels read (`sfig3{a,b}_dots`, `sfig3{a,b}_fit`): the
  threshold at spike initiation against time since the last spike for the two example cells, and
  the red exponential fit at chosen times. Frame ticks matched to the labels by their spacing
  (a tick hidden by a dot is skipped). Dots found by morphological opening; vertical stacks give
  their top and bottom dots, side-by-side overlaps their centre with the blob's height as interval;
  dots partly under the red line or cut by the frame (about five in panel a) are not read. The fit
  parameters for these cells are not printed, so nothing is compared. The left panels (stimulus and
  voltage traces of single sweeps) and (c, d), which repeat Fig. 3e, f as scatter clouds, are left out.
- **SI Fig. 4** (p. 20): left out. Scatter clouds of per-cell explained variance against spike
  statistics, overlapping.
- **SI Fig. 5** (p. 21): left out in this pass. One example cell's noise-voltage histogram,
  cumulative distribution and autocorrelation with fitted curves; the fit parameters are not
  printed. The bars are separable and could be read later.
- **SI Fig. 6** (p. 22): read, 15 readings (`sfig6_{exc,all,inh}_{median,q1,q3,p05,p95}`): box
  plots with the measured threshold. Left-frame ticks matched to 0.2-0.8, frame lines to 0.0 and
  1.0. Boxes by colour; caps found beside the outlier dots that sit on them. The y axis is a
  fraction though titled '%'. Every median is below the post-hoc medians of SI Fig. 8, as the
  caption says.
- **SI Fig. 7** (pp. 23-24): left out. Scatter clouds of measured against optimized thresholds of
  hundreds of cells, overlapping.
- **SI Fig. 8** (p. 25): read, 15 readings (`sfig8_*`), calibrated as SI Fig. 6 (labels -20 to 100).
  Medians reproduce Table 3 (`cmp_sfig8_*_median`). Table 3's bracketed 'first and third quartiles'
  do not match the box edges in any of 30 cells (`cmp_sfig8_*_q1/q3`, not reproduced); they lie
  close to the 5%/95% whisker caps: `q_table3_brackets`.
- **SI Figs. 9, 10** (pp. 26-27): read, 8 lines x 5 statistics each (`sfig9_<line>_*`,
  `sfig10_<line>_*`), boxes picked by their flat line colours (tolerance 25) and assigned to a level
  by position. Medians compared with the Table 3 rows (`cmp_sfig9_*`, `cmp_sfig10_*`). Medians on a
  box edge (Pvalb at GLIF3-5, Ndnf at GLIF2 and 5, Vip at GLIF2, Chat at GLIF5) and caps hidden by
  outlier dots are not read. SI Fig. 10 draws Chat boxes at all five levels, as Fig. 5 does.
- **SI Fig. 11** (p. 28): read, AIC differences, 2 panels x 5 statistics (`sfig11{a,b}_*`), gray frame
  (threshold 170), labels 6000/-12000 and 30000/-30000 at the frame lines. No printed counterpart.
- **SI Fig. 12** (pp. 29-30): bottom panels read (`sfig12L_*`, `sfig12R_*`) as Fig. 6 (legend in the
  bottom right); they reproduce the affinity-propagation dots of SI Fig. 16b, d (`cmp_sfig12_16*`).
  Top dot plots left out as in Fig. 6.
- **SI Fig. 13** (p. 31): left out. Confusion matrices of printed integer counts (no plotted values);
  they could be transcribed as tables and summed to 645 in a later pass.
- **SI Fig. 14** (p. 32): bottom panels read (`sfig14L_*`, `sfig14R_*`); the shared categories
  reproduce SI Fig. 12 (`cmp_sfig14_12*`). The last AVOI vertex of the left panel lies under the red
  line and is not read. Dot plots left out.
- **SI Fig. 15** (p. 33): (a) scatter of hundreds of cells with regression lines: left out
  (overlapping). (b) read (`sfig15b_x`, `sfig15b_sub`): five dots joined in level order; x reproduces
  the Table 3 medians (`cmp_sfig15b_x_table3`).
- **SI Fig. 16** (p. 34): (a-d) read (`sfig16{a,b,c,d}_{x,ari,avoi}`): frame ticks are faint (found
  beyond the frame's anti-aliasing halo); dots isolated by morphological opening and ordered along
  the polyline. Black GLIF1 in b, d lies under the red dot and line (not read; levels assigned by
  matching x with the red path); black GLIF4 in c is clipped by the frame (not read; x from the red
  dots). ARI/AVOI agree with Fig. 6 and SI Fig. 12; c, d x agree with SI Fig. 15b; a, b x do not
  agree with Table 3: `q_sfig16_ev_positions`. (e, f) left out in this pass: the same scores against
  the number of parameters, with points identified only by text labels.
- **SI Fig. 17** (p. 35): read (`sfig17{L,R}_{avoi,ari}`): bootstrap medians (open circles) with
  bars at the 5th/95th percentiles (recorded as `error_bars: range`, the caption's definition).
  Bootstrap medians are a different quantity from the full-data scores of Figs. 6-7, so they are
  recorded without a comparison.
