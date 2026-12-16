# Audit of armstrong1965

Second, independent reading against the page images (pp. 2, 3, 5, 9, 11 opened; the other pages'
text read in full). Figures were not read (not part of this job).

## Values checked: no transcription error found

- `temperature_range_all`, `tea_injectate_conc`, `injected_volume_usual`, `injected_length`,
  `tea_axoplasm_conc_printed` (p. 2): 3-6 degC, 0.25 M, "slightly less than a microliter", 3 cm,
  "about 40 mM" all match the image.
- `axon_diameter_range` (p. 3): 425 to 650 microns, matches.
- `asw_na`, `low_na_43`, `asw_k` (p. 3, Table I): 430, 43, 10 mM, match.
- `B33_*`, `B35_*`, `B44_*` gm rest / gm late / g leak and `temp_B39`, `temp_B41`, `temp_B35`,
  `temp_B37` (p. 3, Table II): all match. That g leak is larger than gm rest is as printed and
  agrees with the text on p. 7 ("gleak more than accounts for resting gm").
- `ena_early_asw`, `ena_early_low_na`, `ena_shift_printed`, `ena_shift_predicted`,
  `temperature_na_shift`, `ek_estimated` (p. 5): +56, +5, 51, 55 mV, 5 degC, -90 mV, match.
- `late_to_rest_ratio_printed` (p. 6): "two or three", matches.
- All Table III data (p. 9): `B39/B41/B35/B37_rp_vs_k` and every `t3_g_*` table (RP, gm at RP+100,
  gm at RP-100, the * rows at RP-80 for B39 440 and B41 100, the choline footnote on B45 100):
  every number and sign matches the image.

## Models checked

- `nernst_shift`, `nernst_ek`, `rest_equals_ek`, `reversal_shift`, `late_rest_ratio`,
  `tea_injection` (pp. 2, 5, 6, 11): the paper prints none of these as an equation. Each
  translates the words faithfully (from_words), with correct unit bookkeeping. No change.
- `diode_circuit_9c` (pp. 11-12): description matches the text of pp. 11-12 (diode in series with the
  n^4 rheostat, rectifying around EK, excluding outward current). Not runnable is right. No change.

## Additions

- `B32_rp_vs_k`, `B47_rp_vs_k`, `B33_rp_vs_k`, `B34_rp_vs_k`, `B40_rp_vs_k`, `B44_rp_vs_k`,
  `B45_rp_100K_choline`, `B45_rp_440K` (p. 9, Table III): the resting potentials of the seven
  axons not yet recorded, with their temperatures `temp_B32` ... `temp_B45` (p. 3, Table II),
  runs `run_rp_*` of `rest_equals_ek`, and `approximation` comparisons `cmp_rp_*`. The paper's RP = EK
  assumption (p. 11) covers every row with [K]o of 100 mM or more; the first reading compared only four.
  Question `q_rp_audit_extension`.
- `rp_normal_magnitude` (p. 3): normal resting potential "55 to 59 mV", printed as a positive
  magnitude; new quantity `resting_potential_magnitude` (-RP) so the sign convention is not blurred.
  Measured data for later validation.

## Disagreements and new questions

- `q_choline_axon_B41_vs_B45` (pp. 9, 11): the Fig. 7 caption puts B41 in 100 mM K+ with choline;
  Table III marks only B45 with choline. Kept the Table III conditions; recorded as a `reading` question.
- No disagreement with the first reader's added `k_internal_added` (400 mM, alternatives 340 and
  430): basis and alternatives are adequate.
