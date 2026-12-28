# Audit of goncalves2020 (second reading)

Checked against the page images of pp. 5, 7, 15 and 20-25, and the OCR text of the rest.

## Values and equations checked, no change needed

- Every datum in `data.yaml` written by the first reader match the page images: digits, signs and pages.
  Signs lost in the OCR were also checked on the images: `hh_E_K` = -107 mV (p. 23) is right. On
  `grid_five_printed` (p. 25) the page shows 4.65 · 10^21 and `grid_two_printed` (p. 15) shows 2^31 > 2 billion.
- `mdn_min_units` (p. 20): K(1 + N_theta + N_theta(N_theta + 1)/2) - 1 is entered as printed.
- `hh_pospischil` (p. 23): the current-balance equation and the gate equation are entered as printed,
  with E_l described as the membrane reversal potential and a noise term sigma eta(t).
- `grid_count`, `ibea_budget`, `omni_feature_count`, `sta_size`, `glm_*`, `time_bins` and
  `stg_param_count` match the printed counts on pp. 5, 15 and 20-25.
- I made no transcription corrections.

## Added

- Data: `omni_ss_params`, `omni_tau_params`, `omni_params_printed` (p. 22), `omni_theta_dim_printed`
  (p. 23, theta in R^8) and `omni_params_p7` (p. 7). Also new: model `omni_param_count` (2 + 6) and
  comparisons `cmp_omni_params`, `cmp_omni_theta_dim` and `cmp_omni_params_p7`.
- Data: `hh_params_words`, `hh_theta_dim_printed`, `hh_features_words` and `hh_x_dim_printed` (p. 23).
  Also the consistency comparisons `cmp_hh_theta_dim` (eight parameters vs theta in R^8) and `cmp_hh_x_dim`
  (seven features vs x in R^7).
- Data: `stg_prinz_features` (15), `stg_extra_features` (3), `stg_x_dim_printed` (x in R^18) and
  `stg_features_p25` (all p. 25), plus `stg_features_p12` (p. 12). Also new: model `stg_feature_count`
  and comparisons `cmp_stg_x_dim`, `cmp_stg_features_p25` and `cmp_stg_features_p12`.
- Data: `bias_prior_mean` (-0.57; the minus sign is on the image but not in the OCR), `bias_prior_variance`
  (1.63) and `bias_prior_rate` (lambda = 1), all p. 21. Also new: model `log_exp_prior` (from words: the
  mean and variance of log Y for Y ~ Exp(lambda)) and the approximation comparisons `cmp_bias_prior_mean`
  and `cmp_bias_prior_variance`.
- Quantities: `n_activation_curve_parameters`, `n_time_constant_parameters`, `n_base_features`,
  `n_added_features`, `bias_prior_mean`, `bias_prior_variance` and `exponential_prior_rate`.

## New open questions

- `q_bias_prior_variance` (p. 21, unexplained_difference): the exact moments are -0.5772 and pi^2/6 =
  1.645, against the printed -0.57 and 1.63.
- `q_logit_sd_uniform` (p. 21, reading): the claim "SD around 1.78 is close to uniform" is not compared,
  because the closeness criterion is not stated (moment matching gives pi/sqrt(3) = 1.81).
- `q_gabor_transform_subscripts` (p. 21, possible_error): the printed l_{0,pi} and l_{0,2pi} formulas
  appear swapped.
- `q_stg_posterior_over_features` (p. 25, possible_error): the text says "posterior distribution over the
  18 summary features" where the posterior is over the 31 parameters.

## Disagreements with the first reading

- None on values. The first reader's scope choices stand: the HH model is not runnable, the HH prior
  bounds are not entered, and no figures were read. The added inputs file is empty, and that is right
  because no recorded model needs an unstated input.

## Re-read with the revised guide

Second audit: the text of pp. 5-7, 9-15, 20-26, 44 and 45 was read in full, the other pages were searched
for numbers, and the page images of pp. 20, 21, 22, 23 and 25 were opened.

