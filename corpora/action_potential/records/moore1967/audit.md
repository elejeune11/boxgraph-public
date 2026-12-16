# Audit of moore1967

Second reading against the page images (pp. 1-11). Figures were not read (left to the figure job).

## Checked, no change

- Table I (p. 3), all 31 data in the `asw_*`, `na_sw_*`, `li_sw_*`, `k_sw_*`, `cs_sw_*`, `rb_sw_*` and `nak_sw_*` rows: digits and the rows they belong to match the page image. `na_sw_cl` = 636 is right: the image shows 636 where the OCR reads 656.
- `ttx_conc_range` (p. 1, "100 to 150 nM"), `temperature_range` (p. 2, "5-10 degC"), `leak_tau` (p. 2, 0.4 ms), `peak_ina_sw_control` (p. 3, "about 1.5 ma/cm2"), `na_reversal_shift_cs` (p. 5, "some 75 mv"), `pna_over_pk_early` (p. 8, "one-twelfth"), `lobster_erev_initial` / `lobster_erev_ttx` (p. 9, +57 and +30 mV, 3.5 min, 90 nM): all match the page images.
- Model `electroneutrality`: it is the reader's charge balance (marked reconstructed); signs and valences are correct. Model `reversal_shift_ghk`: a reconstructed constant-field stand-in (no equation is printed); `run` and `symbolic` agree, and the sign convention (E1 - E2, positive toward a more negative inside) matches the p. 5 wording.
- The paper states no other model producing a printed number; no reproduction is missing.
- Added inputs: `temperature_added` and `pcs_over_pna_added` have a basis and alternatives. The added zeros for blank Table I cells have no alternatives (validator warnings); a blank cell can only mean zero, so this is acceptable.

## Changes

- Added `leak_final_fraction_printed` (p. 2, "about one-half", I_inf/I_0 of the leakage current) and its quantity `leak_final_fraction`. It is a printed measurement that was only mentioned in a note.

## Disagreements and doubts (recorded as questions; nothing changed)

- `q_shift_from_fig4` (p. 5): the "some 75 mv" may be a shift observed in Fig. 4 (INa in Cs sea water reaches zero only near -30 to -40 mV) rather than a computed one, so the constant-field comparison `cmp_shift_na_to_cs` may test something other than what the paper printed.
- `q_pcs_alternative_source` (p. 5): the alternative PCs/PNa = 0.016 in `pcs_over_pna_added` gives no source; the value is kept.
- `q_ttx_per_figure` (p. 7): the note of `ttx_conc_range` assigns 150 nM to Fig. 6, but its K sea water panels use 100 nM and only the Rb panel uses 150 nM.
