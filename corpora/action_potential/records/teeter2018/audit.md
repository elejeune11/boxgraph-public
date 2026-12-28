# Audit of teeter2018

Second reading, 2026-12-10, against the page images and text of
`corpus/action_potential/2018_Teeter_with_SI.pdf` (born-digital; the extracted text matches the images).

## Checked, no change

- Fig. 2 cell counts (`n_lines_excitatory`, `n_lines_inhibitory`, `n_groups`, `n_inhibitory`,
  `n_excitatory`, `n_all`), p. 6: every count matches.
- `ev_table2` (p. 5), `ev_table3_all`, `ev_table3_inhibitory`, `ev_table3_excitatory` (p. 10), the text
  percentages (pp. 4, 5) and `ev_discussion_all_g1`, `ev_biophys_passive`, `ev_biophys_active` (p. 9):
  all match.
- SI Table 2 (p. 38) columns R, tau, C, El, th_inf, Delta th_inf for all 18 rows, and R_ASC, Q1 for the
  inhibitory and excitatory rows: all match, row order included.
- SI Table 3 (p. 39) scalars for inhibitory and excitatory (Q2, delta t, slope, intercept, a_spike,
  1/b_spike, a_v/b_v, log10 b_v): all match, units included (a_spike in V, 1/b_spike in s).
- SI Table 4 (p. 40) R, tau, C, El, th_inf, Delta th_inf for all 16 clusters: all match.
- `asc_basis_time_constants`, `n_basis`, `n_chosen`, `n_pairs` (p. 47); `avoi_bound_si` (p. 56),
  `avoi_bound_main` (p. 7); stimulus durations (pp. 6, 13, 14); spike cut lengths (pp. 5, 39): all match.
- Models `glif1`-`glif5` against main Eqs. 1-8 (p. 12) and SI Eqs. 1-12 (pp. 44-46): symbols, signs
  (including the printed `- delta V`) and factors are as printed. `glif_params`, `tau_rc`,
  `threshold_above_rest`, `avoi_bound`, `basis_pairs`, `count_total`: correct for what they state.
- No transcription error was found; nothing was corrected.

## Added

- `n_lines_excitatory_table3`, `n_lines_inhibitory_table3`, `n_groups_table3` (p. 10, Table 3 column n),
  with comparisons `cmp_lines_excitatory_table3`, `cmp_lines_inhibitory_table3`, `cmp_groups_table3`
  against the Fig. 2 counts (p. 6). The excitatory rows are entered in Fig. 2's order (Table 3 prints
  Nr5a1 before Scnn1a-Tg3), as the note says.
- `n_per_level_table2` (p. 5, Table 2 Num. cells) and `n_per_level_si` (p. 57, SI p. 42), with
  `cmp_n_per_level`.

## Disagreements and new questions (kind `reading`)

- `q_aspike_symbol` (pp. 39, 47): the SI tables' a_spike and b_spike are not symbols of any printed
  equation; the record's mapping to delta Theta_s and b_s is a reading, now recorded as one.
- `q_reset_intercept_meaning` (p. 46, SI 31): the SI Table 3 'intercept' is used as delta V, but a
  regression of V(t+) on V(t-) has intercept E_L(1 - f_v) + delta V; which regression was done is not
  printed, and the readings differ by about 42 mV for the median cells. Not changed: the runs are the
  first reader's choice.
- `added.yaml` checked: every added input has a basis and alternatives. No change.

## Revision, batch 2

2026-12-11. Nothing was deleted; no printed value or equation was changed.

### 1. Shared spike features

- `glif1`-`glif5` (`model.py`, SI pp. 44-46): the rate output is now the shared `spikes.firing_rate` over
  [0, t_max) (times in ms, times 1000 for Hz), in place of the record's own `n / (t_max / 1000)`. The two are
  the same definition, so no second model was needed, and the shared default is used unchanged (no setting).
  Spike detection is not replaced: GLIF models are hybrid systems whose spike is the threshold-crossing
  event itself (`V > Theta`), with no voltage upstroke for `spikes.spike_times` to find. The models compute
  no threshold, width, adaptation or f-I feature of their own.
- New model `glif_rheobase` (built from `glif1`; SI p. 44): the rheobase from the model's own sweep of 1 s
  steps (p. 14, the long square of the features), by `spikes.rheobase` with its default. The first spike from
  rest is the same in GLIF1-GLIF4, so it stands for the GLIF4 clusters. Added numerical choices, in its
  settings: the sweep (coarse grid, then 1 pA steps) and a 2 ms spike cut length that cannot affect the
  first spike. A direct test reproduces the closed form (Theta_inf - E_L)/R to the 1 pA step.

### New data, runs, comparisons

- `Ithreshold_clusters` (p. 42, SI 27, SI Table 6, I_threshold long square): the 16 cluster medians,
  checked against the page image. The bracketed quartiles are left out: an IQR is printed as a pair and
  `spread` holds one value per point. Same clusters as SI Table 4 (V_rest matches E_L row by row).
