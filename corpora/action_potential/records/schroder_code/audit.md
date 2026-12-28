# Audit of schroder_code

## 2026-12-22

Second, independent reading of `corpus/action_potential/code/schroder_code` against the record. No earlier
`audit.md` existed. Nothing was retrained; the code was read, and run only through the record's adapters by
the validator. Final state: `boxgraph validate` says SOUND (0 errors, 1 warning, explained below).

### 1. Version

- `source.yaml` `version`: `boxgraph digest corpus/action_potential/code/schroder_code` gives
  `sha256:4fc7dfe2c26161c8ca7d728b3523d88af60d176e6152b297ebead07d547a7eaa`, equal to the recorded
  version. The code present is the code that was read.

### 2. Values of `data.yaml` against the cited file and lines

Every value, sign, line number and quote was checked; none had to be corrected.

- `w_start_l1`, `w_start_l2`, `w_start_q`, `w_start_sin` (model_specs.py lines 121-124): 2, 1, 2, 2 as written.
- `w_additive_pairs` (model_specs.py line 113; utils.py lines 6-22 give both directions of every pair): 1.
- `w_additive_noise` (model_specs.py lines 125-132), `w_noise_end` (lines 133-134): 1, as written.
- `pos_coupling_factor_code` (model_specs.py line 37): 2; its note's lines 39-46, 48-55 and graph_model.py
  line 48 are right.
- `bounds_lo_code`, `bounds_hi_code`, `n1_sd_lo_code`, `n1_sd_hi_code`, `n2_sd_lo_code`, `n2_sd_hi_code`
  (model_specs.py line 69; column use in lines 73-107): as written; columns 6 and 7 are nodes 100 and 103.
- `params_per_comp_code` (model_specs.py line 66): [1, 1, 1, 2, 1, 1].
- `dt_code` (model_specs.py line 144): 0.02. `t_lo_code`, `t_hi_code` (additive_model_compiler.py line 98):
  0 and 10, end point excluded as the note says.
- Units: the code and the paper give no unit for t, f(t) or any parameter; all are entered dimensionless, as
  the header of `data.yaml` says. No unit is taken from a comment.
- Values copied from the paper (`n_models_printed`, `n_params_printed`, `n_components_printed`,
  `sigma_row_fig3b`, `c_pos_printed`, `c_neg_printed`, `bounds_lo_printed`, `bounds_hi_printed`,
  `n_obs_printed`, `rmse_*_printed`) were checked against schroder2024's page text: p. 5 line 24 (Σ row),
  p. 17 line 52 (c = 0.5 and c = 2), p. 18 lines 4-17 (Table S1), p. 19 lines 6-11 (Table S3). All as printed.

### 3. Parameters the code holds that the record did not

- Added `dt_default_code` = 0.01 (additive_model_compiler.py line 31): default grid step, overridden.
- Added `pos_coupling_factor_default_code` = 2.0 (graph_model.py line 22; also line 286 and
  additive_model_compiler.py line 30).
- Added `max_walk_length_default_code` = 1000 (graph_model.py line 92; line 343 writes 1_000).
- Added `max_len_token_notebook` = 20 (sample_additive_dataset.ipynb lines 92, 277): the value the record's
  `run_resample_rmse` already used as a setting, now with its source.
- Added `n_dataset_notebook` = 5000, written `5_000` (sample_additive_dataset.ipynb line 271): the number of
  prior draws of the notebook's empirical model prior. The stored cell output `torch.Size([5000, 500])`
  confirms the 500 grid points of `q_grid_hidden`.
- Added quantities `prior_sample_count`, `walk_length_cap`, `noise_component_count` for these.
- Added question `q_notebook_prior_draws` (unstated_input): the notebook's 5,000 draws against the paper's
  500k prior samples (p. 5); which the plotted empirical prior of Figs. 3b, S1b uses is not stated.
- Added question `q_code_defaults` (choice): the defaults above are in the code and not in the paper.
- Not added: the branches of `run_model` for components 20, 21, 101, 102, 104-106 and the commented
  `noise * t * 0.5` (additive_model_compiler.py lines 102-117, 134-145, 154, 157-182). They are not
  components of the released model and are already described in `q_unused_components`.

### 4. Models against the code

- `additive_prior` (graph_model.py lines 92-173, 175-219): the adapter calls the code's own
  `update_dynamic_properties` after every visited node and does not call it for the end node, as
  `get_random_walk` breaks before the update (lines 151-154, 165). Row normalisation is the code's (lines
  108-109, 213-217). Same order of operations: unique removal, positive coupling, negative coupling,
  exclusive nodes. `COLUMNS` equals the table of schroder2024's `models/component_marginal`; `TOKENS`
  matches `model_dict` (model_specs.py lines 14-23). No difference found.
