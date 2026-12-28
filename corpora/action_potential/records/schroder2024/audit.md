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

# Re-read with the revised guide

Auditor: boxgraph-auditor (agent), 2026-12-21. A second independent reading against the page images of pp. 7, 18, 19,
21, 23, 24 and 25 and the page text of pp. 4-9 and 13-33. No page was rendered and no figure was read; the new checks
that use figures run on the readings the figure pass saved.

## Audit: values and equations
- Every printed value of `data.yaml` was checked again: digits, sign, exponent, unit and page (Tables 1, S1, S3, S7,
  S10, S11, S12; pp. 4, 6-9, 18, 19, 21-24, 27). No transcription error; nothing changed.
- `hh_prior_spiking` (p. 23), `ddm_lower_bound` and `ddm_lower_bound_collapsing` (p. 21), `bayes_factor` (p. 6) and
  `ddm_model_prior` (p. 21) match the printed equations and words as the first audit found. No model changed.
  The disagreement on `ddm_lower_bound` (`q_audit_ddm_printed_rule`) stands.
- `C_added` (p. 23) still has no alternatives: the first reader's judgement, left as it is.

## Audit: printed results added
- `B_l1l2_printed` 1.02 and `B_l1l12_printed` 1.45 (A7.2, p. 18). The first reader left them out because the prior's
  edge weights are not printed; the figure pass has since read the empirical prior and the SBMI posterior of Fig. 3b.
  Runs `run_post_l1_fig3b`, `run_post_l2_fig3b`, `run_post_l12_fig3b`, `run_bf_l1l2_fig3b`, `run_bf_l1l12_fig3b`;
  comparisons `cmp_bf_l1l2` (1.01, close) and `cmp_bf_l1l12` (1.41, not reproduced, within the reading of the small
  prior dot). Question `q_reread_bf_additive`.
- `c2st_mode_hh_printed` 0.53, `c2st_p05_hh_printed` 0.49, `c2st_p95_hh_printed` 0.64 (p. 9), against the histogram
  of Fig. S12a (p. 33) that the figure pass read but never compared. Run `run_c2st_figS12a`; comparisons
  `cmp_c2st_mode_hh` (reproduced), `cmp_c2st_p05_hh` (0.470, not reproduced: inside the lowest 0.05-wide bar,
  `q_reread_c2st_hh_p05`), `cmp_c2st_p95_hh` (reproduced).
- `mass_top3_printed` 72% and `p_top3_figS1d` (legend p = 0.32, 0.31, 0.09; p. 25). New models `sum_of_values` and
  `top_k_mass`, runs `run_mass_top3_legend` and `run_mass_top3_figS1b`, comparisons `cmp_mass_top3_legend`
  (reproduced) and `cmp_mass_top3_figS1b` (77% from the MADE posterior plotted in Fig. S1b, not reproduced). New
  question `q_reread_figS1_mass` (unexplained_difference).
- `perf_made_S1a` (p. 25): the table drawn in Fig. S1a (MADE performances with SD), which is not in the page text and
  was not in the record. Read from the page image; its reference column repeats Table S1. Not compared (network
  output).
- New quantities `model_rank_index` and `posterior_mass_fraction`.

## Kind of value (`stat`, `n`, `spread`)
- `stat: mean` with `n` and `spread: {sd}` on `perf_ref_S3_printed` (0.88, SD 0.15, n 100; p. 19), `perf_ddm_mean_printed`
  (0.87, SD 0.21, n 1000; p. 7), `perf_hh_all_mean_printed` (0.85, SD 0.16, n 1000; p. 8), `perf_hh_spikes_mean_printed`
  (0.96, SD 0.03, n 439; p. 8), `rmse_sbmi_S3_printed` (7.05, SD 6.19, n 1000; p. 19); `perf_sbmi_S3_printed`
  (0.86, SD 0.09; p. 19) without `n`, which the caption gives only for the reference posteriors.
- These spreads change two verdict words and no number: `cmp_perf_ref_S3` close to reproduced, `cmp_rmse_mogr_500k`
  not reproduced to reproduced. The differences stay recorded in `q_audit_perf_ref_mean` and `q_fig_rmse_500k`;
  `q_reread_spread_judging` asks a person to decide.
- `stat: mean`, `n: 1000`, no `spread`, on `rmse_ref_mean_printed` (p. 19) and `lb_dmu_mean_printed`,
  `lb_dsigma_mean_printed`, `lb_dcorrect_mean_printed` (Table 1, p. 7); `stat: mean` on `mse_pyddm_pooled_printed`
  and `mse_sbmi_pooled_printed` (p. 22). Their SDs are data of their own with their own comparisons
  (`rmse_ref_sd_printed`, `lb_*_sd_printed`, `mse_*_pooled_sd_printed`); entering them again as a spread would turn
  misses such as `cmp_lb_dsigma_mean` into reproductions (`q_reread_spread_judging`).
- `stat: mean` with `n: 10` on `mse_pyddm_S11` (ten pyDDM fits) and `n: 10000` on `mse_sbmi_S11` (10k posterior
  samples), p. 23.
