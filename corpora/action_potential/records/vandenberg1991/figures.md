# Figures of vandenberg1991

All readings are code readings (`figures/`), calibrated from the image itself; checked with
`boxgraph figure check` and the overlays in `figwork/` (not committed).

## Read

- **Fig. 2** (p. 8), three panels: per-voltage rate estimates with SE bars (`fig2_a_pts`, `fig2_c_pts`,
  `fig2_b_pts`, `fig2_d_pts`, `fig2_g_pts`, `fig2_f_pts`; open/filled symbols per panel) and the fitted
  lines (`fig2_*_line`), log10 rate axis calibrated on the labelled decades. (Earlier pass.)
- **Fig. 4** (p. 9), four panels: openings per 22-ms record, hatched bars (data, `fig4_m*_data`) and open
  bars (model 3, `fig4_m*_pred`); y ticks every 0.1 counted up from the baseline. (Earlier pass.)
- **Fig. 5A** (p. 10), four panels: open-time histograms, open bars (`fig5a_m28_bars` ... `_m58_bars`,
  measured) and model 3's density line (`fig5a_m*_curve`, read at 0.1-1.5 ms; at -58 mV only to 1.1 ms,
  beyond which the line runs on the bar tops and the baseline). Calibration: the baseline is 0 and the
  y ticks (labelled every 0.2) are 0.1 apart; the y axis is t = 0 and the x ticks are 0.5 ms apart; misfit
  under 0.002 in y and 0.01 ms in x. Bars: 0.2-ms bins, grid fitted to the bar edges (misfit 2-15 px);
  each bar's value is its top edge; bars no taller than two line widths are given as 0 with that height
  as the interval. The line is traced as the smoothest falling path through the image with the bar edges
  removed; where it runs along a bar top the interval is the whole merged run.
- **Fig. 5B** (p. 10), four panels: closed-time histograms (`fig5b_m*_bars`, 0.1-ms bins) and model 3's
  closed-time density line (`fig5b_m*_curve`, read 0.15-2 ms), as for 5A (y ticks 0.1 apart, x ticks 1 ms).
  Beyond about 1.5 ms many bar tops merge with the line; their intervals cover the merged run.
- **Fig. 6A, 6B** (p. 11): the four points of mean open and mean closed time. (Earlier pass.)
- **Fig. 7A, 7B** (p. 11), read later on request (2026-12-22; replaces "left out" below for Fig. 7):
  `fig7_currents` (datum `fig7_currents_d`), the dots of nine records in one reading, 9 to 14 times each; each
  point's note names its record.
  - Which record: by order on each column of dots. Panel A has five records, but the legend names four
    potentials. The fifth (first to peak, third in size; probably +22 mV) is not read: q_fig7_five_records.
  - Dots: all dots of a panel stand on one column grid (33.4 px in A, 32.1 px in B; misfit 4.0 and 2.0 px).
    The fitted lines are removed by an opening, and a dot is read only where the ink on its column is one dot
    tall, so no overlapped dot is read. Not readable: -48 and -38 mV before 0.37 ms, -18 and +2 mV near
    their crossing (1.2 to 1.5 ms), most tails between 0.09 and 0.16 ms where all five cross (-38 and -28 mV to
    0.25 ms), and -98 and -78 mV after 0.5 ms, where they merge with each other and the zero line.
  - Scales: the bars, 200 pA = 548 px and 1 ms = 550 px in A, 50 pA = 426 px and 1 ms = 1334 px in B. Two
    bars give no tick misfit; half a pen width of the bar's length is in the intervals. Zero current is a
    straight line through the dashes (misfit 2.3 and 1.5 px).
  - Zero time is not marked. A: where the fitted lines leave the zero line together, known to about 0.07 ms.
    B: where the lines drop from the end of the -8 mV pulse, known to about 0.02 ms. This error is in each
    note, not in the current's interval; on the steep limbs it matters more than the interval does.
  - Not read: the fitted lines, and the current during the -8 mV pulse of B (not asked for).
  - No run or comparison: the record's models give the open probability (`ext_states`), not a current. The
    paper scales it by its current equation and a fitted factor it does not print.
