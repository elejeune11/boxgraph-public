# Figures of bernaerts2025

Every reading below is calibrated by code from the page image (`figures/*.py`), checked with
`boxgraph figure check` and its overlay inspected (`figwork/<id>.png`, not committed): the magenta marks sit on
the curve, point, bar top or cell that was meant. Quoted misfits are the largest tick-calibration residuals.

## Read

- **Fig. 6C** (`fig6c_r2`, p. 11; first pass): the 13 per-parameter R2 of the rank-2 sRRR model (entire
  MOp dataset), markers found as the centres of the thick dark blobs, y calibrated on the ticks 0.0-0.6
  (misfit < 0.001). Overlay now inspected: all 13 crosses on the markers. Their mean (0.200) is compared with
  the printed "Multivariate R2 = 0.20" (`cmp_mean_r2`).
- **Fig. S14C** (`figS14c_r2`, p. 32): the 14 per-parameter R2 for V1, same code; misfit 0.0000; values
  0.339 ... 0.007, mean 0.118, compared with the printed "Multivariate R2=0.12" (`cmp_mean_r2_S14c`). This
  answers `q_figS14c_unread`, and both panels agreeing with the mean-of-R2 reading supports the reconstruction
  in `q_multivariate_r2`.
- **Fig. 6B** (`fig6b_rank2`, `fig6b_fullrank`, p. 11) and **Fig. S14B** (`figS14b_rank2`,
  `figS14b_fullrank`, p. 32): cross-validated R2 against the number of selected genes, navy (rank 2) and
  orange (full rank, r = 13 / 14) lines, traced by colour, the largest connected component after bridging the
  gap cut by the dashed line at 25 genes; axes on the ticks 0.0/0.2/0.4 and 0/20/.../80 (misfit <= 0.011
  genes, 0.0001 in R2). The rank-2 MOp curve at 25 genes (0.170) is compared with the text's 0.17 ± 0.03
  (`cmp_r2_cv_25_fig6b`, via the processing model `r2_at_genes`).
- **Fig. 4B** (`fig4b_experiment`, `fig4b_model`, p. 9), **Fig. S3** (`figS3_experiment`, `figS3_model`,
  p. 21), **Fig. S4** (`figS4_experiment`, `figS4_no_rss`, `figS4_model`, p. 22): ephys distance to the k-th
  closest prior simulation, k = 20 ... 990; each line traced by its colour (grey markers "1/2/3" bridged), the
  shaded band around it returned as the error bar (`error_bars: unstated`; the captions do not say what the
  band is). Pixels are classified by nearest palette colour, with the band-overlap colours (S3, S4) counted for
  both series. Ticks 0/1/2 (S4: -1 ... 4) and 0/500/1000; misfit 0.85 ranks and 0.003 (4B, an embedded raster),
  0.06 ranks and 0.0005 (S4), 0 and 0.0003 (S3). Fig. S4's blue and orange lines repeat Fig. 4B's MOp
  quantities and are compared with them point by point (`cmp_fig4b_S4_experiment`, `cmp_fig4b_S4_model`).
- **Fig. 3A** (`fig3a_npe`, `fig3a_npen`, p. 8), **Fig. S2a** (`figS2a_*`, p. 20), **Figs. S5A-S10A**
  (`figS5a_*` ... `figS10a_*`, pp. 23-28): per-feature model fit error of the NPE (orange) and NPE-N (green)
  MAP simulations, one row per feature (row order in each reading's `what`). Rows from the 23 y ticks, shifted
  by the measured dot-to-tick offset; x on the ticks 0/2/4 (S9A, S10A: 0.0/2.5/5.0; `figS9a_*.py`), misfit
  <= 0.001. Partly hidden orange dots are placed one radius in from their visible edge; wholly hidden ones get
  the green value with a one-radius interval. Rows with no dot are left out: S10A rows 21-23 (no green dot),
  S8A row 22 and S9A row 21 (green dot almost wholly under the trace inset), S8A row 20 orange, S2a row 21
  green (`q_fit_error_dots_missing`).
- **Fig. S11a, S11b** (`figS11a_freq`, `figS11b_freq`, p. 29): total height of each stacked bar (the split
  into 1st-5th selections is not read), y on the ticks 0-8 / 0-400 (misfit 0.001 / 0.000). The bars of a sum
  to 50 (10 runs x 5 features for one neuron); those of b to about 2500, i.e. 50 neurons, as the text says, not
  the caption's 955 (`cmp_S11b_neurons_*`, model `implied_neurons`, `q_s11_counts`).
- **Figs. 2B, 8B, S13B** (`fig2b_*`, `fig8b_*`, `figS13b_*`; nine feature panels each, pp. 5, 13, 31): one
  point per family. 2B: x = experimental feature, y = closest prior simulation; 8B and S13B: x = simulation
  from the family-average NPE-N MAP estimate, y = from the family-average sRRR prediction. Each axis calibrated
  on its two labelled ticks (labels read from the page at 600 dpi); points found per family colour, partly
  hidden ones centred by a fixed-radius circle fit. Not found: in 2B AHP the Pvalb point (not visible) and the
  Vip point (clipped at the top edge, value >= 2); in S13B AP CV the Pvalb point (hidden under Vip). The family
  of each point is in its reading note. No comparison is made: the paper only says the values "match".
- **Fig. 7A, 7B** (`fig7a_<param>`, `fig7b_<param>`, p. 12) and **Fig. S15A, S15B** (`figS15a_*`,
  `figS15b_*`, p. 33): heat maps of Z-scored parameters per family (columns 1-6) and cell type; one reading per
  parameter row, x = column. Values by inverting the colour bar, calibrated on its five ticks (-1.0 ... 1.0);
  the interval spans the colour-bar rows of indistinguishable colour; cells at the colour-bar ends are marked
  saturated (interval open on that side). S15 is read with both panels in one crop so panel B keeps panel A's
  column positions; its white column (Vip Igfbp6 Pltp, column 33) has no value.

## Left out, and why

- Figs. 1, 4A, 6A: drawings without values.
- Figs. 2A, 8A, S13A and the trace panels of 3A/3B, 4B, S2-S10: single voltage traces (experiment and
  simulations from unprinted parameter sets); a single trajectory, no values to check.
- Figs. 3B, S2b, S5B-S10B: posterior marginals (1-D densities without a density axis, 2-D colour maps
  without a colour bar); their shapes are not values, and the guide says not to take posterior summaries as
  printed values.
- Figs. 5, S12 and the embeddings of 6D, S14D: t-SNE or sRRR latent-space scatter of hundreds of cells with no
  value axes; the gene and parameter overlays are colour maps without colour bars.
- Fig. 6B and S14B are read only along their lines: the individual markers (one per tested number of genes)
  lie on those lines and are not read separately.