- `stat: single` on `post_gt_model`, `post_cdrift_model`, `B_ddm_printed` (p. 7) and the two new Bayes factors
  (p. 18): each is of one example observation.
- The paper prints no median, SEM, range or confidence interval of a recorded value. Modes and percentiles (c2st) have
  no `stat` in the schema and are left without one.

## Specimen
- `specimen: "monkey N"` on `mse_pyddm_S11`, `mse_pyddm_sd_S11`, `mse_sbmi_S11`, `mse_sbmi_sd_S11`,
  `mse_pyddm_pooled_printed`, `mse_pyddm_pooled_sd_printed`, `mse_sbmi_pooled_printed`, `mse_sbmi_pooled_sd_printed`
  (pp. 22-23; "show the results for 'monkey N' throughout the manuscript", p. 22). The runs `run_pool_pyddm` and
  `run_pool_sbmi` take it from their inputs.
- The Allen recordings carry no cell or specimen number in the paper, so `sumstats_xo_figS10d` and the Fig. S11b
  data get no label (`q_reread_specimens`). The corpus has no `specimens.yaml`; no match to report.

## Conventions
- `convention: {sign: 1, reference: absolute}` on `leak_reversal_potential`, `threshold_shift`,
  `na_reversal_potential`, `k_reversal_potential`, `ca_reversal_potential`, `initial_potential` and
  `injected_current_density` (pp. 23-24), each with a note of where the paper shows it. The paper states no
  convention in words and prints EL and Vt without a unit; the reading is recorded in `q_convention_potentials`.
- `noise_current_sd` is a standard deviation and has no sign; the conductances and the DDM and additive-model
  quantities have no sign or reference to declare. No quantity is printed relative to a resting or holding level.

## Printed constants in model code
- No code changed. The validator's two warnings (13, 20, 28, 30 in `hh_prior_spiking` and `component_marginal`)
  match rate-function constants of Pospischil et al. (2008) and column numbers of Fig. 3b to unrelated printed
  counts (`q_reread_code_constants`, bookkeeping).

## Reaction schemes
- None. The paper prints no kinetic scheme: the gating kinetics are given only by reference to Pospischil et al.
  (2008) (p. 23), and the model priors are random walks on graphs with edge weights (pp. 14-15), not states with rates.

## Ranges and referents
- `referent` on the `Iinj` input of `hh_prior_spiking` (p. 23): "the injected current to stimulate the cell", set to
  the Allen stimulus protocol (`known: mapped`).
- No `range`: the uniform prior bounds of Tables S7 and S12 are themselves the inputs of the models (the models draw
  from them), and the paper gives no bounds for the inputs that are single values.

# Third reading and repairs for cross-record comparison

Auditor: boxgraph-auditor (agent), 2026-12-22. An independent reading against the page images of pp. 6, 7, 8, 9, 18,
19, 21, 22, 23, 24, 25 and 27 and the page text of pp. 4-9 and 23. No page was rendered and no figure was read.

## Audit: values, equations, added inputs
- Every printed value of `data.yaml` was checked against the page image: Fig. 4 caption c2st values, 500k, "30
  possible models", 2^20 ≈ 1M (p. 6); Table 1 lower bounds, 0.87±0.21, 0.75 / 0.25, B = 2.32 (p. 7); 1k, 0.85±0.16,
  0.96±0.03, n = 439 (p. 8); 31k / 41k / 100k, c2st 0.53 (0.49/0.64) (p. 9); Tables S1 and S2 rows, "seven" and 13
  parameters, B = 1.02 and 1.45 (p. 18); Table S3 and the 28 parameters and 20 rows of Table S4 (p. 19); Table S7 and
  400 / 300 / 10 s / 200k / ≈180k / 1k (p. 21); Table S10 (p. 22); Table S11, 2 uA/cm^2, 1000 ms (p. 23); every
  bound and exponent of Table S12 and its Km and Ca performances (p. 24); the table drawn in Fig. S1a, the legend
  p = 0.32 / 0.31 / 0.09 and 72% (p. 25); 11, 20, 2^11 = 2048 (p. 27). No transcription error; no value changed.
- `hh_prior_spiking` (p. 23): the current balance in the code is the printed one term by term (the unprinted C is
  the added input `C_added`); `ddm_lower_bound` (p. 21): drift terms and b(t) = θ1 − exp(−t/θ2) as printed, the
  corrected boundary only in the variant `ddm_lower_bound_collapsing`; `bayes_factor` (p. 6) as printed. No model
  changed. The first audit's disagreement `q_audit_ddm_printed_rule` (|z| ≥ b(t) used for the printed
  |d(z,t)| ≥ b(t), p. 21) stands; I read the page the same way.
