# Audit of nickander2020

A second, independent reading of the paper (PDF pp. 1-9) against the record, from the page images. Figures were not
read: that is left to the figure pass.

## Values checked, no change

- `data.yaml`, every datum checked against the page image: Table 1 (p. 3, all 17 rows, mean and SD for All, Females
  and Males); Table 2 (p. 5, HR, RPP, change in RPP, MPR and p values); Results text on perfusion (p. 3), ECV, MBV
  and the rest-to-stress increases (p. 4); Abstract coefficients (p. 1); Table 3 rest coefficients (p. 6); the
  Discussion's restatement of rest perfusion (p. 6). Digits, signs, units and pages all match what is printed.
  No transcription error found. The minus signs of the Abstract betas (-0.31, -0.37, -0.33, -0.48) are as printed
  on p. 1, including the MBV beta -0.37 that Table 3 prints as 0.37 (already `q_mbv_beta_sign`).
- `global_thickness` (p. 3): matches the printed GT = 0.05 + 1.60 * LVM^0.84 * LVEDV^-0.49.
- `bsa_dubois`: not printed in the paper, correctly marked reconstructed.
- `pool_*`, `ttest_*`: correct formulas for pooling two groups and for Student/Welch t tests from summaries.
- `added.yaml` is empty; no model needs an unstated input that the record does not take from the paper.
- Recomputed all 25 pooled means and SDs: every row pools within rounding except stress MBV (already
  `q_mbv_stress_all`) and rest RPP (new, below).

## Added

- `q_rpp_rest_pool` (p. 5, Table 2), unexplained_difference: the rest RPP of all volunteers (7815) is not the
  n-weighted mean of the female and male means (7816.9) even with their rounding; also notes the repeated SD 2266.

## Disagreements (recorded as questions, nothing changed)

- `q_audit_coronary_sinus` (p. 6): the Discussion's claim that ref. 34's coronary sinus rest perfusion 1.0 +- 0.1
  ml/min/g "corresponds closely" to this study's 0.9 +- 0.2 could be recorded and tested as a validation
  comparison; the first reader left literature values out by choice.
- `q_audit_definitions` (pp. 3, 5): `perfusion_reserve`, `stroke_volume`, `ejection_fraction`, `rpp_change` are
  marked from_words, but the paper only names the abbreviations and does not state the definitions. Also notes
  for the cross-paper job that kellman2017 now has `flow_reserve`, the same definition as `perfusion_reserve`;
  the relation is not stated by this paper, so `relations.yaml` stays empty.

## Printed results not compared, and why they stay so

- The sex-difference p values printed as "p < 0.01" / "p < 0.001" (pp. 1, 3, 4) carry no precision and would get no
  verdict; recomputed by hand from the summaries they are consistent (e.g. rest perfusion p = 0.009, rest ECV,
  stress perfusion and stress MBV far below 0.01).
- Table 3 coefficients other than those quoted in the Abstract, and the Fig. 4 line ECV = 1.1 x MBV + 17 with
  R2 = 0.35: they need subject data. For the figure pass: a regression of ECV on MBV with slope 1.1 and R2 = 0.35
  implies a plotted MBV-on-ECV line of slope about 0.35/1.1 = 0.32, which the dotted line in Fig. 4 can check.
