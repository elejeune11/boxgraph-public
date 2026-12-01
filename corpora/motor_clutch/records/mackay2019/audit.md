# Audit of mackay2019 (second reading)

Checked against the page images: pp. 4, 6, 7, 10, 21-23, 25-28; p. 11 against its text file.

## Values (data.yaml)

- No transcription errors found. Checked every value of Table S1 (p. 26), Table S2 (p. 27), Table S3 and its
  footnote (p. 28), the parameter-estimation text (pp. 25, 27), Eq. S15 (p. 23), the footprint and packing
  values (p. 6), sigma_c (p. 10) and the Fig. 6 ligand densities (p. 11): digits, signs, exponents and units
  match the pages.
- Table S1 prints the unit of Iin as "um2" (p. 26): the first reader's per-um^2 reading is already a question
  (q_unit_Iin); agreed.
- Table S1 cites refs. (3, 29) for E (p. 26); the datum E_enrich names only ref-S3. Not changed (one of the
  two cited sources is named).

## Models

- Checked against the printed equations, no errors: Eq. 2 (p. 6), Eq. 3 and its definitions of C^_I, Gamma,
  omega, phi (p. 7), beta (p. 22, below Eq. S9), Eq. 1a (p. 4, basis of stress_critical), A0 and A^inf
  (pp. 4, 6), S6 footnote (pp. 21, 28), S13 (p. 23), S14, the Lambert-W d, S15 (p. 23), S20, S21 (p. 25),
  S26-S29 (p. 26), S30 (p. 27). steady_area_eq3 is the printed form; the correction is only in the variant.
- stress_critical: re-derived its quadratic from Eq. 1a = 0 with S8-S9; it is correct, and its root is the
  corrected Eq. 3, not the printed one. Disagreement on what cmp_sigma_c tests, recorded as
  q_sigma_c_uses_corrected_steady_state (p. 10).

## Added (new results compared)

- New model kbind_s23 (Eq. S23, p. 25: Kbind = E/Kin - 1), runs run_kbind_s23 (tabulated Kin) and
  run_kbind_s23_chain (Kin from Eq. S26), comparisons cmp_Kbind_s23 and cmp_Kbind_s23_chain against Table S3
  Kbind = 8.81 (p. 28). Direct test: 8.836 and 8.815. Question q_kbind_s23_vs_s28.
- New datum CI_text (p. 6, "C_I = 1844 um^-2" in the main text) and comparison cmp_CI_text with CI_pred
  (Eq. S20 chained on Eq. S21: 1844.4).

## Questions added

- q_A2_label (p. 26): the text says "A2 ≈ 2.7 × 10^-3 um^2" where Table S1 and the equations need A3.
- q_s15_capital_F (p. 23): Eq. S15 prints F in the first exponent and f in the second.
- q_sigma_c_uses_corrected_steady_state (p. 10): see Models.
- q_kbind_s23_vs_s28 (p. 25): see Added.

## Judgements of the first reader left as they are

- Kbind0_figs = 8.81 (added, alternatives 3.87 and 40.25) and CI_limit = 10^9 um^-2: bases and alternatives
  are real; agreed.
- delta_from_frap marked reconstructed (formula not printed, p. 25); agreed.
- Fig. 7 stochastic simulations and the conditional expectation analysis left out (q_stochastic_not_rerun);
  agreed. The main-text limit A-bar* (p. 7, Kbind -> infinity) has no printed value and is not modelled;
  it is the beta -> infinity limit of Eq. 3 and agrees with the printed Eq. 3 in that limit.
- Figures are not read here (next job).
