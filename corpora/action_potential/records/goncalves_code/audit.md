# Audit of `goncalves_code`

## 2026-12-22: second reading of the code

Second, independent reading of `corpus/action_potential/code/goncalves_code` against the record. Line numbers
are those of each file. No earlier `audit.md` existed.

### 1. Version

- `source.yaml` `version` equals the output of `boxgraph digest` on the code present
  (`sha256:3c591b60e403984e011e536464b77ad18962bd19d98507ac2202b1024414f1cc`): the code read is the code
  present.

### 2. Values checked, no change

- `gNa_true_code` .. `minus_El_true_code` (utils.py line 28): the eight values, their order and labels
  (lines 30-31) are as written. Units: mS/cm2 and ms come from comments of HodgkinHuxleyBioPhys.py (lines 30,
  42), as the record says; mV and the noise unit are the first reader's, and each note says so.
- `gNa_low_code` .. `minus_El_high_code` (utils.py lines 185-186): the sixteen bounds as written. They equal
  the p_low and p_high goncalves2020 prints on p. 23 (checked on its page text).
- `nois_fact_obs_code`, `C_code`, `E_Na_code`, `E_K_code`, `E_Ca_code`, `Vx_code`, `gbar_L_code`,
  `gbar_T_code` (HodgkinHuxleyBioPhys.py lines 54-64): values, signs, quotes and lines as written. The unit
  comments are only on lines 55 (uF/cm2) and 56 (mV); the notes say where a unit is not in the code.
- `am_coef_code` .. `taup_slope_code` (HodgkinHuxleyBioPhys.py lines 81-111): all 22 constants, with their
  lines and quotes, as written. The forms in the notes (alpha_m = 0.32 v1/(1 - exp(-v1/4)) and the like)
  follow from the code's efun(z) = z/(exp(z) - 1) (lines 74-78).
- `duration_code`, `dt_code`, `t_on_code`, `curr_level_code`, `soma_radius_code`, `V0_code` (utils.py lines
  36, 37, 44, 62): as written. The unit of `curr_level_code` (uA) comes from the comments on lines 44 and 46.
- `spike_clip_code`, `spike_merge_code`, `rest_window_code` (HodgkinHuxleyStatsMoments.py lines 47-48, 59,
  83): as written.
- `p_fig4c_obs`, `p_app10d_obs`: the copied values and their half-widths equal goncalves2020's readings
  (`readings.json`, `fig4c_obs` and `app10d_obs`), rounded to three decimals.
- Line numbers cited in the questions (`q_sign_convention` line 44, `q_noise_units` lines 192-194,
  `q_unused_currents` lines 60-64 and 18-28, `q_hidden_feature_rules` lines 46-50, `q_m2_is_variance` lines
  97-99, `q_feature_settings` line 12, `q_allen_loader` utils.py lines 127 and 106): all point at the code
  they quote.
- No transcription error was found, so no value, line number or quote was corrected.

### 3. Parameters of the code added

- `m_exponent_code` (3), `n_exponent_code` (4) (HodgkinHuxleyBioPhys.py line 190); `q_exponent_code` (2),
  `s_exponent_code` (2) (line 191). New quantity `gating_exponent` (canonical `gating_exponent`).
- `exp_floor_code` (-5e2, lines 69-70) and `efun_series_code` (1e-4, lines 75-76): the numerical guards that
  `q_hidden_feature_rules` describes in words. New quantity `numerical_guard`.
- The fixed values of the 2-parameter reduced model: `gNa_true_reduced_code`, `gK_true_reduced_code`
  (utils.py line 26); `gl_reduced_code`, `gM_reduced_code`, `tau_max_reduced_code`, `VT_reduced_code`,
  `noise_reduced_code`, `El_reduced_code` (HodgkinHuxleyBioPhys.py lines 23-28). New quantities
  `leak_reversal_potential` and `spike_threshold_parameter` (the two values the code writes with their own
  sign: Vt = -60., E_leak = -70.).
- The constants of the switched-off L and T Ca2+ currents: `aq_coef_code`, `aq_scale_code`, `aq_offset_code`,
  `bq_coef_code`, `bq_scale_code`, `bq_offset_code`, `ar_coef_code`, `ar_scale_code`, `ar_offset_code`,
  `br_coef_code`, `br_scale_code`, `br_offset_code`, `sinf_offset_code`, `sinf_scale_code`,
  `uinf_offset_code`, `uinf_scale_code`, `tauu_offset1_code`, `tauu_offset2_code`, `tauu_const_code`,
  `tauu_divisor_code`, `tauu_numerator_code`, `tauu_scale2_code`, `tauu_scale1_code` (HodgkinHuxleyBioPhys.py
  lines 116-143). New quantities `tau_u_numerator`, `tau_u_divisor`.
