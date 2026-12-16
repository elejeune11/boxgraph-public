# Audit of kobayashi2015

Second, independent reading against the page images (pages 2-8). No figures were rendered or read.

## Checked, no change

- `data.yaml`, Table 1 (p. 4): every count, percentage, mean, SD and p value of all rows (patient characteristics,
  hormonal status, medications, chest pain, stress tests, CFR/IMR/FFR, QCA and IVUS indexes, IVUS n = 106/36)
  agrees with the page image. Numbers, signs and units are correct.
- `n_*`, `pct_*`, `age_all`, `age_all_sd` (p. 4, Results): 157 / 117 (74.5%) / 40 (25.5%), 142 of 157 (90.4%), age 53.7 ± 11.9. Agree.
- `ds_all`, `ffr_all`, transit times, `cfr_le2_*`, `imr_ge25_*`, Spearman rho 0.58 / 0.53 and p (p. 5, Results; also Fig. 3 labels): agree.
- `rho_vi`, `p_rho_vi` (p. 4, Statistical analysis): 0.88, p < 0.001. Agree.
- Table 2 (p. 6): B, SE, 95% CI and p for all five coefficients agree. The minus signs (female and ACEI/ARB rows, both
  outcomes, with negative CI bounds) are on the page image, as the first reader recorded (`q_regression_signs`).
- Fig. 4 labels (p. 7): all 16 subgroup means and SDs and the four ANOVA p values agree with the image, including
  the partly hidden IMR B label 22.1 ± 10.4 and resting Tmn B 1.17 ± 0.44.
- Models `ffr`, `cfr_thermo`, `imr` (p. 3, Methods and Fig. 1 legend): FFR = Pd/Pa at hyperemia, CFR = resting Tmn /
  hyperemic Tmn, IMR = Pd at hyperemia x hyperemic Tmn. The code is the printed definition in each case.
- Model `percent_plaque_volume` (p. 4): 100 x (vessel VI - lumen VI) / vessel VI, as printed.
- `percent_diameter_stenosis` is correctly marked `reconstructed` (no definition printed).
- Statistics models (t tests, chi-square/Fisher, ANOVA from summaries, pooled mean/SD, Spearman t approximation,
  regression CI/p): standard formulas, correctly coded.
- `added.yaml`: the regression df and the Fig. 4 subgroup sizes each have a basis and alternatives.
- Pages 1, 8 and 9 print no further numerical results.

## Changes

- None to data, models, runs or comparisons: no transcription error was found.

## Added

- `q_tmn_flow_volume` (overstated_claim, p. 6): the reading of shorter resting Tmn as higher resting flow ignores
  the smaller vessel volume index in women printed in Table 1 (Tmn = volume / flow).

## Not added (agree with the first reader's scope)

- Univariate p values of age vs IMR (0.005) and vs hyperemic Tmn (0.045) (p. 5): no coefficient or n printed, so
  nothing to recompute.
- Fig. 4 post hoc p values (A vs D for CFR 0.002; A vs C 0.03 and A vs D 0.002 for resting Tmn; p. 7): need the
  subgroup sizes and the post hoc test, neither printed.
