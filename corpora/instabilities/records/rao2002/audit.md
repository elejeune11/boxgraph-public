# Audit of rao2002 (second reading)

Auditor: boxgraph-auditor, 2026-12-16. Page images pp. 1-3 checked; the
unrelated note at the top of p. 1 (Brazier moment) is ignored, as in the record.

## Values (data.yaml): no transcription errors found
- gamma_pp_present, gamma_cc_present, gamma_pc_present (p. 2, Table 1): 0.25, 0.0625, 0.1504 match the image. 0.1504 also matches Eq. 20 (p. 3).
- lamL_pc_present (p. 2, Eq. 18 and Table 1): 20.3474 matches.
- lamTa_pc_present (p. 2, Eq. 19): 3.06135 matches.
- lamL_pp_fe, lamL_cc_fe, lamL_pc_fe (p. 2, Table 1): 9.8699, 39.4985, 20.2322 match.
- gamma_pp_fe, gamma_cc_fe, gamma_pc_fe, gamma_pp_rr (p. 2, Table 1): 0.25, 0.0624, 0.1480, 0.25 match.

## Models: they match the equations as printed
- intuitive_pp (p. 2, Eqs. 5, 7-11): w = a sin(pi x/L), lambda_L = pi^2. Eq. 5 with prefactor L/(2r^2) becomes (a/r)^2 (1/2) int phi'^2 dxi. Correct.
- intuitive_cc (p. 2, Eqs. 12-15): w = (a/2)[1 - cos(2 pi x/L)], lambda_L = 4 pi^2. Correct.
- intuitive_pc (p. 2, Eqs. 16-19; p. 3, Eq. 20): the polynomials xi/2 - 3xi^3/2 + xi^4 and xi - 2xi^3 + xi^5 match the image. The model gives lambda_L = 20.347429 and lambda_Ta = 3.0613255.
- rayleigh_ritz_pp (p. 2, Eqs. 1-4): U, W and the shapes of w and u match. The minimisation is done correctly (gamma = 1/4).

## Coverage
- Every printed number the method produces is compared. The closed forms pi^2, 4 pi^2 (Eqs. 9, 13, Table 1) and pi^2/4 (Eqs. 10, 14) are not numeric printed values. The first reader left them out, and I agree. The coefficients of Eqs. 11, 15 and 20 repeat Table 1 and are recorded once. That is the first reader's choice, and I leave it.
- Added inputs: a_over_r_rr has a basis and alternatives. Nothing else is unstated.

## Added and disagreements
- Added question q_pc_amplitude_definition (kind reading, p. 3). The pinned-clamped shape is asymmetric, with its largest deflection near x/L = 0.4. Normalising there gives gamma of about 0.129 instead of 0.1505. The paper uses the central deflection, and the record follows it. This matters for cross-paper checks and for the finite-element gamma of Ref. 3.
- A minor point, not changed: the text before Eq. 18 (p. 2) names "the critical load parameter lambda_cr", but Eq. 18 prints lambda_L. The record reads it as lambda_L, which is consistent with Table 1.
- No other disagreements with the first reader.
