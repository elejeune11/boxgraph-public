# Audit of gosselin2014 (second reading)

Checked against the page images of PDF pages 1-5 (no figures read).

## Values checked, no change
- `d_wire`, `B_wire`, `mu_syrup`, `rho_syrup`, `Le_extrusion`, `U_min`, `U_max`, `ReL_printed`, `Red_printed` (p. 2): digits, units and the exponent of 2.4 x 10^-2 match the page.
- `U_fig2`, `tau_frame*_fig2`, `zeta_par_fit` (p. 3): match.
- `zeta_ratio`, `kappa0_small`, `kappa0_large`, `Fpeak_k0small` 8.7, `tpeak_k0small` 8.8, `Fplateau_k0small` 3.7, `Fpeak_k0large` 6.3, `tpeak_k0large` 6.8, `Lcr_ratio_dynamic` 7 ± 1, `Lcr_ratio_static` 1.986 (p. 4): match. The page prints the static length with a prime, L'_cr/l; the OCR drops it. No change.
- `Lcr_ratio_trichocyst`, `Lcr_trichocyst`, `zetaU_trichocyst` 17.5 x 10^-12 N/um, `B_trichocyst_pred` 3 x 10^-9 N um^2, `B_cilia` 6.2 x 10^-10 N um^2, `B_ratio_printed` (p. 5) and `B_trichocyst_pred_abstract` (p. 1): match.

## Models checked, no change
- `extrusion_elastica_rft` (p. 4, Eqs. 2-5): the component form C' = F_s + B kappa' kappa, B kappa'' = F_n - C kappa follows from Eq. 2 as printed (de_s/ds = kappa e_n, de_n/ds = -kappa e_s); Eq. 3 with zeta_perp/zeta_par = 2, and Eqs. 4-5 including the + U term, are as printed.
- `frame_time_eq1`, `rigidity_from_critical_length` (Eq. 1, p. 3 and p. 5): l = (B/(zeta_par U))^(1/3) as printed.
- `standing_column_critical` (p. 4, Ref. [34]): (3 j/2)^(2/3) with j the first zero of J_{-1/3} gives 1.986.
- `reynolds_number`, `reynolds_number_diameter` (p. 2): as printed.

## Changes
- `frame_interval_fig2` (p. 3): citation quote moved from the words before the number to "at 67 ms intervals. Their background was subtracted", which contains the value. Value unchanged.
- Added data `ReL_trichocyst` 0.52 and `Red_trichocyst` 2.6 x 10^-3 (p. 2, exponent checked on the image), `L_trichocyst` 40 um and `r_trichocyst` 200 nm (p. 1); quantities `rod_length`, `rod_radius`.
- Added model `reynolds_ratio_trichocyst` (Red = ReL d/L from the two printed definitions, d = 2 r), run `run_Red_trichocyst` and comparison `cmp_Red_trichocyst` (consistency). The printed pair implies d/L = 0.005, i.e. the radius, not the diameter: expected not reproduced (factor 2).
- Added question `q_trichocyst_red_radius` (possible_error, p. 2) for that finding.

## Disagreements (recorded as questions, nothing changed)
- `q_audit_trichocyst_re` (reading, p. 2): the first reading (`q_trichocyst_re`) left the trichocyst Reynolds numbers unchecked; their ratio needs no unprinted input, and ReL = 0.52 could be checked with added water properties and U ~ 40 um / 3 ms (p. 1), giving about 0.53.
