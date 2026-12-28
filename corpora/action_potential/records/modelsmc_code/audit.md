# Audit of modelsmc_code

## 2026-12-22: second reading of the code against the record

Source: `corpus/action_potential/code/modelsmc_code`. No earlier audit.md existed. ModelSMC itself was not
run. Paths below are relative to the source folder.

### 1. Version

- `source.yaml` `version` equals the output of `boxgraph digest` today
  (`sha256:0a9a5097317725d9cfee7b1bb11849eb7a47feacf723f8dae9ed2cfe247c92cd`): the code present is the
  code that was read.

### 2. Values of data.yaml against their file and lines

- All 155 data were checked. The 111 with a file citation have their quote on the lines named and their
  printed value in that quote (digits, sign, exponent). `gptmini_seeds_code` is the length of the list
  on its line (ten seeds), as its note says. No value was changed.
- Units taken from a comment are from the line cited or say which line (`E_K_code`, `junction_code`,
  `duration_code` already said so). The ms of `duration_code` is not in `allen_utils.py`; it is stated
  in `modelsmc/tasks/allen/level0/prompts.yaml` lines 52-53 (now said in `q_hh_constants_units`).
- The 44 copies of wahl2026 data (`p_*`) equal the linked datum: printed values exactly, figure
  readings as that record's `readings.json` value ± half-width, rounded.
- Corrected, a line number: `q_bootstrap_unseeded` said Table 2 reuses `compute_cell_stats` at
  `tables/Tab_2_ablation/compute_table.py` line 24; the import is on line 25.

### 3. Parameters of the code not yet in the record (added)

- HH base simulator, `modelsmc/tasks/allen/level0/base_simulator.py`:
  `m_exponent_code` (line 144), `n_exponent_code` (145); alpha_m `am_offset_code` (79),
  `am_prefactor_code`, `am_coefficient_code` (80); beta_m `bm_offset_code` (83), `bm_prefactor_code`,
  `bm_coefficient_code` (84); alpha_h `ah_offset_code` (87), `ah_prefactor_code`, `ah_scale_code` (88);
  beta_h `bh_offset_code` (91), `bh_prefactor_code`, `bh_coefficient_code` (92); alpha_n
  `an_offset_code` (95), `an_prefactor_code`, `an_coefficient_code` (96); beta_n `bn_offset_code` (99),
  `bn_prefactor_code`, `bn_scale_code` (100); `obs_noise_code` (64), `exp_clamp_code` (72),
  `efun_series_code` (75). The code gives these no unit; how each unit was entered is in
  `q_hh_constants_units`. The paper prints the same listing (App. H.1, pp. 36-37), but wahl2026 holds
  only E_Na, E_K and C of it, so there is nothing to link.
- Summary statistics: `hh_nxcorr_code`, `hh_nmom_code` (`config/task/allen_base.yaml` lines 9, 10);
  `spike_level_code`, `spike_separation_code`
  (`modelsmc/tasks/allen/external_code/allen_summary_stats.py` lines 75, 88).
- Settings: `hh_resampling_tau_code`, `hh_few_shot_code` (`config/experiment/allen_modelsmc_sonnet.yaml`
  lines 13, 8); `default_resampling_tau_code` (`config/method/smc_method.yaml` line 5), a default of
  0.75 against the paper's tau = 1 (`q_default_resampling_tau`); `sir_T_code`
  (`modelsmc/tasks/SIR/level3/prompts.yaml` line 55).
- Not added: `prior_original` (`allen_utils.py` lines 123-154), the eight-parameter prior of the code
  this file was copied from; nothing in the release calls it. The ten (cell, sweep, area) rows of
  `allen_utils.py` lines 54-63 stay with allen_cells_data, as the first reader decided. `eps = 1e-10` of
  the MSE metric (`allen_task_base.py` line 270) is not used by the paper's runs
  (metric_to_optimize is neg_log_marginal_NLE).

### 4. Models against the code they port

- `table_cell_stats`: `tables/Tab_1_main_table/compute_table.py` lines 141-176 and 178-207; same
  median, same alpha, same `rng.choice` and quantiles; defaults ci 90.0 (line 94) and n_bootstrap
  10000 (line 102). The seed and the sorted run folders are the first reader's, and are stated.
