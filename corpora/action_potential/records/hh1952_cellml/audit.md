# Audit of hh1952_cellml

## 2026-12-22: second reading of the code against the record

Source: `corpus/action_potential/code/hh1952_cellml/hodgkin_huxley_1952.cellml` (one file, 596 lines; line 596
holds the RDF metadata). Paper: hodgkin1952d (pages below are its PDF pages, as its record cites them).
"Lines" are lines of the CellML file.

### 1. Version

- `source.yaml` `version` equals the output of `boxgraph digest` on the code folder
  (`sha256:77d7470b…16bb1aa2`). The code present is the code that was read.

### 2. Values of `data.yaml` against the file

- All 37 values cited to the file were checked against their lines: digits, sign, unit and quote. None was
  wrong. `V_init_code` (69), `E_R_code` (70), `Cm_code` (71), `I_stim_code` (83), `t_on_code` (89), `t_off_code`
  (94), `g_Na_code` (134), `ENa_off_code` (148), `m_pow_code` (160), `m_init_code` (173), `am_k_code` (188),
  `am_v1_code` (193), `am_v2_code` (207), `am_s_code` (210), `bm_a_code` (222), `bm_v_code` (232), `bm_s_code`
  (235), `h_init_code` (270), `ah_a_code` (281), `ah_v_code` (291), `ah_s_code` (294), `bh_a_code` (304),
  `bh_v_code` (316), `bh_s_code` (319), `g_K_code` (357), `EK_off_code` (370), `n_pow_code` (382), `n_init_code`
  (394), `an_k_code` (409), `an_v1_code` (414), `an_v2_code` (428), `an_s_code` (431), `bn_a_code` (443),
  `bn_v_code` (451), `bn_s_code` (453), `g_L_code` (489), `EL_off_code` (501).
- Units are those the file declares on each `cn` or variable (`units` definitions, lines 40-64); none comes from a
  comment or from the paper. The unary minus over 0.1 and 0.01 (lines 187, 408) is in the notes of `am_k_code`
  and `an_k_code`, as written.
- The 42 values copied from the paper's record (`*_paper`) were compared with hodgkin1952d's `data.yaml`
  (Tables 1, 2, 4, 5; pp. 10, 15, 28, 34; `V_rest` p. 8; `T_ref_63` p. 20; the shocks pp. 26, 28): all agree,
  digit for digit, and each `from_datum` names the datum that holds the value.

### 3. Parameters of the code the record did not hold

- Added `I_stim_off_code` = 0 uA/cm^2 (line 99): i_Stim outside the pulse. Not made an input of
  `cellml_membrane`, which writes it in its code (`q_audit_constants_in_code`).
- Added `sim_max_step_code` = 0.1, `sim_end_code` = 30, `sim_point_density_code` = 50000 (line 596, the
  simulation metadata), under new quantities `simulation_step`, `simulation_end_time`,
  `simulation_point_density`. The metadata print no unit: ms is the unit of the file's time variable (line 66)
  and each note says so. 0.1 and 30 were already the settings `max_step` and `t_end` of `cellml_membrane`;
  50000 is used by no model. In the code and not in the paper: `q_audit_sim_metadata`.
- Not entered as data: the dimensionless 1 of `exp(...) - 1`, `exp(...) + 1` and `(1 - m)` (lines 213, 256, 322,
  342, 434, 474): the form of the equations, not parameters (`q_audit_constants_in_code`).
- Values of the code that differ from the paper or are not in it were already questions of the first reader
  and were checked against the file: the sign of the beta_n exponent (lines 446-454, `q_beta_n_sign`), E_R = -75
  (lines 69-70, `q_rest_potential`), the initial gates (lines 173, 270, 394, `q_initial_gates`), the stimulus
  (lines 81-101, `q_stimulus`), no temperature (`q_no_temperature`). Nothing to add to them.

### 4. Models against the code they port

- `cellml_rates` (lines 179-239, 276-325, 400-457): the six rate equations, their constants and the order of
  operations are the file's, beta_n with `exp((V + 75)/80)` as written. Corrected a line number: the alpha_m
  equation starts at line 179, not 180 (`models/cellml_rates/model.yaml` comment, `model.py` comment,
  `validations.yaml` basis of `val_fig7_alpha_m_pts`). No code changed.
- `cellml_membrane` (lines 68-131, 132-171, 355-392, 487-518): dV/dt, the three currents, the reversal
  potentials as offsets from E_R, the stimulus with both ends inclusive (`geq`, `leq`, lines 86-95) and the
  initial values agree with the file. Settings `max_step` 0.1 and `t_end` 30 agree with line 596.
