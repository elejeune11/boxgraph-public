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
