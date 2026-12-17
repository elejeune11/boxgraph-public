# Audit of schroder2024 (second reading)

Auditor: boxgraph-auditor (agent), 2026-12-16. Checked against the page images, pp. 4-9, 18-24, 27, 29.
No figures were read (left for the figure job).

## Values checked: no transcription errors found
- Every value in `data.yaml` matches the page image: digits, sign, exponent and page. That covers Table S1 noise priors
  (p. 18), Table S3 Reference RMSE 6.87 (6.05) (p. 19), Table S7 DDM priors (p. 21), A7.3 counts 400 / 10 s / 300 / 200k /
  ≈180k / 1k (p. 21), Table 1 lower bounds (p. 7), B = 2.32 and posteriors 0.75 / 0.25 (p. 7), Fig. S4 2^11 = 2048 and
  2^20 ≈ 1M (p. 27), Table S12 HH priors including every exponent (p. 24), Iinj 2 uA/cm^2 and 1000 ms (p. 23), 41k / 31k /
  100k (p. 9) and 1k / n = 439 (p. 8). Nothing was changed.

## Models checked against the printed equations
- `hh_prior_spiking` (p. 23, Fig. S8 p. 29): the current balance matches the printed equation term for term. The prior
  graph matches Fig. S8 (S→I_L→K; K→Km; K→Na at 1/3; Km→Na; Km→CaL; CaL→Na; Na→Noise→E). No change.
- `bayes_factor` (p. 6): matches p(M1|xo)/p(M2|xo) · p(M2)/p(M1). No change.
- `ddm_model_prior` (p. 21, Fig. 5b): matches the words. No change.
- `ddm_lower_bound` (p. 21): the drift terms and the boundary b(t) = θ1 − exp(−t/θ2) match the page. **Disagreement**:
  the model is labelled "as printed" but uses |z| ≥ b(t) in place of the printed |d(z,t)| ≥ b(t). I left it as the
  first reader built it and added `q_audit_ddm_printed_rule` (reading).
- `ddm_lower_bound_collapsing`, `additive_gt_rmse`, `n_combinations`: consistent with their stated forms. No change.

## Printed results added (data, models, runs, comparisons)
- Parameter totals: Table S1 "seven" (p. 18), Table S2 "13" (p. 18) and Table S4 "28" (p. 19). They are checked
  against the sum of the θ listed per row. Added data `params_per_comp_S1/S2/S4` and `n_params_S1/S2/S4_printed`, model
  `table_totals`, runs `run_totals_S1/S2/S4` and comparisons `cmp_params_S1/S2/S4`.
- Component counts: the six (p. 18), eleven (p. 18) and 20 (p. 19) components are checked against the table rows. Added
  data `N_six_additive` and `N_eleven_additive`, and comparisons `cmp_ncomp_S1/S2/S4`. The 20-component check reuses the
  first reader's `N_twenty_additive`.
- "30 possible models" (p. 6): added data `n_models_additive_printed` and `N_noise_additive` (p. 4), model
  `n_possible_additive_models` (from words), run `run_n_models_additive` and comparison `cmp_n_models_additive`.
  Question `q_audit_possible_models_rule`.
- Averages of marginal performances: added model `mean_of_values`, five runs and five comparisons.
  - Table S3 Reference 0.88 and SBMI 0.86 (p. 19) from Table S1 (p. 18): data `perf_ref_S1`, `perf_sbmi_S1`,
    `perf_ref_S3_printed` and `perf_sbmi_S3_printed`.
  - DDM 0.87 (p. 7) from Table S7's drift and boundary rows (p. 21): data `perf_ddm_S7_drift_bound` and
    `perf_ddm_mean_printed`.
  - HH 0.85 and 0.96 (p. 8) from Table S12 Km and Ca (p. 24): data `perf_hh_S12_all`, `perf_hh_S12_spikes` and
    `perf_hh_*_mean_printed`.
  - The printed "±" SDs are not entered as uncertainties, and they are not compared (`q_audit_hh_perf_sd`).
- Pooled MSE on densities: Table S10 (p. 22) from Table S11 (p. 23). Added data `mse_{pyddm,sbmi}_S11`,
  `mse_{pyddm,sbmi}_sd_S11` and `mse_*_pooled*_printed`, model `pooled_mean_sd`, runs `run_pool_pyddm` and
  `run_pool_sbmi`, and four comparisons.
- Quantities added for these: `possible_model_count`, `noise_component_count`, `component_index`,
  `parameter_count_per_component`, `parameter_count`, `marginal_model_performance`, `mean_marginal_model_performance`,
  `motion_coherence`, `ddm_density_mse`, `ddm_density_mse_sd`, `ddm_density_mse_pooled_mean` and
  `ddm_density_mse_pooled_sd`.

## New open questions
- `q_audit_perf_ref_mean` (unexplained_difference, pp. 18-19): Table S1's reference performances average to 0.887,
  but Table S3 prints 0.88. The DDM average 0.875 against the printed 0.87 sits exactly on the rounding edge.
- `q_audit_pyddm_pooled_sd` (unexplained_difference, pp. 22-23): pooling Table S11 gives an SD of 8.95 for pyDDM and
  8.94 for SBMI. Table S10 prints 8.94 for SBMI (it matches) but 9.18 for pyDDM.
- `q_audit_possible_models_rule` (reading, pp. 5-6, 19, 27): the rule behind the 30 models is read from Fig. 3. The
  same rule gives 1022 and 163,835 valid models for the 11- and 20-component classes, against the 2^N binary vectors
  printed.
- `q_audit_hh_perf_sd` (reading, pp. 7-8): the printed SDs of the averages do not follow from pooling the tables.
- `q_audit_ddm_printed_rule` (reading, p. 21): see the models section above.

## Unstated inputs
- `added.yaml`: every entry has a basis. All have alternatives except `C_added`, which is C = 1 uF/cm^2 standing in
  for the capacitance the printed equation leaves out; the validator warns about it. That is the first reader's
  judgement and I left it unchanged. I do not count the missing alternative as a disagreement: the printed equation
  has no capacitance at all, so C = 1 in its units is the literal reading.

## Not added (no derivable printed result)
- Table S9's ground-truth parameters (p. 22) and Table S10's |µ−µ̂|, |σ−σ̂| and %-correct rows. They have no per-condition
  counterpart in Table S11.
- Table S1-S12 performances, KL, c2st values, SBC and posterior-predictive MSEs: outputs of the trained networks.
