# Audit of the record `beattie_code`

## 2026-12-22

Second, independent reading of `corpus/action_potential/code/beattie_code` against the record, by an
agent (no earlier `audit.md` existed). The code is cited by file and lines; it has no pages.

### 1. Version

- `source.yaml` `version` equals the output of `boxgraph digest` on the code folder
  (`sha256:8a82b29f…88a03`): the code present is the code that was read.

### 2. Values checked against the code (no change needed)

- `mex_*` (Code/MexHH.c lines 46-49, 73, 102, 109, 111-154): amplitudes, frequencies, offset, t0,
  shift, step times, duration, potentials, tolerances and maximum step are as written.
- `sim_*` (Code/SimulatingData.m lines 16, 155, 247-251), `temperature_cells`
  (Code/CalculatingGoodnessOfFitActionPotential.m lines 22-64; the same values in every script),
  `temp_fig1` (Code/PlottingFigure1AllModels.m line 3), `temp_fig3` (Code/PlottingFigure3.m line 5),
  `cell_1`..`cell_9` (ExperimentalData/cell_index.txt lines 3-11): as written.
- `prior_*` (Code/sampling_prior.m lines 4-43), `rate_upper_code`, `rate_lower_code`,
  `spike_keep_start`, `spike_keep_end` (Code/objective_without_capacitance.m lines 13, 27),
  `noise_samples`, `cmaes_*` (Code/FullGlobalSearch.m lines 77, 85, 101, 112), `mcmc_*`
  (Code/AdaptiveMCMCStartingBestCMAES.m lines 113, 116, 175, 181; Readme.md line 136),
  `scale_a_*` (Code/CalculatingGoodnessOfFitActionPotential.m line 108), `pr3_*` and `sexp_cell5`
  (Code/PlottingSteadyActivationPeakCurrentCurves4.m lines 182, 187, 241): as written.
- `P1_c1_code` … `G_avg_code` (Figures/figure_7/parameters_each_cell_and_average.txt lines 1-9): all
  90 values equal the file, digit for digit.
- `iv_fig5_*_file`, `iv_fig7b_*_file` (the Figures/figure_5 and Figures/figure_7 text files, lines
  1-7): all values equal the files.
- Line numbers and quotes of the questions' citations (MexHH.c 76, 101; Readme.md 120, 136, 141-142,
  165-169; CalculatingGoodnessOfFitSineWave.m 188; GettingAllParameters.m 3;
  PlottingSmallMultiplesInstantaneousInactivation.m 4) are right.

### 3. Corrections (transcription errors)

- `p_d6_pr7`, `p_d6_ap`, `p_d6_pr3`, `p_d6_deact`, `p_d6_inact`: the citation said "not in the
  code". The five values are in the code, Figures/table_d_2_to_d_10/results_to_latex_tables_cell_5.m
  line 9. Citation changed to that file and line; `specimen: "cell 5"` added. Values unchanged; the
  links to beattie2018 (`d6_new_*`) kept.
- `p_f12_sine_spec`, `p_f12_ap_spec`, `p_f12_pr3_spec`, `p_f12_deact_spec`, `p_f12_inact_spec`: the
  citation said "not in the code". The nine values of each column are in the code: the first row of
  `fits` (line 9) of Figures/table_d_2_to_d_10/results_to_latex_tables_cell_<n>.m, n = 1..9.
  Citation changed (it names the cell 1 file; the note names the others). Values unchanged.
- `p_f12_*_avg` (five columns): "not in the code" is right for these values, but the note now says
  that the released Table F12 script holds other values (see 5).
- models/trace_error/model.py, comment on the spike windows: "SineWave.m lines 355-356, 375" →
  lines 103-104, 123 (the file has 234 lines).
- models/trace_error/_hh.py, docstring of `drop_spikes`: "objective_without_capacitance.m line 137
  and CalculatingGoodnessOfFitSineWave.m lines 355-356" → line 27 and lines 103-104. Comments only;
  no code changed (the runs of trace_error, iv_peak_tail and ml_params were made again).
