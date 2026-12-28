# Audit of vandenberg1991 (second reading)

Checked against the page images: Table 1 (p. 6), Table 2 (p. 7), Fig. 2 legend (p. 8), the
single-channel text (pp. 8-9), Table 3 (p. 14), the charges in the text (pp. 12, 18), the Fig. 11
legend (p. 16), the peak F-V values (p. 19), Methods (p. 2) and the slow-state test (p. 5).

## Values and equations: no transcription errors found

- All 27 Table 3 rate parameters (A, q, x for y, z, a, b, c, d, f, i, g), RT/F = 24 and the 5 degC match p. 14, signs included.
- The `ext_recovery` and `ext_peak_popen` generators match the eight printed state equations of Table 3 (p. 14) transition by transition, with j = g i/f.
- The model 3 topology (C2 <-g,i-> I, O -f-> I) in `m3_burst` and `m3_record` matches Table 1 and the diagram on p. 7. The Fig. 2 rates (p. 8) match.
- The Table 1 log-likelihoods, parameter counts and AIC ranks (p. 6), and the Table 2 chi2, df and P values (p. 7), match.
- The p. 5 slow-state test (P = 0.06, chi2 = 10.5, df = 5), the burst and record numbers (pp. 8-9), the charges 1.5/0.4/1.9/0.9 (p. 12), 6.8 (p. 18), 0.9 and 0.8 (p. 12), 98% and +10 mV and 10 ms (p. 16), and 81%/91% (p. 19) all match.

## Corrections

- `q_param_brackets` (question text, p. 5): it said the dotted transitions sit at a lower bound of "10 s-1". The page image prints 10^-5 s-1 (the OCR dropped the exponent). Corrected to 10^-5 s-1.

## Additions: printed results not compared before

- `qeq_inact_overall_text` (p. 18): "0.9-1.2 e-" for the overall inactivation transition. Compared with the existing run output `qeq_fi_pred` (`cmp_qeq_inact_overall`).
- `qx_return_text` (p. 18): the return rates' voltage dependence of 0.9 e-. New model `rate_dependence` (q x of one Table 3 rate), run `run_qx_i`, `cmp_qx_return`.
- `qx_inact_ext_text` (p. 19): "0.0-0.3 e-" for the extended model's inactivation rates. Runs `run_qx_f` and `run_qx_g`, comparisons `cmp_qx_inact_f` and `cmp_qx_inact_g`.
- `V_cross_yz_text` (p. 13): z exceeds y at potentials "<-45 mV". Recorded as the bound -45 mV (see its note). New model `rate_crossover`, run `run_cross_yz`, `cmp_cross_yz`. By hand, Table 3 gives about -45.4 mV.
- `q_inact_m3_text` (p. 7): "0.5-0.6 charges" for model 3's inactivation rates. Consistency comparisons with the Fig. 2 legend values: `cmp_m3_qf_text` (0.49) and `cmp_m3_qg_text` (0.66).
- New quantities `rate_voltage_dependence` and `rate_crossover_potential`.

## New questions and disagreements

- `q_m3_inact_valence` (possible_error, pp. 7, 8, 19): the Fig. 2 legend prints g = 0.66 e-, outside the text's 0.5-0.6 (and 0.1-0.6 on p. 19).
- `q_peak_holding` (reading, p. 19): the peak F-V values sit beside Fig. 14, whose simulations hold at -98 mV. The first reader chose -108 mV (Figs. 7, 13). That choice is kept, and -98 is already among its alternatives.

## Left out, with reasons

- The approximate values on p. 9 (about 75% of first-burst openings by 22 ms at -58 mV; about 25% from a second burst at -28 mV) and on p. 13 (under 10% of the time closed after the peak at +10 mV). They would get no verdict, and they need new model outputs.
- Model 4's return rates of 18-26 s-1 (p. 5) and the best-fit u = 1.1 (p. 11): no recorded model produces them.
- The warning on `chi2_slow` (p. 5) remains. Its log-likelihoods are not printed, so it can only be used as an input (to `run_P_slow`).

# Re-read with the revised guide