### Audit (values, equations, uncompared results)

- No transcription correction. Every printed datum of `data.yaml` was checked again: `mdn_*` (p. 20),
  `ln_*` (p. 20), `v1_*` and `bias_prior_*` (pp. 5, 20, 21; -0.57 has its minus sign on the image),
  `omni_*` (pp. 7, 22, 23), `hh_E_Na` = 53 mV and `hh_E_K` = -107 mV (p. 23, minus sign on the image),
  `ibea_*` (p. 24), `stg_*` and `grid_*` (pp. 12, 15, 24, 25; 4.65 · 10^21 on the image).
- Models `mdn_min_units` (p. 20), `hh_pospischil` (p. 23), `time_bins` (p. 21) and the counting models
  are the printed equations and sentences; no change.
- Added data `omni_features_per_protocol_p7` (11) and `omni_features_total_p7` (55), p. 7, with
  comparisons `cmp_omni_per_protocol_p7` and `cmp_omni_total_p7` against run `run_omni_features`.
- Added datum `stg_total_p12` (31 parameters, p. 12) with comparison `cmp_stg_total_p12` against
  `run_stg_params`.
- Added datum `v1_sta_dims_p21` (1681 summary features, p. 21) with comparison `cmp_v1_sta_dims_p21`
  against `run_v1_sta`.
- Added data `stg_bursting_samples_methods` (174,000, p. 25) and `stg_bursting_samples_app12` (170,000,
  caption of Appendix 1-figure 12, p. 44), consistency comparison `cmp_stg_bursting_samples`, and
  question `q_stg_bursting_sample_count` (unexplained_difference).
- Added data `v1_sims_round1`, `v1_sims_round2` (100,000 each, p. 21) and `smc_abc_budget` (10^6, p. 22;
  exponent checked on the image) with question `q_smc_abc_same_budget` (unexplained_difference, p. 7):
  "the same simulation-budget" against 2 x 100,000 for SNPE and 10^6 for SMC-ABC. No model or comparison:
  the paper prints no SNPE total.
- Unstated inputs: `added.yaml` is still not needed; no runnable model takes an input the paper does not
  print.
- Disagreements with the first reading: none. Its choices stand (HH model not runnable, HH and STG prior
  bounds, synapse constants and the 299 spikes not entered).
- The one remaining validator warning (`hh_pospischil` is stochastic and has no refined run) cannot be
  met: the model is `runnable: false` and has no run (`q_hh_not_runnable`, p. 23).

### Fields of the revised guide

- Kind of value, `stat: mean` on `relerr_snpe_fig2d`, `relerr_smcabc_fig2d`, `relerr_rejabc_fig2d`
  (p. 6, caption of Fig. 2d: "mean and 95% CI"; no n is printed).
- `stat: mean` on `rf_corr_fig2g` (p. 6, caption of Fig. 2g: "Average correlation (± SD)"; no n printed).
- `stat: mean`, `n: 100` on `hh_features_obs_fig4c`, `hh_features_mode_fig4c` and
  `hh_features_lowprob_fig4c` (p. 10: "mean feature ± standard deviation across 100 simulations").
  Nothing on the three `*_app10d` data: the caption of Appendix 1-figure 10d (p. 42) gives no statistic.
- `stat: median`, `n: 500` on `cond_corr_top_fig6e` and `cond_corr_bottom_fig6e` (p. 14: medians
  "across 500 conditional correlations").
- `stat: median` on `stg_post_app14c` and `stg_fact_app14c` (p. 45, boxplot medians). No `n`: the caption
  gives 500 samples of which 80% and 23% have well-defined features, not a count.
- `stat: single` on `stg_obs_app14c_left` and `stg_obs_app14c_right` (pp. 12, 45: one extracellular
  recording).
