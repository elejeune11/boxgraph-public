# Audit of brette2015 (second reading)

Auditor: boxgraph-auditor (agent), 2026-12-16. I checked every datum and model against the page images (pp. 3, 5-10) and searched the text of all pages for numbers.

## Data checked: no transcription errors
- `span_twice_ka`, `p_open_low`, `p_open_high`, `span_about_12mV`, `ka_about_6` (p. 5): "about 12 mV", "27% to 73%", "twice the Boltzmann activation slope ka, which is about 6 mV" all match the page image. `ka_about_6` cites refs 16 and 17. `from_source` names only ref-16, which is acceptable and was left unchanged.
- `hh_curvature_approx_6`, `curvature_measured_order_1` (p. 5): "ka ≈ 6 mV" and "on the order of 1 mV" match. The OCR drops the ≈, but the image shows it.
- `sharpness_factor_1` (p. 6): "sharpness factor of 1 mV" matches.
- `cutoff_ratio_order` (p. 7): "one order of magnitude lower" is in words, and recording it as bare `10^1` is correct.

## Models checked: they match the paper as printed
- `boltzmann_span_fractions`, `boltzmann_span_from_fractions`, `span_voltage`, `cutoff_ratio`, `hh_exp_curvature`: all are `from_words`. The paper prints no equations for them, and each model matches the wording on pp. 5 and 7.
- `coupling_identity` (p. 9): "f(Va) = (Va-Vs)/Ra" matches the image. It is correctly not runnable.

## Results not yet compared
- None in text. The only remaining plotted check is Fig. 5E (see `q_fig5e_span_check`), which belongs to the figure job.

## Added inputs
- `u_below_half_activation` (p. 5): has a basis and the alternatives -10 and -30 mV. The printed value is approximate, so no verdict depends on it.

## Questions added (no data, model or question changed or deleted)
- `q_fig3c_axonal_current` (p. 9, possible_error): the text points to Fig. 3C for the somatic voltage-clamp axonal current. That figure is Fig. 3B.
- `q_fig5c_caption_left` (p. 10, possible_error): the Fig. 5C caption says "left" twice. The 40 µm case is on the right.
- `q_fig5d_line_count` (p. 10, reading): the caption says "5 lines" for Vs from -60 to -47.5 mV. The panels seem to show six, so the figure job should count them.
- `q_curvature_gate_exponent` (pp. 3, 5, reading): the curvature equals ka only when ka is the slope of the channel-level activation. With m^3 kinetics and a per-gate ka, the curvature would be ka/3. This is a disagreement in the form of a question, not a change.
- `q_fig5e_span_check` (p. 10, reading): the dotted lines at m ≈ 0.27 and 0.73 in Fig. 5E allow a plotted check of the 12 mV span.

## Re-read with the revised guide

Auditor: boxgraph-auditor (agent), 2026-12-21. A second, independent reading against the page images of pp. 5-10 and the text of all pages, then the fields the revised guide added. Nothing was deleted or renamed; `figures.yaml`, `readings.json` and `relations.yaml` were not touched; no `model.py` was edited.

### Audit (second reading)
- Printed data (pp. 5-7): `span_twice_ka`, `p_open_low`, `p_open_high`, `span_about_12mV`, `ka_about_6`, `hh_curvature_approx_6`, `curvature_measured_order_1` (p. 5), `sharpness_factor_1` (p. 6), `cutoff_ratio_order` (p. 7) checked again against the page images: digits, approximation signs, units and pages all as printed. No transcription error, nothing corrected.
- Models: `coupling_identity` (p. 9) is "f(Va) = (Va-Vs)/Ra" as printed; the five `from_words` models (pp. 5, 7) match the wording. Nothing corrected.
- References: the entries the record uses (refs 7, 11, 16, 17, 20, 21, 23, 31, 39, 40; pp. 11-13) match the printed list.
- Results not yet compared: none in the text. The 16 remaining validator warnings are figure curves of the models of refs 31, 39 and 40 (Fig. 4A, 4C, 5D-F; pp. 8, 10), which no model of this record produces (`coupling_identity` is not runnable); they are left as they are.
- Added inputs: `u_below_half_activation` (p. 5) has a basis and real alternatives; unchanged.
- `q_left_out_values` (pp. 6, 7, 9; reading, added): disagreement on scope. The values the first reader left out as feeding no model (0.38 and 0.52, the optimal slope factor of 0 mV, 86/84/62%, 20-40 um, 500 um, 100 mV over 30 um, 100 us) could be entered as reported data; the 0 mV slope factor is a second value of `exp_iv_slope_factor`. Nothing changed.

