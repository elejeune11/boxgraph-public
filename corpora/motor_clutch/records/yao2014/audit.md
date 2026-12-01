# Audit of yao2014 (second reading)

Checked every datum in `data.yaml` against the page images (PDF pp. 1-11), every model against the text it
translates (no model here is a printed equation: all are `from_words`, and their wording matches pp. 8-9 and 11),
and the added inputs and open questions. Figures were not re-read (next job).

## Corrections (transcription)

- `force_calibration_15` (p. 2): printed as "~15" but the page image shows "<15% relative errors in force
  calibrations" (the OCR renders "<" as ","). Changed to "< 15"; id kept, note added.

## Checked and agreed

- `xu_printed` 7.3 nm, `xf_printed` 9.4 nm, `fluctuation_step` ~18 nm, `sampling_rate_200` 200 Hz (p. 11): as printed.
- `temperature_methods` 22 degC (p. 6): as printed.
- `vbs_turns` 5, `vbs_residues` ~19, `vbs_helix_length` ~2.8 nm, `helix_rise` 0.54 nm, `persistence_printed` 0.5 nm,
  `persistence_range` 0.4-0.6 nm, `coil_extension_si` 5.3-5.8 nm at 25-40 pN, `step_size_si` ~2.5-3 nm (p. 9): as printed.
- `force_range_main` 20-40 pN, `step_approx_text` ~3 nm, `loading_rate_5` 5 pN/s (p. 3): as printed.
- `force_jump_high` 40 pN, `step_mean_fig4a` "Mean=2.9 nm" (inset label), `kd_vbs_peptide` ~2 nM (p. 5): as printed.
- `f_unfold_r3_wt` ~5, `f_unfold_full_wt` ~25, `f_unfold_r3_ivvi` ~8 pN (p. 2); `f_unfold_species*` ~5/~15/~20 pN (p. 10): as printed.
- Models `coil_extension_ms`, `helix_coil_step` (Marko-Siggia interpolation, standard form, solved for x/L), `helix_length`
  (5 x 0.54), `unfolding_rate_fit` (Delta x_u = kT x slope), `refolding_rate_fit` (Delta x_f = -kT x slope): match the
  words on pp. 8-9, 11.
- `temperature_added` (alternatives 298.15, 300 K) and `residue_length_added` (alternatives 0.4, 0.36 nm): have a basis
  and alternatives that change verdicts; no disagreement.

## Additions

- `dissociations_typical_text` (p. 3): "the typical number of dissociation events detected is 2-3", measured, at 40 pN.
- `dissociations_max_fig4c` (p. 5): up to five dissociation events by ~50 pN (Fig. 4c, 100 nM Vd1, 1 pN/s); printed as
  the word "five", recorded as "5".
- `step_fig3cd_text` (p. 3): small ~3 nm steps at forces >25 pN in force ramps with 1 and 10 nM Vd1 (Fig. 3c-d).
- `q_rate_definition_methods` (possible_error, p. 8): the Methods sentence defines the unfolding rate from the unfolded
  lifetime (word order), opposite to the Fig. S2 caption (p. 11); the record follows the caption.
- `q_transition_distance_sum` (reading, p. 11): 7.3 + 9.4 = 16.7 nm against the ~18 nm step of the same fluctuation.
- `q_fig3e_sample_sizes` (reading, p. 4): Fig. 3e's n = 67/74/64 are not recorded, and what n counts is not stated.

## Disagreements with the first reading

- None on judgement. No new printed model result was found that the record does not already compare: the paper's
  only model outputs are the two transition distances and the 5.3-5.8 nm / ~2.5-3 nm Marko-Siggia estimate.