- Printed results not yet compared: none found that follows from printed equations and inputs. What is left
  uncompared is output of the trained networks or of fits to data not in the record (Table 1 posterior column and
  MSE row, p. 7; 0.57±0.13 / 0.58±0.14 / 0.61±0.14, 0.06±0.09, p. 8; 0.24±0.11, 0.10±0.14, 0.48±0.55, "4 out of 10",
  p. 9; Table S9 and the first three rows of Table S10, p. 22; 99,895 finite simulations, p. 23), as `source.yaml`
  says.
- `added.yaml`: every entry has a basis; `C_added` (p. 23) still has no alternatives. The first reader's judgement,
  left as it is (the validator warns).
- `additive_gt_rmse` and `gt_rmse_line` are stochastic and not refined (validator warning): their only setting is
  the seed, and the sample size is the paper's own input (1k observations, p. 19), so there is no numerical setting
  to refine. Left as it is.
- **Disagreement, not changed**: the notes of `perf_ddm_mean_printed`, `perf_hh_all_mean_printed` and
  `perf_hh_spikes_mean_printed` (pp. 7, 8) still say "only the mean is entered", although the second audit entered
  the SD as `spread`. The values are as printed; the notes are stale. Covered by `q_reread_spread_judging`.

## Repairs for cross-record comparison
- **Quantities mapped (point 1).** All 62 quantities that had neither `canonical` nor `canonical_none` now have one
  (`quantities.yaml`; the validator's warning is gone). No id, name or dimension changed.
  - `initial_potential` → `canonical: membrane_potential` (the V of the current balance at t = 0, p. 23; its
    absolute convention was already declared; its one value is the added `V0_added`), with a description saying so.
  - `canonical_none` on the other 61: the counts (components, parameters, models, trials, samples), the indices of
    tables and figures, the statistics of the inference method (model priors and posteriors, Bayes factor, KL, RMSE,
    c2st, marginal performances), the additive-model and drift-diffusion quantities (pp. 4-7, 18-22), and of the
    Hodgkin-Huxley part (pp. 23-24): `threshold_shift` and `adaptation_tau_max` (parameters of the Pospischil
    kinetics, unmapped as in pospischil2008), `noise_current_sd`, `stimulus_duration`, `stimulus_onset` (the
    registry's `time` is the index of a time course), `model_set_size`, and `spiking_model_count` (a number of
    models that spike, not the registry's `spike_count`).
  - `normalized_summary_statistic`, `hh_posterior_mode_normalized`, `hh_ground_truth_normalized` (Figs. S10, S11,
    pp. 31-32) are `canonical_none`: values on axes normalized by a rule the paper does not print
    (`q_repair_sumstats_unmapped`).
  - The 13 quantities mapped earlier (conductances, reversal potentials, capacitance, injected current) are
    unchanged; their conventions were declared by the second audit. No new convention was needed: no newly mapped
    quantity other than `initial_potential` has a sign or zero that matters.
- **Conditions on the datum (point 2).** Nothing added, because the source prints none. The record's one
  measurement, `sumstats_xo_figS10d` (Fig. S10d, p. 31), is of an Allen recording for which the paper gives no cell
  or sweep number, no current amplitude and no temperature; the 2 uA/cm^2 and 1000 ms of p. 23 are the simulation's.
  The experimental DDM results (Tables S10, S11, pp. 22-23) already carry `specimen: "monkey N"` and the coherence
  as the index of their tables. Recorded in `q_repair_sumstats_unmapped`.
- **Model inputs (point 3).** No model computes a quantity the registry ties to a condition. `hh_prior_spiking`
  holds no temperature in its code and the paper prints none (p. 23); nothing to declare
  (`q_repair_hh_temperature`, unstated_input).
- **Roles.** `mean_of_values` (pp. 7, 8, 19), `sum_of_values` (p. 25), `pooled_mean_sd` (pp. 22-23) and
  `table_totals` (pp. 18-19) changed from `role: model` to `role: processing`: each reduces values the paper prints
  to check a printed total against its parts, and predicts no measurement. Code, runs and comparisons unchanged;
  every verdict is as before (`q_repair_processing_roles`). The other models were checked and left: the stated
  formulas and simulators are `role: model`, the figure reductions were already `processing`.
- **Two inputs of one canonical quantity.** `hh_prior_spiking` takes the lower and the upper bound of each uniform
  prior of Table S12 (p. 24) as two inputs of one quantity (gL, EL, gK, gM, gNa, gCa map to the registry; Vt, tau and
  sigma do not). Each of the 18 inputs now has a `description` saying which bound it is. `model.py` is untouched,
  so the cached runs stand.
- **Class labels.** The paper prints no class of excitability; nothing to map to `excitability_class`.
- **Specimens.** `corpora/action_potential/specimens.yaml` now exists; it holds only the 1952 axons. 'monkey N'
  (p. 22) is in no other record, and the Allen recording of Fig. 7b is not identified by the paper, so there is no
  match to report.
- None of the record-specific points of the notes names this record.
- Validation after the repairs: SOUND, 0 errors, 5 warnings (the missing alternatives of `C_added`, the two
  unrefined stochastic models and the two code-constant warnings of `q_reread_code_constants`), all present before.