### Fields of the revised guide
- `membrane_potential`, `somatic_voltage`, `axonal_voltage`, `channel_membrane_potential` (pp. 6, 8, 10): `convention: {sign: 1, reference: absolute}` added, each with a note of where the values are printed plainly and signed.
- `q_convention_potentials` (p. 10; reading, added): the paper never defines the sign or reference of its potentials in words; the declaration rests on the printed signed values. Also notes that Fig. 5E-F label the axis Vm where the caption says Vs.
- `axonal_current` (p. 9): `convention: {sign: 1, reference: absolute}` added with the paper's own definition, I = (Va-Vs)/Ra, positive from the initiation site to the soma (the inward Na current is plotted positive in Fig. 5D).
- `peak_na_current_normalized` (Fig. 3B, p. 6) and `somatic_current` (Fig. 5F, p. 10): no convention declared, because the paper does not say which they are in; `q_convention_currents` (reading, added) says so.
- `voltage_offset_from_half_activation` (p. 5): no convention declared. It is the first reader's added quantity, relative to a half-activation voltage the paper does not print, and no value of it crosses to another record.
- `quantities.yaml`, all 19 quantities that had no mapping: `canonical: membrane_potential` on `somatic_voltage`, `axonal_voltage` and `channel_membrane_potential` (absolute membrane potentials at a named place); `canonical_none` with its reason on the other 16. `membrane_potential` keeps its `canonical`. This clears the validator's mapping warning.
- `vector_strength_sine_noise_fig3d` (Fig. 3D, p. 6): `n: 14` added, as printed in the figure ("n=14").
- `vector_strength_noise_only_fig3d` (Fig. 3D, p. 6): `n: 18` added, as printed in the figure ("n=18").
- `q_fig3d_n_kind` (p. 6; reading, added): the paper does not say what n counts or that the plotted values are means, so no `stat` is set.
- `stat` and `spread`: the paper gives none. No printed value is called a mean or a median and none carries a spread; the ranges it prints (20-40 um, p. 8 and p. 9) are not data of the record.
- Specimen: the paper gives nothing. It names no cell or preparation by a label for any datum (Fig. 3A's "Human pyramidal cell" is a trace that is not read).
- Printed constants in `model.py`: nothing to do. The validator gives no such warning; the only numbers in the code are the 100 of percent and the 2 of a half span.
- Reaction schemes: the paper gives none. No model is a set of states with transition rates.
- `span_voltage`, `hh_exp_curvature`, `cutoff_ratio`, input `ka` (pp. 5, 7): `referent` added (Boltzmann activation slope of the Na channels, from patch-clamp measurements; `known: measured`).
- `cutoff_ratio`, input `dT` (pp. 5-6): `referent` added (curvature of the exponential term fitted to the measured I-V relationship of cortical neurons, ref. 21; `known: fitted`).
- Ranges: the paper gives none. It prints no bounds for ka or for the measured curvature, so no `range` is declared.
- `coupling_identity` inputs `Vs`, `Ra` (p. 9): no referent or range added; the paper says only that Ra is the axial resistance between the two sites and proportional to their distance, and prints no value.

Validator: SOUND, 0 errors, 16 warnings (the uncompared figure curves above).

## Third reading, 2026-12-22

Auditor: boxgraph-auditor (agent), 2026-12-22. An independent reading against the page images of pp. 5, 6, 8 and 10 and the text of pp. 3 and 5-10. No page was rendered and no figure read; `figures.yaml`, `readings.json` and every `model.py` are untouched. Nothing was deleted or renamed.

### Audit
- Printed data: `span_twice_ka`, `p_open_low`, `p_open_high`, `span_about_12mV`, `ka_about_6`, `hh_curvature_approx_6`, `curvature_measured_order_1` (p. 5) and `sharpness_factor_1` (p. 6) match the page images in digits, approximation sign, unit and page (the image of p. 5 shows "ka ≈ 6 mV" where the text file drops the sign). `cutoff_ratio_order` (p. 7) is "one order of magnitude" in words, checked on the text only. No transcription error, nothing corrected.
- `vector_strength_sine_noise_fig3d` `n: 14` and `vector_strength_noise_only_fig3d` `n: 18` (Fig. 3D, p. 6): as printed in the figure.
- Models: `coupling_identity` (p. 9) is "f(Va) = (Va-Vs)/Ra" as printed in the text; the `from_words` models follow the wording of pp. 5 and 7. Nothing corrected.
- Results not yet compared: none in the text. The 16 validator warnings are the figure curves of the models of refs 31, 39 and 40, which no runnable model of this record produces.
- Added inputs: `u_below_half_activation` (p. 5) has a basis and alternatives; unchanged.
- No new disagreement with the first reader; the standing ones are `q_left_out_values` and `q_curvature_gate_exponent`.

## Repairs for cross-record comparison

### 1. Quantities and the registry
- All 20 earlier quantities already carried `canonical` or `canonical_none`. Checked against the registry's ten new entries (time, prepulse_potential, sodium_inactivation_recovery_time_constant, conductance_onset_delay, gating_exponent, potassium_conductance, sodium_conductance, frequency_current_slope, spike_time_explained_variance, excitability_class): none is a quantity of this record, so no mapping changed. In particular `na_open_fraction` stays unmapped (a proportion of open channels, not m_inf; p. 5), and `axonal_current` and `somatic_current` (nA, Fig. 5D and 5F, p. 10) are whole-site currents, not conductances or current densities.
- `activation_span_voltage` (p. 5): `convention: {sign: 1, reference: difference}` added. It is a gap between two potentials ("membrane potential must increase by about 12 mV"); it stays `canonical_none`.
- `coupling_strength` (new quantity, Fig. 4A legend and caption, p. 8): lambda of the model of ref. 40, `canonical_none`. Added only to carry a condition.
- `na_channel_distance_from_soma` (new quantity, Fig. 5 caption, p. 10): where the Na channels are placed in the model of ref. 31, `canonical_none`. Kept apart from `distance_from_soma`, which is where a spike is recorded (Fig. 4C, p. 8).
- Class labels: the paper prints none as a result. "type I HH models" (p. 3) names a class of models in passing and is not a datum, so nothing maps to `excitability_class`.

### 2. Conditions on the datum
- `activation_lambda0_fig4a`, `activation_lambda2_fig4a`, `activation_lambda4_fig4a` (Fig. 4A, p. 8): `conditions: {coupling_strength: "0" | "2" | "4"}`, as printed in the legend; before, lambda was only in the id.
- `intersections_20um_fig5d`, `na_current_20um_fig5d`, `open_fraction_20um_fig5e`, `somatic_iv_20um_fig5f` (Fig. 5D-F, p. 10): `conditions: {na_channel_distance_from_soma: "20 um"}`, from the caption ("at 20 μm (left)", "at 20 μm (green)").
- `intersections_40um_fig5d`, `na_current_40um_fig5d`, `open_fraction_40um_fig5e`, `somatic_iv_40um_fig5f` (Fig. 5D-F, p. 10): `conditions: {na_channel_distance_from_soma: "40 um"}`, from the caption.
- Not added, because the paper does not print them as values:
  - `open_fraction_soma_fig5e`, `somatic_iv_soma_fig5f` (p. 10): "with Na channels at the soma" gives no distance in numbers.
  - `intersections_*_fig5d` (p. 10): the caption gives Vs only as a span for all the lines together ("between -60 mV and -47.5 mV"), not a value for each dot.
  - `peak_iv_axonal_inactivated_fig3b` (p. 6): "axonal Na channels are inactivated" is a state, not a value; it stays in the citation.
  - `vector_strength_*_fig3d` (p. 6), `onset_rapidness_*_fig4c` (p. 8): the series differ by a protocol or a morphology named in words only.
  - Temperature, solution, specimen: the paper prints none for any datum of the record ("physiological temperature", p. 9, belongs to the 100 μs value that is not recorded).

### 3. Model inputs
- No `model.py` holds a condition as a fixed number, and no output maps to a registry quantity that requires one. Nothing to do; no code edited, so no run is repeated.
- Two ports of one quantity: `activation_crossing_span` and `boltzmann_span_from_fractions` inputs `p_lo`, `p_hi`, and `boltzmann_span_fractions` outputs `p_lo`, `p_hi` (p. 5): a `description` now says which is the lower and which the higher fraction. Their quantity is not mapped to the registry, so this is for the reader rather than the matrix.
- Roles: `activation_crossing_span` and `curve_mean_level` are already `role: processing`. `boltzmann_span_from_fractions` inverts two values the paper derived, not a measurement, and stays `role: model`, as do the other `from_words` models.

### Particular records
- None of the points listed for particular records names brette2015.

Validator: SOUND, 0 errors, 16 warnings (the same uncompared figure curves).