- Spreads: none added. The paper prints no value with a spread in its text; the plotted SDs and CIs are
  the error bars of the figure readings (`figures.yaml`, not touched). The posterior means of Appendix
  1-figures 1a and 3 and the min/max data of Appendix 1-figure 12 were given no `stat`: a posterior mean
  and an extreme along a path are not a summary of n specimens or trials.
- Specimen: nothing added. The paper labels the eight Allen recordings by cell id and sweep (p. 23,
  "ID 518290966" etc. in Fig. 4f, p. 10) but no datum or run of the record is of one of them; the STG
  recording (pp. 12, 24) carries no label in the paper.
- Conventions (`quantities.yaml`): `convention: {sign: 1, reference: absolute}` with a note on
  `sodium_reversal_potential`, `potassium_reversal_potential`, `leak_reversal_potential` and
  `membrane_potential` (p. 23; voltage axes of Fig. 4, p. 10), and question `q_convention_potentials`
  (reading): the paper says only "V is the membrane potential".
- Convention `{sign: 1, reference: absolute}` (positive = depolarizing) on `injected_current_density`
  (pp. 9, 23), and question `q_convention_current` (reading).
- No convention on `spike_threshold_parameter` (V_T): the paper does not print how V_T enters the rate
  functions, and prints it only as -V_T in the prior and the figure axes (pp. 10, 23); said in
  `q_convention_potentials`. No quantity of the record is printed relative to a resting or holding level.
- Registry mapping: `canonical_none` with a reason on the 53 quantities that had neither `canonical` nor
  `canonical_none` (counts, sizes, prior parameters, figure axes, z-scored and normalized features, V_T,
  tau_max, the noise amplitude, time, the STG conductances as plotted). The 11 existing `canonical`
  mappings are unchanged.
- Printed constants inside `model.py`: the validator gives no such warning for this record; no model
  changed, no result changed.
- Reaction schemes: none. `hh_pospischil` prints gates as first-order relaxations to q_inf(V) with
  tau_q(V) and no transition rates (p. 23), and it is not runnable; the Omnimodel (p. 22) is not a model
  of the record.
- Referents (`models/hh_pospischil/model.yaml`, p. 23): `referent` on gNa, gK, gl, gM, tau_max, VT, sigma
  and El (`known: fitted`, the eight parameters whose posterior is inferred) and on ENa and EK
  (`known: assumed`, "We set ..."). None on Cm and Iinj: the paper does not say how they are known.
- Ranges: none. The only bounds the paper gives for these inputs are the prior bounds p_low and p_high
  (p. 23), printed without units and, for V_T and E_l, with the sign reversed; the first reader did not
  enter them as data (`q_hh_prior_units`), so no bound can cite a datum.

## Third reading (independent audit for the cross-record repairs)

Page images opened: pp. 10, 20, 21, 22, 23, 24 and 25. The text of pp. 5, 7, 11, 12, 15 and 44 was
searched for the recorded numbers.

- No transcription correction. Checked on the images: `mdn_*`, `ln_*`, `v1_bin_width` (p. 20; 89 units,
  theta and x in R^10, 9 x T, Delta t = 0.025 s); `v1_grid_side`, `v1_T_printed`, `v1_x_dim_printed`,
  `v1_theta_dim_printed`, `v1_sims_round1/2`, `v1_sta_dims_p21`, `bias_prior_*` (p. 21; -0.57 with its
  minus sign, 1.63, lambda = 1, T = 300/Delta t = 12000, R^9, R^1682); `omni_*`, `smc_abc_budget` (p. 22;
  10^6 with the exponent raised); `hh_E_Na` = 53 mV, `hh_E_K` = -107 mV, `hh_*_words`, `hh_*_dim_printed`,
  `omni_x_dim_printed`, `omni_theta_dim_printed` (p. 23); `ibea_*`, `stg_neurons`, `stg_currents`,
  `stg_synapses`, `stg_membrane_params_printed`, `stg_total_params_printed` (p. 24); `stg_samples_*`,
  `stg_bursting_samples_methods`, `stg_prinz_features`, `stg_extra_features`, `stg_x_dim_printed`,
  `stg_features_p25`, `stg_dim_p25`, `grid_five_*` (p. 25; 4.65 · 10^21).
