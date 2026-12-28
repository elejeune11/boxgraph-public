# Audit of zagotta1994

Second reading of the record against the page images (pp. 2, 5-9, 12-14, 16-20, 24, 31-32, 38-39) and text.

## Checked, no change

- Every datum in data.yaml checked against the page image: Fig. 2 legend (p. 6: 25.5, 3.5, K0 = 1,700, L = 1,000 ... 0.1, n = 1.35, 1.72, 2.53, 3.55, 3.94, K0 = 1,200); Fig. 3 legend (p. 8: 420 exp(V/7.8), phi = 6.5; 440 exp(V/7.8), L = 5; 450 e^(V/7.5), L = 5, f = 10; 3 e^(V/14), 132 e^(V/17.6), 9.44); p. 12 and Fig. 5 B legend (1,140/s, 100 mV, 0.25; 2,800/s, 80 mV, 0.32); p. 13 (about 70% at -40 mV); p. 14 (22 mV, 1.16, ~0.4, 1.6, 6.4); pp. 16-17 (~2,000 s-1, about 1000 s-1, K_-100 = 0.0011, ~1,000 s-1, 60 mV, 190 s-1, 1.7 x 10^5 s-1); Table I (p. 18, all 13 entries and theta = 9.4); p. 19 (150 mV, 0.17); p. 24 (1,000, 100 mV); p. 32 (2.9, 3.5, 1.3 kcal/mol, 13 charges). No transcription error found: digits, signs, exponents, units and pages all agree.
- Every model checked against the printed equation: Eq. 3 (p. 5), Scheme II (p. 5), Scheme III weights 4K, 6K^2 phi, 4K^3 phi^3, K^4 phi^6 (p. 7), Scheme IV with Ci <-> Oi = L f^(i-5) (p. 9, detailed balance with the printed O row 4Kf, 3/2Kf, ...), Fig. 7 with 4 delta/theta (p. 18), Eq. 4 (p. 17), Eq. 5 (p. 31), Eqs. A1-A6 (p. 38). All are as printed; no change.
- added.yaml is empty; the only unstated input, RT/F, is taken from the paper's own Fig. 2 legend (25.5 mV) and is discussed in q_thermal_voltage. No disagreement.

## Added

- `K_m100` (p. 17): new model `equilibrium_efold_extrapolation`, run `run_K_m100_classA` and comparison `cmp_K_m100` (reproduction). The printed K_-100 = 0.0011 follows from the Fig. 3 class A constants, 420 exp(-100/7.8) = 0.00114; it was entered but never compared.
- `deact_efold_p14` (p. 14): the measured e-fold of the deactivation time constant (24 mV), with new model `efold_from_charge`, run `run_efold_delta_t1` and comparison `cmp_efold_delta_deact` (fit_quality) against z_delta of Table I (25.5/1.1 = 23.2 mV).
- `K1_classE_fig3`, `s1_classE_fig3`, `K2_classE_fig3`, `f_classE_fig3` (p. 8): the class E constants of the Fig. 3 legend (1,100 e^(V/6), 20, f = 10), as data only; the first reader's choice not to enter a class E model is kept. New quantity `pathway_coupling_factor`.
- `alpha0_t2` ... `z_CfO_t2`, `theta_t2`, `eta_t2` (p. 32): Table II of the Fig. 17 model (1010/0.32, 6.25/2.5, 3400/0.32, 8.5/1.1, 600/0, 3800/0.17, theta = 11.8, eta = 2 mV/e-), as data only. New quantity `electrostatic_offset`.

## New questions

- `q_K_m100_source` (reading, p. 17): the text speaks of Scheme I, but K_-100 matches the Fig. 3 class A (Scheme III) constants; Scheme I of Fig. 2 B would give 0.0013. Bears on q_classA_fig3_K0: K0 = 420 is used as printed by the authors here.
- `q_classC_f_bound` (unexplained_difference, p. 9): f must be "at least 20", yet the Fig. 3 class C model uses f = 10.
- `q_scheme_label_p9` (possible_error, p. 9): "the class B model in Scheme III" should be Scheme II.
- `q_hoshi_year` (reading, p. 14): "Hoshi et al., 1993" in the text vs 1994 in the reference list.
- `q_fig17_not_entered` (choice, p. 32): Table II entered as data only; the Fig. 17 model is not.

## Disagreements with the first reading

- None that change a value or a model. The first reader's choices (RT/F = 25.5 mV everywhere, no class E model, the Fig. 7 open-state weight multiplied by theta, L of Scheme IV on C5-O5) are consistent with the page images.

