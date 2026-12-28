# Audit of narahashi1964

Second reading against the page images (pp. 1-8). Figures were not read (left to the next job).

## Checked, no change
- Table I (p. 6): every C, T, R, T/C, R/C, Mean and Over-all mean value in `ttx_conc_by_row`,
  `gna_*`, `gk_*`, `gl_*` matches the page image and the OCR text, digit for digit; the
  concentration blocks (1X10-7, 3X10-8, 1X10-8, 5X10-9 gm/ml) and their row boundaries are right.
- `temperature_expt` (p. 3, about 10 degC), `ttx_threshold_conc` (p. 8, 5 x 10^-9),
  `transient_reversal_potential` (p. 4, +35 mv on the image; OCR garbles it), `resting_potential_sucrose`
  (p. 2, -90 to -140), `holding_potential_range` (p. 3, -100 to -170): all match the images.
- `gna_chord` (p. 5): gNa = INa/(EM - ENa) as printed; the x1000 converts mA/cm^2 per mV to mmho/cm^2.
- `ratio_*`, `group_mean_*`, `overall_mean_*`: arithmetic as described. Re-checked the over-all mean
  reading: the mean over all 23 rows of gNa T/C is 0.105, the mean of the four concentration means
  is 0.115 (printed 0.115), so `q_overall_mean_reading` stands.
- Existing questions (`q_gna_RC_mean_1e8`, `q_gl_TC_104Bd`, `q_gl_TC_114Ac`, `q_truncation`)
  confirmed against the image: the printed values are as recorded.
- No added inputs needed (no `added.yaml`); no disagreement with the first reader's scope.

## Added
- `data.yaml`: `threshold_potential_anodal` (p. 4, "-30 to -40 mv", Narahashi 1964 b),
  `ap_amplitude_sucrose` (p. 3, "170 mv"), `block_time_5e9` (p. 3, "4 to 8 min" at 5 x 10^-9 gm/ml).
  These feed no model here but are printed measurements another record may use.
