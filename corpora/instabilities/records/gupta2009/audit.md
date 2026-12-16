# Audit of gupta2009 (second reading)

Second, independent reading of Gupta et al. 2009 (PDF pp. 1-9) against the record, 2026-12-16.
Figures were not read (left to the figure job).

## Values (data.yaml)

- Checked every datum against the page images: Table 2 (p. 6), Table 3 (p. 6), Tables 4-6 (p. 7),
  Tables 7, 8, 10, 11 (p. 8), nu = 0.3 (p. 5), a/r = 1 and 32 elements (pp. 6-7). All digits, signs
  and trailing zeros match the printed tables; no exponents are involved. No transcription errors
  found; nothing changed.
- `lamNL_HG2_cubic` (p. 7, Table 4): all four entries are printed 3.7012, including 2 elements:
  checked on the image, recorded correctly.
- `hist_*` (p. 8, Tables 7-8): the printed iteration numbers skip 3 and the H-G2 columns stop at 6;
  recorded as printed.
- `bR_sh_CG1` / `bI_sh_CG1` (p. 8, Table 10): beta = 100 entries differ (2.9165 vs 2.9164) on the
  page as well; recorded correctly.

## Models

- `fe_slender` (p. 3, Eq. 6): the matrix [1/r^2, w'/2r^2, 0; w'/2r^2, u'/2r^2 + w'^2/2r^2, 0; 0, 0, 1]
  over (u', w', w'') with factor EI, and [g_e] from Eq. 7, match the printed equations and the code.
- `fe_shear` (p. 5, Eq. 21): the 4x4 matrix over (theta, theta', u', w') with factor EI/2, entries
  k/((1+nu)r^2), 2, 2/r^2, w'/r^2 and u'/r^2 + (w')^2/r^2 + k/((1+nu)r^2), matches the code.
- Boundary conditions of Tables 1 and 9 (pp. 4, 8) match `BC_SLENDER` and `BC_SHEAR` in
  `fe_slender/model.py`, C-G1 shear as printed (the theta(0) = 0 variants are labelled as such).
- `intuitive_slender`, `intuitive_shear` (p. 4, Eq. 16): lambda_Ta = L/(2 r^2) int (w')^2 dx with
  L = 1 matches the code; Eqs. 17-19 match.
- `timoshenko_shear`: reconstructed, marked as such; not a printed equation. No change.
- No model changed.

## Coverage, added inputs, questions

- Every printed result of Tables 2-8, 10 and 11 is already compared; no comparison added.
- `kappa_added` (p. 5): k = 5/6 is printed; entered as a decimal with a basis and an alternative.
  No disagreement.
- Added question `q_eq15_dimension` (p. 4, Eq. 15): the printed Eq. 15 lacks the factor L^2 on its
  right-hand side; the record uses Eq. 16, so no verdict depends on it.
- Added question `q_iter_critical_claim` (p. 7, text): the claim that H-G1 and H-H are the most
  critical for iteration count holds only among the three boundary conditions of Tables 7-8; Tables
  3-4 print 13 (C-G1) and 10 (C-H) iterations.
- The first reader's existing questions (q_tol_kind, q_iter_numbering, q_cg1_oscillation, q_a_r_fit,
  q_table9_cg1, q_eq10_vector, q_ref5_values, q_ansys_claim, q_linear_u_b, q_center_vs_max) were
  checked against the pages and agree with my reading; no disagreement to record.