- `n_xcorr_default_code`, `n_mom_default_code`, `n_summary_default_code` (HodgkinHuxleyStatsMoments.py line
  12) and `n_summary_syn_code` (utils.py line 69): the numbers of statistics the code sets, against the
  seven of the paper. New quantity `feature_count`.
- New question `q_tau_u_differs_from_pospischil` (HodgkinHuxleyBioPhys.py line 143): the code divides 30.8
  by 3.7 alone; pospischil2008 (p. 4) prints 30.8 over the whole denominator. No effect on any result while
  gbar_T = 0.
- New question `q_fig4a_step_amplitude` (utils.py line 37): the code's step is 0.5 nA; the one scale the
  paper prints (Fig. 4a, p. 10 of goncalves2020, checked on the page image) has a tick at 0.55 nA. The
  timing (10 to 110 of 120 ms) agrees with the figure.
- New question `q_code_values_not_entered` (utils.py lines 47-58, 83, 93-94, 177, 182-183, 198;
  HodgkinHuxleyBioPhysCython.py lines 5-7): values of branches the model never runs, listed and not entered
  as data.

### 4. Model against the code

- `hh_code_features` runs the released files themselves (it imports them from the source folder), so there
  is no ported equation to compare. Its adapter was checked against utils.py: it calls `syn_current`,
  `prior(prior_extent=True)`, `HodgkinHuxley(I, dt, V0, seed).gen_single` and
  `HodgkinHuxleyStatsMoments(t_on, t_off, n_xcorr, n_mom, n_summary).calc` as `syn_obs_data` and
  `syn_obs_stats` do (utils.py lines 62-81). With n_xcorr = 0, n_mom = 4, n_summary = 7 the statistics are
  [spike count, rest_pot, rest_pot_std, mean, moment 2, moment 3/std^3, moment 4/std^4]
  (HodgkinHuxleyStatsMoments.py lines 97-109), as `equation` says. `stated` (HodgkinHuxleyBioPhys.py lines
  189-195) is the integration loop.
- `models/hh_code_features/model.yaml`: `role: model` written out (it was the default). `model.py` is
  unchanged.
- New question `q_model_default_n_prior` (bookkeeping): `model.py` falls back to n_prior = 100, `model.yaml`
  says 200; every run states 200. Not changed.

### 5. Links to the papers' records

- `E_Na_code` -> goncalves2020/`hh_E_Na` (53 mV) and `E_K_code` -> goncalves2020/`hh_E_K` (-107 mV): both
  data exist and print these values (p. 23).
- `C_code` -> pospischil2008/`Cm` (1 uF/cm2), `E_Ca_code` -> pospischil2008/`ECa` (120 mV), `Vx_code` ->
  pospischil2008/`Vx_default` (2 mV): all three exist with these values.
- The sixteen prior bounds keep `from_source: goncalves2020` without `from_datum`: goncalves2020 still does
  not enter them as data (goncalves2020/`q_hh_prior_units`).
- The gating constants have no link: pospischil2008 holds no rate constant as a datum (its kinetics are in
  its model code). Nothing to link.
- No other value of the code is a datum of goncalves2020 or pospischil2008. The equalities of the
  ground-truth parameters with pospischil2008's Fig. 1 cell stay unlinked, as the first reader decided
  (`q_true_params`): neither the code nor the paper states them.

### 6. Results of the paper not yet compared

- None added. goncalves2020 prints no number for this model beyond the bars already compared. New question
  `q_outputs_without_printed_value` (HodgkinHuxleyStatsMoments.py line 82): the outputs `n_spikes_code`,
  `rest_pot_code` and `f_norm_sd_code` have no printed counterpart. The traces of Fig. 4 show five spikes,
  but a count taken off a drawn trace is not a printed value and was not entered. goncalves2020's bar
  readings hold no error-bar ends, and feature 3 (sigma_rpot) was read in neither panel.
- The posterior-mode, low-probability, SNPE and IBEA bars (goncalves2020/`hh_features_mode_fig4c` and the
  like) still cannot be run: their parameter sets are in neither the code nor the paper.

### 7. What the guide now asks

- `p_fig4c_obs`: `stat: mean`, `n: 100`, as goncalves2020's caption of Fig. 4c (p. 10) states and its own
  datum carries. `p_app10d_obs` gets none: the caption of Appendix 1-figure 10 (p. 42) does not say.
- `basis` on the sixteen prior bounds (utils.py lines 185-186): what goncalves2020 (p. 23) says the ranges
  rest on; the code gives none.