- **Fig. 9** (p. 13), three panels stacked in one frame: first-latency histograms averaged over three
  patches, hatched bars with SD error bars (`fig9_m28`, `fig9_m38`, `fig9_m48`; error_bars: sd).
  Calibration: frame edges are 0 and 10 ms with the bottom ticks at 2-8 ms; each panel's baseline is
  0.00 and its y ticks (on both frame edges) are 0.05 apart. Bins of 0.3 ms, grid fitted to the bar
  outlines (5-14 px wide columns dark over 36 px above the baseline; misfit 4-18 px). The bar top is
  where the hatch fill (9x9 dark share >= 0.3) ends; the error bar is the capped stem at the bin centre,
  upper end read, lower end hidden in the bar and taken as its mirror. Bins with no capped stem say so.
  The predicted line (extended model) is not read: it runs inside the hatched bars over most of its
  length.
- **Fig. 10** (p. 15), three panels: the eight rate lines of the extended model (`fig10_y`, `fig10_a`,
  `fig10_c`; `fig10_b`, `fig10_z`, `fig10_d`; `fig10_g`, `fig10_f`), read at -68 to -22 mV (the frame edges
  are left out). Log10 axis calibrated on the long ticks (100, 1000, 1E4 and the bottom edge at 50),
  misfit 1.7-2.5 px; x on the labelled ticks -70 to -20, misfit 4.5-9 px (carried into y by the local
  slope). Each line is picked by its order at one frame edge, traced, and then followed through the
  crossings (a with c near -24 mV, b with d near -60 mV, z with b near -30 mV) by the dark run nearest the
  straight line through its first 250 px.
- **Fig. 11** (p. 16): the predicted line, the Keynes (1986) triangles and the Bezanilla and Armstrong
  (1977) circles. (Earlier pass.)
- **Fig. 13** (p. 17), three panels: the open probability O (thick solid line, `fig13a_open`,
  `fig13b_open`, `fig13c_open`) and I_tot (dash-dot-dot, `fig13*_itot`, read where it is the top curve).
  Calibration: the frame edges are t = 0 and 5 ms and probability 0 and 1, refined with the inner ticks
  (misfit 3-7 px). O is isolated by a morphological opening that removes every line thinner than it, then
  traced leftwards from the right edge; I_tot is traced leftwards from the topmost run at the right edge,
  bridging the gaps of its dash pattern. At -40 mV O is read from 0.75 ms (earlier it merges with the
  crowded closed-state curves).

## What the new readings settle

- **q_fig13_voltages**: the panels of Fig. 13 are labelled +10, -20 and -40 mV, as the text (p. 13) says;
  the legend's -10 and +20 mV are the misprint. The extended model run at the panel voltages reproduces
  the read O and I_tot curves of all three panels; run at the legend's +20 and -10 mV it does not
  reproduce the O curves (`cmp_fig13*_legend`). See q_fig13_panels.
- **Fig. 10** reproduces Table 3: all eight plotted lines agree with the printed rate equations.
- **Fig. 5**: model 3 with the Fig. 2 line fits reproduces the open-time density lines but not the
  closed-time lines at -28 and -38 mV (q_fig5_closed_curve), the same gap as q_closed_time.

## Left out

- **Fig. 1** (p. 4): example single-channel current records (single random trajectories).
- **Fig. 3** (p. 8), four small panels of model 3 first-latency histograms: faint, about 50 hatched bars
  of 0.2 ms per 1-inch panel with the line drawn over them. Not read in this pass; the averaged and larger
  Fig. 9 histograms of the same quantity are read instead.
- **Figs. 7, 8, 14**: macroscopic ionic and gating current traces with fits, given as traces; reading
  them would mean digitizing hundreds of points per trace of currents in arbitrary units.
- **Fig. 12** (p. 16): tail-current rates and inverse open times as dozens of overlapping open symbols of
  four shapes (and SE bars) that cannot be told apart reliably; its lines d and f are the Table 3 rates
  already read in Fig. 10.
- **Fig. 13**: the closed-state curves C1-C5 (dotted and dashed lines that cross and overlap).
- **Figs. A1, A2**: diagrams.
