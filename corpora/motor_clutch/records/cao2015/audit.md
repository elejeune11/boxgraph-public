# Audit of cao2015 (second reading, 2026-11-30)

Checked against the page images: pp. 3-8 (Eqs. 3-14, Table 1, Figs. 2-4 and their tables), p. 15 (Eq. S1), pp. 18-19
(SI quantitative comparison, uniform-load equations). No figures were read and no pages were rendered.

## Checked, no change

- data.yaml, Table 1 (p. 5): kc 5, kp 1, dc ~100, f0 ~100, ka ~50 pN/nm, kN 10-50, Delta mu0 10-250 kBT, ks ~1-100 pN/nm all match the page; source-column notes (108 nm, 0-200 pN, 43.7-65.3 pN/nm) match.
- beta_text 0.8 and nu_text 0.5 (p. 4) match.
- ks_fig2a_10/25/50 (p. 6): legend of Fig. 2A reads 10, 25, 50 pN/nm.
- E_stiff_ecm ~7.5, E_soft_ecm 5, Lmesh_low/high 5 and 15 um (p. 18); ks_* 25-75 and 37.5-112.5 pN/nm, Lst_* 1.8-5.2 (median 3.5) and 2.7-7.8 (median 5.25) um, L_*_measured_si 3.5 and 5.1 um (p. 19) match. SI ref. 9 is main ref. 53 (Goetz 2011), so from_source ref-53 is right.
- Lst_stiff_main / Lst_soft_main 5.25 and 3.5, L_stiff_measured_main ~5.1, 45.87 % and 18.82 % (p. 7) match.
- Fig. 4B/4C table means and CIs (p. 8): 3.549, 5.177, 3.260-3.839, 4.776-5.578, 1.615, 1.919 confirmed as far as the image resolution allows, and each mean is the midpoint of its CI; 5.177/3.549 - 1 = 45.87 % and 1.919/1.615 - 1 = 18.82 %.
- Lnu_paa16 ~0.02 and Lst_paa16 ~2 um at 16 kPa shear modulus (p. 8) match.
- r_collagen ~50 nm, l_collagen ~30 um, E_collagen ~300 MPa, Fcr_text 16 pN (p. 15) match; Eq. S1 with a solid circular section and K = 1 gives 16.1 pN.
- displacement_eq4 (p. 3): both lines of Eq. 4 match the printed signs and factors (+csch in up, -csch in us, the same tail term); Lc of Eq. 5 matches. Eq. 4 at x = L reproduces Eq. 7 term by term.
- displacement_eq7 / keff_eq6_7 (p. 3): match Eq. 7 and Eq. 6. With Table 1's kc, kp, dc they give keff about 2.0, 0.77, 0.32 pN/nm (ks 10) at L = 0.1, 1, 3 um, in line with Fig. 2A.
- actin_force_eq11 (p. 4): matches Eq. 11, and Eq. 11 follows from Eqs. 6, 9, 10 as printed.
- stable_critical_size, implied_barrier, stable_size_same_threshold: Eqs. 12-14 (p. 4) as printed (Delta mu = 2 Delta mu0 - fa dc, J = -D Delta mu); the reduction to one threshold keff* holds because fa rises monotonically with keff.
- continuum_eq8 (p. 4) and uniform_load_s (p. 19): equations match the page; not runnable as the first reader said.
- ks_from_modulus (p. 19): ks ≈ E Lmesh as printed; 1 kPa x 1 um = 1 pN/nm.
- added.yaml: kN_added, T_added, Lmesh_mid_added, K_buckling_added, ks_fig3b_added each have a basis and real alternatives.

## Changes

- Added data E_soft_range_text ("2 to 5" kPa) and E_stiff_range_text ("5 to 15" kPa), p. 7: the main text's modulus ranges for the two ECMs were not recorded.
- Added comparisons cmp_E_soft_si_text and cmp_E_stiff_si_text (consistency, SI single values against the p. 7 ranges; the stiff one has no verdict because of '~7.5').
- Added question q_ecm_modulus_ranges (unexplained_difference, p. 7): the ranges differ from the single values the SI's ks and stable sizes use.
- Added question q_fig4_table_digits (reading, p. 8): the counts (531 or 631; 26 or 28) and the stiff upper CI of Fig. 4C (2.015 or 2.016) in the notes of L_stiff_mean_fig4b and ff_*_mean_fig4c cannot be confirmed at this image resolution. The notes were left as written; none enters a comparison.

No transcription errors were found in the values or equations, so nothing was corrected.

## Disagreements and remarks (no change)

- Lst_soft_low (p. 19) is used as the reference size of every stable_size_same_threshold run and cannot also be compared; the validator's "never compared" warning for it is expected.
- p. 5 says keff stays nonzero at "~10 um, approximately twofold larger than that measured in our experiments". Both numbers are approximate (no verdict), so they were not entered.
- Whether val_Lst_stiff_fig4b / val_Lst_soft_fig4b are validations or fit_quality depends on whether Delta mu0 was tuned; the first reader's q_dmu0_unstated already covers this. I agree with keeping them as validation until the paper says otherwise.
- Relations: none to the clutch models (chan2008, bangasser2013, elosegui2016, oria2017) or the durotaxis models in this batch. I agree with the first reader: the models are quasi-static and have no motor velocity law or binding kinetics. walcott2010 is not the Walcott et al. 2011 paper this record cites (ref. 30).