- `quantities.yaml`: `threshold_potential`, `action_potential_amplitude`, `ttx_block_time` for the above.
- `questions.yaml`: `q_complete_recovery` (p. 3, "complete recovery ... in a few cases" but no gNa R/C
  reaches 1); `q_gk_no_change` (p. 1/p. 7, "no change"/"little change" in g'K vs Table I means 1.01-1.21).

## Re-read with the revised guide

Second audit against the page images (pp. 2-8), 2026-12-21. Figures were not rendered or read;
`figures.yaml`, `readings.json`, `relations.yaml` and `validations.yaml` were not touched. Nothing
was deleted or renamed, and no model code was edited (no result changes).

### Audit: checked, no change
- Table I (p. 6): `ttx_conc_by_row`, `gna_*`, `gk_*`, `gl_*`, the Mean rows and the Over-all means,
  and the nine scalars `gna_116Af_*`, `gk_116Af_*`, `gl_116Af_*` of row 116-Af, read again from the
  page image: all digits as printed. No transcription error found.
- Text values `temperature_expt` (p. 3), `resting_potential_sucrose` (p. 2), `holding_potential_range`
  (p. 3), `ap_amplitude_sucrose` (p. 3), `block_time_5e9` (p. 3, 5 x 10^-9 on the image, OCR "10-°"),
  `threshold_potential_anodal` (p. 4), `transient_reversal_potential` (p. 4, +35 mv on the image),
  `ttx_threshold_conc` (p. 8): as printed.
- Models: `gna_chord` and `gna_max_iv` against gNa = INa/(EM - ENa) (p. 5); `gk_slope_iv` against
  "the steady-state slope conductance defined as dIK/dEM" (p. 6); `ina_reversal` against "the
  membrane potential at which INa reverses its direction" (p. 5); `gl_slope_line` against IL "changed
  linearly" (p. 5): as printed or as worded. `ratio_*`, `group_mean_*`, `overall_mean_*`: unchanged.
- `added.yaml`: `gk_fit_lower_EM` (p. 6) has a basis and alternatives; nothing else is unstated that
  a run needs.
- No disagreement with the first reader's or first auditor's judgements.

### Changes
- `resting_potential_micropipette` (p. 2): new datum, "the typical value of ER = -70 mv measured
  with micropipettes in other preparations", origin reported. The schema's `stat` has no "typical";
  the word is kept in the note.
- `q_one_experiment_1e8` (p. 7): new question, "except for one experiment at a concentration of
  1 X 10-8 gm/ml" against the four rows at that concentration in Table I.
- Kind of value, `stat: mean` (p. 6): `gna_TC_mean`, `gna_RC_mean`, `gk_TC_mean`, `gk_RC_mean`,
  `gl_TC_mean`, `gl_RC_mean` (the Mean rows) and `gna_TC_overall`, `gna_RC_overall`, `gk_TC_overall`,
  `gk_RC_overall`, `gl_TC_overall`, `gl_RC_overall` (Over-all mean). No `n` and no spread: the paper
  prints neither (question `q_means_n`, p. 6).
- Kind of value, `stat: single` (p. 6): `gna_C`, `gna_T`, `gna_R`, `gk_C`, `gk_T`, `gk_R`, `gl_C`,
  `gl_T`, `gl_R` (each row is one preparation's value) and the scalars `gna_116Af_C/T/R`,
  `gk_116Af_C/T/R`, `gl_116Af_C/T/R`.
- Spread: nothing to add. The paper prints no SD, SEM or confidence interval anywhere; its ranges
  (`resting_potential_sucrose`, `holding_potential_range`, `threshold_potential_anodal`,
  `block_time_5e9`) are already the printed values.
- Specimen `"116-Af"` (the label printed in Table I, and "Preparation 116-Af" in the legends of
  Fig. 1, p. 4, and Fig. 2, p. 5): on `gna_116Af_C/T/R`, `gk_116Af_C/T/R`, `gl_116Af_C/T/R` (p. 6),
  on `ina_C_fig2`, `ina_T_fig2`, `ina_R_fig2`, `ik_C_fig2`, `ik_T_fig2`, `ik_R_fig2`, `il_C_fig2`,
  `il_T_fig2`, `leak_line_CT_fig2`, `leak_line_R_fig2` (p. 5), and on `ap_A_fig1`, `ap_B_fig1`,
  `ap_C_fig1`, `im_late_A/B/C_fig1`, `im_early_A/B/C_fig1` (p. 4). Runs take the specimen from these
  inputs; none needed its own. The Table I column tables hold one preparation per row (labels in the
  comment at the head of `data.yaml`) and carry no specimen. The corpus has no `specimens.yaml`; no
  match with another record's specimen was found.
- Conventions, `{sign: 1, reference: absolute}` with the paper's words in the note:
  `membrane_potential` (p. 2, "on an absolute scale as internal potential minus external
  potential"), `na_equilibrium_potential` (pp. 4-5, a value of EM), `resting_potential` (pp. 2-3),
  `holding_potential` (p. 3), `threshold_potential` (p. 4), `na_current`, `k_current`, `leak_current`
  (Fig. 2 legend, p. 5, "inward direction negative"), `action_potential_amplitude` (p. 3, a positive
  height).
- Conventions not declared: `membrane_current_late`, `membrane_current_early` (Fig. 1, p. 4): the
  paper gives neither the sign nor the zero of the Fig. 1 current records; question
  `q_fig1_current_convention`.
- Registry mapping (validator warning): `na_equilibrium_potential` given `canonical:
  sodium_reversal_potential` (absolute reversal potential of the sodium current, pp. 4-5);
  `canonical_none` with the reason on `table_row`, `ttx_concentration` (mass per volume here,
  substance per volume in the registry), `k_slope_conductance` (p. 6, "is not the potassium
  conductance defined as gK = IK/(EM - EK)"), `na_conductance_rel_control`,
  `k_conductance_rel_control`, `leak_conductance_rel_control`, `na_current`, `k_current`,
  `leak_current`, `threshold_potential`, `action_potential_amplitude`, `membrane_current_late`,
  `membrane_current_early`, `ttx_block_time`. No existing `canonical` was removed.
- Printed constants inside `model.py`: none. The validator gives no such warning; the only number
  in the code is the 1000 that converts mA/cm^2 per mV to mmho/cm^2.
- Reaction schemes: none. The paper states no kinetic scheme.
- Ranges and referents on model inputs: none. The paper gives no bounds for any model input (the
  range of the g'K slope fit is not stated: `gk_fit_lower_EM`, `q_gk_definition`).

## Repairs for cross-record comparison

Third reading against the page images (pp. 1-10), 2026-12-22. No figure was rendered or read. No
printed value, model code, run, comparison, validation or relation was changed; nothing was removed
or renamed. The validator is SOUND with the same one warning as before (`gna_chord` never run).

### Checked, no change
- Table I (p. 6): all 23 rows of `gna_*`, `gk_*`, `gl_*` (C, T, R, T/C, R/C), the Mean rows, the
  Over-all means, the block labels in `ttx_conc_by_row` and the nine `*_116Af_*` scalars read once
  more from the page image: as printed. No transcription error.
- Text values (pp. 2, 3, 4, 8) and the model definitions (pp. 5-6): as printed.
- Registry mapping (point 1): every quantity already has `canonical` or `canonical_none`. Checked
  against the 55 entries: none of the new ones fits an unmapped quantity. `ttx_block_time` (p. 3) is
  a time to block, not the registry's `time` (the index of a time course); `k_slope_conductance`
  (p. 6) is a steady-state slope, not `potassium_conductance` (the paper says so itself);
  `na_current`, `k_current`, `leak_current`, `membrane_current_*` stay out of `ionic_current_density`
  (mapped only within the 1952 squid papers); `ttx_concentration` is a mass per volume (gm/ml), the
  registry's a substance per volume, and the paper prints no molecular weight. Conventions are
  declared on every mapped potential (absolute, inside minus outside, p. 2).
- Model inputs (point 3): no `model.py` holds a temperature or any other condition as a fixed
  number (the only constant is the 1000 from mho to mmho). No model computes a registry quantity
  that requires a condition. Nothing to declare.
- Roles: all 14 models are `role: processing` (ratios and means of Table I, reductions of the
  Fig. 2 curves). None is listed as predicting another record's measurement.
- Class labels: the paper prints none.
- The notes for particular records name none of this record's data.

### Changes
- `gna_T`, `gk_T`, `gl_T` (Table I, T columns, p. 6): condition `ttx_concentration: "5 x 10^-9 to
  1 x 10^-7 g/ml"` added, with a note. These columns are values in tetrodotoxin, and `gna_T` and
  `gl_T` are mapped to the registry (`max_sodium_conductance`, `leak_conductance`) but carried only
  the temperature, so they looked like values of an untreated axon. A table holds one value per
  condition, so the range of the four concentrations is given (printed "1 X 10-7 to 5 X 10-9
  gm/ml", p. 1; the block labels of Table I, p. 6); the row's own concentration stays in
  `ttx_conc_by_row`. The quantity is unmapped (mass per volume), so the matrix reports the condition
  as one it cannot set rather than passing over it.
- `gk_slope_iv`, input `E_lo` (p. 6): a description added saying it is the lower end of the fitted
  range, not the potential of a measurement; the model has two uses of `membrane_potential` (the
  index of the IK curve and `E_lo`). The model code was not touched.
- `q_gna_is_peak_chord_not_gbar` (p. 5): new question, kind `reading`. A disagreement in part with
  the mapping `max_na_conductance` -> `max_sodium_conductance`, which is left as the first reader
  made it: the paper's gNa is the peak chord conductance during a step, a lower bound of a model's
  maximal conductance.
- `q_holding_potential_116Af` (p. 5): new question, kind `unstated_input`. The holding potential of
  preparation 116-Af is only an arrow (EH) on the axis of Fig. 2; the text gives the range over all
  preparations (-100 to -170 mv, p. 3). No holding or resting potential was put as a condition on
  the Fig. 1, Fig. 2 or Table I data, because none is printed for a preparation.

### Not done, and why
- The R columns (`gna_R`, `gk_R`, `gl_R`, p. 6) and the after-washing data of Figs. 1 and 2 carry no
  condition saying "after washing": the record has no quantity for it and the paper gives no
  residual concentration. Said in `q_gna_is_peak_chord_not_gbar`.
- The range over which the leakage current is linear, "EM = -160 mv to -60 mv" (p. 5), is still
  not a datum: it feeds no run (`gl_slope_line` takes the drawn line as read).

### Left as it was
- `gna_chord` is still never run (validator warning): the paper prints no single INa with its EM.
- Text values not recorded, as in the first reading's scope: the node length (p. 2), the
  hyperpolarization by sucrose "20 to 70 mv" (p. 2, in the note of `resting_potential_sucrose`) and
  of the holding potential "10 to 30 mv" (p. 3), the pulse duration (p. 3), the clamp levels at which
  the inward current appears (p. 4), and the times in toxin before the clamp runs (p. 7).