A second independent reading of the text and of the page images of pp. 6-9, 12, 14, 16, 18, 19 and 21.

## Values and equations

- No transcription error found: Table 1 (p. 6), Table 2 (p. 7), the Fig. 2 legend (p. 8), the single-channel numbers (pp. 8-9), the charges (pp. 12, 18, 19), Table 3 (p. 14) and the Fig. 11 and 13 legends (p. 16) match `data.yaml` digit for digit, signs included. No value was changed.
- The models match the printed equations: the 18 transitions of `ext_recovery` against Table 3 and the diagram on p. 9; `appendix_three_particles` (3p, 2q, r forward; w, 2v, 3u backward) against the scheme on p. 21. No model code was changed, and no result.
- Printed constants inside `model.py`: the validator gives no such warning for this record; nothing to move.

## Disagreement

- `q_reread_m3_reversibility` (reading, pp. 2, 6, 7, 8): model 3 probably has a return I -> O fixed by microscopic reversibility (Methods p. 2; 'rate i and rate I to O' in the Fig. 2 legend; the double line between O and I in Table 1 and Fig. 2). The first reader's model 3 has none and takes i as the whole 20-25 s-1. Their models are kept; no variant was written, because i is not printed.

## Conventions (`quantities.yaml`)

- `membrane_potential` (pp. 4, 14): `convention: {sign: 1, reference: absolute}`, printed plainly and signed, depolarization positive. The paper never writes 'inside minus outside': `q_reread_potential_convention` (reading).
- `rate_crossover_potential` (p. 13): `{sign: 1, reference: absolute}`, a value of the same V.
- `sodium_reversal_potential` (new quantity, p. 14): `{sign: 1, reference: absolute}`, canonical `sodium_reversal_potential`.
- No quantity of the record is a current or a flux, and none is printed relative to a resting or holding level: nothing else to declare.
- Registry: the 35 quantities the validator listed as unmapped now carry `canonical_none` with the reason (one of them, `recovery_time_constant`, says that mapping it to the registry's tau_h is the owner's decision). The three existing `canonical` entries are unchanged.

## Kind of value (`data.yaml`)

- `nrec_m58`, `nrec_m28` (p. 8): `stat: mean, n: 474` ('the mean number of openings per record'; 474 records per potential, p. 2).
- `nnonblank_m58`, `nnonblank_m28` (p. 9): `stat: mean`. The number of records with an opening is not printed, so no `n`.
- `fig9_m28_d`, `fig9_m38_d`, `fig9_m48_d` (p. 13): `stat: mean, n: 3` ('averaged from three one-channel patches'; the SD error bars are already in the figure readings).
- `fig4_m28_data_d`, `fig4_m38_data_d`, `fig4_m48_data_d`, `fig4_m58_data_d` (p. 9): `n: 474`, the records each histogram counts (pp. 2, 10).
- No value of the record is printed as a mean with a separate SD, SEM or confidence interval, so no `spread` was added. The ranges the paper prints (0.5-0.6, 0.9-1.2, 0.0-0.3, 20-25, 4.5-4.6) were already entered as ranges.

## Specimen

- The paper gives no specimen label: the single-channel data are from 'a patch that contained one channel' (p. 2) and Fig. 9 from 'three one-channel patches' (p. 13), none numbered or named. No `specimen` was set.

## Which data set a value (`fitted_to`)

- The 27 Table 3 parameters `A_*`, `q_*`, `x_*` (p. 14): `fitted_to: [fig9_m28_d, fig9_m38_d, fig9_m48_d]`. The Fig. 10 legend (p. 15) says the rates were fitted simultaneously to the ionic currents (Fig. 7), the gating currents (Fig. 8) and the first latency densities (Fig. 9). Only Fig. 9 is in the record, so the list is the part of the fitted data the record holds.
- The 12 Fig. 2 line-fit parameters `m3_A_*`, `m3_q_*` (p. 8): `fitted_to` the plotted estimates of the same rate (`fig2_a_pts_d` ... `fig2_g_pts_d`), 'Lines show fits to the estimated rate constants'.