- `temperature_cells`: note now says where the unit degC comes from (Code/SimulatingData.m lines 6-8).

### 4. Models against the code (no change needed)

- `trace_error`, `_hh.py` against Code/MexHH.c lines 32-93 and 96-257, Code/SimulatingData.m lines
  8, 16, 34-123, 155, 245-275, Code/FindingBestFitsAfterMCMC.m lines 1-33, and the five
  CalculatingGoodnessOfFit*.m scripts (SineWave 86-123, 228-229; ActionPotential 65-121, 212-214;
  SteadyActivation 84-128, 231-232; Deactivation 229-230; Inactivation 233-234): same rate
  expressions and state equations, same initial state, first output sample left at zero, protocol
  read as v = pr[floor(10 t) + 9], Nernst potential with T = 273.15 + temperature, I = g X (V - Vr),
  the scaling grid of 500 values with the one-step offset, the mean absolute error. The CVODE solve
  is replaced by exact propagators, as the first reader says (q_port_reads_release).
- `iv_peak_tail` against Code/PlottingSteadyActivationPeakCurrentCurves4.m lines 85, 182-236, 294
  and …7b.m lines 79-131, 189-191: same windows, sign rule and normalisation.
- `ml_params` against Code/GettingAllParameters.m lines 8-47: the script reads one named chain per
  cell, the port every chain whose name matches (FindingBestFitsAfterMCMC.m); MCMCResults/ holds one
  chain per recording, so they are the same.
- `nernst_code` (Code/SimulatingData.m lines 8, 247-253), `normalise_peaks`
  (PlottingSteadyActivationPeakCurrentCurves4.m line 292), `sine_protocol_max` (Code/MexHH.c lines
  142-146), `temp_stats`: as written.
- Roles: `ml_params`, `normalise_peaks`, `sine_protocol_max` and `temp_stats` reduce data and are
  `role: processing` already; `nernst_code`, `trace_error` and `iv_peak_tail` predict and stay
  `role: model`.

### 5. Added: what the code holds that the record did not

- `f12script_sine_spec` … `f12script_inact_avg` (ten tables) and `f12script_leak_change`
  (Figures/table_f_12/results_to_latex_tables.m lines 8-16): the matrix of the released Table F12
  script. **It is not the paper's Table F12**: its values are larger (Cell 5, sine wave: 0.0338
  against the printed 0.0203), and its caption (line 42) calls them a root-mean-square difference.
  Question `q_f12_script_values`.
- Model `trace_rms_error` (new, written by the audit, marked `reconstructed`), runs
  `run_rms_<protocol>_cells` and comparisons `cmp_f12script_<protocol>_<spec|avg>`: the root of the
  mean square over the simulations of trace_error, compared with that matrix.
- `d6script_<model>_<protocol>` (25 values; Figures/table_d_2_to_d_10/results_to_latex_tables_cell_5.m
  lines 10-14): the literature-model rows of Table D6, each linked to the datum beattie2018 prints
  (`d6_<model>_<protocol>`). Held, not recomputed (the literature models are not ported).
- `sexp_cell1` … `sexp_cell9` without 5 (Code/PlottingSteadyActivationPeakCurrentCurves4.m lines
  246, 251, 257, 262, 268, 274, 280, 286) and `iv_fig7b_c<n>_exp_file` for the same eight cells
  (Figures/figure_7/steady_activation_peak_current_figure_7_b/cell_<n>_steady_activation_peak_exp.txt
  lines 1-7): the hand-picked peaks and released experimental I-V of the other cells, with runs
  `run_sexp_c<n>` and comparisons `cmp_iv_exp_fig7b_c<n>`. Question `q_audit_peaks_all_cells`.
