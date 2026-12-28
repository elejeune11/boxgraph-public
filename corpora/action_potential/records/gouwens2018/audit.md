# Audit of gouwens2018

Second reading of `corpus/action_potential/2018_Gouwens_with_SI.pdf` (PDF pp. 1-28) against the record,
2026-12-10. Figures were not read (left to the next job).

## Values checked, no transcription error found

- Every datum in `data.yaml` checked against the page text of pp. 2, 4, 5, 7, 8, 10, 11, 12, 19 (a born-digital
  PDF, so the text layer is exact), with the page images of pp. 11, 12 and 14 opened for the solutions, Eq. 1 and the SI
  (solutions, E_Na = +53 mV, E_K = –107 mV, Ih reversal –45 mV, LJP −14 mV, Q10 2.3, AIS 60 µm × 1 µm,
  Ca shell 100 nm, Ri 100 Ω cm, Cm 1 and 2 µF cm−2, SI Cm medians 2.8/1.9/2.4/1.1/0.8, shrinkage ~30 %,
  counts 170/60/65/45/23/22, training errors 0.16/3.01/0.59/0.42–0.89, threshold 3, 15/16 free
  parameters, 1200 organisms, 500 generations, 10 × 24 = 240 cores, 130/230/240/170 pA, 25 pA s−1,
  20 pA, 10 ms, clusters 16 and 11, n = 146 and 89, all eight Fig. 7 accuracies in text and figure).
  Digits, signs, units and pages all agree. No change.
- Models `ek_from_solutions`, `ena_from_solutions` (from words, p. 11), `free_parameter_count`,
  `cells_by_conductance_set`, `intermediate_split`, `total_cores`, `z_scale_from_shrinkage` checked
  against the words they translate; correct. E_K of the listed solutions at 34 °C recomputed by hand,
  −104.6 mV, as the record's question says.
- Eq. 1 (p. 12): the page image confirms var(PSTH1 − PSTH1) in the numerator; `q_ev_eq1_misprint` stands.
- SI pp. 14-18: the page image of p. 14 confirms the equations are blank in this PDF; `q_si_equations_missing` stands.

## Additions

- Data `n_features_methods` (12, p. 11), `n_features_fig2f` (12, p. 4), `n_features_results` (12, p. 8),
  `n_features_stage1_methods` (7, printed "seven", p. 11), `n_features_stage1_fig2f` (7, p. 4),
  `n_features_added_stage2` (5, printed "five", p. 11); quantity `n_target_features`.
- Model `stage_feature_count` (n_total = n_stage1 + n_added, from words, p. 11), run `run_feature_count`,
  reproduction `cmp_feature_count` (7 + 5 against the printed 12).
- Consistency comparisons `cmp_features_fig2f`, `cmp_features_results`, `cmp_features_stage1`.
- Data `n_clusters_assessed_results` (10, p. 7) and `n_clusters_assessed_methods` (10, p. 12), compared in
  `cmp_clusters_assessed`. The quantity `n_clusters_assessed` was declared but had no datum.
- Datum `n_models_fig2b` (n = 170, Fig. 2b caption, p. 4), compared with `n_models_total` in `cmp_n170_fig2b`.
- Question `q_feature_list_eleven` (possible_error, p. 11): Methods says 12 features but lists 11;
  Fig. 5c (p. 8) adds "Baseline Vm".
- Question `q_clusters_omitted_count` (reading, p. 10): the six omitted clusters named in the Fig. 7 caption
  agree with 16 − 6 = 10, but six is not printed as a number, so it is not run.

## Disagreements and remarks (no change made)

- Scope (source notes): the per-class accuracies (pp. 7, 8: Pyr 91/88 %, Pvalb 80/96/64 %, Sst 59/59/29 %,
  Htr3a 50/58/47 %), the passive-fit step (0.5 ms, ±200 pA, p. 4 and p. 11), the "15–16 model parameters"
  repeat (p. 11) and the SI ball-and-stick numbers (n = 26, +106 %, −53 %, p. 19-20) are left out by the
  first reader. They are measurements that no model here predicts; I agree they can wait and did not add them.
- The SI title block (p. 14) lists six authors (no Zeng, no Hawrylycz), the article eight; `source.yaml`
  follows the article, which is right.

## Revision, batch 2

2026-12-11. Shared spike features, results printed as labels, and fits with uncertainties.

