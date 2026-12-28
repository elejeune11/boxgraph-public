# Audit of bernaerts_code

## 2026-12-22: second reading of the code against the record

Source: `corpus/action_potential/code/bernaerts_code`. `boxgraph digest` gives
`sha256:b58f5d13e0d95b632e0ebded140764ff8fb1e64e3cd3f213b92c2a0d3ca0c87e`, equal to `source.yaml: version`:
the code present is the code that was read. No audit.md existed before this one. No model.py, hh_core.py or
_pandas_shim.py was edited, so every cached run still holds. Validator after the changes: SOUND, 0 errors,
0 warnings (with runs).

### 1. Values of data.yaml against the lines they cite

- Every value, sign, exponent and line number of the data of the first reading was compared with the file
  and lines of its citation (simulator.py 54, 55, 324-337, 505, 537-539, 546, 623-624; ephys_extractor.py 58-59;
  ephys_utils.py 402, 542; build_simulations.ipynb 138-139, 162-163, 186-208, 230-250, 469-482, 603-616, 1119,
  1182, 1247-1249, 1306-1308; nernst_potentials.ipynb 39-40, 67-304; build_amortized_posteriors.ipynb 208,
  513-891). No transcription error was found: no value, line number or quote was changed.
- Unit sources added as notes (the unit was right in every case, but its origin was not said):
  `dt_default_code`, `dt_mop_code` (ms: simulator.py docstring line 68, `defaultclock.dt = self.dt*ms` line 294);
  `filter_code` (kHz: ephys_extractor.py docstring line 70); `count_8th_end_code`, `count_quarter_end_code`,
  `count_half_end_code` (s: `t/1e3` at simulator.py line 503, no unit at the number); `dv_cutoff_code`,
  `max_interval_code`, `min_height_code`, `min_peak_code` (ephys_extractor.py docstring lines 71-74);
  `latency_offset_code` (ms: `*1000` at simulator.py line 593); `ljp_mop_code`, `ljp_v1_code` (mV:
  ephys_utils.py docstrings lines 411, 549); `T_mop_code`, `T_v1_code`, `start_*_code`, `end_*_code`
  (simulator.py docstrings lines 62, 66-67, 651, 655-656); `ENa_*_code`, `EK_*_code`, `ECa_*_code` (mV:
  simulator.py lines 63-65, 314-316); `noise_mop_code`, `noise_v1_code` (pA: lines 346, 934); the 14
  `prior_*_code` and the 28 `tr1_*`, `tr2_*` (no unit in the notebook; from how simulator.py uses theta, lines
  416-432 and 1022); the nine concentrations `na_*_nb`, `k_*_nb`, `ca_*_nb` (no unit in the notebook; mM read
  from the comment at line 256; only the ratio enters); `R_nb`, `F_nb` (no unit in the notebook: the reader's);
  the `nb_*` outputs in mV, ms and mV^2 (no unit in the notebook output; simulator.py lines 448, 574).
- `tr2_tau_max`, `tr2_VT`, `tr2_rSS`: cited from the V1 cell (build_simulations.ipynb line 250) although also
  used by the MOp runs; the MOp cell writes the same three values at line 234. Note added, citation kept.

### 2. Parameters of the code's model added (data.yaml sections 7 and 8)

- The constants of the Brian2 equation string, simulator.py lines 353-354 and 372-395 (repeated at 941-942 and
  960-983): gate exponents `exp_m_code`, `exp_m__code`, `exp_n_code`, `exp_q_code`; and for each rate,
  steady-state and time-constant expression its prefactor, voltage offset and voltage scale: `alpham_*`,
  `betam_*`, `alphah_*`, `betah_*` (lines 372-375), `alphan_*`, `betan_*` (377-378), `alpham__*`, `betam__*`,
  `alphah__*`, `betah__*` (380-383), `pinf_*`, `taup_*` (385-386), `vinf_*`, `tauv_*` (388-389), `alphaq_*`,
  `betaq_*`, `alphar_*`, `betar_*` (392-395). 56 data. None is printed in bernaerts2025: question
  `q_rate_constants_code`. No from_source: the code's comment (lines 309-311) names Pospischil et al. and Hay et
  al. without saying which constant is whose.
- `tauv_V_code` (56.56 mV, line 389): question `q_kv31_tau_offset` (kind reading). The auditor's recollection of
  the cited Kv3.1 mechanism has 46.56; Hay et al. is not in the corpus, so this is unverified and says so.
- Protocol and feature constants: `start_default_code`, `end_default_code` (simulator.py line 54),
  `end_default_v1_code` (line 643), `step_bin_mop_code`, `step_nbins_mop_code` (line 338), `step_bin_v1_code`,
  `step_nbins_v1_code` (line 926), `post_step_code` (line 445), `count_8th_end_v1_code`,
  `count_quarter_end_v1_code`, `count_half_end_v1_code` (lines 1128-1130; in the code only: question
  `q_v1_count_windows`), `ap3_min_count_code` (line 577), `ap3_min_count_v1_code` (line 1168), `n_mom_code`
  (line 488), `filter_default_code` (ephys_extractor.py line 57), `z_na_nb`, `z_k_nb`, `z_ca_nb`
  (nernst_potentials.ipynb lines 72, 163, 254).
- New quantities for these: `gate_exponent`, `rate_prefactor_per_voltage`, `rate_prefactor`,
  `rate_voltage_offset`, `rate_voltage_scale`, `time_constant_weight`, `gate_time_constant_scale`,
  `min_count_for_3rd_ap`, `n_moments`, `current_array_bin`, `n_current_bins`, `post_step_duration`,
  `ion_valence`, `feature_distance`.
- Not added: `baseline_interval=0.1` and `baseline_detect_thresh=0.3` (ephys_extractor.py line 59). They feed
  the extractor's baseline voltage (ephys_extractor.py lines 442-452), which the 23 statistics of simulator.py
  lines 617-630 were not seen to read; this was checked by reading simulator.py, not by tracing every call of
  ephys_features.py.

### 3. Models against the code they adapt

- `hh_mop_released`, `hh_v1_released` (hh_core.py): the adapter executes the released set-up statements,
  equation string and `_calculate_summary_statistics` from simulator.py itself, so constants and order of
  operations cannot differ from the source. Checked by reading: the dictionary given to the feature function
  (`data`, `time`, `dt`, `I`) is that of simulator.py line 277; the time step is `defaultclock.dt = self.dt*ms`
  (line 294); the voltage is recorded at the start of each step and the TimedArrays are indexed by
  floor(t/dt), as Brian2 does; the V1 class's dimensionless 0/1 current array divided by pA (line 1065) is
  mirrored. The stand-ins that are the record's own (exponential Euler loop, pandas shim, seeded noise) are
  already declared in `q_adapter` and `q_seed_bug`. No change.
- `stated` lines: `hh_mop_released` 413, `hh_v1_released` 1002, `nernst_notebook` 76, `prior_fail_percentage`
  1267, `stored_fail_percentage` 225: all hold the quoted text.
- `stored_fail_percentage` divides by the number of stored rows, the notebook by `Xo.shape[0]`
  (report_performances.ipynb line 270). The new comparisons `cmp_rp_map_nsims_2d` and `cmp_rp_post_nsims_2d`
  check that the two are the same number (955, 9550).
- `nernst_notebook`: disagreement, not changed: question `q_nernst_no_inputs` (kind reading). The model has no
  inputs; temperature, concentrations and valences are set in the notebook cells it executes.
- Roles: `prior_fail_percentage` and `stored_fail_percentage` are already `role: processing`; the two
  simulators and the Nernst notebook are models. No change.

### 4. Links to bernaerts2025

- All existing `from_datum` links name the datum of bernaerts2025 that prints the value (q10_printed,
  Iinj_printed, T_mop, T_v1, ENa_ours, ENa_v1, t_on, t_off, noise_mean_printed, the 13 prior_*, n_prior_sims,
  n_prior_sims_defined, t1_map_fails, t1_post_fails). No change.
- Added: `t1_prior_post_fails_paper` -> `t1_post_fails` (it had from_source only); `t1_v1_prior_post_fails_paper`
  -> `t1_v1_post_fails`; `n_prior_mop_total_out` -> `n_prior_sims`; `ENa_mop_nb_out` -> `ENa_ours`;
  `ENa_v1_nb_out` -> `ENa_v1`.
- Not linked: the code's `na_out_mop_nb` (151.25) equals bernaerts2025's added input `na_out`, which the paper
  does not print; the count 955 of the notebook equals `n_cells_table1`, a number of cells, not of simulations.

### 5. Results of the paper not compared before (data.yaml section 9)

- The stored outputs of report_performances.ipynb, which the record did not hold. The notebook was last run
  with `tr_schedule='2d'` (line 112), the record's row 6 of Table 1 (NPE-N), and its prior cells are row 10:
  `rp_map_fails_2d_out`, `rp_map_nsims_2d_out`, `rp_map_nfailed_2d_out` (line 240), `rp_map_dist_2d_out` (line
  241), `rp_bestprior_fails_out` (line 286), `rp_bestprior_dist_out` (line 287), `rp_post_fails_2d_out`,
  `rp_post_nsims_2d_out`, `rp_post_nfailed_2d_out` (line 346), `rp_post_dist_2d_out` (line 347),
  `rp_prior_fails_out`, `rp_prior_nfailed_out` (line 416), `rp_prior_dist_out` (line 417). Those that are entries
  of Table 1 are one-row tables indexed by the row, with `from_datum` to the paper's table, so the build checks
  each against the row it is. Those that need files outside the release carry `reported_only`
  (best_1000_Euclidean_sims.npz, full_batch.npz).
- Runs `run_map_fails_2d`, `run_post_fails_2d` and reproductions `cmp_rp_map_fails_2d`, `cmp_rp_map_nsims_2d`,
  `cmp_rp_post_fails_2d`, `cmp_rp_post_nsims_2d`. Run directly, the model gives 2.513% of 955 and 6.220% of
  9550, the notebook's 2.51 and 6.22.
- Question `q_table1_distance_zscore`: the Table 1 distances are standardized with the mean and SD of the
  observed cells (report_performances.ipynb lines 74-75); the paper states a standardization by the prior
  simulations, for another step (p. 4).
- Question `q_v1_prior_row_distance`: the notebook's MOp prior output, 52.29% and 11.79 +/- 3.31 (lines
  416-417), is what Table 1 prints in its V1 prior row too.
