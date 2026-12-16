# Audit of mackinnon1991

Second, independent reading against the page images (PDF pp. 1-4). Figures were not read (left to the next job).

## Checked, no change

- data.yaml: every value checked against the page images. Fig. 1 legend constants 3.7, 6, 12, 19, 1,020 nM; 250-fold (p. 2); Table 1 (0.9, 0.49 ± 0.012, 3.8 ± 0.3; 0.8, 0.32 ± 0.024, 3.7 ± 0.3), 400 nM and U_mut = 0.73 ± 0.01 (p. 2); Fig. 3a legend n = 4, f_mut = 0.9, K_n = 1,020 nM, K_(n-2) = K_(n-1) = 19 nM, n = 3, 4, 5, "> 0.99" (p. 3); 12- and 9-subunit, K_i = 16 nM, 19 nM (p. 4). All digits, units and pages agree; no transcription error found.
- The printed uncertainties of Table 1 (± 0.3) follow from propagating the printed s.e.m. of U_mix and U_mut through the Eq. 5 left side (0.27 and 0.34); noted only, no comparison added (the paper does not say it propagated them).
- Models: Eq. 1, Eq. 2 (F_i = C(n,i) f_mut^i f_wt^(n-i)), Eq. 3, Eq. 4, Eq. 5 (both sides) and the Fig. 3a legend's R (i = n-2 to n-1) are entered as printed on pp. 2-4. Eq. 5 has no leading minus on the image, as q_eq5_sign_ocr already says.
- Models from words (inhibition_ratio, hybrid_fourfold, stoichiometry_two_weak) match the text of pp. 2 and 4.
- added.yaml is empty; the only unstated element, f_wt = 1 - f_mut, is recorded as the choice question q_fwt_definition. No other unstated input feeds a model.
- Printed results from models: all scalar results the paper derives (Table 1, 12 and 9, tail sums, 16 nM, 250-fold) are compared. The likelihood ratios (30, 10^5, p. 3) stay out, as q_likelihood_ratios explains; I agree.

## Changes

- questions.yaml, added q_Umut_25nM_computed (p. 3, Fig. 3b legend): U_mut at 25 nM was calculated from K_n = 1,020 nM, not measured, so that Fig. 3b point is part model. For the figure-reading job.

## Disagreements

- None.
