# Figures of anderson2024: what was read and what was left out

All readings are by the record's own code (`figures/*.py`), calibrated on each crop's tick marks
(straight-line fit of the tick rows/columns to the printed labels; the fit misfit is added to every
interval). Shared helpers: `_lines.py` (Fig. 2B-D curves), `_bars.py` (grey bar charts), `_points.py`
(coloured line plots of the PDX lines), `_cms_points.py` (Fig. 2E-F markers), `_cms_bars.py` (their
error bars); each reading pins its helper by hash. Every reading was checked on its overlay
(`figwork/`).

## Panel by panel

- **1A**: left out, schematic.
- **1B-E**: left out, micrographs.
- **1F-I**: left out, kymographs of single cells.
- **1J**: read, `fig1j_hist` -> `fig1j_counts`: stacked histogram (U251 + PDX), count per 1 nm/sec bin
  from -8 to 6; processed by `histogram_stats` (n, mean, SEM against the printed 22, 2.2, 0.52).
- **2A**: left out, schematic.
- **2B**: read, `fig2b_ks0001`, `fig2b_ks0005`, `fig2b_ks001` (the three ks curves),
  `fig2b_avg` and `fig2b_max` (dashed 'Avg' and 'Max Exp Stretch' lines) -> `xs_fig2b_*`,
  `xs_fig2b_avg_line`, `xs_fig2b_max_line`; colour masks per curve, axes from ticks.
- **2C**: read, `fig2c_cs60`, `fig2c_cs40`, `fig2c_cs20`, `fig2c_cs10` -> `xs_fig2c_*` (cs = 20 and 10
  end at 120 min).
- **2D**: read, `fig2d_koff002`, `fig2d_koff001`, `fig2d_koff0005` (and `*_end`, at 145 min only for the
  slow spring-load runs) -> `xs_fig2d_*`.
- **2E**: read, `fig2e_cms` -> `rmc_2e_cms` (markers), and, new in the second pass, `fig2e_cms_bars` ->
  `rmc_2e_cms_bars` (same markers with both error-bar ends). Every bar is hidden in or merged with its
  marker (at 750 motors the caps touch the marker edges), so each is reported as at most the marker.
  The CMS is not run in this record (`q_cms_not_runnable`), so neither is compared.
- **2F**: read, `fig2f_cms` -> `rmc_2f_cms`, and, new, `fig2f_cms_bars` -> `rmc_2f_cms_bars`: bars with
  caps read at 750 and 1250 clutches; the others hidden in the markers (at most the marker). What the
  bars are is not stated (`q_fig2ef_bars`).
- **3A-B**: left out, tracks of single cells (wind-rose plots).
- **3C-D**: left out, MSD curves of single unidentified cells (about a dozen overlapping black lines,
  no cell can be told from another, no summary curve).
- **3E**: read, `fig3e` -> `rmc_fig3e`: grey bars, black 95% CI error-bar ends.
- **3F**: read, `fig3f_gbm44fbs`, `fig3f_gbm85fbs`, `fig3f_gbm80fbs` -> `rmc_3f_*`; point and
  same-colour error-bar ends per condition. GBM44 + FBS at 10 uM is under GBM85 + FBS (not found).
- **3G**: read, `fig3g_gbm12`, `fig3g_gbm117`, `fig3g_gbm39`, `fig3g_gbm85` -> `rmc_3g_*`. GBM117 at
  control, 5 and 10 uM and GBM39 at 50 uM are hidden under other markers (not found); bar ends of
  overlapping lines less certain than their intervals say.
- **3H**: left out, simulated speed against motor-to-clutch ratio with no numbers on either axis; the
  cell lines are placed by hand.
- **4A-B**: left out, tracks of single cells.
- **4C, 4D, 4E**: read, `fig4c`, `fig4d`, `fig4e` -> `rmc_fig4c`, `area_fig4d`, `ar_fig4e` (95% CI).
- **4F, 4G**: read, `fig4f`, `fig4g` -> `rmc_fig4f`, `rmc_fig4g` (95% CI).
- **4H**: read, `fig4h_gbm44fbs`, `fig4h_gbm85fbs`, `fig4h_gbm80fbs` -> `rmc_4h_*`; GBM85 + FBS at
  control hidden.
- **4I**: read, `fig4i_gbm12`, `fig4i_gbm117`, `fig4i_gbm39`, `fig4i_gbm85` -> `rmc_4i_*`; GBM39 at
  control hidden.
- **5A**: read twice. `fig5a_median` -> `se_fig5a`: the red line and red whiskers of each group.
  New in the second pass: `fig5a_cells` -> `se_fig5a_cells`, every single-cell dot (black or red
  pixels, the red lines removed by an opening; touching dots split by distance-transform peaks).
  53 control and 5 CD44 KO dots, all marked on the overlay; n per group is not printed, so this is
  the only count. The median of the dots is compared with the red line (`run_fig5a_median`,
  `cmp_fig5a_median`), and the whisker ends sit at the ranks of a 95% confidence interval of the
  median (min and max for the 5 KO cells): this settles what the caption leaves unsaid
  (`q_fig5a_whiskers`).
- **5B, 5C**: read, `fig5b`, `fig5c` -> `rmc_fig5b`, `rmc_fig5c` (95% CI).
- **5D**: read, `fig5d_gbm44fbs`, `fig5d_gbm117`, `fig5d_gbm39`, `fig5d_gbm85` -> `rmc_5d_*` (log y
  axis); GBM39 at control hidden.
- **6A, 6B, 6C**: read, `fig6a`, `fig6b`, `fig6c` -> `rmc_fig6a-c` (error bars not stated in the caption).
- **Supplementary Figs. 1-3**: not in the PDF (only their legends, pp. 16-20).

Where markers of two lines overlap partly, a read centre can be pulled a few pixels toward the other
marker (e.g. 3F GBM85 + FBS at control).
