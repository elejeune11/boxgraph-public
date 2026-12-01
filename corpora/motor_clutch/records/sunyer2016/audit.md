# Audit of sunyer2016 (second reading, 2026-11-30)

Checked against the page images: Tables S1-S2 (PDF pp. 44-45), Eqs. 7-12 (pp. 17-19), Eqs. 13-18 and
the modelling text (pp. 20-22), Supplementary Text 3 (p. 23), fig. S1 caption (p. 25), report p. 1157
(p. 1) and the gradients on p. 1160 (p. 4).

## Transcription checks (no change needed)

- All 24 values in Tables S1-S2 (`kBT_tableS1` ... `T_total_tableS2`), p. 44-45: digits, signs,
  exponents and units match the page (decimal commas in 4,142·10^-21 and 4,88·10^5 correctly entered).
- `grad_steep_measured`, `grad_shallow_measured` (p. 25), `grad_step_measured` (p. 4),
  `grad_*_rounded` (p. 4, p. 23): match.
- `v_duro_*` (p. 23): match; the page shows µm/min where the OCR drops the µ.
- `contraction_eq7_8` (p. 17-18): Eq. 7 and Eq. 8 match as printed (Fm·L/(v_max·Δt·A); (Fm − F_AC)·L/(E·A·Δt)).
- `catch_slip_eq12` (p. 19): matches as printed, exp(φc − φ) + exp(φ − φs), φ = Fb/F*.
- `generalized_clutch_sim` (p. 17-21): equation summary matches Eqs. 9-18; not runnable, as recorded.
- `q_E_contractile_dt` arithmetic re-checked: Eq. 7 gives 2.03e8 Pa at Δt = 0.03 s and 3.05e6 Pa at Δt = 2 s.
- `T_added` (300 K, alternatives 298 and 310 K): basis and alternatives are adequate; kB·300 K = 4.1419e-21 J.

## Additions

- Added datum `cluster_width_p1` (p. 1): the 500 µm experimental cluster width (OCR "500 mm").
- Added comparison `cmp_width_tableS2` (consistency): Table S2's L_monolayer = 5·10^5 nm (p. 45) against
  the 500 µm width (p. 1).
- Added question `q_friction_units` (possible_error, p. 21 footnote vs. p. 45): the friction coefficient
  3·10^4 is printed in Pa.s in Table S2 but said to be in kg/nm.s in the Eq. 15 footnote, a factor 10^9 apart.
- Added question `q_kbind0_name` (reading, p. 44 vs. p. 19): Table S1 calls k0_bind "zero-force", the
  text after Eq. 11 "zero-distance"; the record follows Eq. 11.
- Added question `q_Fm_vs_elosegui2016` (unexplained_difference, p. 44): Fm = 800 pN cited to refs. 23, 27,
  while ref. 27 (elosegui2016, Supplementary Table 1) uses 800 motors × 2 pN = 1600 pN and v_u = 110 nm/s
  (not 80 nm/s).

## Disagreements with the first reading

- None on transcription. No first-reader judgement was changed.

## Not done

- No new printed model results were found that a runnable model in the record could reproduce. The
  remaining model outputs (Fig. 4C, figs. S7D, S9B, S16B, S16F) belong to the non-runnable simulation and
  are left for the figure job.
- Validator warnings left as they are: `catch_slip_eq12` is used only in the kong2009 validation (no printed
  result of its own), and `generalized_clutch_sim` is not runnable, so it cannot be refined.
