# Audit of vogel2005 (second reading)

Checked against the page images of PDF pp. 1-9 and the appendix text, pp. 10-13.

## Values and equations checked, no change needed
- Every value in `data.yaml` matches its page image: `rhoT`, the filter rBVs and the 13.1% (pp. 2, 5, 8); 187/240/77.9% (p. 5); all of Table 1 (p. 5); the six Fig. 3 panels: a, beta, c, A_LV, rBV, MBF_MCE, MBF_PET (p. 6); 12.3%/15.7% and 0.145/0.200 (p. 8). I found no transcription errors in digits, signs or units.
- `mbf_eq2` matches Eq. 2 (p. 2) and Eq. A5 (p. 11) as printed. `rbv_eq_a8` matches Eq. A8 (p. 12) with A = a + c from the Fig. 3 caption (p. 6). `rbv_underestimation` and `success_rate` match their wording (pp. 8, 5).
- `added.yaml` is absent and nothing calls for it: rho_T, the 1/s to 1/min conversion and A = a + c are all stated in the paper.
- The regression lines in the abstract (p. 1) agree with Fig. 4 (p. 7), Fig. 5 (p. 7) and Fig. 6 (p. 8). Like the first reader, I left them out as fits.

## Additions
- `stenosis_range_abstract` (p. 1, "0 to 89") and `stenosis_range_table2` (p. 7, "0 to 86"): data, the consistency comparison `cons_stenosis_range` and the question `q_stenosis_range_mismatch` (possible_error). The same 15 patients have two different printed upper limits.
- `mbf_rest_patients_table2`, `mbf_ado_patients_table2`, `mpr_patients_table2`, `cfvr_patients_table2`, `stenosis_mean_table2` (p. 7, Table 2): the patient cohort statistics, entered as printed. New quantities: `stenosis_severity`, `myocardial_perfusion_reserve`, `coronary_flow_velocity_reserve`.
- `rbv_rest_patients_text`, `rbv_hyper_patients_text` (p. 8): the patients' rBV, 0.124 and 0.132.
- `q_mpr_vs_cfvr_not_compared` (choice, p. 7): MPR and CFVR are different quantities. They are recorded but not compared.

## Disagreements and doubts (questions only, no changes)
- `q_plateau_A_definition` (reading, pp. 3, 6): the Methods derive A from the frames before MBD, while the Fig. 3 caption gives A = a + c. The first reader's use of a + c is kept.
- `q_group2_rest_overestimation` (unstated_input, p. 8): the 11.8% overestimation of group II resting MBF cannot be checked, because group II's resting means are not printed.
- `q_regional_success_counts` (reading, p. 5): the regional success rates match whole-segment counts of the 16-segment model that sum to 187. They are not compared, because the counts per wall and level are not printed.