- **Shared code.** `fi_features` (Fig. 6j caption, p. 9) now uses `spikes.rheobase` and `spikes.fi_slope`
  instead of its own lines. Its setting `zero_rate: 0.5` stays, and so does the rule: a rate at or below 0.5
  spikes/s counts as no spike and no repetitive firing. The shared definitions match the paper's: the smallest
  step that fires, and a least-squares line through the non-zero part of the curve. The results are therefore
  the same: on the saved readings, 6g experiment 130 pA / 0.190, model 150 pA / 0.177, 6h experiment
  330 pA / 1.65, model 130 pA / 0.378 (1/s/pA). So the model was changed in place, with no second model and no
  `choice` question. No other model detects spikes or computes a spike feature: `block_onset` finds the drop
  of an f-I curve, which no shared function covers, and the rest are counts and statistics.
- **Label: quantity `fi_falloff_outcome`** (dimension category; categories "depolarization block" and
  "sustained firing").
- **Label: data** (one per Fig. 4b curve):
  - `falloff_without_check`: "depolarization block", Fig. 4b caption, p. 7.
  - `falloff_with_check`: "sustained firing", "did not fail to sustain firing at higher current steps", p. 5.
  - `falloff_experiment`: "sustained firing", "which the actual cells did not exhibit", p. 5.
- **Label: model and comparisons.** Processing model `falloff_label` (from words, p. 5) uses the half-peak
  rule of `block_onset`. Runs are `run_falloff_without_check`, `run_falloff_with_check` and
  `run_falloff_experiment`, on the Fig. 4b readings. The consistency comparisons are
  `cmp_falloff_without_check`, `cmp_falloff_with_check` and `cmp_falloff_experiment`. On the saved readings
  all three labels equal the printed ones.
- **Question `q_falloff_label_rule`** (choice, p. 5): the paper detects block on the voltage trace
  ("failure to repolarize"), which is not available here, so the label is read from the f-I curve instead.
- **Question `q_no_excitability_class`** (choice, p. 9): the paper states no Hodgkin class or type for any
  cell or model. It names only regular-spiking and fast-spiking patterns and gives no criterion for them, so
  no class label is entered.
- **Fits.** The record has no `fit_quality` comparison. The paper's fits use the Allen recordings and their
  feature SDs (Methods, p. 11), which are not printed. No datum a model was fitted to prints an uncertainty,
  so nothing changed.
- Validator: SOUND, every model run. The one warning (`ball_stick_runtime_difference` never compared) was
  there before this revision.

## Second audit, 2026-12-22

An independent re-read of pp. 1-28 against the record. Page images opened: pp. 5, 7, 11, 12, 14, 15, 18, 19,
20, 21, 26; the other pages were read from the text layer (a born-digital PDF, which agreed with the image
on every page opened). No figure was rendered or read.

### Values and models checked

- No transcription error found: every `printed` value of `data.yaml` (pp. 2, 4, 5, 7, 8, 9, 10, 11, 12,
  19, 20, 23, 24) has the digits, sign, unit and page of the source. Nothing was corrected.