- Models: `hh_pospischil` (p. 23) and `mdn_min_units` (p. 20) are the equations as printed on the images;
  `time_bins` is the printed T = 300/Delta t (p. 21). No change.
- Roles: no model of the record reduces a measurement (they count parameters, features, bins and
  simulations from printed numbers, or are the HH equation), so none is changed to `role: processing`.
- Unstated inputs: no runnable model takes one; `added.yaml` is still not needed.
- New question `q_stg_neuron_names_p24` (possible_error, p. 24): the three model neurons are printed as
  "AB/PD, LP, and PD"; elsewhere the third is PY.
- New question `q_fig4a_input_in_nA` (reading, p. 10): the stimulus axis of Fig. 4a is labelled
  "input (nA)", a current and not a density, while the port `Iinj` is `injected_current_density`
  (canonical `applied_current_density`). A disagreement with the first reading's mapping, recorded and not
  changed.
- New question `q_hh_port_units` (reading, pp. 10, 23): the units of the ports of `hh_pospischil` are the
  first reader's; the paper prints none for the eight parameters. Not changed.

## Repairs for cross-record comparison

- Registry mapping (`quantities.yaml`): every quantity already had `canonical` or `canonical_none`. The
  reason on `time` said "the registry holds no time", which is no longer true; it now says that no datum,
  port or axis of the record uses the quantity, so it is not mapped. The other `canonical_none` reasons
  were checked against the 55 entries: none of the new entries (prepulse_potential,
  sodium_inactivation_recovery_time_constant, conductance_onset_delay, gating_exponent,
  potassium_conductance, sodium_conductance, frequency_current_slope, spike_time_explained_variance,
  excitability_class) is a quantity of this record. The 11 `canonical` mappings and their conventions are
  unchanged.
- Conditions on the datum (p. 24): new quantity `temperature` (`canonical: temperature`), and
  `conditions: {temperature: "11 degC"}` on the two measured data `stg_obs_app14c_left` and
  `stg_obs_app14c_right`, from "The data was recorded at a temperature of 11 °C". Question
  `q_stg_obs_temperature` (reading) says what it rests on and that the recording has no specimen label.
  No other datum of the record is a measurement; no temperature, solution or potential is printed for the
  simulated data, so none is added.
- Model inputs: no model holds a condition (a temperature, say) as a number inside `model.py`;
  `hh_pospischil` has no code and the paper prints no temperature for it. Nothing to declare.
- Prior units unprinted (pp. 10, 23): confirmed on the page images. p_low and p_high are bare numbers and
  the axes of Fig. 4b,d give only symbols and bounds. Already `q_hh_prior_units`; the bounds stay out of
  `data.yaml` (a unit would have to be assumed) and no `range` is put on the model inputs. Added
  `q_hh_port_units` for the port units that follow from the same gap.
- 8 or 10 cells (pp. 10, 11, 23): the paper prints eight everywhere (text twice, eight ids in Fig. 4f,
  eight (cell, sweep) pairs); ten is not printed. Already `q_allen_cell_count`; added
  `q_allen_cell_count_released`, which says where the ten comes from (the released recordings, record
  `allen_cells_data`, hold these eight and two more).
- Class labels: the paper prints no class of excitability; nothing to map to `excitability_class`.
- Two inputs of one canonical quantity: no model has two (`hh_pospischil` takes gK and gM, E_K, E_Na and
  E_l, each under its own canonical quantity).
- Validator: SOUND, with the one warning that cannot be met (`hh_pospischil` is stochastic and has no
  run, being `runnable: false`).
