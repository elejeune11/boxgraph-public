# Audit of wahl2026 (second reading)

Checked against the page images: every printed value in `data.yaml` (pp. 6, 7, 8, 24-31, 36,
40, 42, 55), the IM column of Fig. F-2 (p. 28), and the equations behind each model
(App. F.6 budget p. 29, App. G.1 expected share p. 29, M-current tau code p. 40 / feedback
p. 42, Ih r_inf code p. 48 / feedback p. 55).

## Transcription check

- No transcription errors found. Tables 1 (p. 6), 2 (p. 8) and G-1 (p. 30) medians and CIs,
  the family counts and percentages (p. 28), the Fig. F-2 ranks (p. 28), the SIR, kidney and HH
  settings (pp. 25-29) and the LLM-response numbers (pp. 42, 55) all match the page images.
- Models `mcurrent_tau_compression` (p. 40, lines 142-145: dv = (x - V_half_p)/20.0,
  denom = 3.3*(Exp(dv)+Exp(-dv)) + 1e-7), `ih_open_fraction` (p. 48, line 168) and
  `new_particle_budget` (p. 29) match the printed forms; the 1e-7 guard is left out, as the model
  says, which does not affect any verdict.

## Additions

- `n1_population`, `n1_alpha` (p. 6), `hh_n1_iterations` (p. 28), run `run_budget_hh_n1` and
  comparison `cmp_budget_hh_n1` (consistency, against `hh_budget_printed`): p. 30 says ModelSMC
  and ModelSMC N=1 generate the same expected number of particles; this was not checked.
- `ih_open_rest_p54_printed` (p. 54) and comparison `cmp_ih_rest_p54`: the second LLM response
  restates "~19% of Ih channels are open at -70 mV rest" in its main diagnosis.
- Question `q_hh_parameter_count` (p. 7 vs pp. 27, 42): "eight biophysical parameters" against a
  10-dimensional parameter vector with six base entries.

## Not added (noted only)

- The code comment on p. 40 (line 140) "At V_half_p: tau_p = tau_max_p / (3.3*2) ~= tau_max_p / 6.6"
  could be compared with `mcurrent_tau_compression` at dv = 0, but needs an added V equal to
  V_half_p and is printed with "~=", so it would get no verdict.
- The kidney ModelSMC budget (15 iterations, alpha = 0.8, N = 50, p. 27) and its N=1 baseline
  (150 iterations, p. 27) have no printed budget of their own to compare with.

## Disagreements with the first reading

- None on judgement. `added.yaml` is absent, which is consistent: every model input in the
  record is printed.

## Re-read with the revised guide

Second independent reading (2026-12-21) of pp. 4-9, 24-32, 36-37, 40, 42, 48, 54-55 against the
record; page images opened for pp. 8, 28, 30, 54, 55.

### Transcription check

- No transcription error found: every printed value in `data.yaml` and every model equation
  (pp. 4, 25-29, 40, 42, 48) is as printed. Nothing was corrected.

### Additions (printed results not compared before)

- `ih_gbar_prior_upper`, `ih_gbar_phys_lower`, `ih_gbar_phys_upper`, `ih_prior_ratio_low_printed`,
  `ih_prior_ratio_high_printed` (p. 55), model `bound_ratio`, runs `run_ih_prior_ratio_low` /
  `run_ih_prior_ratio_high`, comparisons `cmp_ih_prior_ratio_low` / `cmp_ih_prior_ratio_high`:
  the LLM response says the prior bound of gbar_Ih (120 mS/cm2) is "~25–100x the physiological
  range (0.05–5 mS/cm2)". Question `q_ih_prior_ratio` (possible_error): the multiple of 100
  follows from neither printed end of the range.
- `hh_observations` (p. 7), `nle_total_p54`, `nle_avg_p54` (p. 54), model `metric_per_observation`,
  run `run_nle_avg_p54`, comparison `cmp_nle_avg_p54`: the two metrics printed in the feedback
  prompt (35.3 and 353) against the 10 observed recordings. Question `q_metric_avg_definition`
  (reading): the paper does not define the metric names; the division by M is this reader's.
- New quantities for these: `max_h_conductance`, `conductance_bound_ratio`,
  `observed_instance_count`, `neg_log_marginal_total`, `neg_log_marginal_per_observation`, each
  with `canonical_none`.

### Fields of the revised guide

- Conventions (`quantities.yaml`): `membrane_potential` (pp. 42, 55), `half_activation_voltage`
  (pp. 42, 48, 55), `reversal_potential_na` and `reversal_potential_k` (p. 36) declared
  `{sign: 1, reference: absolute}`, each with a note quoting where the value is printed signed.
  The paper never states the convention in words: question `q_convention_potentials` (reading, p. 55).
  `voltage_slope_factor` is a difference of potentials and takes none. The record holds no current
  or flux datum.
- Canonical: `reversal_potential_na` -> `sodium_reversal_potential`, `reversal_potential_k` ->
  `potassium_reversal_potential` (p. 36: E_Na and E_K of the base simulator). The other unmapped
  quantities of the first reading were left as they were (validator warning remains).