- Quantity `rheobase_current`; run `run_rheobase_clusters` (glif_rheobase on `R_clusters`, `C_clusters`,
  `EL_clusters`, `thinf_clusters`, p. 40); comparison `cmp_rheobase_clusters` (purpose validation). The model
  is above the measured median in 14 of 16 clusters, typically by 1.2-1.8 times; recorded as
  `q_rheobase_clusters` (unexplained_difference).
- `source.yaml` pages: added 42 -> "SI 27" and 43 -> "SI 28".

### 2. Results printed as labels

- None printed: the paper gives no class of excitability or qualitative firing label with a criterion. No
  category datum or label comparison added; the reason is recorded as `q_no_class_labels` (choice, p. 8, Fig. 4
  caption on GLIF1/GLIF2 having no adaptation mechanism, a statement of structure, not an outcome).

### 3. Fits

- The record has no `fit_quality` comparison. The one fit it reads (SI Fig. 3, the exponential through a
  single cell's points, p. 19) has no error bars; the error bars it reads (SI Fig. 16, p. 35) are
  bootstrap percentiles of clustering scores, already recorded as `error_bars: range`. No change.

### Not entered

- SI Table 7 (p. 43): f-I slope, average ISI, latency, adaptation and burst index of the same clusters
  would need per-cluster after-spike, reset-rule and spike-cut parameters that SI Table 4 does not print;
  recorded as `q_table7_features_not_run` (unstated_input).

Validator: SOUND (0 errors, 0 warnings), with every model run.

## Second audit

2026-12-22. An independent second reading against the page images (pp. 5, 6, 10, 12, 38, 39, 40, 42, 43,
44-47) and the page text. Nothing was deleted; no printed value, equation, added input or run was changed.
Figures were not read or rendered.

### Checked, no change

- p. 5, Table 2 (`ev_table2`, `n_per_level_table2`) and the text percentages and spike cut lengths
  (`ev_text_inhibitory_g2_g5`, `ev_text_excitatory_g2_g5`, `cut_text_inhibitory`, `cut_text_excitatory`): match.
- p. 6, Fig. 2 table (`n_lines_excitatory`, `n_lines_inhibitory`, `n_groups`, `n_inhibitory`, `n_excitatory`,
  `n_all`) and the stimulus durations in its caption: match.
- p. 10, Table 3: the medians of all 19 rows (`ev_table3_*`), the n column (`n_*_table3`) and the bracketed
  values of the first three rows (`ev_table3_*_q1`, `_q3`): match, NaN cells of Chat included.
- pp. 7, 8, 9, 56, 57: `avoi_bound_main`, `ari_text_cre`, `avoi_text_cre`, `ev_biophys_passive`,
  `ev_biophys_active`, `ev_discussion_all_g1`, `avoi_bound_si`, `n_cells_avoi`, `n_per_level_si`: match.
- p. 38, SI Table 2 (`R_groups`, `C_groups`, `tau_groups`, `EL_groups`, `thinf_groups`, `dthinf_groups`, and the
  scalars `R_*`, `C_*`, `EL_*`, `thinf_*`, `RASC_*`, `Q1_*`): all 18 rows match, signs and row order included.
- p. 39, SI Table 3 (`Q2_*`, `cut_si_*`, `fv_*`, `dV_*`, `aspike_*`, `inv_bs_*`, `avbv_*`, `log10bv_*`): match,
  with the units of the column heads (a_spike in V, 1/b_spike in s).
- p. 40, SI Table 4 (`R_clusters`, `C_clusters`, `tau_clusters`, `EL_clusters`, `thinf_clusters`,
  `dthinf_clusters`) and p. 42, SI Table 6 (`Ithreshold_clusters`): all 16 rows match.
- Models `glif1`-`glif5` against main Eqs. 1-8 (p. 12) and SI Eqs. 1-12 (pp. 44-46): as printed, including
  `- delta V` in Eq. 5 / SI Eqs. 4, 9, 12 (the SI text on p. 46 writes `+ delta V`; already `q_reset_sign`) and
  f_j = 1 (p. 12) against exp(-k_j delta t) (p. 45; already `q_fj_value`). The 0.2 ms step is printed (p. 53).
  `glif_params`, `tau_rc`, `threshold_above_rest`, `ev_ratio`: as stated.
- `added.yaml`: every added input has a basis and alternatives. No change.
- No transcription error was found.

### Added

- `taum_clusters_feature`, `Ri_clusters_feature`, `Vrest_clusters_feature`, `Vthreshold_clusters_feature`
  (p. 42, SI Table 6) and `fI_slope_clusters_feature` (p. 43, SI Table 7): the medians of the 16 clusters,
  checked against the page images; quartiles left out as for `Ithreshold_clusters`. Each carries
  `stimulus_duration: "1 s"` (the features are from one-second steps, p. 14) and `stat: median`.
- Quantities `input_resistance` (the measured R_i), `spike_threshold_long_square`, `fi_slope`.
- Comparisons `cmp_tau_clusters_feature` (GLIF tau = RC of SI Table 4 against the measured tau_m) and
  `cmp_EL_clusters_Vrest` (E_L against V_rest), purpose validation. Neither gets a verdict word: the
  measured medians print quartiles, not one spread.

### Disagreements and new questions

- `q_vrest_vs_el` (reading, p. 42): the note of `Ithreshold_clusters` says V_rest "matches" E_L row by row;
  the columns differ in 14 of 16 rows, by up to 0.6 mV. The note is left as written.
- `q_table5_cluster_parameters` (reading, p. 41): `q_table7_features_not_run` and the "Not entered" bullet
  above say the per-cluster reset-rule, threshold and spike-cut parameters are not printed. SI Table 5
  prints them for all 16 clusters; only the choice of basis time constants is missing. A GLIF4 run per
  cluster against the f-I slope of SI Table 7 is therefore possible; it was not made here (the first
  reader's choice of protocol), and SI Table 5 is not entered.
- `q_threshold_long_vs_short` (unexplained_difference, p. 42): the long-square V_threshold medians lie 2.9 to
  12 mV above the Theta_inf medians of the same clusters; bears on `q_rheobase_clusters`.
- `q_temperature_not_printed` (unstated_input): no temperature, solution or junction-potential statement
  anywhere in the 58 pages.
- `q_ri_not_compared_with_glif_r`, `q_registry_mapping_choices` (bookkeeping).

## Repairs for cross-record comparison

2026-12-22. Nothing printed was changed and no id was removed.

### 1. Quantities mapped to the registry (`quantities.yaml`)

- Mapped: `explained_variance_ratio`, `ev_ratio_cell`, `ev_median_measured_theta` and
  `explained_variance_biophysical` to `spike_time_explained_variance` (the ratio EV_DM/EV_D of SI Eq. 42,
  p. 54; the biophysical values of p. 9 print neither window nor normalisation, said in the description);
  `membrane_resistance` and `membrane_resistance_asc` to `input_resistance` (R of Eq. 1, p. 12, is the input
  resistance of a one-compartment model; a fit, said in the description); the new `input_resistance` and
  `fi_slope` to `input_resistance` and `frequency_current_slope`. Seven quantities were already mapped.
- `canonical_none`, each with its reason: the 71 others (counts and table indices, GLIF-only parameters,
  thresholds, clustering scores, quantiles, AIC differences, `time_window`, `time_since_spike`,
  `stimulus_duration`, `first_spike_time`, `ev_data_self`, `ev_model_data`). `ev_model_data` (undivided
  EV_DM) could be put under the registry's entry by its description; it is kept apart so it is not pooled with
  the ratio. For the owner: `q_registry_mapping_choices`.
- Conventions declared: `resting_potential` (absolute, sign 1; E_L -72.2 mV, p. 38; "RMP -67 mV", p. 6),
  `injected_current` (sign 1; +I_e/C in Eq. 1, p. 12), `rheobase_current` (sign 1; p. 42),
  `threshold_above_rest` (a difference).
- No class of excitability is printed (`q_no_class_labels`): nothing to map to `excitability_class`.

### 2. Conditions on the datum (`data.yaml`)

- `time_window: "10 ms"` on the 165 data of the explained-variance ratio and its quantiles (tables, text and
  figure readings): "The EV ratio at a resolution of Delta t = 10 ms ... is used as the explained variance
  metric throughout" (p. 54), and the head of Table 2 (p. 5). Not put on `ev_biophys_*` (p. 9), whose
  window is not printed.
- `stimulus_duration: "1 s"` on `Ithreshold_clusters` (p. 42, the dagger "long square"; one-second steps,
  p. 14). `cmp_rheobase_clusters` now notes the condition on one side only; its run uses t_max = 1000 ms and
  its verdict (none) is unchanged.
- `stat: median` on the 65 printed values the paper calls medians (Table 3 rows, SI Tables 2-4 and 6, p. 5
  and p. 9 text), with `n` on `ev_discussion_all_g1` (645), `ev_biophys_passive` (195) and
  `ev_biophys_active` (107). Not put on `ev_table2`, which its caption calls an average
  (`q_table2_average`), nor on the rounded text percentages of p. 4, nor on figure readings.
- Temperature, solution, specimen: none is printed for any value here (`q_temperature_not_printed`); nothing
  added.

### 3. Model inputs

- No model computes a quantity whose registry entry requires a condition, and no `model.py` holds a
  temperature or other condition as a fixed number. No change.
- Two inputs of one quantity: `dI1`/`dI2` and `k1`/`k2` of `glif3`, `glif4`, `glif5`, and `Q1`/`Q2`,
  `tau1`/`tau2` of `glif_params`, now say in their `description` which after-spike current each is
  (`model.yaml` only; no `model.py` was touched).
- Roles: `threshold_above_rest` (Theta_inf - E_L of two measured medians, p. 7) changed from `model` to
  `processing`. `tau_rc` is left `role: model` (tau = RC is the model's time constant from its parameters);
  `count_total`, `glif_params`, `ev_ratio` and its variant were already `processing`.

### Checked after the repairs

- The committed record and the repaired one were both built with every model run: all 123 comparisons that
  existed before keep their verdict and per-value verdicts, all 42 runs and every produced value are the
  same. The two new validations get no verdict word, as said above.
- Validator: SOUND (0 errors, 0 warnings), with every model run.
