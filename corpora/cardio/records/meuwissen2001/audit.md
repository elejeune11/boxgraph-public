# Audit of meuwissen2001

Second, independent reading against the page images of PDF pages 1-4 (2026-12-02). Figures were not read here.

## Checked, no change
- All 103 data in `data.yaml` were checked against the page images (Table p. 3; Results p. 2; Abstract p. 1): digits, signs, units and pages all match. The PDF is born-digital, so no exponents were garbled; the only odd item is the printed h-MRv unit, which `q_hmrv_unit` already covers (p. 2, p. 3).
- `ffr_pressure_ratio`, `cfvr_velocity_ratio`, `hmrv`, `rcfr` (p. 2, Methods) match the definitions as printed in words (Pd/Pa, h-APV/baseline APV, Pd/h-APV, CFR target/CFR reference).
- `cohen_kappa_2x2`: the cells match the paper's groups (a = both below = 36, b = group A = 26, c = group B = 15, d = both above = 73; p. 2).
- `count_sum`, `percent_of_lesions`, `ttest_p_*` (p. 2, Statistical Analysis: an unpaired Student's t test) match. `series_stenosis_microvascular` matches the Fig. 2A inset and caption (p. 3).

## Changes (additions; nothing was corrected or removed)
- `p_htn` (p. 2): the printed chi-square P = 0.015 for hypertension was added as a datum. It is not compared because the patient counts are not printed.
- `p_hmrv_B_target_vs_ref` (p. 2): the printed P = 0.048 (h-MRv target vs reference vessel, group B) was added as a datum. It is not compared because it needs per-lesion pairs.
- `adenosine_dose_right`, `adenosine_dose_left` (p. 2) and `nitroglycerin_dose` (p. 1): the protocol doses were added as reported data. The quantities `adenosine_bolus_dose` and `nitroglycerin_dose` were added, plus `coronary_artery` as a condition key.

## New open questions
- `q_aortic_pressure_groups_swapped` (possible_error, p. 2 vs p. 3): the Results give aortic pressure as 100 ± 19 (A) vs 95 ± 12 (B). The Table gives h-MAP as 90.4 ± 12.4 (A) vs 96.5 ± 19.1 (B). The SDs and the order of the means are reversed, as if the groups were swapped in one of the two places.
- `q_htn_denominator` (reading, p. 2): 57% of 15 and 22% of 26 are not whole numbers of lesions, so these shares are per patient. The number of patients per group is not printed, which also leaves open which n the t tests used.

## Disagreements with the first reading (recorded, not changed)
- `q_relations_proposed` (reading): `relations.yaml` holds four relations with provenance `proposed` (to debruyne2021 and fearon2003). The paper states none of them. The reading guide keeps relations.yaml for stated relations only, but the batch instructions ask for cross-paper relations. They are left as entered.

## Validation
`.venv/bin/boxgraph validate corpora/cardio/records/meuwissen2001` returns SOUND with 0 errors and 17 warnings. The warnings are expected:
- runs that mix flow states or groups by design (CFR, rCFR, t tests, kappa);
- printed results that need per-lesion data (r values, the two new P values);
- the series model, which is used only qualitatively.
