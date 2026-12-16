# Figures of xaplanteris2018

Second pass (2026-12-02), with the figure tools. The first pass read no figure (it had no renderer); its Fig. 1
display values are printed text and stay as they were. Every panel that plots values is now read by calibrated code
(`figures.yaml`, code in `figures/`).

All plots in the PDF are low-resolution rasters (about 200 dpi: at 1200 dpi each native pixel is a 6 x 6 px block),
so positions are known to about one native pixel. Shared code: `figures/_dots.py` (Figs. 3-4) and `figures/_fig5.py`
(Fig. 5); their docstrings give the method. Calibration: tick marks found in the image and matched to the printed
labels, straight-line fit, largest misfit added to every interval. The Pd/Pa readings of Figs. 3 and 4 land on the
0.01 grid of the printed values within 0.0003, which checks the calibration independently.

- **Fig. 1 (p. 3)**: a screenshot of the Coroflow console for one LAD measurement. Its values are printed digits on
  the display (FFR 0,84; Pd 91; Pa 108; Inf rate 20; Inf temp -4,44; Mix temp -0,66; Q 0,146 L/min; Qnorm 0,174 L/min;
  R 622), entered as printed data (`f1_*`). The pressure and temperature tracings are a single recording: left out.
- **Fig. 2 (p. 4)**: Pd/Pa at baseline and during infusion, one line per artery (about 129 lines). Left out: the lines
  overlap into a solid band and the end points of individual arteries cannot be told apart (the printed medians and
  IQRs are recorded instead).
- **Fig. 3 (p. 5), T, Ti, Q, R and Pd/Pa panels** (second against first measurement): read, `fig3_{T,Ti,Q,R,pdpa}_pts`
  -> data `f3_*_pairs`, **isolated dots only** (11, 26, 41, 20 and 44 of 129). The regression line and its dashed
  confidence curves are drawn in black about two native pixels wide, as thick as a dot, so dots on or touching them
  (most of the cloud) cannot be separated from them. Misfits x/y: T 1.5/2.4 px, Ti 1.6/2.4, Q 0.3/1.8, R 1.9/1.2,
  Pd/Pa 1.5/1.8 (1 px = 0.0015 degC, 0.004 degC, 0.26 mL/min, 1.1 mmHg/L/min, 0.0003). Recorded as measurements; no
  statistic is computed from them (a subset of outliers). The R panel's title prints the unit as mmHg*mL/min
  (q_fig3_R_axis_unit).
- **Fig. 4 (p. 6), T, Ti, Q, R and Pd/Pa panels** (Bland-Altman): every dot read, `fig4_*_pts` -> `f4_*_points`
  (T 120, Ti 127, Q 130, R 114, Pd/Pa 91 dots for 129 arteries). Dots are found by their black cores; fused groups
  are counted by their total darkness and split by k-means (their interval is one dot diameter, 22 px). The dense
  clusters (up to 60 dots in T, 55 in R) are such groups. Dots on the tick labels and the word "Average" are masked;
  coincident dots (identical pairs, common in Pd/Pa on its 0.01 grid) count once. x calibration: T on its -2.0 and 0.0
  ticks only (the others are hidden under the dotted bias line; the -1.5 tick, a gray column between dashes, sits
  where these two put it), Ti and Q on the ticks one native pixel below the dotted line (misfit 2.1 and 0.3 px), R on
  1000/1500/2000 (0.3 px), Pd/Pa on 0.7-1.1 (1.6 px); y misfits 0-4.8 px.
  The dotted **limit lines** are read as `fig4_*_ula` / `fig4_*_lla` -> `f4_*_{ula,lla}_line` (origin derived),
  each at three averages: T +0.174 / -0.197, Ti +0.781 / -0.685, Q +66.8 / -72.5 mL/min, R +208 / -206, Pd/Pa
  +0.065 / -0.062.
  Checks (`run_loa_*`, `run_ba_points_*`): the text's bias ± 1.96 SD reproduces the drawn limits for T, Ti, Q and R;
  for Pd/Pa the printed 0.06 ± 0.67 does not (limits 1.37 / -1.25 against +0.065 / -0.062): this settles
  q_pdpa_bias_sd, see **q_fig4_pdpa_limits** (the figure says bias about 0.002, SD about 0.033). From the points:
  biases reproduce in every panel; SDs reproduce for Ti and Q, are close for T, and miss for R (118 vs 106) and
  Pd/Pa (0.038 vs the printed 0.67; vs 0.033 implied by the lines). Spearman rho and ICC(3,1) from the pairs rebuilt
  as average ± difference/2 differ by 0.01-0.08 (ICC T and Ti close, the rest not reproduced) except rho Pd/Pa
  (0.930 vs 0.93) and ICC R (0.904 vs 0.90), which reproduce: the fused
  clusters' guessed positions limit these rank and pairing statistics (q_fig4_point_statistics).
- **Fig. 5 (p. 6), Rest and Hyperemia panels**: read, `fig5_rest_pairs`, `fig5_hyper_pairs` -> `f5_*_pairs`: one point
  per drawn segment (x without catheter, y with catheter), found by testing each pair of markers for a straight inked
  segment between them. 16 segments at rest and 21 in hyperemia for 25 vessels (vessels with identical value pairs
  share a segment). y misfit 2.0 px (0.0004). Medians of the segments (`run_fig5_medians_*`): hyperemia 0.900 / 0.860
  against the printed 0.90 / 0.87 (reproduced / close); rest 0.945 / 0.930 against 0.96 / 0.95 (close / not
  reproduced), see q_fig5_coincident_pairs.

Open questions the figures bear on: q_pdpa_bias_sd is settled by Fig. 4 (q_fig4_pdpa_limits). q_icc_abstract and
q_cv_definition are not settled: the ICCs computed from the read points are too uncertain to tell which ICC was
printed.
