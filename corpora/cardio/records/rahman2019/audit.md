# Audit of rahman2019

Second reading against the page images of PDF pages 1, 3, 4, 5 and 7 (the pages with all the numbers the record
uses), and the text of pages 2, 6 and 8-12. No figures were read or rendered.

## Transcription check

- No transcription errors found. Every value in `data.yaml` from the Abstract (p. 1), Methods (p. 3-4), Results
  (p. 4-5), Table 1 (p. 5) and Table 2 (p. 7) matches the page image: digits, signs, units and pages. These include
  the Statin row "23 (51) 19 (48)", entered as printed and questioned in `q_statin_columns`; RPP with thin-space
  thousands; and `sbp_peak_structural` 188±25, taken from the Abstract because p. 5 prints "188±2 5mmHg".
- Models `mr_pd_over_apv` (p. 3, "distal coronary pressure divided by flow velocity"), `mpr_ratio` (p. 4,
  "ratio between stress and rest perfusion") and `cfr_velocity_ratio` (words, Abstract) match the paper as
  stated. The statistics models (unpaired pooled-variance t test, uncorrected Pearson chi-square) match the
  Methods (p. 4).

## Additions (printed results not compared before)

- `t1_age_*`, `t1_antiang_*`, `t1_antihyp_*` (p. 5, Table 1): the age and medication-count rows (mean ± SD, P).
  New models `ttest_p_age` and `ttest_p_medcount` (the same test as `ttest_p_mr`, with other port quantities),
  new quantities `age`, `age_sd`, `medication_count`, `medication_count_sd`. Runs `run_t_age`, `run_t_antiang`,
  `run_t_antihyp`; comparisons `cmp_p_age`, `cmp_p_antiang`, `cmp_p_antihyp`. Question `q_age_precision`.
- `female_pct_all` (p. 1, Abstract "78% female"), with model `pct_of_union`, run `run_pct_female_all` and
  comparison `cmp_pct_female_all`: (27 + 39)/85 from the Table 1 counts.
- `p_htn_struct_func` (0.03) and `p_dm_struct_func` (0.04) (p. 5): the endotype chi-square P values. The counts are
  not printed, so four counts are added to `added.yaml` (`htn_n_structural_added` 13, `htn_n_functional_added` 12,
  `dm_n_structural_added` 8, `dm_n_functional_added` 5): each is the only whole count that gives the printed
  percentage with the first reader's endotype sizes 17 and 28, and each has alternatives. Runs
  `run_chi_htn_endotype` and `run_chi_dm_endotype`, comparisons `cmp_p_htn_endotype` and `cmp_p_dm_endotype`.
  Checking them against the Table 1 MVD counts (13 + 12 = 25, 8 + 5 = 13): model `count_sum2`, runs
  `run_sum_*_endotype`, comparisons `cmp_sum_htn_endotype` and `cmp_sum_dm_endotype`. Question `q_endotype_counts`.
- `venn_exercise_only` 13, `venn_exercise_and_cmr` 55, `venn_cmr_only` 10, `venn_cfr_only` 7 (p. 3, Fig. 1 Venn
  diagram; these numbers are printed in the figure and are not in the OCR text, so the quote is from the caption) and
  `n_cmr_all` 65 (p. 4). Models `count_sum` and `count_sum2`. Comparisons `cmp_venn_exercise` (68), `cmp_venn_cmr`
  (65), `cmp_venn_all` (85) and `cmp_cmr_groups` (38 + 27 = 65).

## New questions

- `q_fig4_caption_panels` (p. 7): the Fig. 4 caption's (A) and (B) descriptions are swapped relative to the panel
  titles.
- `q_endotype_counts` (p. 5): the endotype counts are rebuilt from the percentages, and the test is not stated.
- `q_subset_p_values` (p. 4-5): lists the printed P values left uncompared because the per-group sizes of the
  exercise and CMR subsets are not printed, plus the paired tests, which need the paired SD.
- `q_age_precision` (p. 5): age is printed in whole years, so P = 1.0 from the printed means is expected.

## Disagreements with the first reading (not changed)

- `figures.md` gives the reason for leaving out Fig. 1 as "counts are in the text". The Venn region counts (13, 55,
  10, 7) are not in the text. They are now recorded as printed data (see above). The figure needs no reading.
- None of the first reader's judgements were changed (the endotype sizes 28/17, the share-based pooling, the
  choices of what to leave out: LV EF and mass P = 0.33 and 0.77, NT-proBNP, E/e', the segmental endo/epi rows).