## Re-read with the revised guide

Third reading: the whole text (pp. 1-39) and the page images of pp. 5, 6, 8, 9, 17, 18, 31, 32, 38, 39. Nothing was deleted or renamed; figures.yaml, readings.json, relations.yaml and cited.yaml are untouched.

### Second check of values and equations

- No transcription error found. Checked again against the page images: the Fig. 2 legend (p. 6), the Fig. 3 legend (p. 8), Eq. 4 and the -100 mV extrapolation (p. 17), Table I and the labels of Fig. 7 (p. 18), Table II (p. 32), Eqs. 1-3 and Schemes I, II (p. 5), Scheme IV (p. 9), Eq. 5 and the labels of Fig. 17 (p. 31), Eqs. A1-A14 (pp. 38-39). The code of `colemoore_fig17` gives each rate of Fig. 17 as labelled (checked label by label: C2 -> C3 3 alpha x_alpha, C6 -> C7 3 alpha x_alpha y_alpha, C12 -> C14 2 gamma x_gamma^3 y_gamma^2, O -> C14 4 delta x_delta^3 y_delta^3/theta).

### Conventions

- `membrane_voltage` (pp. 10, 14, 22): `convention: {sign: 1, reference: absolute}`. The paper prints plain voltages (holding -100 mV, potassium Nernst potential -110 mV) and never a displacement from rest; it does not spell out inside minus outside, so the evidence is in the convention's note and in the new question `q_voltage_convention` (reading).
- `potassium_nernst_potential` and `linear_reversal_voltage` (new quantities, p. 22): `convention: {sign: 1, reference: absolute}`; the first is mapped to the registry's `potassium_reversal_potential`, the second has `canonical_none` (an assumed straight-line reversal the paper says is not the Nernst potential).
- No current or flux is a quantity of the record (ionic and gating currents are only drawn as traces), so no current convention is declared. `efold_voltage`, `thermal_voltage` and `electrostatic_offset` are voltage intervals or parameters, not potentials: no convention.
- The 27 quantities the registry does not hold were given `canonical_none` with the reason (the validator's warning); no existing `canonical` was changed.

### Kind of value

- `po_fig3a_data`, `po_fig3b_data` (p. 8): `stat: mean` ("The error bars indicate the standard error of the mean"); n is not given in this paper. The bars themselves belong to the figure reading and were not touched.
- `q_fig12b_data` (p. 24): `stat: mean`, `n: 19` ("averaged from 19 patches").
- Nothing else: the paper prints no other mean, n or spread with a value. The patch-to-patch variation (~1 ms and 0.5 ms in time to half maximum among six patches, p. 10; +/-5 mV in voltage dependence, p. 13) is printed apart from any value and is recorded in the bookkeeping question `q_kind_of_value_not_stated` rather than attached to a datum.

### Specimen

- None. The paper labels no patch, cell or oocyte ("six different patches", "the same patch", "the particular tail shown"); no `specimen` was written and there is no match to report for `specimens.yaml`.

### Printed constants inside model.py

- `fig2a_boltzmann_power_fit` (p. 6): the bounds of the least-squares search (0.2 and 20 for n, +/-50 for ln K0), which the validator matched to printed 20 and 50, are now settings `n_min`, `n_max`, `lnK_max` with the same values. The 0.25 it matched to the charge 0.25 is the fourth root of the legend's K0 rule, now written `1.0 / 4`; it comes from the four transitions of Scheme II, not from a datum, so it is not an input.
- `po_scheme2_fig2a` (p. 6): the same fourth root, written `1.0 / 4`.
- `colemoore_fig17`, `colemoore_fig7` (p. 29): the 80 the validator matched to "e-fold per 80 mV" was the number of bisection steps in the search for the half-maximal time; it is now the setting `bisection_steps: 80` of both models.
- No result changed: the three models were run directly before and after with the paper's inputs and gave the same digits (n = 1.3478, 1.7249, 2.5405, 3.5559, 3.9397; relative delays 0.99993 ... 0.12611 for Fig. 17 and 0.99992 ... 0.10494 for Fig. 7; Po of Scheme II identical to 17 digits). The validator no longer warns.

### Reaction schemes

- `colemoore_fig7`, `first_latency_fig7` (p. 18): `scheme` with the 16 states of Fig. 7 (C1-C14, O, Cf) and its 42 one-way rates as labelled, with Eqs. A1-A4, checked at -100, 0 and +50 mV with the Table I constants. All six cycles balance.
- `colemoore_fig17` (pp. 31, 39): `scheme` with the same states and the rates of Fig. 17 written out with Eqs. A7-A14, checked at the same voltages with Table II and eta = 2 mV. All six cycles balance (they do so only because z_x and z_y enter the x and y factors symmetrically).
- Not declared: the equilibrium models of Schemes I-IV and of Fig. 7 (`po_*`, `q_fig7_equilibrium`, `fig2a_boltzmann_power_fit`) are stated by equilibrium constants, not rates; `scheme1_activation_from_rest` has a number of states that is an input.

### Ranges and referents

- `colemoore_fig7`, `colemoore_fig17`, `first_latency_fig7` (pp. 2, 18, 30, 38, 39): `referent` on alpha0, beta0, gamma0, delta0, their charges, the O-Cf rates, theta and eta, each `known: fitted`, in the Appendix's own words.
- `total_charge_classB` (new, p. 15): `range` on z1 from the datum `z_sub_classB_p15`, printed "2.6 to 3.6" (both ends, `author_fit`), and referents on z1 and z2.
- No other range: the paper gives no bounds for a parameter of an entered model. L "varied between 0.1 and 1,000" (p. 6) and phi "ranging from 1 to 5" (p. 7) are the values the authors drew curves for, not limits of what the parameter may be; f "must be at least 20" (p. 9) is one end only (`q_classC_f_bound`).

### Added

- `Ztot_est_p14` (p. 14, also pp. 1, 8), `z_sub_classB_p15`, `z_conc_classB_p15` (p. 15): the 12 to 16 charges estimated for activation and the class B charges of Scheme VIII, with model `total_charge_classB`, run `run_total_charge_classB` and comparison `cmp_total_charge_classB` (consistency): 4 x (2.6 to 3.6) + 1.6 against 12 to 16.
- `EK_nernst_p22`, `V_rev_linear_p22` (p. 22): the Nernst potential for potassium (-110 mV) and the reversal assumed for the linear driving force (-75 mV), as data only.
- `V_ref_fig16_legend` (p. 29): the holding voltage (-100) the Fig. 16 legend shifts the simulated records relative to, as data only.

### New questions

- `q_voltage_convention` (reading, p. 22): what the declared convention rests on.
- `q_classB_charge_arithmetic` (reading, p. 15): the sum over Scheme VIII is the record's reading; the paper does not print it.
- `q_fig16_reference_voltage` (unexplained_difference, pp. 29-30): holding voltages -125 to -45 mV in the text, -100 to -40 mV in the legend; the delay normalized at -125 mV in the text and shifted relative to -100 in the legend; "as defined in A" where B defines it.
- `q_figure_numbers_p22_p38` (possible_error, pp. 22, 38): "The models in Fig. 7 and 16" for Fig. 17, and "the model of Fig. 8" for Fig. 7.
- `q_fig15_adjusted_rates` (bookkeeping, p. 28): the adjusted rate constants of the Fig. 15 legend are not entered.
- `q_kind_of_value_not_stated` (bookkeeping, pp. 10, 13, 24): what the paper does and does not say about means, n, spreads and specimens.

### Disagreements

- None with a value or a model. The warning "model scheme1_activation_from_rest: never run" is left: the model is a helper kept for a relation, and running it is not the re-read's to decide.

## Repairs for cross-record comparison

Fourth reading (the record's comments call its additions "third reading" / "Third audit"). Most of the changes below were found already made in the record by an earlier pass that left no log; each was checked here against the text and the page images (pp. 6, 8, 17, 18, 32 as images; pp. 12, 14, 16, 19-21, 24, 25, 27-30 as text) before being listed. Nothing printed was changed, no id was removed. Two changes are this reading's own and are marked "(this reading)".

### Second check of values and equations

- No transcription error found. Checked again on the page images: Fig. 2 legend (p. 6: 3.5V/25.5, L = 1,000 ... 0.1, K0 = 1,700, z = 14, n = 1.35, 1.72, 2.53, 3.55, 3.94, K0 = 1,200, and the label 0.01 inside Fig. 2 A); Fig. 3 legend (p. 8: 420, 7.8, 6.5; 440, 7.8, 5; 450, 7.5, 5, 10; 3, 14, 132, 17.6, 9.44; 1,100, 6, 20, 10); p. 17 (Eq. 4, K_-100 = 0.0011, ~1,000 s-1, 60 mV, 190 s-1, 1.7 x 10^5 s-1, 2,000 s-1); Table I and the labels of Fig. 7 (p. 18); Table II, 2.9, 3.5, 1.3 kcals/mol and 13 charges (p. 32). In the text: p. 12 (1,140, 100 mV, 0.25; ~2,800, 80 mV, 0.32), p. 14 (24 mV, 22 mV, 1.16, ~0.4, 1.6, 6.4, 12 to 16), p. 16 (~0.5 ms, ~2,000 s-1, about 1000 s-1), p. 20 (~0.3 ms, ~3 ms, +50 mV), p. 24 (1,000, 100 mV, 19 patches), p. 25 (-100 mV, theta = 43, factor of 4), pp. 29-30 (0 mV, -125 mV, -100).

### 1. Quantities mapped to the registry

- `boltzmann_power`, `transition_number` (pp. 5, 6): `canonical: gating_exponent` (were `canonical_none`). Both are the n of Eq. 3, the power to which the Boltzmann distribution of one transition is raised.
- `time` (p. 21): `canonical: time`; its zero (the start of the depolarizing step, the abscissa of Fig. 9 C) is in the description.
- `holding_voltage` (new quantity; pp. 10, 25, 29, 30): `canonical: holding_potential`, `convention: {sign: 1, reference: absolute}`. The data `V_hold_fig12` (p. 25), `V_ref_fig16` (p. 30), `V_ref_fig16_legend` (p. 29) and the added `V_hold_fig9c_added` are now of this quantity instead of `membrane_voltage`; their printed values are untouched. The x axis of the three Fig. 16 C readings in `figures.yaml` (`fig16c_data`, `fig16c_fig7`, `fig16c_fig17`) is `holding_voltage`, as the legend says ("as a function of the holding voltage", p. 29): see `q_fig16c_axis_and_test_voltage`.
- `external_potassium` (new quantity; p. 21): `canonical: external_potassium_concentration`.
- `relative_delay` (p. 29): stays `canonical_none`, with the reason sharpened: it is a ratio of delays, and the registry's `conductance_onset_delay` is a time; the paper prints no delay in ms. Not stretched.
- `off_gating_time_constant`, `closed_time_constant`, `closing_slowing_ratio` (new quantities; pp. 16, 20, 25): `canonical_none`, each with its reason.
- Every quantity of the record now has `canonical` or `canonical_none`. Left as they were and checked: `normalized_open_probability` is not the registry's n_inf; `rate_constant`, `subunit_reverse_rate` and `open_closing_rate` are rates of Shaker subunit schemes, not the squid-axon alpha_n and beta_n; `efold_voltage` and `electrostatic_offset` are voltage intervals, not potentials. The conventions of `membrane_voltage`, `potassium_nernst_potential` and `linear_reversal_voltage` were declared by the previous re-read.
- No class label (class 1, 2, 3 of excitability) is in this paper; its "class A" to "class E" are classes of kinetic model and are not mapped to `excitability_class`.

### 2. Conditions on the datum

- `delay_fig16c_fig7`, `delay_fig16c_fig17` (p. 29): `conditions: {membrane_voltage: "0 mV"}`, the test step printed for the model ("activation time course at 0 mV predicted by the model").
- `delay_fig16c_data` (pp. 29, 30): no condition added. This paper prints no test voltage for the measured delays "from several different patches" (the experiment is Fig. 5 of the previous paper); the datum's note still says "at 0 mV", which is the model's step. Recorded in `q_fig16c_axis_and_test_voltage` (reading).
- `open_hist_fig9a_m90` (p. 21): `external_potassium: "140 mM"` added to its conditions ("in the presence of 140 mM K+ in the external solution"). The histograms at 0 and +50 mV are in "the standard low K+ external solution", with no concentration printed: nothing added.
- `off_tau_p16` (p. 16): entered with `conditions: {membrane_voltage: "-100 mV"}`.
- `deact_efold_p14` (p. 14) (this reading): `conditions: {membrane_voltage: "-160 to -50 mV"}`, the range printed in the text ("at hyperpolarized voltages (-160 to -50 mV)") and until now only in the note; `cmp_efold_delta_deact` given a `conditions_ok` saying why an e-fold voltage can be compared over a range.
- Not printed, so not added (`q_temperature_not_printed`, unstated_input): the temperature and the composition of the standard solutions of any measurement; the holding voltage of the five patches of Fig. 5 B (p. 12, printed for Fig. 5 A only) and of the 16 ms pulses of Fig. 12 B (p. 25, printed for Fig. 12 A only); the holding voltage of the first latencies of Fig. 9 C (`V_hold_fig9c_added`, `q_fig9c_holding`); the voltage of the closed-time components of p. 20, given only as "depolarized voltages" (`q_closed_fast_voltage`).

### 3. Model inputs

- No model of the record holds a temperature or another required condition as a fixed number in `model.py`: every model takes RT/F as its input `VT` from the datum `VT_fig2` (25.5 mV, p. 6). The paper prints no temperature, so none can be declared as an input; the only registry quantity a model here gives is `gating_exponent`, which requires none. Nothing changed.
- Two inputs of one canonical quantity are told apart by a description on each: `colemoore_fig7` and `colemoore_fig17` (`V`, `V_ref`, both holding voltages; `V_test` is a membrane voltage), `q_fig7_equilibrium` and `po_fig7_cf_equilibrium` (`V`, `V_norm`), `first_latency_fig7` (`V_hold`, `V`), `po_scheme2_fig2a` (`L`, `L_ref`). No `model.py` was edited, so no cached run was invalidated.

### Roles

- `rate_from_time_constant` (p. 16): `role: processing`; it turns the measured OFF gating time constant into a rate.
- `charge_from_efold` (pp. 12, 14, 19) (this reading): `role: processing`, was `model`. Its four runs turn a fitted or measured e-fold voltage (`efold_slow_fig5`, `efold_fast_fig5`, `efold_close_p14`, `efold_CfO_p19`) into an equivalent charge, and the printed values they are compared with are of origin `derived`: a reduction of the paper's own data, not a prediction. No result changed (validated with runs before and after).
- `fig2a_boltzmann_power_fit` is `role: fit` (unchanged). The other models stay `role: model`: they give what a stated scheme or equation predicts from its parameters (`efold_from_charge` gives the e-fold voltage the class D closing rate predicts and is compared with the measured 24 mV; the charge sums, Eq. 4, Eq. 5 and the equilibrium and kinetic schemes are properties of the models). None of their outputs is mapped to the registry, so none is listed as predicting another record's measurement.

### Printed results now compared

- `off_tau_p16` (p. 16, "~ 0.5 ms"): run `run_off_rate_from_tau`, comparison `cmp_off_rate_from_tau` (reproduction) against `off_rate_p16` (~2,000 s-1). Both printed as approximate: no verdict.
- `closed_tau_fast_p20`, `closed_tau_mid_p20` (p. 20, "~ 0.3 ms", "~ 3 ms"): new model `closed_time_cf` (the mean time in Cf, 1/(Cf -> O rate), from words), run `run_closed_tau_fast` at the added `V_closed_fast_added` = 0 mV (alternatives -40, +50 mV), comparison `cmp_closed_tau_fast` (fit_quality). The intermediate component has no model: the paper says the Fig. 7 model does not give it.
- `slow_factor_fig12` (p. 25, also p. 27: "slowed by a factor of 4 by setting theta = 43"): new model `closing_slowing_ratio`, run `run_slow_factor_theta43`, comparison `cmp_slow_factor_theta43` (reproduction, `explained_by: q_theta43_factor4`). 43 over Table I's 9.4 is not 4: a finding, left as it is.

### Added inputs

- `V_closed_fast_added` (p. 20): new, with basis and alternatives. `V_hold_fig9c_added` moved to `holding_voltage` (value unchanged). `V_norm_fig12_added` unchanged. No other unstated input found.

### New questions

- `q_theta43_factor4` (unexplained_difference, pp. 25, 27, 28): theta = 43 against "a factor of 4" and Table I's 9.4.
- `q_closed_fast_voltage` (unstated_input, p. 20): no voltage for the fast closed-time component.
- `q_fig8_normalization` (unexplained_difference, pp. 19, 20): "normalized to the probabilities at 0 to 50 mV" in the text, "to one at +50 mV" in the legend.
- `q_fig16c_axis_and_test_voltage` (reading, pp. 29, 30): the axis of Fig. 16 C and the unprinted test voltage of the measured delays.
- `q_temperature_not_printed` (unstated_input, pp. 10, 12, 21, 25): no temperature, no solution composition, holding voltage printed for some figures only.

### Disagreements

- `delay_fig16c_data` (p. 30): its note says the measured delay is "at 0 mV"; this paper prints that voltage only for the model. The note is the figure reader's and is left; the doubt is in `q_fig16c_axis_and_test_voltage`.
- The notes of `delay_fig16c_fig7` and `delay_fig16c_fig17` (p. 29) still say "no model in this record computes it"; `colemoore_fig7` and `colemoore_fig17` have done so since the second figure pass (`q_kinetic_models_entered`). The notes are an earlier reader's and are left.
- Nothing asked of other records in the repair notes applies here: no class labels, no temperature held in code, no shared `cs_common.py`.
- The warning "model scheme1_activation_from_rest: never run" is left, as before.