- `hh_start_params` (ParameterSets/HHModelSimulatedParameters.mat, a binary file; used at
  Code/FullGlobalSearch.m lines 94-98), `cmaes_penalty` (Code/objective_without_capacitance.m line
  18), `ap_part_first`, `ap_part_last` (Code/CalculatingGoodnessOfFitActionPotential.m line 221),
  `scale_a_end_iv` (Code/PlottingSteadyActivationPeakCurrentCurves4.m line 97): values the code
  uses that the paper does not give. Question `q_audit_hidden_choices`, which also records that the
  CMA-ES search runs on log10 of the parameters (Code/FullGlobalSearch.m line 107).
- Quantities `root_mean_square_current_error`, `leak_resistance_change`, `parameter_index`,
  `start_parameter_value`, `objective_penalty`, `holding_potential` for the above.
- Question `q_audit_units`: which units come from the Readme, from comments, or from the paper.

### 6. Links to beattie2018

- Every `from_datum` names an existing datum of beattie2018 and the validator reports no mismatch.
- Not linked, and why: `G_*_code` (the paper record has no G_Kr datum), the prior bounds and MCMC
  settings (no data in the paper record; the notes say so), `pr3_vsteps_code` (the paper record
  holds first, last and increment as three values, not a list), `pr3_window_first`/`_last` (sample
  indices 56292, 57292; the paper record holds 5.6292 and 5.7292 s, another quantity),
  `iv_fig7b_c<n>_file` (the paper record holds readings of the figure, not the numbers),
  `p_f12_sine_spec`, `p_f12_deact_spec`, `p_f12_inact_spec` and the five `_avg` columns (the paper
  record has no table datum for them; it has Cell 5's values as `f12_spec_*_cell5`, which equal
  the linked `p_d6_*`).

### 7. Disagreements left as the first reader entered them

- `mex_v_hold` is under `membrane_potential`; it is a holding potential. Question
  `q_audit_holding_quantity` (kind `reading`). Nothing moved.
- `q_manual_peaks` says only Cell 5's peaks are recorded; that is no longer so. The question is
  kept; `q_audit_peaks_all_cells` says what was added.
- The validations (`val_iv_*`) run against beattie2018's readings of Fig. 7B although the release
  holds the plotted numbers (now `iv_fig7b_c<n>_exp_file`). Left as they are.

## Repairs for cross-record comparison

- **Quantities mapped** (quantities.yaml; the code has no pages, the basis is the file and lines
  given): all 38 quantities that had neither `canonical` nor `canonical_none` now have
  `canonical_none` with the reason. None of them is a registry quantity: they are constants of the
  command waveform, settings of the solver and of the fits, labels and indices, parameters and
  errors of the hERG model. The five already mapped (`membrane_potential`, `temperature`,
  `k_concentration_out`, `k_concentration_in`, `k_reversal_potential`) are right.
- **Conventions declared**: `membrane_potential` and `k_reversal_potential` `{sign: 1, reference:
  absolute}` (Code/SimulatingData.m lines 253 and 274: erev = (R T / F) log(k_o / K_i), I = g X (V -
  Vr), so inside minus outside); the same on `sine_offset_potential`, `protocol_max_potential` and
  the new `holding_potential`.
- **Conditions on the datum**: the measured data (`sexp_cell<n>`, `iv_fig7b_c<n>_exp_file`,
  `iv_fig5_experiment_file`) now carry `specimen`, `stat: single` and `conditions` (cell number,
  the temperature the scripts assign to the recording, K+ concentrations of
  Code/SimulatingData.m lines 250-251, holding potential -80 mV from the first sample of
  Protocols/steady_activation_protocol.mat). The -40 mV tail potential is not a condition: see
  `q_audit_measurement_conditions`. The specimens are beattie2018's 'Cell 1'-'Cell 9'
  (`q_audit_specimens`); `corpora/action_potential/specimens.yaml` has no entry for them and was
  not edited.
- **Model inputs**: no model holds a required condition as a fixed number: the temperature is an
  input of `nernst_code`, `trace_error`, `iv_peak_tail` and `trace_rms_error`. No model has two
  inputs of one canonical quantity. Nothing to change.
- **Roles**: checked (section 4); none changed.
- None of the points listed for particular records names this record.
