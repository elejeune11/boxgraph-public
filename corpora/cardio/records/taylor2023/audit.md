# Audit of taylor2023

Second reading against the page images (pp. 1-6, 9; figures not read, as instructed).

## Transcription checks (no corrections needed)

- Every value of `data.yaml` checked against the page images: Table 1 and the text of §3.1-3.2 (p. 3), Fig. 2 box
  percentages and §3.3-3.4 text (p. 4), Tables 2 and 3 (p. 5), the abstract (p. 1), §4.1 (p. 6). Digits, signs
  (all z minus signs), units (WU, ml/min) and pages agree; no transcription error found.
- Models `cmvr` and `cfr` match the two equations as printed on p. 2 (CMVR_CFD = 1,000 Pd/Q_CFD; CFR_CFD =
  hyperaemic/baseline Q_CFD). The statistical models (`percent_rows`, `consort_flow`, `chi2_rows`, `ttest_p`,
  `pooled_age`, `z_to_p*`, `kruskal_p`, `pearson_p`) implement the tests named in §2.4 (p. 2) correctly.
- `added.yaml`: the three added inputs (n_corr_arteries, n_corr_female, k_artery_groups) have a basis and a real
  alternative; no disagreement.

## Additions

- `abs_cmvr_hyp_median` (p. 1, abstract) with `cmp_cmvr_hyp_abstract_table` against Table 2 (p. 5).
- `txt_cmvr_bl_median` (pp. 3-4, text) with `cmp_cmvr_bl_text_table` against Table 2 (p. 5).
- `age_mean_female_txt`, `age_mean_male_txt` (p. 6, §4.1) with `cmp_age_female_text_table`,
  `cmp_age_male_text_table` against Table 2 (p. 5).
- Question `q_ethnicity_group_size` (pp. 3-6): the black and Asian group is "only eight" patients, but Table 1
  leaves 15 patients who are not White Caucasian.
- Question `q_median_all_cases` (p. 3, kind `reading`): the all-case medians (CMVR 710, FFR 0.80, stenosis 60) are
  not recorded and cannot be checked; the all-case FFR equals the male FFR of Table 2. The first reader's scope is
  left unchanged.

## Disagreements

- None with the first reader's judgements.
