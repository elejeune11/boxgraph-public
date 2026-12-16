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
