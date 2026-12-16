# Audit of wang2023 (second reading, 2026-12-16)

Checked against the page images (pp. 3-10): every printed value in `data.yaml`, every model
against its printed equation, the added inputs and the open questions. Figures were not re-read.

## Values checked, no change

- h_norm, nu_sheet, w0_noise (p. 3): 2.5 x 10^-3, 0.5, 10^-10 as printed.
- V_1e4, ua_005 (p. 6); eta_004, ta_500 (p. 7, Fig. 4 caption); lam_eq_025, lam_eq_017, K_69e4, K_35e3 (p. 9);
  K_0, K_43e5, K_11e2 (p. 9, Fig. 9 legend); eta_c (p. 6, "~ 10^-4"); V_c (p. 8, "~ 2.5 x 10^-7"): as printed.
- h_exp 25 um, R_exp 20 mm, lc_exp 1 mm (p. 5); delta_fig3 5 mm (p. 6); x0_exp 0.02 m, eta0_exp 3150 Pa s (p. 8);
  V0_exp 1.5 m/s (p. 9): as printed.

## Models checked, no change

- theory_eq26 / theory_eq26_evolution (p. 4, Eqs. 26, 28, 22, 23): prefactor w0^2/(16B) sqrt(eta/pi), exponent
  (2/eta)[(int p)^2/(4Bt) - Kt], + p/h - Vt, as printed. I re-derived the Laplace estimate and agree with
  q_laplace_factor (one peak gives exactly the printed w0^2/(16B); the two peaks k = +-k* give twice that).
- critical_time_eq31 (p. 5, Eq. 31): as printed; I re-derived it from Eq. 29 with p = hVt and it follows exactly.
- critical_time_eq32 (p. 5, Eq. 32): argument 2^(29/4) pi^(3/4) B^2 / (3^(1/2) V^(1/4) eta^(1/4) h^(7/4) w0^3)
  and factor (16 eta B/(3 h^2 V^2))^(1/3), as printed; I re-derived it as the Lambert-W solution of Eq. 31 and it is exact.
- critical_time_scaling_eq33, critical_wavelength_scaling_eq36, critical_wavelength_eq23_30 (p. 5-6): as printed.
- equilibrium_wavelength (p. 4, lambda_eq = 2 pi (B/K)^(1/4)), airy_profile (p. 5), loading_time (p. 7), as printed.
- simulation_mol / simulation_mol_evolution (p. 3, Eqs. 16-18): signs of the D4, D2 and K terms and of Eq. 18 agree
  with the printed equations (and with Eq. 12 differentiated in time).

## Changes

- Added data eta_4e1, eta_4e3, V_1e3, V_1e5 (p. 9, text) and eta_4e2, ua_01 (p. 10, Fig. 10 legend and caption):
  the printed parameters of Fig. 10, which the record did not hold; they are for the figure job if it reads Fig. 10.
- figures.md (Fig. 7 entry): the amplitude of w_eq was transcribed as 2 sqrt(Delta lambda_eq)/pi; p. 4 prints
  A = sqrt(2 Delta lambda_eq)/pi. Corrected the prose (no model uses it).
- Added question q_fig10_claims (p. 9-10): the Section 3 claims about Fig. 10 (lambda reaches 0.17 for K = 3.5 x 10^-3,
  does not reach 0.25 for K = 6.9 x 10^-4, etc.) are not compared until Fig. 10 is read; Fig. 10(a) legend has three
  viscosities, the text names two.

## Disagreements

- None with the first reader's judgements (added inputs ua_added, K_fig5, V_fig9a, eta_fig9b have bases and real
  alternatives; the downward Airy variant is supported by Fig. 3).