- `referent` and `range` on the eight parameter inputs of `hh_code_features`, each bound one of the prior
  data (utils.py lines 185-186). New question `q_range_kind`: `author_fit` is the nearest kind, and what is
  stated is only "similar to" Pospischil's fitted ranges.
- Specimens: none. The run is of synthetic parameters. The code's default Allen cell (464212183, sweep 33,
  utils.py line 83) is not in `specimens.yaml` and is not among the paper's eight; no match to report.
- Conditions: no datum of the record is a measurement, and the code states no temperature or solution.

### Disagreements with the first reading (nothing changed)

- `resting_potential` (output `rest_pot`) is mapped to the registry's `resting_potential`, but the code's
  value is the mean of the noisy trace over the first 10 ms from V0 (HodgkinHuxleyStatsMoments.py line 82),
  a rest only as far as V0 is the model's rest. Mapping kept; said in `q_outputs_without_printed_value`.
- `p_fig4c_obs` and `p_app10d_obs` have origin `predicted` here and `run` in goncalves2020. Kept.
- The validator's one warning (the stochastic model has no refined run) stands: the first reader explains
  in `q_prior_sample_count` why no refinement over n_prior is entered. Not changed.

## Repairs for cross-record comparison

1. **Registry mapping** (`quantities.yaml`). Every quantity now has `canonical` or `canonical_none`.
   - Newly mapped: `leak_reversal_potential_negated` -> `leak_reversal_potential` with `convention: {sign:
     -1, reference: absolute}` (HodgkinHuxleyBioPhys.py line 48: E_leak = -params[0,7]; question
     `q_leak_reversal_mapped_negated`); `step_current_amplitude` -> `injected_current`, sign 1, positive
     depolarizing (HodgkinHuxleyBioPhys.py line 194, utils.py lines 44-46); the new `gating_exponent` and
     `leak_reversal_potential`.
   - `canonical_none` with a reason: `adaptation_time_constant_scale`, `spike_threshold_parameter_negated`,
     `spike_threshold_parameter`, `noise_factor`, `t_voltage_shift`, `observation_noise_sd`, the six gating
     constants' quantities, `tau_u_numerator`, `tau_u_divisor`, `numerical_guard`, `simulation_duration`,
     `time_step`, `stimulus_onset`, `soma_radius`, `initial_membrane_potential`, `spike_clip_level`,
     `spike_merge_interval`, `rest_window_fraction`, `feature_count`, `hh_feature_index`,
     `hh_feature_normalized`, `hh_feature_normalized_sd`. The three time settings are not the registry's
     `time` (an index of a time course); `soma_radius` is not `membrane_area`; `initial_membrane_potential`
     is a starting value, not a potential a measurement was taken at.
   - Conventions declared (sign 1, absolute) on `sodium_reversal_potential`, `potassium_reversal_potential`,
     `calcium_reversal_potential`, `resting_potential`, `leak_reversal_potential`,
     `spike_threshold_parameter`, `initial_membrane_potential`, `spike_clip_level`; sign -1, absolute on the
     two negated quantities; `t_voltage_shift` is a difference. They rest on how each enters the one scale
     of V (HodgkinHuxleyBioPhys.py lines 192-194); the code never states "inside minus outside" in words.
   - No class label is in the record, so nothing maps to `excitability_class`.
2. **Conditions on the datum.** Nothing to add: the record holds no measurement, and the code prints no
   potential, temperature, solution or specimen that a value was taken at.
3. **Model inputs.** The fixed numbers of the simulation (C, E_Na, E_K, the gating constants, the soma
   radius) are inside the released files, not inside `model.py`; the model runs those files as they are, so
   they cannot be declared as inputs without rewriting the released code. None is a condition the registry
   requires of an output: no output is a quantity with `requires`. Said in `q_fixed_constants_not_inputs`.
   Nothing changed, and no result changed (the cached run was reused; the validator is SOUND).
4. **Role.** `hh_code_features` is a simulator, not a reduction of measured data: `role: model` is right.
5. **Two inputs of one canonical quantity.** None: gK and gM map to different registry entries, and
   `minus_El` is the only input of `leak_reversal_potential`. Each time-like and potential-like input now
   has a `description` saying what it is.
6. **The note for goncalves2020** (prior units unprinted; 8 or 10 cells) is about that record. What this
   record adds to it was already here: the code shows the prior is on -V_T and -E_leak and gives units for
   gNa and tau_max only (`q_sign_convention`), and it names no set of cells beyond one default (464212183,
   sweep 33), which is not one of the paper's eight (`q_allen_loader`).

Validator after the audit: SOUND, 0 errors, 1 warning (the stochastic model has no refined run; see above).
