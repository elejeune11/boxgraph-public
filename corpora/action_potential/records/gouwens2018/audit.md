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