- `prior_marginal`, `prior_bounds`: read the code's objects; no difference found.
- `prior_summary`: `n_params`, `n_components` are the code's attributes (graph_model.py lines 316-317),
  the factors lines 47-48, the grid additive_model_compiler.py line 98. Two changes by this audit, in
  `models/prior_summary/model.py` and `model.yaml`: a new output `n_noise`
  (`len(model_dict) - len(additive_model_ids)`, model_specs.py lines 14-26), and the walk cap 20 that was
  typed into the adapter is now the setting `max_len_token: 20` (same value, so no result changes; the
  validator's warning about it is gone).
- `resample_rmse` (additive_model_compiler.py lines 87-189; graph_model.py lines 343-348): the simulator and
  sampler are the code's. Disagreement, not changed: the adapter's loop is not `get_dataset`'s loop draw for
  draw (data_handling.py lines 31-38 run one extra model first), and ddof = 1 is the adapter's choice. Logged
  as question `q_audit_get_dataset_loop` (reading).
- Roles: `prior_bounds` and `prior_marginal` are `role: processing`; `additive_prior`, `prior_summary` and
  `resample_rmse` are `role: model`. None reduces a measurement, so none was changed.
- Remaining validator warning: `additive_prior/model.py` "holds 20 ... 30". Both are keys of `COLUMNS`
  (column indices), not the walk cap or the model count. Not changed; see `q_audit_numbers_in_adapter`.

### 5. Links to the paper's record

- Checked: `n1_sd_lo_code` -> `n1_sd_lo`, `n1_sd_hi_code` -> `n1_sd_hi`, `n2_sd_lo_code` -> `n2_sd_lo`,
  `n2_sd_hi_code` -> `n2_sd_hi`, `params_per_comp_code` -> `params_per_comp_S1`, `t_lo_code` ->
  `t_lo_additive`, `t_hi_code` -> `t_hi_additive`, `n_models_printed` -> `n_models_additive_printed`,
  `n_params_printed` -> `n_params_S1_printed`, `n_components_printed` -> `N_six_additive`, `n_obs_printed`
  -> `n_obs_rmse`, `rmse_ref_mean_printed`, `rmse_ref_sd_printed` -> the same ids. Each names the datum the
  paper's record holds for that value, with the same printed value.
- `sigma_row_fig3b`, `c_pos_printed`, `c_neg_printed`, `bounds_lo_printed`, `bounds_hi_printed`,
  `rmse_prior_mean_printed`, `rmse_prior_sd_printed` have `from_source` without `from_datum`: schroder2024's
  record still holds no datum for them (checked in its `data.yaml`), so no link can be named.
- Added `n_noise_printed` (2) with `from_datum: N_noise_additive` (schroder2024 p. 4).

### 6. Printed results not yet compared

- Added comparison `cmp_n_noise` (consistency): `n_noise_code` of `run_prior_summary` against
  `n_noise_printed`. By reading, the code gives 6 - 4 = 2 (model_specs.py lines 14-26).
- Nothing else could be added: the other printed results of the additive model come from trained networks,
  and the Bayes factors of A7.2 need a posterior (`q_not_released`, `q_bayes_factors_a72`).

### 7. What the guide now asks

- `rmse_ref_mean_printed`, `rmse_prior_mean_printed`: added `stat: mean`, `n: 1000` (schroder2024 p. 19,
  Table S3 caption: "we used 1k observations ... We report mean and standard deviation"), as the paper's
  record has for the reference value.
- `references.yaml` `ref-schroder2024`: the text was a paraphrase of README.md lines 1-6; now as written
  ("for the time beeing here is a link to the preprint:"). Transcription correction.
- `q_not_released` cites data_handling.py lines 446-447 for a statement about two branches; the second is
  lines 470-471. Not changed; recorded in `q_audit_not_released_lines`.

## Repairs for cross-record comparison

- **Quantities mapped (for every record, point 1).** All 23 quantities had neither `canonical` nor
  `canonical_none`. Each was checked against the 55 entries of `corpora/action_potential/quantities.yaml`;
  none is a registry quantity, so each has `canonical_none` with the reason (the same reasons schroder2024's
  record gives for the quantities the two share). In particular `additive_t` is not `time` (it has no unit;
  model_specs.py line 139 names it `x_1`), and the counts are not `spike_count`. No convention is declared:
  no quantity is mapped and none is a potential or a signed displacement. Rests on model_specs.py lines
  14-23 (the released model is the additive toy model only) and data_handling.py lines 446-447, 470-471
  (the DDM and HH branches raise NotImplementedError).
- **Conditions on the datum (point 2).** The record holds no measurement: its data are constants of the code
  and values copied from the paper's tables. No condition is printed for any of them; none added.
- **Model inputs (point 3).** No model computes a registry quantity or holds a registry condition as a fixed
  number; nothing to declare.
- **Class labels, roles, two inputs of one canonical quantity.** The record has no class label, no model
  that reduces a measurement, and no model with two inputs of one canonical quantity (`prior_summary` has
  two outputs of `coupling_weight_factor`, which is not canonical).
- **Particular records.** None of the listed points names `schroder_code`.
- Recorded in the record as `q_audit_no_conditions` (bookkeeping).

## Not verified

- The verdict of the new comparison `cmp_n_noise` and the unchanged outputs of `run_prior_summary` could
  not be printed in this session (only `boxgraph validate` was allowed to run). The validator ran every run
  of the record and reports SOUND.