- Kind of value, `stat: median, n: 10`: `t1_*`, `tg1_*` (the eight medians each, pp. 6, 30: "the
  median metrics for the best particles over ten discovery runs") and `t2_default` (p. 8; p. 29
  "The default is run with ten independent seeds"); `target_share_upper_bound_observed` (p. 29,
  median of ten seeds, Fig. 2 caption p. 6); the Fig. 2 readings `fig2_*_fig` (p. 6); the Fig. G-4
  readings `figG4_*_fig` (pp. 30, 32: median over all ten discovery runs).
- `stat: mean, n: 5`: `figG3a_*_fig` (p. 30, "averaged over five random seeds").
  `stat: mean, n: 10`: `fig4a_mean_fig` (p. 8, "the mean (solid line)" of the 10 runs).
- `stat: single`: `figG3b_share_fig`, `figG3b_start_fig`, `figG3c_ess_fig` (p. 30, "a selected
  run"); `nle_total_p54`, `nle_avg_p54` (p. 54, one particle).
- Spread: none recorded. The only printed intervals are 90% bootstrap confidence intervals
  (Tables 2 and G-1, pp. 8, 30), which are none of sd, sem, range or ci95 and are not turned into
  one: question `q_ci90_not_recorded_as_spread` (bookkeeping).
- Not given a kind: the Fig. 3(b) measurements (`fig3b_*_fig`, p. 7). The text calls them "a single
  measurement ... at five time points per scenario", but the plotted points carry error bars of
  unstated kind (`q_fig3b_units`), so neither `single` nor `mean` is stated plainly. The Fig. 5
  readings and the Fig. 4(a) band are statistics of a distribution (median, quartiles, percentiles)
  over a number of particles or runs the paper does not print per subtype.
- Specimen: the paper gives nothing. The 10 Allen recordings are not labelled individually, and
  no value in the record is tied to a named cell; seeds and runs are not specimens.
- Printed constants inside `model.py`: the validator gives no such warning for this record, so no
  model was changed. (The factor 3.3 of `mcurrent_tau_compression`, p. 40, is typed in the code as
  part of the printed equation; it has no datum.)
- Reaction schemes: none. No model of the record is a set of states with transition rates; the
  HH simulators printed in App. H are not modelled (first reader's scope, see `source.yaml`).
- Ranges and referents: none. The paper gives no bounds for any input of the record's models; the
  ranges printed in the code comments and LLM responses (prior bounds of gbar_X1/X2, "[-80, -95] mV"
  for E_K, "10–12 mV" for k_r, pp. 36, 55) are prior bounds or suggested replacements of parameters
  that are inputs of no model here.

### Disagreements with the first reading

- None on judgement.

### Not verified

- The record validates SOUND with the three new runs. Their verdicts were not inspected one by one
  in this session (single-run commands were refused); the inputs are 353 and 10, and 120 against
  5 and 0.05.

## Third reading (2026-12-22)

Independent reading of pp. 6-8, 25-31 (text and, for Tables 2 and G-1, the page images of pp. 8
and 30) and of the printed code and LLM responses the record uses (pp. 36, 40, 42, 48, 54, 55).

### Transcription check

- No transcription error found; nothing printed was changed. Table 1 (p. 6), Table 2's default row
  (p. 8), Table G-1 (p. 30), the settings of pp. 25-29, the family counts and the IM column of
  Fig. F-2 (p. 28) and the numbers of the LLM responses (pp. 42, 54, 55) are as printed.
- Models `mcurrent_tau_compression` (p. 40, lines 143-145), `ih_open_fraction` (p. 48, line 168),
  `new_particle_budget` (p. 29) and `expected_target_share` (p. 29) are the printed forms.

### Additions (printed results not compared before)

- `kidney_iterations`, `kidney_alpha`, `kidney_population`, `kidney_n1_iterations` (p. 27), runs
  `run_budget_kidney` and `run_budget_kidney_n1`, comparison `cmp_budget_kidney_n1` (consistency):
  p. 30 says ModelSMC and ModelSMC N=1 generate the same expected number of particles on all three
  tasks; SIR and HH were checked, the kidney task was not. The paper prints no kidney budget, so the
  comparison has a computed value on both sides: `q_kidney_budget_not_printed` (bookkeeping). This
  reverses the earlier audit's "not added" note for the kidney budget.
- `hh_funsearch_models` (p. 28) and `hh_funsearch_models_p31` (p. 31), comparison
  `cmp_hh_funsearch_models` (consistency): the 180 FunSearch+ models of the HH task, printed twice.
- Question `q_fig2_median_or_mean` (reading, p. 6): the Fig. 2 caption says "Median proportion ...
  averaged over ten random seeds".

### Not added

- The other rows of Table 2 and the other interval ends of Table G-1 (pp. 8, 30) stay out, as the
  first reader chose: no model or second printing checks them.

### Not verified

- The record validates SOUND with the two new runs and two new comparisons. Their verdicts were not
  inspected one by one (only `boxgraph validate` could be run in this session); the inputs are 15,
  0.8 and 50 against 150, 0.0 and 1, and 180 against 180.

## Repairs for cross-record comparison

Each point of the repair notes was checked against the source before acting.

### The point named for this record: two tables disagree on a confidence interval

- Confirmed on the page images, and already recorded as printed; nothing was changed. Table 2
  (p. 8) prints the default HH configuration as 256.00 [255.05, 262.03] (`t2_default`,
  `t2_default_ci_lo`, `t2_default_ci_hi`); Table G-1 (p. 30) prints the same configuration as
  256.00 [255.05, 260.50] (`tg1_hh_modelsmc`, `tg1_hh_modelsmc_ci_lo`, `tg1_hh_modelsmc_ci_hi`).
  The lower ends agree and the upper ends differ (`cmp_t2_tg1_hh_ci_lo`, `cmp_t2_tg1_hh_ci_hi`);
  the question is `q_table2_ci` (possible_error). Both intervals are 90% bootstrap intervals with
  10,000 replicates by their captions; the default is run with ten seeds (p. 29).

### 1. Quantities mapped to the registry

- `quantities.yaml`: all 48 quantities that had neither field now have one (the validator's warning
  is gone). `time_since_infusion_start` -> `canonical: time` (p. 27; its zero, the start of the
  potassium chloride infusion, is said in its description). The other 47 take `canonical_none`:
  the quantities of the discovery algorithm, of the classification of discovered models, the counts
  of the data sets, the likelihood metrics and the figure indices are not quantities of a membrane;
  `half_activation_voltage`, `voltage_slope_factor`, `gate_open_fraction` (the Ih gate's r_inf),
  `tau_compression_factor`, `normalized_voltage_offset` and `two_cosh_dv` (pp. 40, 42, 48, 55) have
  no registry entry (the registry's steady states and time constants are those of the Na and
  delayed-rectifier gates); `plasma_potassium_plotted` is not mapped to
  `external_potassium_concentration` (human plasma, plotted without a unit, p. 7) and
  `aldosterone_plotted` has no entry. The reasons repeated across lines are written once as YAML
  anchors in the file.
- Conventions: unchanged. The four potentials whose sign and zero matter already declare
  `{sign: 1, reference: absolute}`; `voltage_slope_factor` is a width and takes none.
- Class labels: the paper prints no class of excitability (searched the text of all 55 pages), so
  nothing maps to `excitability_class`.

### 2. Conditions on the datum

- `ih_open_rest_printed` (p. 55) and `ih_open_rest_p54_printed` (p. 54): conditions
  `membrane_potential: "-70 mV"`, `half_activation_voltage: "-80 mV"`, `voltage_slope_factor: "7 mV"`,
  each printed in the sentence that gives the ~19%.
- `ih_open_shifted_printed` (p. 55): `membrane_potential: "-70 mV"`, `half_activation_voltage:
  "-90 mV"`; k_r is not restated for the shifted value and is not added (a note on the datum says so).
- `mcur_dv_printed`, `mcur_two_cosh_printed`, `mcur_compression_printed` (p. 42):
  `membrane_potential: "+40 mV"`, `half_activation_voltage: "≈ -35 mV"`, as printed.
- The 16 Fig. 3(b) data `fig3b_*_fig` and `fig3b_*_model_fig` (p. 7): the diet of the panel's group,
  `dietary_potassium_intake` (200 or 40 mEq/day) and `dietary_sodium_intake` (200 or 10 mEq/day),
  from App. F.3.1 (p. 27), under two new quantities with `canonical_none`. Until now the group was
  only in `where`. See `q_fig3b_conditions_infusion` (reading) for what was left out and why.
- Not printed, so not added: a temperature (the paper gives none for any value of the record), a
  specimen (the ten Allen recordings are not labelled), units for Fig. 3(b).
- The medians of Tables 1, 2 and G-1 carry their task and method only in their ids and `where`:
  these are not values of quantities, and no condition was invented for them.

### 3. Model inputs

- No model of the record computes a quantity for which the registry requires a condition, and none
  holds a temperature or another condition as a number in `model.py`; nothing to declare. No
  `model.py` was edited.

### Roles and ambiguous inputs

- `metric_per_observation`: `role: model` -> `role: processing` (p. 54). It divides one particle's
  printed metric by the number of observations: a reduction of the paper's own output, not a
  prediction. `family_share`, `family_total`, `seeds_ranked_first` and `curve_final_value` were
  already `processing`.
- Left as `role: model` (first reader's judgement; a disagreement is noted only for the first):
  `bound_ratio` (p. 55) is also plain arithmetic on two printed values and could be `processing`,
  but its inputs are a prior bound and a quoted range, not data being reduced; the counting models
  (`kidney_data_points`, `observation_dimension`, `series_time_points`, `context_combinations`,
  `copies_per_candidate`) give counts the paper derives from its stated design. None of them has an
  output mapped to the registry, so none can be listed as predicting another record's measurement.
- `bound_ratio` has two inputs of one quantity (`max_h_conductance`): each input now has a
  `description` saying which is the numerator (the prior bound) and which the denominator (an end
  of the range). `family_total` has six inputs of `family_particle_count`, named by family in their
  symbols; neither quantity is canonical.
