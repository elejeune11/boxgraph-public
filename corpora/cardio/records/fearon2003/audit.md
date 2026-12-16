# Audit of fearon2003 (second reading, 2026-12-01)

## Checked, no change
- data.yaml, all Table values (IMR and TMR means and SDs, p. 2): match the page image digit for digit.
- data.yaml, n_normal_present 16, n_normal_absent 19, n_abnormal_present 11, n_abnormal_absent 15 (p. 2), n_total 61 (p. 1): match.
- data.yaml, % changes 159±105, 147±66, 150±67, 166±89, 173±115, 141±68 (p. 2) and r = 0.54, 0.60, 0.75 (p. 2), 0.87 (p. 3): match.
- data.yaml, cfr_baseline 2.8±0.7, cfr_stenosis 2.1±0.9, cfr_disrupted 1.4±0.5, cfr_disrupted_stenosis 1.3±0.4 (p. 3), ffr_stenosis 0.67±0.14, tmn_variability 14±9, stenosis_resting_pd_target 90 (p. 2): match.
- models imr (IMR = Pd x Tmn, p. 2), tmr (Pd / Q, p. 2), cfr_flow (hyperemic / resting flow, p. 2), cfr_thermo (resting / hyperemic Tmn, p. 1): match the printed definitions; units as declared. The PDF text is a clean text layer, not OCR, so no exponent problems.
- Pooling, count and ratio models: the arithmetic is right (pooled sample SD with n - 1).
- added.yaml n_pct_absent_added, n_pct_present_added: basis and alternatives present; not changed.

## Changes (additions)
- Added data p_imr_total 0.002, p_imr_absent 0.01, p_imr_present "<0.03", p_tmr_total 0.0001, p_tmr_absent 0.005, p_tmr_present "<0.001" (Table, p. 2): printed results not yet recorded.
- Added quantity p_value.
- Added models ttest_p_imr and ttest_p_tmr (unpaired, pooled-variance, two-sided Student's t test from summary statistics; "Mean values were compared with Student's t test", p. 2, from_words).
- Added runs run_p_imr_total/absent/present, run_p_tmr_total/absent/present and comparisons cmp_p_* (purpose reproduction). By hand, the IMR total-group test gives t ≈ 3.3 with df 59, P ≈ 0.002, matching the printed P.
- Added inputs n_normal_total_added (35 = 19 + 16) and n_abnormal_total_added (26 = 15 + 11) (p. 2), alternatives 9 (one value per pig), for the total-group tests.
- Added question q_ttest_form (choice, p. 2): which test produced each Table P (unpaired, paired, Welch, Bonferroni, per pig) is not stated.
- Added question q_cfr_n (unstated_input, p. 3): the CFR P values cannot be recomputed because the n per CFR group is not printed.

## Disagreements with the first reading
- None that call for a `reading` question. The first reader's interpretation of "% change" as percent of baseline (q_pct_meaning) agrees with Fig. 2 (p. 3), where all bars stand near 150%, not near 50%.
