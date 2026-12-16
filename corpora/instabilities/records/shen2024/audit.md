# Audit of shen2024

Second, independent reading against the page images and text (pages 1-18). Figures were not read (next job).

## Checked, no change

- Table 1 inputs `nu_table1` (0.49), `mu_s_table1` (0.01 MPa), p. 8: match the page.
- Table 2 rows (`width_table2`, `rg_2065`, `rg_215`, `rg_22`, `gf_cr_*`, `eps_f_cr_*`, `eps_s_cr_*`), p. 11: every digit matches the page; the strains follow from eps = g/(1+g) to the printed four places (checked by hand).
- `eps_cr_mu1` (0.458) and `mu_ratio_wavelength_min` (2.5), p. 8; Fig. 5 labels `mode_rg2`, `mode_rg22`, `mode_rg3`, `minimum_rg*`, p. 9; `rg_biot_2p5_p11` (2.065), p. 11; `mu_ratio_631` (6.31), p. 12; `mu_ratio_transition_fe` (1.753), `gfgs_kink_10` (6.055), `gfgs_kink_2p5` (2.065), p. 14; `rm_transition_uniform` (0.57045), p. 7; `mu_ratio_transition_intro` (1.75), p. 2: all match.
- Eq. 6 in `exact_bifurcation` (p. 3): the code uses W = mu/2 (I1 - 2) - c log J + mu nu/(1 - 2 nu)(log J)^2 with c the printed 2, as printed. The corrected variant changes only the log J coefficient, with stated evidence.
- Eqs. 19-20 (`asym_kh_eq19`), 21-22 (`asym_strain_eq21`), 23 (`asym_strain_eq23`), 24 (`asym_kh_eq24`), 25 with 29-30 (`asym_growth_eq25`), 26-28 (`asym_kh_eq26`), p. 5: every coefficient, power and root matches the page image.
- Consistency checks made while auditing (not added as relations, because the paper does not state them): at r_g = 1, g4* = g4 + a^2 and g5* = g5 + 2ab, where a and b are the first two coefficients of Eq. 21. Eq. 25 at r_g = 1 is therefore exactly Eq. 21 written for g = eps/(1 - eps), to the printed order. At r_g = 1, g2* = g2 and g3* = g3. At nu = 0.5, Eq. 21 gives the three coefficients of Eq. 23 exactly. Eq. 19's r_m coefficient gives -27/20, not the +3/20 of Eq. 24, which confirms `q_eq24_coefficient`.
- `added.yaml` `c_log_printed`: has a basis and alternatives. The choice of 2 MPa is the first reader's judgement, and the conclusion of `q_eq6_log_term` does not depend on it.

## Changes

- Added datum `mode_mu1` (p. 8, "the critical strain of the Biot mode" at mu_f/mu_s = 1), runs `run_mode_mu1` and `run_mode_mu1_corrected`, and comparisons `cmp_mode_mu1` and `cmp_mode_mu1_corrected`. This label is a printed result of Eq. 16 that the record did not yet compare.
- Added question `q_table1_mu_range` (reading, p. 8). Table 1's mu_f range starts at 1.05 mu_s, while 0.458 is printed at mu_f/mu_s = 1, so that value does not come from the Table 1 FE models.

## Validator

SOUND with 0 errors and 10 warnings, all already explained in the record:
- The asymptotic models are never run because they are tested through relations, and no number is printed outside Fig. 3 (`q_figures_not_read`).
- `gf_cr_215` and `gf_cr_22` are not compared (`q_table2_gf_source`).
- `rm_transition_uniform` and `mu_ratio_631` are not compared (`q_weakly_nonlinear`, c1 not printed).

## Disagreements

None with the first reader's judgements. No transcription errors were found.
