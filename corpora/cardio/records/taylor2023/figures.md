# Figures of taylor2023

- **Fig. 1 (p. 3)**: schematic of the CFD workflow. A drawing, with no values.
- **Fig. 2 (p. 4)**: consort diagram. Its counts (256, 20, 19, 7, 7, 203 arteries; 169 and 144 patients) repeat
  the text of p. 3. Its three percentages (7.8%, 8.1%, 6.5%) are printed only in the boxes, which are part of the
  image and not of the page text. They are recorded as printed values (`pct_excl_*_fig2`), cited to the figure
  caption, and checked by `consort_flow`: each is the excluded number over the arteries remaining at that box. It
  has no plotted values to read.
- **Fig. 3 (p. 5)**: box plot of hyperaemic CMVR_CFD, male (grey box, x = 1) and female (white box, x = 2). It is read
  at 900 dpi (crop [840, 1140, 3600, 3960]) by `figures/_kit.py` in five readings: `fig3_median`, `fig3_q1`,
  `fig3_q3`, `fig3_whisker_lo`, `fig3_whisker_hi`, each with a datum `<reading>_read`.
  - Calibration: the y axis has labels but no tick marks. Each of the eleven labels (0 to 2000) is located by its
    text row, and its centre is fitted linearly to its value: 0.802 WU/px, RMS misfit 1.1 WU.
  - The boxes are found as three long horizontal lines with common ends, and the whisker caps as short horizontal
    runs on the box centre.
  - Intervals: half the line thickness plus twice the misfit, about +-5 to +-7 WU.
  - Comparisons with Table 2: the medians come out close or reproduced (`cmp_fig3_median`: 679 and 860 against 680
    and 860). The box edges are not reproduced (`cmp_fig3_q1`, `cmp_fig3_q3`: men 494-877 against 520-865, women
    639-1248 against 650-1,205); see `q_box_edges_vs_iqr`.
  - Whiskers: men 159-1401, women 221-1781. They are recorded only, because what they mark is not stated.
- **Supplementary figure 1 (p. 9)**: box plot of hyperaemic CMVR_CFD, White (grey, x = 1) and Black and Asian
  (white, x = 2). It is read at 600 dpi (crop [1400, 940, 3780, 3540]) with the same code in `figs1_median`,
  `figs1_q1`, `figs1_q3`, `figs1_whisker_lo`, `figs1_whisker_hi`.
  - Calibration: 0.808 WU/px, RMS misfit 1.0 WU. The axis is drawn in dark grey, so the axes and labels are found
    with a lighter threshold than the box lines.
  - Comparisons with Table 3's ethnicity row, which is now recorded as `t3_eth_median`, `t3_eth_q1`, `t3_eth_q3`:
    - Medians (`cmp_figs1_median`): 687 and 985 against 690 and 985. The White median misses by 3 WU, just outside
      its interval of +-6.
    - Box edges: White 505-906 against 520-890, and Black/Asian 707-1428 against 810-1,303. This is the largest
      difference (`q_box_edges_vs_iqr`).
  - Whiskers: White 159-1397, Black/Asian 613-1810.

This settles the earlier `q_box_plots_not_read` (see `q_box_plots_read`). The figures cannot settle the size of the
Black and Asian group (`q_ethnicity_group_size`), because a box plot does not show n.