- Models: the two Nernst models and the count arithmetic translate the words they cite (pp. 5, 11, 19);
  the paper prints one equation, Eq. 1 (p. 12), which is not run (`q_ev_eq1_misprint`, confirmed on the
  page image: the numerator's last term is var(PSTH1 − PSTH1)). No model was changed.
- Added inputs: `na_internal_added` and `k_titration_added` each have a basis and alternatives (p. 11). No
  change.

### Additions (data, comparisons, questions)

- `fi_step_duration` (1 s, p. 12), `passive_step_duration` (0.5 ms, p. 4), `passive_step_amplitude` (200 pA,
  p. 4; printed ±200 pA in the Fig. 2a caption and on p. 11); new quantity `step_duration`.
- `ap_width_set_b_limit` (0.5 ms) and `ap_width_set_a_limit` (1 ms), p. 5: the widths that decided which
  conductance set a cell was fit with (until now only in notes).
- `training_error_inspection` (2, p. 12); `ev_window_min` (0.5 ms) and `ev_window_max` (20 ms), p. 12.
- `cacl2_external` (2 mM, p. 11), compared with the [Ca2+]o of the Nernst equation in `cmp_ca_external`.
- SI repeats, each compared with the main text: `temperature_si` (34 °C, p. 14; `cmp_temperature_si`),
  `q10_si` (2.3, p. 14; `cmp_q10_si`), `ca_shell_depth_si` (100 nm, p. 15; `cmp_ca_shell_si`),
  `ca_internal_min_si` (0.0001 mM, p. 15; `cmp_ca_rest_si` against 100 nM of p. 11).
- `cm_ball_stick_assumed` (1 µF cm-2, origin assumed, p. 19).
- `cm_sfig1a_without_axon` (3.2) and `cm_sfig1a_with_axon` (1.1 µF cm-2), Supplementary Fig. 1a caption,
  p. 21: one neuron, with `specimen`.
- `n_cells_clustered` (645, p. 7; new quantity). `n_clusters_fig7_caption` (16, p. 10), `n_clusters_sfig4`
  (16) and `n_clusters_assessed_sfig4` (10), p. 24; `n_features_sfig5` (twelve), `n_cells_sfig5a` (146)
  and `n_cells_sfig5b` (89), p. 25; comparisons `cmp_clusters_fig7_caption`, `cmp_clusters_sfig4`,
  `cmp_clusters_assessed_sfig4`, `cmp_features_sfig5`, `cmp_n146_sfig5`, `cmp_n89_sfig5`.
- `acc_transfer_line_test` (76%), `acc_transfer_cluster_test` (74%), `acc_transfer_line_train` (90%),
  `acc_transfer_cluster_train` (92%), p. 20; new quantity `transfer_classification_accuracy`.
- Supplementary Table 1, p. 26, twelve data `tol_avg_rate` ... `tol_resting_potential`; new quantities
  `feature_tolerance_rate`, `_time`, `_potential`, `_dimensionless`.
- Constants printed under the NaV scheme, p. 18: `nav_Con`, `nav_Coff`, `nav_Oon`, `nav_Ooff`, `nav_a`,
  `nav_b`, and `nav_unnamed_250`, `nav_unnamed_60` (their symbols are blank in the PDF); new quantities
  `nav_rate_constant`, `nav_allosteric_factor`.
- Questions: `q_nav_scheme_printed` (reading, p. 18), `q_si_blank_symbols` (reading, pp. 14, 15, 18),
  `q_explained_variance_ratio` (unstated_model, pp. 6, 12), `q_q10_not_all_mechanisms` (reading, pp. 11,
  14-17), `q_sfig5_generally_higher` (overstated_claim, pp. 20, 25: the 76% testing accuracy for
  transgenic lines is below the 79% and 81% of Fig. 7a, though the caption says the scores are generally
  higher), `q_table_s1_twelve_features` (reading, p. 26: the twelfth feature is the resting potential,
  which the Methods list omits), `q_ljp_scale_of_potentials` (unstated_input, p. 11).
- `source.yaml` notes: a paragraph on this audit.

### Disagreements with the first reading (nothing of the first reader's changed)

- `q_si_equations_missing` (p. 18) says the equations of the Supplementary Methods are blank. For NaV the
  kinetic scheme, Eq. 56, is printed as a picture and can be read; only the expressions of alpha and beta
  are blank. Recorded as `q_nav_scheme_printed`; no model entered, since it cannot be run.
- Scope: the source notes left out Supplementary Table 1 and the SI accuracies because no model uses them.
  They are printed inputs and results of the paper, so they are now entered (additions above); the notes
  are kept and a paragraph says what changed.
- Not printed with the result, so not compared: the overall accuracies against the confusion matrices
  (`q_overall_vs_class_accuracy` stands, also for Supplementary Fig. 5), and `ball_stick_runtime_difference`
  (−53%, p. 20), which waits on a fuller reading of Supplementary Fig. 2b (`q_sfig2_points`).
- Still left out, as values no model or comparison here uses: pixel sizes (p. 19), the other solution
  components, pipette resistance, digitization and filter rates, the age of the mice (p. 11), five seeds
  and 1-4 h per stage (p. 11), the temperatures each channel was scaled from and the +10 mV correction of
  Ca_LVA (pp. 14-18; named in `q_q10_not_all_mechanisms` and `q_ljp_scale_of_potentials`).
- Specimens: the paper prints no cell identifier for its example cells (`q_specimen_labels`); no match with
  a specimen of another record was found. The only identifier is "Model 488759006" in the Fig. 1c
  screenshot (p. 3), a model id that the paper ties to no cell of Figs. 2-6; no other record of the corpus
  mentions that number (searched the records' YAML files).

## Repairs for cross-record comparison

2026-12-22. Each point of the re-read notes, checked against the source.

1. **Quantities mapped to the registry.** All 72 quantities now have `canonical` or `canonical_none`
   (58 had neither). Newly mapped:
   - `potassium_equilibrium_potential` → `potassium_reversal_potential` and `sodium_equilibrium_potential` →
     `sodium_reversal_potential`, both `convention: {sign: 1, reference: absolute}` (printed signed,
     "ENa = +53 mV, EK = –107 mV", p. 11).
   - `q10_kinetics` → `q10` (p. 11).
   - `stimulus_amplitude` → `injected_current`, `convention: {sign: 1, reference: absolute}` (positive
     depolarizes: Fig. 4a, p. 7; "de- and hyperpolarizing ... ±200 pA", Fig. 2a, p. 4).
   - `fi_slope` → `frequency_current_slope` (Fig. 6j caption, p. 9; p. 12).
   - `explained_variance` → `spike_time_explained_variance`; its description now says that it is a ratio
     to the cell's own trial-to-trial value and that the window is a condition or the curve's index
     (pp. 6, 12). The paper does not print the ratio's formula: `q_explained_variance_ratio`.
   - Already mapped, convention or description added: `rheobase` (convention; assessed in 20 pA steps,
     p. 9), `firing_rate` (the statistic: mean rate over a 1 s step, pp. 9, 12).
   - `canonical_none`, each with its reason: the salts of the solutions (parts of the internal K+, and Na+
     and Ca2+, which the registry lacks), `ih_reversal_potential` (convention declared all the same),
     `liquid_junction_potential`, `specific_intracellular_resistivity`, `depolarization_block_onset_current`,
     `rheobase_increment`, `ramp_rate`, `explained_variance_window`, `ramp_first_spike_latency`,
     `ramp_ap_height`, `ap_width`, and the counts, scores, errors and indices of this paper alone.
   - **Class labels.** `fi_falloff_outcome` is `canonical_none`: depolarization block or sustained firing is
     not a class of excitability. The paper names no class 1/2/3 or type I/II (pp. 5, 9;
     `q_no_excitability_class` stands), so nothing is mapped to `excitability_class`.
2. **Conditions on the datum.** Added from the source, on the figure data of electrophysiology:
   - `temperature: "34 degC"` (recordings and simulations, p. 11) on `fig4b_experiment_fi`,
     `fig4b_without_check_fi`, `fig4b_with_check_fi`, `fig6b_ev_curve`, `fig6c_red_ev_dot`, `fig6c_points_ev`,
     `fig6e_*`, `fig6f_*`, `fig6g_*`, `fig6h_*`, `fig6i_*`, `fig6j_*`, `fig3c_set_a_points`,
     `fig3c_set_b_points`.
   - `explained_variance_window: "10 ms"` on `fig6c_red_ev_dot` and `fig6c_points_ev` (Fig. 6c caption, p. 9).
   - `ramp_rate: "25 pA/s"` on the six `fig6e_*` and `fig6f_*` data (Fig. 6d caption, p. 9).
   - `step_duration: "1 s"` on `fig6g_*`, `fig6h_*` and the three `fig6j_*` data (p. 12).
   - `rheobase_increment: "20 pA"` on the three `fig6i_*` data (Fig. 6i caption, p. 9).
   - `specimen` and `stat: single` on the measured f-I curves `fig4b_experiment_fi`, `fig6g_experiment_fi`,
     `fig6h_experiment_fi`; `specimen` on `fig6e_red_experiment_dot` and `fig6f_red_experiment_dot` (captions
     of Figs. 4 and 6, pp. 7, 9). The labels are the captions' descriptions, the paper printing no cell
     identifier (`q_specimen_labels`).
   - Not printed, so not added: the step duration of Fig. 4b (its caption gives only a 250 ms scale bar for
     panel a, p. 7), the holding or resting potential of any example cell, and whether the red dots of
     Fig. 6e, f are single trials or means over the repeated ramps (p. 6 speaks of an average difference).
   - Of the mapped quantities only the registry's gating and conductance entries require a temperature;
     none of this record's quantities is one of them.
3. **Model inputs.** No model holds a condition as a fixed number in its code: the two Nernst models take
   the temperature as the input `T` (`temperature_simulation`, 34 °C, p. 11), and no other model computes
   a quantity the registry gives a required condition. Nothing to change.
- **Class labels (any record).** See point 1: none in this paper.
- **Roles.** Every model that reduces the paper's data already has `role: processing`; the eight with
  `role: model` are the two Nernst potentials and arithmetic on printed counts whose outputs are
  `canonical_none`. Left as the first reader set them (`q_roles_checked`, bookkeeping).
- **Two inputs of one canonical quantity.** `example_cells_pair` takes two rheobases and two f-I slopes
  (Fig. 6 caption, p. 9): each input's `description` now says which cell it is. No `model.py` was edited.
  The other models with several inputs of one quantity (`cells_by_conductance_set`, `intermediate_split`,
  `free_parameter_count`, `sum_of_counts`) take counts that are `canonical_none`.
- The points for particular records name other records; none concerns gouwens2018.
- Validator after the repairs: SOUND, every model run; the one warning (`ball_stick_runtime_difference`
  never compared) is as before.
