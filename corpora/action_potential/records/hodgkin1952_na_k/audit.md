# Audit of hodgkin1952_na_k

Second, independent reading against the page images (2026-12-10). Figures were not rendered or read.

## Checked, no change

- Table 1 (p. 6): all 4 rows (temperatures 6.3/8.5, ratios 0.3/0.1, VNa, V'Na, E'r - Er, observed and
  theoretical shifts) match the page image digit for digit and sign for sign.
- p. 7 values (`dEr_choline` 4, `dEr_30pct` 2.8, `VNa_fresh_mean` -109, `temp_fresh_mean` 8, `Er_taken` 50,
  `junction_sw_axoplasm` 10-15, `Er_absolute` 60-65, `ENa_absolute` -45 to -50, `Na_seawater` 460,
  `Na_internal_required` 60-70): match.
- Table 2 (p. 16): `t2_gNa` (18, 22, 23, 17), `t2_gK` (21, 20, 28, 23, 31), means 20 and 25, and the dashes
  in rows 1, 3 (Na) and 6 (K): match.
- pp. 15, 17 fresh-fibre conductances (28, 35, 30, 24, 30-35, about 30 ohm cm2) and e-fold steps (4, 5 mV): match.
- Fig. 13 caption and p. 20 (p. 21): VNa -106.8, -98.8, -93.8; f 1.20, 1.333, 1.60; temperatures 6 and 8.5 degC: match.
- Models against the printed equations: `nernst_shift_eq3` (Eq. 3, p. 6), `observed_shift_table1` (Table 1
  heading, p. 6), `nernst_eq1_internal` (Eq. 1, p. 3: ENa = RT/F ln([Na]i/[Na]o)), `absolute_sodium_potential`
  (VNa = ENa - Er, p. 6), `independence_eq12` (Eq. 12, p. 20, including the ratio [Na]'o/[Na]o multiplying the
  exponential in the numerator), and the from-words models (p. 7, p. 17): all as printed.
- `added.yaml` (`ratio_exact_03`, `ratio_exact_01`): basis and alternatives given; no change.

## Changes

- Added `Er_fresh_measured` (56 mV, measured with sea-water electrode, p. 7): printed but not recorded.
- Added `Na_axoplasm_fresh` (about 50) and `Na_axoplasm_kept` (about 100 mmol/kg), reported from Steinbach &
  Spiegelman 1943 (p. 7): the values the paper judges its 60-70 estimate against.
- Added `R_resting` (about 1000 ohm cm2, Cole & Hodgkin 1939) and `R_ap_peak` (about 25 ohm cm2, Cole & Curtis
  1939) (p. 17): reported values for later validation.
- Added `gNa_fig11_axon41` (16 mS/cm2, axon 41, 3.5 degC, Fig. 11 caption, p. 18): measured.
- Added `f12_gK_caption` (20 and 31 mS/cm2 for axons 17 and 21 at -100 mV, Fig. 12 caption, p. 18) and the
  consistency comparison `cons_f12_t2_gK` against Table 2 rows 2 and 5 (`t2_gK`).

## Questions added

- `q_audit_unrecorded_pairs` (reading; pp. 11, 23): the Fig. 5 caption's 56/60 and 84/88 mV pairs (a 4 mV
  resting-potential allowance, matching Table 1 rows 3-4) and the Summary's "depolarization of 110 mV" (vs the
  -109 mV mean) are printed as unsigned depolarizations; not entered, left to the next reader.

## Disagreements with the first reader

- None on values or models. No transcription errors were found.