- Still not compared, as the first reader says in `q_unchecked_table1` and `q_not_read`: the distances
  themselves, the V1 rows, the saved MAP parameters and posteriors (pandas and torch pickles; neither package is
  installed).

### 6. What the guide now asks

- Conditions: the 80 notebook feature outputs `nb_mop1_*`, `nb_mop2_*`, `nb_v1a_*`, `nb_v1b_*` now carry
  `conditions: {temperature, injected_current}` (25.0 degC and 300 pA, build_simulations.ipynb line 186 and
  simulator.py line 337; 34.0 degC and 200 or 500 pA, lines 200, 247, 250) and `stat: single` (one unseeded
  simulation each). The nine printed Nernst outputs `E*_nb_out` carry `conditions: {temperature}` (the
  notebook's own "at T=25 °C" / "34 °C", lines 67-304).
- Model input descriptions where two ports share a quantity: `hh_v1_released` t_on, t_off;
  `prior_fail_percentage` n_total, n_defined.
- Not added, with the reason, in question `q_audit_not_added` (bookkeeping): port ranges, referents, specimens,
  runs on the saved parameters.

## Repairs for cross-record comparison

- **Quantities mapped to the registry** (quantities.yaml): all 55 unmapped quantities now say `canonical_none`
  with the reason, each citing the line of the code it rests on; the 14 new ones likewise, except
  `gate_exponent`, which is `canonical: gating_exponent` (simulator.py lines 353-354). Kept unmapped on
  purpose: `nat_conductance_density` and `kv31_conductance_density` (as bernaerts2025's record: a second sodium
  current, and a potassium current the registry does not have); `ap_count_feature` and the four window counts
  (ln(count + 3), simulator.py lines 546-550, not `spike_count`); `rest_vm_feature` (the mean of the trace
  before the step, simulator.py line 615, starting at E_leak with noise: not shown to be `resting_potential`);
  `q10_reference_temperature` (T_1, lines 324, 329, not the temperature of the experiment);
  `liquid_junction_potential`; `stimulus_time` and `count_window_end` (fixed instants, not the registry's
  running `time`).
- **Conventions declared** on the mapped quantities whose sign or zero matters: `sodium_reversal_potential`,
  `potassium_reversal_potential`, `calcium_reversal_potential`, `leak_reversal_potential` (`{sign: 1,
  reference: absolute}`: used as g (Vm - E) in mV, simulator.py lines 314-316, 353-354, 429) and
  `injected_current` (`{sign: 1, reference: absolute}`, positive depolarizing: lines 352-356).
- **Conditions on the datum**: see section 6 above. The conditions are under `temperature` and
  `injected_current`, both mapped to the registry.
- **Model inputs**: no model.py of this record holds a condition as a fixed number. The simulators take the
  temperature as the input `T`; the Q10 reference temperatures (21 and 36 degC) are in the released code the
  adapter executes and are data (`t_ref_hay_code`, `t_ref_pos_code`). The Nernst notebook holds its
  temperatures in its own cells: it cannot be given a temperature input without replacing the executed cells
  (`q_nernst_no_inputs`); nothing was changed.
- **Two inputs of one canonical quantity**: none of this record's models has two inputs mapped to one registry
  quantity; the pairs that share an unmapped quantity are now described (section 6).
- **Role of data-reducing models**: checked; `prior_fail_percentage` and `stored_fail_percentage` are
  `role: processing` already.
- **Class labels**: the record has none.
- **Points for particular records**: none names this record. The source supports no further change.
