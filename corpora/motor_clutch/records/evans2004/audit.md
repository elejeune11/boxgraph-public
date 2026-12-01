# Audit of evans2004 (second reading)

Second reading of the paper against the record, from the page images of PDF pages 1-5 and 7-8
(figures were not rendered or read, as instructed).

## Checked, no change

- Every value in `data.yaml` was checked against the page images (pp. 2, 3, 4, 5, 8): digits, signs, ranges,
  ± and ≈ match the print, and the units are right. No transcription error found.
- `tau2_prefactor_fig5a` (p. 5): the Fig. 5A label reads "~ 3 exp(- f/18pN)" on the page image, as recorded.
- Models checked against the printed equations: `krup_exponential` (p. 2), `bell_peak_force` (p. 3),
  `zero_force_ramp` (p. 3), `x_beta_from_fbeta` (p. 3), `energy_difference` (f_cross = f12 ΔE21/kBT, p. 4),
  `two_pathway_rate` and `two_pathway_transition` (p. 4 and Supporting Text p. 7: [k1 Φo + k2 exp(f/f12)]/[exp(f/f12) + Φo]
  with Φo = exp(ΔE21/kBT); code uses exp((f - f_cross)/f12), which is the same), `two_bond_lifetime`
  ([krup(f) + 2 krup(f/2)]/[2 krup(f) krup(f/2)], Fig. 5B legend, p. 5), `ramp_from_speed`, `thermal_energy`, `rate_ratio`.
  All are as printed.
- `q_si_f12_inverted` (p. 7): confirmed on the page image; the Supporting Text prints "f12 = D x12/kBT".

## Added

- `speed_jump`, `ramp_jump` (p. 2): the jump speed ≈20,000 nm/sec "equivalent to" ≈5,000 pN/sec, with run
  `run_ramp_jump` and comparison `cmp_ramp_jump`; the spring constant is unstated, so `kf_jump_added` (0.25 pN/nm,
  alternatives 0.5 and 1.54) is in `added.yaml` and `q_audit_jump_kf` records it.
- `t_jump`, `f_jump` (p. 2): "5-6 msec to reach ≈25 pN", with the new model `force_after_ramp` (f = rf t, from words),
  run `run_force_jump` and comparison `cmp_force_jump`; new quantity `ramp_duration`.
- `inv_toff_slex_text`, `fbeta_slex_text` (p. 5): the text's sLeX values (≈90-100/sec, ≈18-20 pN), compared for
  consistency with the Fig. 4 legend values (`cmp_inv_toff_slex_two_printings`, `cmp_fbeta_slex_two_printings`).
- `q_audit_100fold_claims` (p. 5): the two "100-fold" claims (GP-1 vs sLeX pathway-2 rate; sLeX vs PSGL-1 ramps)
  name no force; from the printed fits the ratios are 300 and ≈270 at zero force and reach 100 only at
  ≈51 pN and above 150 pN. Left as a question, not a comparison.
- `q_audit_gp1_switch_unstated` (p. 5): GP-1 has no printed f12 or crossover force, so its Fig. 5A curve cannot be
  recomputed.

## Disagreements with the first reading

- None that change a value or a model. The source notes say the "100-fold" GP-1 vs sLeX comparison "names no
  force"; I agree, and recorded what the printed parameters imply in `q_audit_100fold_claims`.

## Not changed, noted

- The abstract (p. 1) says jump/ramp bonds were strong under ramps "as slow as 30 pN/sec"; p. 4 says the
  jump/ramp peaks begin "from a slow loading rate of 35 pN/sec". These are measured rates read off Fig. 3A, which
  no model in the record produces.