- `cellml_shock`, `cellml_*_bn_sign`: load the same code; the shock protocol and the corrected sign are the
  record's own and are labelled so. `stated` lines and quotes of all six models are on the lines they name.
- Disagreement, not changed: `cellml_rates/model.py`, `_ratio` fills the 0/0 of alpha_m and alpha_n at
  V = -50 and -65 mV with a branch the file does not have, and the first-order term of that branch has the wrong
  sign. Effect below 1e-9 of the value, within 1e-9 of the singular point. Question `q_audit_ratio_limit`
  (lines 179-216, 400-437).
- Disagreement, not changed: `m_init_code`, `h_init_code`, `n_init_code` (lines 173, 270, 394) are recorded
  under the steady-state quantities `m_inf`, `h_inf`, `n_inf`; the file gives them as initial values only.
  Question `q_audit_initial_gate_quantity`.
- The validator's warning that `cellml_membrane/model.py` holds 20: that 20 is the level of the paper's Table 4
  measure "20 mV to peak" (p. 28), not the stimulus of line 83. Left; `q_audit_constants_in_code`.
- Roles: every model is the file's model, or the paper's measurement of its output; none reduces another
  measurement. All stay `role: model`.

### 5. Links to the paper's record

- `from_datum` of `Cm_code`, `g_Na_code`, `g_K_code`, `g_L_code`, `ENa_off_code`, `EK_off_code`, `EL_off_code`
  name `CM_chosen`, `gNa_chosen`, `gK_chosen`, `gl_chosen`, `VNa_chosen`, `VK_chosen`, `Vl_chosen` (Table 3,
  p. 21): each is the datum the paper prints for that value; `cited.yaml` states the opposite sign of the Na and
  leak offsets. Checked, unchanged.
- The rate constants (lines 188-453) and the exponents 3 and 4 (lines 160, 382) have no datum to link to:
  hodgkin1952d's record keeps eqns. (12)-(13), (20)-(21), (23)-(24) and (26) as models. The first reader's
  `q_rate_constants_not_linked` stands.

### 6. Results of the paper not compared before (added)

