# Audit of nam2016 (second reading)

Second, independent reading of the article and Supporting Material against the record. No figures
were rendered or read in this audit.

## Checked, no change

- Eqs. 1-6 (p. 3, page image): `sls_bingham_plasticity`, `sls_norton_hoff_plasticity`, `sls_creep_fit`,
  `burgers_creep_fit`, `norton_hoff_fit` match the printed equations. Eq. 2 creep solution
  (sigma0/mu2 + sigma0/mu1 (1 - exp(-mu1 t/eta1))) and Eq. 3 creep solution (plus sigma0 t/eta2) checked
  by hand. Eq. 5 is entered as printed, (1 - sigma_y/|sigma|)(sigma/eta)^N, with eta inside the power;
  the dimensional problem is already `q_eq5_dimension`. The reduction D = 1/(1 + B sigma^(1-N)) in
  `norton_hoff_fit` follows from Eqs. 1, 5, 6 with sigma_y = 0.
- `foi_random_network` (p. 4): (1/pi) int_0^pi |cos theta| d theta, as printed.
- Supp. Table S1 (p. 25, page image): all 32 entries of `tS1_*` match the page (stresses, strains in %,
  degrees of plasticity, including "0.03" for fibrin at 60 Pa without a trailing zero).
- `foi_random_p4`, `foi_random_p8`, `foi_random_fig8` (pp. 4, 8, 9): "≈ 0.637" / "~0.637" as printed.
- `sigma_y_zero` (p. 7): printed as "negligible or 0"; the reader's recording as 0 is noted on the datum.
- `added.yaml`: every placeholder has a basis and alternatives spanning orders of magnitude; with
  sigma_y = 0 none can change the Fig. 6D verdict.
- No transcription error was found; nothing was corrected.

## Added

- `foi_random_figS5`, `foi_random_figS6`, `foi_random_figS7` (pp. 20, 21, 22): the random-network FOI
  "~ 0.637" printed again in the Supp. Fig. S5-S7 captions, with comparisons `cmp_foi_figS5`,
  `cmp_foi_figS6`, `cmp_foi_figS7` against `foi_pred` (approximate, so no verdict expected).
- `remodeling_plasticity_p9` (p. 9): measured plasticity of remodeling, "0.82 ± 0.04" (Eq. 7), with a new
  quantity `remodeling_plasticity`. The first reader left it out because it rests on unprinted image
  data; it is a printed measurement, so it is recorded as measured, with no model.
- `foi_prelysis_adjacent_p9` ("~0.68") and `foi_prelysis_actin_p9` ("0.95", "as high as") (p. 9): measured
  FOI before lysis.
- `q_stress_range_tableS1` (unexplained_difference, pp. 3, 5, 25): the stated stress range "1 to 100 Pa" /
  "up to 100 Pa" does not cover the 0.5, 130, 200 and 400 Pa tests of Table S1.
- `q_remodeling_plasticity_error` (unstated_input, p. 9): the ± of 0.82 ± 0.04 is not defined (SD or SEM, n).

## Disagreements

- None with the first reader's judgements. Not entered by either reading: the Spearman correlation 0.948
  of Fig. 8E (p. 9), printed only inside the figure, and the creep times of Fig. 4 (p. 6: 3600, 1200,
  300 s), which identify curves rather than results.