## Schemes (`model.yaml`)

- `ext_recovery`, `ext_peak_popen`, `ext_states` (Table 3, p. 14; diagram p. 9): `scheme` with the nine states and 18 transitions, rates as printed, j written out as g i/f, checked at -108, -40 and +10 mV. Its one cycle (C4-C5-O-I-I5-I4) balances.
- `m3_record`, `m3_openings_dist`, `m3_closed_density` (Table 1, p. 6; Fig. 2, p. 8): `scheme` of model 3 as the first reader took it (C2 <-g, i-> I, O -f-> I), rates of the Fig. 2 legend, the added i = 22.5 s-1 at the check points -58 and -28 mV. Its cycle C2-C3-O-I does not balance (O -> I has no return); see `q_reread_m3_reversibility`. No `driven_by`: the paper names nothing.
- `m3_burst` (p. 9): the same scheme without the return from I, which is what a burst is (I absorbing).
- `appendix_three_particles` (p. 21): `scheme` S1-S4 with 3p, w, 2q, 2v, r, 3u; no cycle.
- Not given a scheme: `m3_open_density` (one exponential out of O), `m3_rate`, `ext_rate` (one rate each) and the unused leftover `m3_dwell_density`.

## Referents and ranges (`model.yaml`)

- Referents (pp. 3, 9, 11, 14): every `A_*`, `q_*`, `x_*` input of `ext_recovery`, `ext_peak_popen` and `ext_states` says which transition it is the zero-voltage rate, effective valence or fractional electrical distance of, `known: fitted`. The same for the `A_*`, `q_*` inputs of `m3_burst`, `m3_record`, `m3_openings_dist`, `m3_closed_density` and `m3_open_density` (pp. 7, 8).
- Range (p. 19): `q_f` and `q_g` of the five model 3 models take the range 0.1 to 0.6 from the new datum `q_inact_m3_range_text` ('in the range of 0.1-0.6 e-'), kind `author_fit`. The printed g = 0.66 lies outside it, which `q_m3_inact_valence` already records.
- No other range: the 0.0-0.3 e- of the extended model (pp. 12, 18, 19) is of the product q x, which is no single input; the 20-25 s-1 (p. 8) is a total of two return rates, not a bound on i alone.

## Data added

