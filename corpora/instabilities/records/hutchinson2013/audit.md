# Audit of hutchinson2013

Second, independent reading against the page images (pp. 2-17). I made no transcription
corrections and found nothing to correct; I added three open questions.

## Checked, no change

- `table1_C111` ... `table1_C212` (p. 5): all 90 entries and the 15 r values match the page image
  digit for digit, signs included, and the column order is right (C111, C122, C112, C211, C222, C212).
- `r_biot_printed` (p. 5), `r_biot_p11` (p. 11): 3.383, matching the page. `r_crease` (p. 5): 2.38, refs [11,12].
- `eps_crease_printed` 0.35 and `eps_biot_printed` 0.458 (p. 11): match the page.
- `boundary_no_prestretch` 1.73 and `r0S_none` (p. 11): match the page ("unstable only for λ3μF/μS < 1.73").
- `r0S_1`, `r0S_2` (p. 10), and added `r0S_05`, `r0S_15`: they match the labels 1/2, 1, 3/2, 2 of Figs. 5, 6 and 9.
- `biot_condition` (p. 5): the root of 1 + r + 3r² − r³ = 0, as printed.
- `film_strain_from_ratio` (p. 9): r_F = 1/(1 − ε)² of Eq. 4.1, inverted.
- `substrate_coefficients_A3` (pp. 3, 14): checked against Eqs. 2.4-2.7 and A1 (f, g, q, c1, c2), including
  the signs of the nonlinear terms and of the tractions (2.7). Matches.
- `substrate_K_eq2_17` (p. 6): both K expressions and D̄22 match the printed (2.17) exactly
  (case 2 with D12/D22 multiplying D111, D112, D122, as printed). D_ab matches (2.12).
- `substrate_K_signfix`, `substrate_K_case2_D11`, `substrate_K_case2_derived`: variants with
  `variant_of` and stated evidence. The printed model is kept. No change.
- `bilayer_postbifurcation_A10` (pp. 15-17): the 6×6 matrix M matches the page entry by entry; A6
  fields; (A9) right-hand sides (with q for the printed h, already in question q_A9_h_for_q); the
  traction-free and interface conditions; G0, H0; F_A, F_B; b and û2^(2). All as printed.
- `bilayer_b_half`: a variant with evidence (p. 10, b "only slightly below unity"). No change.
- `added.yaml`: only `r0S_05` and `r0S_15`, decimal forms of the printed fractions 1/2 and 3/2;
  they are not assumptions, so they need no alternatives.
- `references.yaml`: all 24 references, as printed on pp. 17-18.

## Added questions

- `q_A10_second_term` (p. 16, possible_error): in the explicit third derivative, the term
  λ1Q^(2)(U11 U22 U12 U21) is printed with no operator between the pairs, a quartic product,
  where the same page says Φ has no quartic terms. It should presumably be U11U22 − U12U21. The models
  use the reduced F_B, so their outputs do not change. This adds to q_b_factor.
- `q_conclusion_eps_01` (p. 13, overstated_claim): "for μR < 0.1 the compressive strain in the film
  at bifurcation is less than 0.1". At μR = 0.1 the record's bilayer model gives ε_C a little above
  0.1 for all four r0S (I ran this during the audit; nothing computed is written into the record).
- `q_fig8_not_compared` (p. 12, reading): disagreement with the first reader's choice to leave
  Fig. 8 out. The boundary model already outputs rF_C and rS_C, and Fig. 8 carries the p. 11 claim
  about r_S exceeding r_crease. By eye, its Biot mark sits nearer 3.3 than 3.383. Left for the figure job.

## Not added

- Eq. 3.1-3.2 (p. 8): the first reader left these out on purpose (q_eq31_not_compared; checked in
  cao2012). I agree.
- Word-level thresholds ("less than about 5", "λ3μF/μS < 10", "0.2 < μR < 0.5"): approximate, with no
  verdict possible. The thresholds agree with the printed boundary of Fig. 7(b) (at most about 4.2).