- `running_best_end`: `figures/Fig_G4_token_usage_vs_performance/scripts/plotting.py` lines 80-127,
  130-178, 216-246, TOP_K_RUNS (26), METRIC (36): same steps.
- `family_count`: no script of the release prints the distribution; the count is the first reader's
  (said in its docstring).
- `family_ranks`: `figures/Fig_F2_cross_seed_rank_stability/notebooks/plotting.ipynb` file lines 44-67
  and 84-97: same fence, same filters, minimum per seed and family, rank method min with absent
  families last.
- `subtype_box_stats`: `figures/Fig_5_posterior_mass_analysis/notebooks/plotting.ipynb` file lines
  47-70, 83-91, 118-133, 154-180, 232-235: same. One difference of no effect here: the notebook sorts
  `keep` in order of count, the adapter sorts it by name first; they differ only if two subtypes of a
  family have the same median.
- `target_share_curve`: `figures/Fig_2_ModelSMC_validation_no_LLM/scripts/plotting.py` lines 200-303
  and 382-402: same.
- The `stated` file, lines and quote of all six were found as written. No model code was changed.
- The validator warns that `family_ranks` and `subtype_box_stats` hold 0.25, 0.75, 50 and 75 "which
  the record prints". These are the quartile fractions and percentiles of the notebooks, not the data
  of the same value (a rate coefficient, a default temperature, a population size); nothing to wire.

### 5. Links to the papers' records

- Every `from_datum` names a datum that exists in the record named and prints the same value and unit.
- Added: `tex_hh_modelsmc_lo` -> wahl2026/tg1_hh_modelsmc_ci_lo, `tex_hh_modelsmc_hi` ->
  wahl2026/tg1_hh_modelsmc_ci_hi (`tables/Tab_1_main_table/main_table_ci90.tex` line 13);
  `prior_gX2_hi` -> wahl2026/ih_gbar_prior_upper (`allen_task.py` line 69; see
  `q_prior_bounds_in_paper`); `sir_T_code` -> wahl2026/sir_T.
- New data with links: `tex_sir_funsearch`, `tex_sir_modelsmc`, `tex_sir_n1`, `tex_hh_funsearch`,
  `tex_hh_modelsmc`, `tex_hh_n1`, `tex_kidney_modelsmc`, `tex_kidney_n1` -> wahl2026/tg1_*
  (`main_table_ci90.tex` lines 12-14); `tex_default`, `tex_default_lo`, `tex_default_hi` ->
  wahl2026/t2_default* (`tables/Tab_2_ablation/ablation_allen.tex` line 9).
- No link possible: wahl2026 holds no datum for the other Table G-1 CI ends, the Table 2 ablation rows,
  tau = 1 or the few-shot count, although the paper prints them.
- Disagreement, not changed: `hh_nobs_code` is linked to wahl2026/hh_recordings; hh_observations is
  the closer datum (`q_hh_nobs_link`).
- Disagreement, not changed: the notes say the HH prior bounds are only in the code; four ranges are
  in the simulator's comments (lines 56-59), which the paper prints (`q_prior_bounds_in_paper`).

### 6. Results of the paper not compared before (added)

- Table G-1 medians and the Default row of Table 2 against the release's .tex files: `cmp_tex_sir_funsearch`,
  `cmp_tex_sir_modelsmc`, `cmp_tex_sir_n1`, `cmp_tex_hh_funsearch`, `cmp_tex_hh_modelsmc`,
  `cmp_tex_hh_n1`, `cmp_tex_kidney_modelsmc`, `cmp_tex_kidney_n1`, `cmp_tex_default`,
  `cmp_tex_default_lo`, `cmp_tex_default_hi` (the last is the 262.03 against 260.50 of
  `q_bootstrap_unseeded`, named in its `explained_by`).