- `V_Na` (67 mV) and `gamma_Na` (35 pS), Table 3 legend, p. 14: the constants of the ensemble ionic current, new quantities `sodium_reversal_potential` and `single_channel_conductance`. No printed number rests on them, and the ionic-current expression is still not run (the first reader's scope).
- `q_inact_m3_range_text` ('0.1 to 0.6', p. 19): the bound cited by the range above.

## Left as it was

- The P values of Table 2 printed as '<10^-4' (p. 7), the 3 e- of the companion paper and the 0.6 e- of Stimers et al. (p. 18) are not in the record; none would get a verdict.
- Warnings that remain: `appendix_three_particles` and `m3_dwell_density` never run, `chi2_slow` never compared (see the first audit).

# Re-read for cross-record comparison

A further independent reading: the page images of pp. 6, 7, 8, 14 and 16 and the text of pp. 2, 5, 8, 9, 12, 16, 18 and 19 against `data.yaml` and the models.

## Values and equations

- No transcription error found, and no printed value changed. Table 1 (p. 6: log-likelihoods, ranks, parameter counts), Table 2 (p. 7: chi2, df, P), the Fig. 2 legend (p. 8: six charges and six zero-voltage rates), Table 3 (p. 14: nine rates with A, q, x, their signs, j = g i/f, 35 pS, 67 mV, RT/F = 24 at 5 degC), the Fig. 11 and Fig. 13 legends (p. 16) and the numbers in the text (pp. 5, 8, 9, 12, 18, 19) match digit for digit.
- `ext_recovery`'s generator against the eight state equations of Table 3 (p. 14): each of the 18 transitions is there once, with the printed rate. No model code of the earlier readers was changed.
- No new printed result was found that a model of the record produces and that is not compared; the items listed under "Left out" and "Left as it was" above still stand.

## Repairs for cross-record comparison

### The two-pulse quantity (`ext_recovery`; pp. 12, 16)

- Checked: `ext_recovery` does give the time constant of the decline of Itot = I4 + I5 + I, which is the paper's own calculation (Fig. 11 legend, p. 16: 'simulating the probability of finding the channels in all the inactivated states ... The time course of decline of Itot was nearly exponential, and the time constant is plotted'). The paper simulates no second pulse. So by definition it is not the two-pulse quantity.
- Not supported: the reported factor of 1.5 at -150 mV. Put through two pulses, the same model gives a time constant of recovery of the peak open probability within 0.1% of the Itot decline from -165 to -60 mV, at 5 and at 8 degC, when both are fitted by the record's one rule. At -150 mV the number depends on how one exponential is fitted to a recovery that starts with a delay (0.59 ms by the record's rule; 0.77 ms by least squares through 1 at zero interval; 0.80 ms to 1/e), on either curve alike. Question `q_two_pulse_recovery` (choice) gives the numbers.
- New model `ext_two_pulse_recovery` (Table 3, p. 14; pulse and Q10 from the Fig. 11 legend, p. 16): holding potential, first pulse, interval at the recovery potential, test pulse; output the time constant of recovery of the peak open probability in the test pulse. It loads `ext_recovery`'s generator (`built_from`), is marked `from_words`, and takes the temperature as an input (T, with T_ref and Q10: every rate times Q10^((T - T_ref)/10), the relation of the Fig. 11 legend). Its potentials each have their own quantity (`holding_potential`, `prepulse_potential`, `membrane_potential` for the recovery potential, `test_pulse_potential`), so that a measurement's membrane potential and temperature each meet exactly one input.
- New runs: `run_2p_recovery_curve`, `run_2p_recovery_keynes`, `run_2p_recovery_ba` (5 degC, at the potentials of the three Fig. 11 series), `run_2p_arm_m60` ... `run_2p_arm_m150` (8 degC, armstrong1977's potentials shifted 15 mV). The old runs are kept and say what they are; the Itot computation the armstrong1977 validations used is kept as `run_itot_arm_m60` ... `run_itot_arm_m150`.
- New comparisons: `cmp_2p_itot_arm_*` (consistency: two-pulse against Itot decline at the five potentials of the armstrong1977 validations; a curve-against-computed-curve comparison at 5 degC was tried and the build cannot make it, so it was not entered), `cmp_2p_rec_curve` (approximation: two-pulse against the plotted predicted line), `cmp_2p_rec_keynes`, `cmp_2p_rec_ba` (validation, as `cmp_tau_rec_keynes` and `cmp_tau_rec_ba`).
- `validations.yaml`: the twelve `val_arm_tauh_*` (ids kept) now run `ext_two_pulse_recovery` with the printed Table 3 rates, T = 8 degC (`T_arm_8C`, added), T_ref = 5 degC (`T_fit_table3`, p. 14), Q10 = 2.5 (`Q10_fig11`, p. 16) and the added test pulse; `conditions_ok` and `basis` say so. Their numbers are those of the earlier Itot runs to within 0.1%.
- Not changed: `val_hh_tau_fig7_rest` (hodgkin1952_inact Fig. 7 is also a two-pulse measurement) stays on `ext_recovery`; the repair named only armstrong1977. Question `q_hh_fig7_two_pulse` (reading).

### Quantities mapped (`quantities.yaml`)

- `recovery_time_constant` → `canonical: sodium_inactivation_recovery_time_constant` (p. 16). Fig. 11 plots the measured two-pulse values and the model's value on one axis, and the record now shows the model's Itot decline and its two-pulse recovery agree (`cmp_2p_itot_*`), which is the registry's condition for mapping a decay of the inactivated state.
- `time_after_step` → `canonical: time` (Fig. 13, p. 17: zero at the start of the pulse).
- New: `holding_potential` → `holding_potential`, `prepulse_potential` → `prepulse_potential` (both `convention: {sign: 1, reference: absolute}`, pp. 16), `q10` → `q10` (p. 16). New with `canonical_none`: `test_pulse_potential` (the registry has none; convention declared) and `rate_reference_temperature` (a property of the parameter set, not the temperature of an experiment).
- `peak_open_fraction`, `inactivated_probability`, `open_probability`, `fraction_inactivated`: checked against the 55 entries; none is that quantity (the registry's conductances are per unit area and need a channel density the paper does not give; its gating variables are steady-state m, h, n). They keep `canonical_none`, with the reason rewritten.
- The other `canonical_none` quantities (rates and valences of Markov steps, single-channel statistics, histogram axes, likelihood statistics) were checked against the new entries; none fits. The paper has no class labels, firing measures, conductances per area or currents.

### Conditions on the data (`data.yaml`)

- `tau_rec_fig11` (p. 16; p. 14): `temperature: 5 degC`, `prepulse_potential: +10 mV`, `pulse_duration: 10 ms`. The holding potential is not printed and was not added as a condition.
- `tau_rec_ba` (p. 16): `temperature: 5 degC`, the temperature the plotted values were corrected to ('from 8 to 5°C using a Q10 of 2.5'); the note says they were measured at 8 degC.
- `tau_rec_keynes` (p. 16): no temperature is printed for Keynes's data, so none was entered; the validator warns that the mapped quantity requires one. Question `q_keynes_temperature` (unstated_input).
- The paper's own measurements (p. 2: 'Recordings were made at 5°C'): `temperature: 5 degC` added beside the potential on `nrec_m58`, `nrec_m28`, `nnonblank_m58`, `nnonblank_m28`, `fig4_m*_data_d`, `fig5a_m*_bars_d`, `fig5b_m*_bars_d`, `fig9_m*_d`.
- `fig13a/b/c_open_d` and `fig13a/b/c_itot_d` (Fig. 13 legend, p. 16): `holding_potential: -108 mV`.
- New data, each the printed value under the quantity the two-pulse model takes: `V_P1_fig11` (+10 mV, p. 16), `Q10_fig11` (2.5, p. 16), `T_fit_table3` (5 degC, p. 14).

### Added inputs (`added.yaml`)

- `m3_i_added` (p. 8): checked, it is declared in `added.yaml` with its basis and alternatives (20, 25, 0), not in `data.yaml`. The `i` port of `m3_record`, `m3_openings_dist`, `m3_closed_density` and `m3_dwell_density` now carries `referent: {known: assumed}` with a note that the value is the record's addition.
- New: `V_hold_2p` (-108 mV; the choice of `V_hold_fig11` under `holding_potential`), `V_test_2p` (+10 mV; the paper has no test pulse; alternatives -20, +15, +45), `T_arm_8C` (8 degC, from armstrong1977 Table V B; alternative 5). The hand-scaled `A_*_8C` stay and are used by `run_itot_arm_*`.

### Model inputs and roles (`model.yaml`)

- Temperature: no `model.py` holds a temperature as a number; the 5 degC of the extended-model calculations is in their inputs (Table 3 rates, `RT_F_24` with its condition). Nothing was moved. Question `q_repair_model_temperature` (bookkeeping).
- Two or three inputs of one canonical quantity: `ext_recovery` (V_hold, V_pulse, V), `ext_peak_popen` and `ext_states` (V_hold, V) are all `membrane_potential`. Each input's description now says which it is and which one a measurement's membrane potential is. Their quantities were left as the first reader declared them; the matrix may still report these models as ambiguous. `ext_two_pulse_recovery` has one input per canonical quantity.
- Roles: `lr_chi2`, `lr_df`, `chi2_p` and `aic_rank` reduce the paper's own likelihoods and parameter counts (Tables 1 and 2) to test statistics: `role: processing`. `recovery_charge`, `exp_line_fit` and `hist_mean` already were. The other models compute from model parameters and stay `role: model`.

### Left as it was

- The 15 mV shift and the Q10 of the armstrong1977 validations, the pulse taken for them, and the frame of the hodgkin1952_inact validations: choices of the validation job, with their questions.
- Specimens: the paper labels none (see above).
