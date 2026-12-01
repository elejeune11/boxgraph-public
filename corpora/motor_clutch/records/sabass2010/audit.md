# Audit of sabass2010 (second reading, 2026-11-29)

Figures were not re-read. The figure job reads them from the PDF.

## Checked, no change
- All printed values in `data.yaml` match the page images (pp. 6, 7, 8, 10) in digits, sign, exponent and unit: kappa_est, xb_est, r_est, kminus_est, K_vol_printed, Kk_bulk, inv_theta, phi_low/phi_high, kplus_inactive_printed, xi_est, eta_cortex, L_fiber, d_fiber, xi_drag_printed, F/v/xi reference values (p. 7), v_typical, v_star_printed, xi_star_printed, vstar_kzero_printed (≈ 2.568, p. 8), v_max_traction, r_discussion, kratio_printed (p. 10), the figure parameters in the Fig. 2–4 captions and legends (pp. 7–9).
- Models checked against the printed equations: mf_friction and mf_friction_dim (Eqs. 11–13, p. 6, with Gamma_{eps-}(0) read as E1, as in q_gamma_notation), eq14_weak (Eq. 14, p. 6), eq15_vmax (Eq. 15, p. 8), mf_driving_force (Eq. 10, p. 6), slider_sim (Eq. 1 and the between-event propagation, p. 4), rescaling / to_dimensionless (p. 7), reactive_compliance (p. 4). Each matches what is printed.

## Changes
- **kplus_estimate** (p. 6): **transcription/unit error fixed.** The model took 1/theta as a length (`nm`, from the sentence '1/theta ≈ 10^-4 nm'). Its declared units then gave nm^2/s, not the declared 1/s. The evaluated line prints the factor as '10^-4 nm^-1'. The port `inv_theta` is now quantity `dimension_conversion_factor` (1/[length], new in quantities.yaml) in 1/nm. The numbers are unchanged.
- **inv_theta_formula** (p. 6): new datum, '10^-4' nm^-1 as printed in the evaluated k+ line. run_kplus_low and run_kplus_high now use it. The datum inv_theta ('10^-4 nm') is kept as printed.
- **q_theta_unit** (p. 6): new `possible_error` question on the paper's two units for 1/theta (nm in the text, nm^-1 in the formula).
- **v_lamellipodium, FD_lam_low, FD_lam_high** (p. 6): new data: 'up to 100 nm s^-1' and 'F_D ≈ 5–100 pN', the inputs behind the printed 'xi on the order of 1 pN s nm^-1'.
- **free_sliding_xi** (p. 3/4 'v = F_D/xi'): new model (from words). New runs run_xi_free_low and run_xi_free_high, and new comparisons cmp_xi_free_low and cmp_xi_free_high against xi_est. These get no verdict, because xi_est is printed as 'of order 1'.
- **q_xi_free_sliding** (p. 6): new `reading` question saying that the xi estimate is read as F_D/v.

## Disagreements and remarks (no change)
- runs.yaml notes say '5 seeds' while settings give `seed: 1`. This is consistent: the engine replicates stochastic runs over 5 seeds by default.
- The first reader's slender_drag reconstruction (2 pi eta L/ln(L/d) ≈ 0.5 pN s/nm against the printed 'about 0.6') and the K_bulk 1.7 nm^3 factor (q_kplus_bulk_factor) are judgements. I agree they are recorded as open questions and did not change them.
- vstar_kzero_printed ≈ 2.568 against the computed ≈ 2.586 (q_vmax_kzero_digits): I confirmed on the page image (p. 8) that the printed digits are 2.568.