- Tables 1 and 2, the other columns (pp. 10, 15): data `t1_n_inf_paper`, `t1_tau_n_paper`, `t2_m_inf_paper`,
  `t2_tau_m_paper`, `t2_tau_h_paper`; outputs `ninf_t1_code`, `taun_t1_code` added to `run_rates_t1`,
  `minf_t2_code`, `taum_t2_code`, `tauh_t2_code` to `run_rates_t2`, `ninf_t1_corr`, `taun_t1_corr` to
  `run_rates_bn_t1`; comparisons `cmp_t1_n_inf`, `cmp_t1_n_inf_corr`, `cmp_t1_tau_n`, `cmp_t1_tau_n_corr`,
  `cmp_t2_m_inf`, `cmp_t2_tau_m`, `cmp_t2_tau_h` (fit_quality, as in the paper's record). The h_oo column of
  Table 2 was not added: its values are taken from Hodgkin & Huxley (1952c), and the paper's record does not
  compare it either.
- Tables 1 and 2, row V = (0) (pp. 10, 15): data `t1_n_rest_paper`, `t2_m_rest_paper`, `t2_h_rest_paper`;
  comparisons `cmp_n_rest_t1`, `cmp_m_rest_t2`, `cmp_h_rest_t2` with the outputs of `run_rates_rest`.
- Table 3 footnote (p. 21), the leak potential that zeroes the ionic current at rest: new model
  `cellml_leak_offset` (file lines 142-169, 364-390, 495-516, rates of `cellml_rates`), run `run_leak_offset`,
  comparison `cmp_leak_offset` against the written 10.613 (line 501). Question `q_audit_leak_offset`.
- Figs. 5, 8, 10, the drawn steady-state curves (pp. 12, 17, 19): validations `val_fig5_n_inf`,
  `val_fig5_n_inf_corr`, `val_fig8_m_inf`, `val_fig10_h_inf`.
- Figs. 12 (upper family), 13 (upper curve) and 19, the computed time courses at 6 degC (pp. 26, 27, 33): new
  models `cellml_shock_trace` and `cellml_shock_trace_bn_sign` (the simulation of `cellml_shock` read at a time
  after the shock; outputs -V, g_K and h), validations `val_fig12u_trace_{90,15,7,6}`, `val_fig13u_trace`,
  `val_fig19_gK_trace`, `val_fig19_h_trace`, each with `_bn`.
- Fig. 12, lower family, the recorded traces of axon 17 at 6 degC (p. 26): validations
  `val_fig12l_trace_{92,20,12,98}` and `_bn`, on the first reader's added displacements `dep_fig12l_*`. These
  are measurements; point (1) of `q_hodgkin1952d_measurements_not_used` no longer holds for Fig. 12
  (`q_audit_trace_models`). That question was not edited.
- Inside the record each trace model has one run, `run_trace_15_t0` and `run_trace_bn_15_t0`, at an added time
  `t_after_shock_added` (0 ms; alternatives 1, 5).
- Still not possible with the file: the 18.5 degC, propagated and anode-break results of Tables 4 and 5 and
  Figs. 13 (lower), 14, 22 (`q_no_temperature`).

### 7. What the guide now asks

- `explained_by: q_beta_n_sign` on the as-written comparisons whose result depends on that sign:
  `cmp_t1_beta_n`, `cmp_t1_n_inf`, `cmp_t1_tau_n`, `cmp_s100_height`, `cmp_s100_interval`, `cmp_s90_height`,
  `cmp_s90_interval`, `cmp_s15_{height,posamp,rise,fall,posdur,interval,maxrate,na_out,na_net,k_in,k_out,k_net}`,
  `cmp_s7_{height,rise,interval,maxrate}`, `cmp_s6_response`; and on the validations `val_fig4_beta_n`,
  `val_fig5_n_inf`, `val_fig12u_trace_{90,15,7,6}`, `val_fig13u_trace`, `val_fig19_gK_trace`,
  `val_fig19_h_trace`. Chosen by running both models side by side, not from a built report
  (`q_audit_explained_by`).
- `specimen: "axon 17"`, `stat: single` on the Table 1 and 2 columns and rows where the paper's record gives
  them (Fig. 3 and Fig. 6 legends, pp. 9, 14).
- No range, referent or `fitted_to` was added: the file states none.

### Not verified

- The cross-record validations (old and new) could not be run in this session (`boxgraph validations` and
  `boxgraph run` were not permitted). `boxgraph validate` checks their structure, and the new models were run
  directly on the paper's shocks. Their values and verdicts are for the build.

## Repairs for cross-record comparison (2026-12-22)

### For every record

1. Registry mapping (`quantities.yaml`). 29 quantities had neither `canonical` nor `canonical_none`.
   - Mapped: `gate_exponent` to `gating_exponent` (lines 160, 382).
   - `canonical_none`, each with its reason: `na_reversal_above_rest`, `k_reversal_below_rest`,
     `leak_reversal_above_rest` (offsets from E_R, lines 148, 370, 501; the registry's reversal potentials are
     absolute); `na_equilibrium_displacement`, `k_equilibrium_displacement`, `leak_equilibrium_displacement`
     (the paper's, p. 7; no datum here); `initial_membrane_potential` (line 69); `stimulus_time` (lines 89,
     94); `rate_slope_coefficient`, `rate_amplitude`, `rate_offset_potential`, `rate_slope_potential` (constants
     inside the rate equations); `initial_depolarization`; `spike_height`, `positive_phase_amplitude`,
     `rising_phase_duration`, `falling_phase_duration`, `positive_phase_duration`, `peak_interval`,
     `max_rate_of_rise`, `total_membrane_conductance`, the six flux quantities, `membrane_response_kind` (the
     reasons of hodgkin1952d's record for the same quantities).
   - Conventions declared: `membrane_potential`, `resting_potential`, `initial_membrane_potential` (absolute,
     sign +1; lines 69-70); the three offsets and the three displacements (relative to `E_R_code`);
     `initial_depolarization` (+1, relative to `E_R_code`); `stimulus_current_density` (+1 = depolarizing, from
     lines 103-129). `membrane_potential_displacement` already had one.
   - New quantities for the additions above: `time_after_stimulus` (canonical `time`), `membrane_depolarization`
     (canonical `membrane_potential_displacement`, +1 relative to `E_R_code`), `k_conductance` (canonical
     `potassium_conductance`), `inactivation_h`, and the three simulation settings (canonical_none).
   - Not declared, with the reason in `q_audit_registry_mapping`: a convention on `spike_height` and
     `positive_phase_amplitude`.
   - The class labels of the corpus do not apply: `membrane_response_kind` is the response to one shock, not a
     class of excitability, and is `canonical_none`.
2. Conditions on the datum (`data.yaml`).
   - `initial_depolarization` (100, 90, 15, 7 mV) added beside the temperature on the 19 Table 4 rows
     `t4_*_paper` and (15 mV) on the six Table 5 rows `t5_15_*_paper` (pp. 28, 34, column "Stimulus").
   - `temperature: "6 degC"` and `initial_depolarization` (90, 15, 7, 6 mV) on `resp90_paper`, `resp15_paper`,
     `resp7_paper`, `resp6_paper` (Fig. 12 legend, p. 26). The runs they are compared with state 6.3 degC, so
     the eight comparisons `cmp_s{90,15,7,6}_response` and `cmp_c{90,15,7,6}_response` gained a `conditions_ok`
     (Fig. 12 is captioned 6 degC, Table 4 gives the same solutions at 6.3 degC; the file has no temperature).
   - `temperature: "6 to 7 degC"`, `specimen: "axon 17"`, `stat: single` on `t1_alpha_n_paper`,
     `t1_beta_n_paper`, `t2_alpha_m_paper`, `t2_beta_m_paper` (Fig. 3 and Fig. 6 legends, pp. 9, 14), as in the
     paper's record.
   - Not added: a temperature on `t2_alpha_h_paper`, `t2_beta_h_paper`, `t2_tau_h_paper` (p. 15). Their bracketed
     rows come from Hodgkin & Huxley (1952c), whose temperatures the paper does not restate; the paper's record
     leaves them without for the same reason. The validator's three warnings stay.
   - Consequence, left as it is: eight comparisons (`cmp_t1_alpha_n`, `cmp_t1_beta_n`, `cmp_t1_beta_n_corr`,
     `cmp_t1_tau_n`, `cmp_t1_tau_n_corr`, `cmp_t2_alpha_m`, `cmp_t2_beta_m`, `cmp_t2_tau_m`) now warn that the
     temperature is named on one side only: the table names 6 to 7 degC, and the sweep of the file's rates has
     no input that names one. `q_audit_temperature_conditions`.
3. Model inputs.
   - No temperature input was declared on `cellml_rates`, `cellml_rates_bn_sign` or the models built on them.
     The source does not support it: the file has no temperature anywhere, and the ports hold none in their
     code, so an input would be one the code ignores (as for `hodgkin1952d/hh_rates`). `cellml_shock` already
     takes T, for the flux formula only. `q_audit_temperature_conditions`.
   - Two inputs of one canonical quantity: `m_pow` and `n_pow` are both `gating_exponent` now. Each port's
     `description` says which (lines 160, 382) in `cellml_membrane`, `cellml_membrane_bn_sign`, `cellml_shock`,
     `cellml_shock_bn_sign`, `cellml_shock_trace`, `cellml_shock_trace_bn_sign`, `cellml_leak_offset`. No other
     model has two inputs of one mapped quantity (`t_on`/`t_off`, the rate constants and `E_R`/`V_init` are of
     unmapped quantities or of different ones).

### For this record

- `run_rates_rest` and `run_rates_bn_rest` (paper p. 20): the runs stated no temperature. Their one input from
  the paper, `V_rest_paper`, now carries `temperature: "6.3 degC"` with a note that this is the temperature the
  paper states the rate expressions for, as `hodgkin1952d/V_rest` does; the file itself has none. No input value
  changed. That the outputs of the two runs then carry 6.3 degC rests on the engine's rule that a run's outputs
  take the conditions of its inputs; it was not checked in a built matrix here.
- The same condition is on `t_after_shock_added`, the added time of the two in-record trace runs, so that the
  conductance output of the trace models (which the registry requires a temperature of) states one.
- The other points of the notes name other records and were not acted on here.

### Check

- `boxgraph validate`: SOUND, 0 errors, 12 warnings (three data without temperature, one number in code,
  eight comparisons with the temperature on one side; each is explained above).
- No value of the file, no input of an existing run and no existing model code was changed (one comment line in
  `cellml_rates/model.py`), so the computed values of the first reading are those of before.

Questions added: `q_audit_ratio_limit`, `q_audit_initial_gate_quantity`, `q_audit_temperature_conditions`,
`q_audit_registry_mapping` (reading), `q_audit_constants_in_code`, `q_audit_trace_models` (choice),
`q_audit_sim_metadata` (unstated_input), `q_audit_leak_offset` (unexplained_difference),
`q_audit_explained_by` (bookkeeping).
