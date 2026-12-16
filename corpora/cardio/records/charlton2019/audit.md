# Audit of charlton2019 (second reading, 2026-12-03)

## Checked, no change

- Every value in `data.yaml` was checked against the page images (pp. 2, 4, 5, 8, 9, 16, 17, 18): Table A2 coefficients (p. 17), Table 1 means, SDs and counts (p. 9), Fig. A2 legends (p. 18), k1 = 3 x 10^6, k2 = -13.5, the k3 polynomial (p. 16), rho = 1,060 (p. 2), 3^6 = 729 and 6 x 729 = 4,374 (p. 5), 537, 3% and 32% (p. 8). The digits, signs, exponents, units and pages all match. No transcription error was found.
- The models `sv_age`, `hr_design`, `lvet_design`, `map_sd_age`, `length_age`, `diameter_age`, `pvc_age` (Table A2, p. 17) and `wave_speed_eq3` (Eqs. 2-3, p. 5; k3 polynomial, p. 16) match the printed equations. No model was changed.
- The first reader's questions on the implausible-subject denominator (p. 8), the LVET legend (p. 18), the PFT (p. 9), the diameter trend (p. 17) and the PVC unit (p. 9) were rechecked against the pages. Their arithmetic holds.
- There is no `added.yaml`. No model input is an unstated value: the 25-yr baselines come from Table 1 and the SD design from p. 5. Agreed.

## Added

- Data, p. 17 (Table A2 SDs left out by the first reading): `pft_sd_a2` (11.0), `rfv_sd_a2` (0.630), `len_sd_pct_c`/`len_sd_pct_d` (10.7 + 0.107 x age), `pvc_sd_pct_c`/`pvc_sd_pct_d` (35.2 - 0.311 x age).
- Data, p. 4 (text values that Table A2 repeats): `pft_text` (79), `pft_sd_text` (11), `rfv_text` (0.73), `rfv_sd_text` (0.63), `lvet_text` (282). Consistency comparisons with Table A2: `cmp_pft_text_a2`, `cmp_pft_sd_text_a2`, `cmp_rfv_text_a2`, `cmp_rfv_sd_text_a2`, `cmp_lvet_text_a2`.
- Data, p. 9 (Table 1): the "All subjects" column for HR, SV, CO, proximal aortic length, PVC and aortic MAP, means and SDs (`*_all_t1`), plus the per-age rows `co_sd_t1`, `len_sd_t1`, `pvc_sd_t1` and `map_aortic_t1`.
- Models `pooled_hr`, `pooled_sv`, `pooled_co`, `pooled_len`, `pooled_pvc`, `pooled_map` (p. 9): the n-weighted pooled mean and SD of the per-age columns. Runs `run_pooled_*` and comparisons `cmp_pooled_*` (consistency) test the "All subjects" column. A hand calculation reproduces all twelve values to the printed digit: for example, length 95.1 ± 10.9 is obtained from SDs of 0.0 at every age.
- Data `ci_99` and `z_2575`, model `z_quantile`, run `run_z_99` and comparison `cmp_z_99` (p. 5): the 99% interval is printed as mean ± 2.575 SD, while the normal quantile is 2.5758. The printed value is truncated, not rounded.
- Quantities: `peak_flow_time_spread`, `reverse_flow_volume_spread`, `proximal_aortic_length_sd_pct(_slope)`, `pvc_sd_pct(_slope)`, `confidence_level`, `cardiac_output_spread`, `proximal_aortic_length_spread`, `pvc_spread`, `mean_arterial_pressure`.
- Question `q_z_2575` (possible_error, p. 5): 2.575 against 2.5758.
- Question `q_eq1_reading` (reading, p. 4): a disagreement with the first reader's choice not to model Eq. 1. Eq. 1 gives 248 ms at the baseline, so it can only describe changes in LVET. Read as a change law, it brings the LVET SD to about 25 ms at 25 yr, against 23 ms in Table 1 and 19.0 ms in `cmp_lvet_sd`. The first reader's scope is left unchanged.
- Question `q_unvaried_sd` (reading, p. 5): Table A2 gives SDs for length, PVC, PFT and RFV, but these properties were not varied in the database. This agrees with the Table 1 SDs of 0.0.

## Not changed

- Simulated outputs (pressures, PWVs, indexes, R2 values in Fig. 9 and MAPEs in Fig. 10, p. 13) need the 1D model, which is not runnable (`q_pwdb_not_runnable`). Figures are for the next job.
