# Audit of pereverzev2005

A second reading of the paper against the record. Figures were not read; that is for the next job.

## Checked, no change

- Table 1 (p. 5): all 16 printed values (`L_*`, `Pcf_*`, `Pvf_*`) match the page image, including signs of x_1c and the ± errors; fcr is printed without a unit (already in `q_units_unprinted`).
- Eq. 6 (p. 3) → `lifetime_eq6`: matches the printed form, symbols and signs. Eq. 3 (p. 2) is the Bell form for each pathway.
- Eqs. 8-9 (p. 3) → `critical_force_eq9`: alpha = -k0_1c x_1c/(k0_1s x_1s), f_cr = kT/(x_1s - x_1c) ln(alpha), as printed.
- Eq. 10 (p. 4) → `efficiency_eq10`: as printed. I also derived it from Eqs. 6 and 8, and the limits Eqs. 11, 13 and 14 from it; all agree, so no misprint.
- Eq. 18 (p. 5) → `dimer_lifetime_eq18`: tau_2 = 3/2 tau(f/2), as printed.
- Eq. 19 (p. 6) → `fmax_eq19`: as printed.
- Eqs. A5-A7 (p. 8-9) → `dimer_lifetime_A5`: tau_2 = [tau(f/2) + 2 tau(f1)]/2, as printed. Eq. A8 matches k1/k2 from the stated springs.
- Fig. 5 caption off-rate (p. 7) → `ramp_peak_two_well`: as printed, with fb absent. The variant `ramp_peak_two_well_fb` is correctly kept beside it, and `q_two_well_fb` records the issue.
- Fig. 5 panel labels (p. 7): `B_jump`, `C_jump`, `E_jump`, `F_jump`, `B_ramp`, `C_ramp`, `E_ramp`, `F_ramp` match. Caption parameters `ev_k1rup` (10, also p. 6), `ev_k2rup` (0.36), `ev_fb` (19.6), `ev_f12` (9.0), `ev_fbeta` (14.5) match.
- Appendix (p. 9): `ksm` 1.2 pN/nm, `ksc_low` and `ksc_high` 4 and 13 pN/nm, and `stiff_ratio_low` and `stiff_ratio_high` 0.09 and 0.3 match.
- p. 7 text: `P_rate_ratio_text` "~500" and `distance_ratio_text` "four to eight" match.
- Added input `T_room` (300 K): has a basis and real alternatives (298 and 310 K). I agree with it.
- The existing questions cover every doubt I found: the Fig. 4 legend swap, "two-thirds larger", "fourth line", "inequality 10", the undefined k0_1r, the unprinted units, the distance ratio "in each system", fb missing from the caption, and the Fig. 5 peak offset.

## Changes

- Added datum `L_rate_ratio_text` (p. 7): the text gives the L-selectin unstressed-rate ratio as "approximately five[fold]". The paired "~500" for P-selectin was already in the record, but this value was not. It is printed as "~5", so as an approximate value it gets no verdict.
- Added comparison `cmp_rate_ratio_L` (p. 7): `L_rate_ratio_pred` (34.9/7.2 from `run_ratios_L`, which already existed) against `L_rate_ratio_text`.

## Disagreements and notes (no change made)

- `rel_eq6_to_bell_slip` (p. 2): the paper cites Bell (ref. 2) for Eq. 2-3, the per-pathway rate. It never states that Eq. 6 reduces to Bell's rate, so `provenance: proposed` is defensible. No question added.
- p. 8, "varies over fivefold" (x_1c between the two P-selectin fits; from Table 1 it is 21.7/3.8 = 5.7): left out by the first reader. I agree, because "over fivefold" is not a value that can be compared. It is consistent with Table 1.
- p. 9, "3/2-fold increase in peak lifetime and the twofold increase in force": these follow exactly from Eq. 18. They are covered by `q_two_thirds` and the Fig. 4 line comparisons.