- Fig. 4(a): new adapter `convergence_across_runs`
  (`figures/Fig_4_Hodgkin_Huxley/notebooks/base_panels.ipynb` file lines 287-308), run `run_fig4a`,
  data `p_fig4a_mean`, `p_fig4a_band_hi`, `p_fig4a_band_lo` copied from wahl2026, comparisons
  `cmp_fig4a_mean`, `cmp_fig4a_band_hi`, `cmp_fig4a_band_lo`. Run directly, the adapter gives the read
  mean at all eleven iterations within the reading width; the upper edge at iteration 0 is 273.26
  against a read 273.08 ± 0.09 (`q_fig4a_band`). The panel stops at iteration 10 of 15
  (`q_fig4a_ten_iterations`).
- Fig. G-3(b), (c): new adapter `single_run_trace`
  (`figures/Fig_G3_appendix_ModelSMC_validation_no_LLM/scripts/correct_idx_distribution_single_run.py`
  lines 83, 94-95; `notebooks/panel_ess.ipynb` file lines 30, 41-53, 74-88), run `run_g3_single`, data
  `p_figG3b_share`, `p_figG3c_ess`, `p_figG3c_tau`, comparisons `cmp_g3b_share`, `cmp_g3c_ess`,
  `cmp_g3c_tau`. Run directly, the adapter gives every read point within its reading width. The ESS
  line is drawn one iteration earlier than recorded (`q_figG3c_ess_shift`).
- Still not compared, with the reason: `q_audit_not_compared`.

### 7. What the guide now asks

- `stat: median` on every datum of `neg_log_marginal_likelihood` and `neg_log_ml_running_best` (the
  quantity is a median by `compute_table.py` line 195 and `plotting.py` line 172); `stat: median, n: 10`
  on the five `p_fig2_*` (as the linked wahl2026 data, and `plotting.py` line 565). `n` was not added to
  the table medians: the record computes the number of runs (`*_n` outputs) and the GPT-5 mini config
  names ten seeds for five recorded runs (`q_gptmini_seeds`).
- No conditions, specimens, ranges or `fitted_to` were added: the record holds no measurement, and
  every model is an adapter over recorded results without inputs.

## Repairs for cross-record comparison

- Quantities (point 1). All 56 quantities of the record now have `canonical` or `canonical_none`
  (39 of the first 40 had neither; 16 were added in this audit). Mapped: `reversal_potential_na` -> sodium_reversal_potential and
  `reversal_potential_k` -> potassium_reversal_potential, both with
  `convention: {sign: 1, reference: absolute}` (`base_simulator.py` lines 66, 67: written signed, on
  the scale of the simulated V); `specific_membrane_capacitance` (already mapped); the new
  `gating_exponent` -> gating_exponent (lines 144, 145). Everything else is `canonical_none` with its
  reason: settings and metrics of the discovery method, counts, prior bounds. Not stretched:
  `conductance_density_prior_bound` and `voltage_magnitude_prior_bound` are ends of prior ranges, not a
  maximal conductance or a leak reversal potential; `power_scaling_temperature` and
  `resampling_temperature` are exponents, not the registry's temperature; `recording_duration` and
  `smc_iteration` are not the registry's `time`. `junction_potential_correction` is unmapped and
  declared a difference (`allen_task_base.py` lines 403-404).
- Conditions on the datum (point 2). Nothing to add: the record has no datum of origin measured. The
  simulator constants hold for no stated temperature; the code names none, so none is entered.
- Model inputs (point 3). Not applicable: no model of the record computes a quantity that the registry
  says requires a condition. The eight adapters read recorded files and have no physical input.
- Roles. All eight models are `role: processing` (six were; the two new ones are). None is listed as
  predicting a measurement.
- Class labels. The code and the record hold no excitability class label.
- wahl2026 point (two tables disagreeing on confidence intervals). Checked here from the release's side:
  `tables/Tab_1_main_table/main_table_ci90.tex` line 13 has [255.05, 260.50] and
  `tables/Tab_2_ablation/ablation_allen.tex` line 9 has [255.05, 262.03] for the same ten runs. Both
  are now data of this record as written (`tex_hh_modelsmc_lo/hi`, `tex_default_lo/hi`), linked to
  wahl2026's, with `q_bootstrap_unseeded` (unseeded bootstrap, `compute_table.py` line 199).
- goncalves2020 point (8 or 10 cells). From this code: `allen_utils.py` lines 53-64 list ten (cell,
  sweep) pairs and `allen_task_base.py` line 298 uses ids 1 to 10. Nothing was changed for it here.
