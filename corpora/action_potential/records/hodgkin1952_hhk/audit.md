# Audit of hodgkin1952_hhk

Second reading against the page images (2026-12-10). Figures were not rendered or read.

## Checked, no change

- Table 1 (p. 12): every row of sections A, B and C (diameter, anodic and cathodic capacity, Rs, rs, rs/rcd), the averages, the choline row 25*, and all-methods averages match the page image digit for digit.
- `shock_*`, `coupling_condenser` (p. 8): 10 V, 700 µµF, 0·3 cm² (1·5 cm × π × 0·06 cm), 0·3 µF, 23 mV match.
- `Cm_axon41`, `Ii_max_inward_axon41`, `Ii_peaks_minus65`, `Ii_plus65`, `depol_rate_printed` (p. 14): 0·8, 600, +600/−1300, 30, 750 match; Fig. 11 legend gives axon 41 at 3·8 °C.
- `fig16_*` (pp. 19–20): 6·8, 0·159, 4·5, 0·04, 50 µs, 60 µs, 35 mµC/cm², 40 mV, 0·9, 7 Ω, 1 µs, about 6 µs match; the legend equation `I* = 6·8 [exp(−0·159t) − exp(−t)]` matches `fig16_equation` and `fig16_current` as printed.
- p. 21 values (1000 Ω cm², 7 Ω cm², 76°, 50 µs, 0·89 → 1·03 at 1 kc/s, Curtis & Cole 1·1 and 76°, Cole & Curtis 1·8) and p. 22 values (61 Ω, 30 %, 25 %, 45 %, 23 %, 3·5 %, 80 %, 0·68, 20 %, 2·5 %, eightfold) match.
- p. 7 (rs about 52 Ω, rcd 74 Ω at 20 °C), p. 8 (ratio about 0·7), p. 9 (74 Ω) match.
- pp. 11, 13, 16, 17, 18, 19 measured features (15 and 12 mV thresholds, 100 mV, zero crossings 0/−12/−110 and −12/−106, negative-slope ranges −76…−6 and −70…−7, −117 mV, 2500/35/30/2300/650 Ω cm², 107/103/55 mV, sixfold over 16 °C, Q10 3 and 2·7–3·5, 1·5-fold, 1·3 per 10 °C) match, with their signs in the paper's convention.
- Fig. 13 legend (p. 16) confirms curve A = 0·63 ms ("short times") and curve B = steady state, as `slope_R_0_short`/`slope_R_0_steady` take them.
- Models checked against the printed equations: `eq11_depolarization_rate` (Eq. 11, p. 12, `Ii = −C_M ∂V/∂t`), `rc_charging_with_lag` (RC charge through 7 Ω cm² seen through a 1 µs exponential lag; gives 6·79 and 0·159), `fig16_equation`, `external_fraction`, `choline_resistance_changes`, `shock_displacement`, `q10_amplitude`, `average_all_methods`. No transcription error found.
- `added.yaml`: the single added input `Cm_for_shock_capacity` (1 µF/cm²) has a basis and the alternatives 0·9 and 0·91.
- `q_axon29_Rs` recomputed: 42 Ω × π × 0·054 cm × 0·7 cm = 4·99 Ω cm², against the printed 6·4. The finding stands.

## Changes (additions only; nothing was corrected)

- Added datum `shortshock_Cm_p434` (p. 11): "capacity of about 0·9 µF/cm²" from the short-shock displacements. Compared with the Table 1 B average as `cmp_shortshock_Cm` (consistency).
- Added datum `fig10_Cm` (p. 13): Fig. 10 legend, axon 17, C_M = 0·74 µF/cm², 6·3 °C. It equals the cathodic Table 1 B entry for axon 17. Not compared, because no model picks out one table row for a scalar comparison.
- Added datum `fig16_phase_angle` (p. 20): the Fig. 16 records are "roughly consistent with a constant phase angle of 80°".
- Added datum `summary_Cm` (p. 24): Summary 3 gives an average capacity of 0·9 µF/cm². Compared with the all-methods average as `cmp_summary_Cm` (consistency).
- Added datum `summary_q10_rate` (p. 24): Summary 4 says "about threefold for a rise of 10° C". Compared with `q10_rate_calc` as `cmp_summary_q10` (consistency).

## Disagreements and new questions

- `q_audit_phase_80` (reading; pp. 20, 21): the 1 kc/s conversion uses the Curtis & Cole angle of 76°, while the paper's own Fig. 16 records suggest 80°. The record follows the paper's 76° and this is left as the first reader had it.
- `q_audit_summary_110` (reading; p. 24): the summary's unsigned "about 110 mV", where the inward phase disappears, is not recorded as a datum. It summarizes −110, −106 and −117 mV, which are already recorded.
- Not a disagreement: the first reader left out the shock-calibration values on p. 10 (95 % complete in 8 µs, peak about 50 mA/cm²). They feed no model, and I agree with leaving them out.
