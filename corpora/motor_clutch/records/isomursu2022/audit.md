# Audit of isomursu2022 (second reading, 2026-12-01)

Checked against the page images: pp. 5, 6, 8, 13, 43-46, 50, 51, plus text of pp. 1-4, 7, 11, 12, 41, 47, 48.

## Values checked, no transcription errors found

- Supplementary Table 2 (p. 50): every CMS parameter (Nm_high, Nc, Atot, vp_star, kmod_star, kcap, lin, lmin, kcell, nccell, ks_range_table2, nm_star, Fm, vm_star, nc_star, kon, koff_star, kc, Fb) matches the page, including which rows are marked "Adjusted" (ks, kc) and the "(4,000‒)10,000" of Nm.
- Supplementary Table 1 (p. 50): all five rows (V_AA_*, V_bis_*, V_PBS_*, AA_*, bis_*) and the modulus column of E_table1 match.
- Supplementary Table 3 (p. 51): all growth-cone parameters (gc_*) match, including 10^-2 to 10^2 pN/nm for ks,1 and ks,2 and kon = 0.3 s^-1.
- p. 44-46: koff_cap (100 s^-1), dy_gradient (30 µm), dy_plateau (60 µm), region_180_si, Nm_low (4,000), kc_text (8 pN/nm), and the gradient ranges 10-100, 0.3-3, 100-300 and 10-30 pN/nm match.
- p. 5-8: ks_threshold_fig3e (55), Nm_6500 and Nm_7500 (Fig. 4 legend), opt_fold_text ("threefold", p. 7), fa_median_ctrl/tln (0.85, 0.45 µm²) and force_median_ctrl/tln (198.4, 186.7 nN) match.
- p. 11-13 and 41: E_grad_soft/stiff, E_photo_stiff/soft, E_photo_design_initial/final, d_bead, nu_gel, rho_bead, E_fe_soft/stiff, nu_fe, F_fe, a_fe match.

## Models checked against the printed equations

- off_rate_s1 (Eq. S1, p. 43), flow_rate_s2 (Eqs. S2-S3, p. 44), polymerization_s4 (Eq. S4, p. 44) and nucleation_s5 (Eq. S5, p. 44, linear in Afree/Atot as printed) are the printed equations.
- stiffness_profile_s6_s9 (Eqs. S6-S9, p. 45): the domains, the factor 4 in the erf arguments and the S9 argument (y − Δy_gradient − Δy_plateau) match. The period 2Δg + 2Δp = 180 µm agrees with the axis of Fig. 3b (0, 90, 180, 270 µm, p. 5).
- hertz_depth_eq1 and hertz_modulus_eq2 (Eqs. 1-2, p. 13) match, including 3(1−ν²)f / (4R^1/2 δ^3/2); the unit factor (µN/µm² = 10^3 kPa) is right.
- dilution_table1 reproduces Table 1 when the stocks are taken as 40% and 2% (p. 11).
- Cross-record notes verified against bangasser2017's data.yaml: its kc is 0.8 pN/nm and its nc,cell is 10 (low set) and 100 (high set), as the notes on kc and q_nccell say.

## Additions

- fe_block_x, fe_block_y, fe_block_z (p. 13): the finite element block sides 120 × 60 × 20 µm were not recorded, although the record declared the quantity block_length.
- gc_opt_soft_si (p. 47) and gc_opt_soft_main (p. 7): the growth-cone model's printed result (traction maximal for a soft end of 0.01-0.1 pN/nm) was mentioned only in the gc_model note. Both are recorded as predicted; there is no comparison because gc_model is not runnable.
- q_cms_duration (reading, p. 5): cms_hetero's setting t_sim_h = 16 does not cover Fig. 3f, which runs to 18 h, or the 14 h FMI runs.
- q_fig3_nm (unstated_input, p. 50): the motor number of the Fig. 3 and Supplementary Fig. 9 gradient simulations is not stated.

## Disagreements and comments (no change made)

- y_center_added (p. 45) has no alternatives, so the validator warns. I agree with the reader's value: the 55 pN/nm threshold is the midpoint of S7 by symmetry, so no alternative y would test anything. Left as is.
- cmp_opt_fold / q_fold_which_nm (p. 6): Fig. 4a supports the reader's choice of 6,500. The 7,500 curve peaks at the same grid point (3 pN/nm) as 10,000, so only 6,500 (peak at 10 pN/nm) shows a shift of about threefold. No change.
- None of the printed values or equations I checked differ from the page, so no corrections were made.
