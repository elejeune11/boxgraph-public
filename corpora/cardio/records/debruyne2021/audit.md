# Audit of debruyne2021 (second reading, 2026-12-01)

## Checked, no change needed

- `data.yaml`: checked every value of the article against the page images of pp. 2-7 (Results p. 4; Fig. 2A and 3A/3B legends pp. 5-6; Central Illustration p. 7) and the Supplement examples (pp. 12, 17, 18). Digits, signs and units all match. The minus signs that OCR drops (c_apv_diff −1.12, c_apv_lla −6.01, c_pdpa_lla −0.03, c_mrr_lla −0.99, f1/ci temperatures, f3b r and CI) are entered as the images show them. No transcription error was found.
- Fig. 1 and Central Illustration display values (pp. 4, 7): consistent with the page images at the available resolution. The small Fig. 1 screen text still needs a sharper rendering, as q_display_reading already says.
- Models against the printed equations: rm_rest_eq1 (Eq. 1, p. 2 / p. 13), rm_hyper_eq2 (Eq. 2), mrr_eq3 (Eq. 3, p. 2 / p. 14), mrr_eq4 (Eq. 4, p. 2 / p. 15), mrr_cfr_over_ffr (p. 15), thermo_flow_eq5 (Eq. 5, p. 3 / p. 22) and mrr_doppl_eq4 (p. 23). Each matches the printed symbols, factors and pressure subscripts; the Wood-unit factor 1000 is right. The Central Illustration panel B formula (p. 7) is Eq. 3 with Pd,hyper, as recorded.
- `added.yaml`: q95_added (1.96, alternative 2) has a basis and a real alternative. No other unstated input was found.

## Added

- Models **mrr_eq3a** (Eq. 3a, Suppl. p. 5 = PDF p. 14), **rrr_tmn** and **rrr_cfr** (the RRR definition in both printed forms, Suppl. p. 7 = PDF p. 16), and **mrr_eq3b** (Eq. 3b, PDF p. 16). These are printed equations the record had no model for.
- Quantities `resistance_reserve_ratio` and `mean_transit_time` (for RRR and Tmn, PDF p. 16).
- Runs and comparisons (reproduction) of Eq. 3a against the printed MRR: Fig. 1 (`cmp_f1_mrr_eq3a`, p. 4), Central Illustration (`cmp_ci_mrr_eq3a`, p. 7) and Supplement example B (`cmp_sB_mrr_eq3a`, p. 17).
- Runs of Eq. 3b through RRR (`run_f1_rrr` → `run_f1_mrr_eq3b`, `run_ci_rrr` → `run_ci_mrr_eq3b`), compared with the printed MRR: `cmp_f1_mrr_eq3b` (p. 4), `cmp_ci_mrr_eq3b` (p. 7).
- Approximation comparisons of MRR = CFR/FFR with the displayed MRR: `cmp_f1_mrr_simpl` (p. 4), `cmp_ci_mrr_simpl` (p. 7).
- Stated relations `rel_eq3a_from_eq3` (p. 14) and `rel_rrr_tmn_cfr` (p. 16). The Eq. 3b derivation joins two models, so it is not a single input mapping; a comment in relations.yaml says so. I updated the closing comment of relations.yaml, which had said these models were not written.
- Questions `q_ci_mrr_eq3a_eq3b` (possible_error, p. 7/16): all four printed MRR forms give 2.78 for the Central Illustration, against the displayed 2.62. This supports q_ci_mrr.
- Question `q_saline_pa_equal` (overstated_claim, pp. 3, 15): the paper says Pa,rest = Pa,hyper "generally" holds with saline hyperemia, but its two worked cases show Pa falling by 4% and 10%.
- `rrr_tmn` is not run: the paper prints no transit times. It is linked to rrr_cfr by the stated relation, and it is there so that fearon2003's IMR (Pd × Tmn) can be related to RRR and MRR later. The validator warns that it is never run.

## Disagreements with the first reading (not changed)

- relations.yaml said no model for Eq. 3a/3b or RRR was written "because no number in the paper comes from them". I disagree: Eq. 3a and Eq. 3b are separately boxed printed forms, and run on the printed CFR and pressures they reproduce (or fail to reproduce) the printed MRR. RRR is the index that links MRR to fearon2003's IMR, which the batch asks to relate. I added these models beside the existing ones and changed none of them.
- I found no other disagreement. Leaving out Table 1, the Fig. 3 intercepts and slopes, and the P values is a scope choice, and I left it as it is.
