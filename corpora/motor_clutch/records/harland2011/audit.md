# Audit of harland2011 (second reading, 2026-11-30)

Checked against the page images of PDF pages 3-7 and the text of pages 1-10. No figures were read or rendered.

## Values (data.yaml): no transcription errors found

- Table 1 (p. 5): `kbar` 25 pN/nm, `R_ecm` 1 nm, `ka0` 1 s^-1, `kd0` 1 s^-1, `Nac` 10^3 (the OCR's "103" is 10^3 on the image), `Rc` 20 um, `Nsf_table` 30, `F_sf` 500 pN: all match the image.
- `ell_min` 200 nm (p. 4), `gamma_printed` 1000 Pa^-1, `pmin` 5 x 10^-5 and `pmax` 5 x 10^-4 s^-1 um^-2, `E0_transition` ≈ 6 kPa, `E_6kPa` (p. 5): match, including the exponents' signs.
- `slope_single_sf` 0.68 kPa um^2 s^-1, `E_threshold_model2` ≈ 2.5 kPa (p. 6): match. `E_1kPa`, `gradE_0`, `gradE_10` (p. 7 legends): match the text.
- Table 1's modulus range 10^2-10^4 Pa is still not recorded. The first reader left it out deliberately, so I did not add it. Note that Figs. 3 and 5 run to 20 kPa, beyond that range.

## Models: all match the printed equations

- `adhesion_friction_eq5` (p. 3, Eqs. 3 and 5): b(E) = N_ac kbar [CE/(CE+3kbar)] (k_a/k_d^0) [1/(k_a+k_d^0)] with C = 2 pi R. Matches; units checked (C nm x E Pa = 1e-6 pN/nm).
- `sf_drift_eq10`, `sf_drift_eq11`, `sf_slope_eq11` (p. 4, Eqs. 8, 10, 11): Lambda = (F/2)((k_a+k_d^0)/N_ac)(k_d^0/k_a)(3kbar/C) as printed; the integrand alpha l cos^2(theta)/beta^2 / [1-(alpha l cos theta/2beta)^2] and the prefactor 1/pi match. The unit factor 1e3 (pN/(nm s) x Pa/um x um / Pa^2 = 1e3 um/s) is right.
- Corrected variants (`*_corrected`, 3/C in place of 3kbar/C): I re-derived Eq. 7 from Eqs. 5-6. 1/b(E) = A(1 + 3kbar/(CE)) with A = k_d^0(k_a+k_d^0)/(N_ac kbar k_a), so ½F[1/b(E-) - 1/b(E+)] = (F/2)((k_a+k_d^0)/N_ac)(k_d^0/k_a)(3/C) alpha l/beta^2/(1-(alpha l/2beta)^2). This confirms the first reader's correction and `q_lambda_kbar`.
- `ksf_eq13_14`, `dkac_dE_eq14` (p. 5, Eqs. 13-14): match, including the 1/2 of Eq. 13 and the sign of the exponent.
- `cell_model1_sim`, `cell_model2_sim` (pp. 4-5, Eqs. 12, 15-17, steps i-iv): they follow the stated rules. The settings t_eq = 200 s and t_meas = 50 s are as printed. Adhesions are placed with density proportional to k_ac(E), as in Eq. 17. The added numerical choices are listed in `q_model_rules`.

## Additions

- `E_threshold_fig3` (p. 6, Fig. 3 caption, "Below 3 kPa"): a new datum. It was printed but only mentioned in a question before.
- `cmp_threshold_text_caption` (p. 6): a consistency comparison of the caption's 3 kPa with the text's ≈ 2.5 kPa. It gets no verdict (the text's value is approximate). It also clears the validator's warning that `E_threshold_model2` was never compared.
- `Nsf_below_threshold` (p. 6, "have zero stress fibers at steady state"): a new datum, printed "0" from the word "zero".
- `run_model2_E1_g0` and `cmp_Nsf_model2_E1` (p. 6): model 2 at E = 1 kPa without a gradient, compared with that zero. A direct test run (200 cells, seed 1) gave <N_sf> ≈ 0.58. The printed "0" carries ±0.5, so expect "close" rather than "reproduced". This fits the existing `q_threshold_birth_death`: the birth rate never falls below p_min/2 times the cell area. The comparison has `conditions_ok`, because the printed claim covers every E below the threshold and names no single modulus.
- `q_eq17_normalisation` (p. 5, Eqs. 16-17), kind possible_error: Eq. 17 divides p_ac by K = ∫p_sf, but p_ac = 2 p_sf, so the printed placement density integrates to 2. The record's sampling is unaffected.

## Unstated inputs

- `ell_mean_added` has a basis and two real alternatives (9.05, 20 um). The other unstated choices (step size, n_cells, seeds, the starting fibre number of model 2, the E floor) are settings or run notes with the `choice` question `q_model_rules`. Nothing is missing from `added.yaml`.

## Disagreements with the first reader

- None needing a `reading` question. The printed results the paper claims from its models are now all compared, except those only plotted (Figs. 3-5, `q_figures_pending`), which the figure job will read.
