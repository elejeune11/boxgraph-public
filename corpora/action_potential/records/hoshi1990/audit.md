# Audit of hoshi1990

A second reading of the paper (PDF pp. 1-7) against the record. Page images were read for every
value and for the kinetic scheme. Figures were not re-read; that is the next job.

## Values checked, no change

- `open_dur_control_text` "0.8" and `open_dur_trypsin_text` "2.2" ms (p. 1): match the page.
- `open_dur_control_fig1c` "0.9" and `open_dur_trypsin_fig1c` "2.2" ms (p. 2, Fig. 1C labels): match.
- `ddG_inactivated_printed` "≈ 3" kcal/mol ("approximately 3") and `ddG_transition_printed` "1.5" kcal/mol (p. 2): match, with ref. 2 cited after them.
- `temperature_printed` "19 to 21" degC (p. 6, ref. 7): match.
- Figure data (`tail_*_fig1c`, `kappa_fig4b`, `gamma_fig4b`, `lambda_fig4b`): citations and panel names checked against pp. 2 and 4. Figure readings were not re-checked.

## Models checked, no change

- `coi_rate_estimators` (p. 4, Fig. 4B legend): the four estimators match the legend as printed, including the legend's "C <- I" label for the fourth (already `q_fig4b_c_from_i`). kappa = [nb x to]^-1 also matches the Fig. 3C legend (p. 3).
- `coi_open_duration`: 1/(gamma + kappa) and (gamma + kappa)/kappa follow from the scheme on p. 2. This model is built from words.
- `coi_free_energy`: built from words. The paper does not state the method (already `q_energy_method`).
- `tail_mean`: area under a survival curve. This model is built from words and fits the Fig. 1C legend's definition of the tail distribution.

## Disagreements and additions (open questions only; nothing in the record changed)

- New question `q_gamma_direction` (p. 2): the printed scheme puts gamma above the right-pointing arrow (C -> O), but the record uses gamma as the closing rate, which follows the text's "into and out of the closed state (gamma and delta)". The labels are ambiguous in the paper. The numbers are unaffected because the model uses the C <- O panel.
- New question `q_open_dur_text_conditions` (p. 1, p. 2 legend): the record gives the text's 0.8 and 2.2 ms the condition +20 mV, but they may be the box-plot medians pooled over -20 to +50 mV. The first reader's condition is kept.
- New question `q_burst_criterion` (p. 3, Fig. 2 legend): the burst criterion "1.0 or 1.2 ms" and the 1-2 kHz filtering affect every rate estimator.
- New question `q_fig2_holding_voltage` (p. 3): the Fig. 2 legend prints the holding voltage as "≤70 mV" without a minus sign. No value in the record depends on it.
- Added inputs: `temperature_added` (293 K, alternatives 292 and 294 K) has a basis and real alternatives. No disagreement.
- Uncompared printed results: none found. The paper's other model-derived numbers (kappa in Fig. 3C, the rates for the point mutants in Fig. 6) are only plotted, and the figure job reads them. The burst statistics that `coi_rate_estimators` needs are printed only in the 3-D plot of Fig. 2C (already `q_rate_estimators_inputs`).

## Re-read with the revised guide

A second audit pass against the page images (pp. 1, 2, 4, 6) and the page text (pp. 1-7). No figure
was rendered or re-read. No result changed: no `model.py`, run, comparison or printed value was edited.

### Audit (values, equations, comparisons): no change

- Printed values re-checked against the page images, all as entered: `open_dur_control_text` "0.8" and `open_dur_trypsin_text` "2.2" ms (p. 1); `open_dur_control_fig1c` "0.9" and `open_dur_trypsin_fig1c` "2.2" ms (p. 2, Fig. 1C labels); `ddG_inactivated_printed` "≈ 3" and `ddG_transition_printed` "1.5" kcal/mol (p. 2); `temperature_printed` "19 to 21" degC (p. 6, ref. 7). No transcription error found.
- Models re-checked against the page images: the scheme C-O-I with gamma, kappa above and delta, lambda below the arrows (p. 2) and the four estimators of the Fig. 4B legend (p. 4), including its "C <- I" for the fourth, are as the record states them. No change.
- Printed results not yet compared: none that can be. The validator's five "never compared" warnings (`kappa_fig4b`, `gamma_fig4b`, `lambda_fig4b`, `delta_fig4b`, `kappa_box_fig3c`) and "`coi_rate_estimators`: never run" have one cause, already `q_rate_estimators_inputs`: the burst statistics the estimators take are printed together only in the 3-D plot of Fig. 2C (p. 3).
- Added inputs: `temperature_added` (293 K; 292, 294 K) still has its basis and both ends of the printed range as alternatives. No change.

### Fields of the revised guide

- Convention, `membrane_potential` (quantities.yaml; pp. 1, 2): declared `{sign: 1, reference: absolute}`, with the abstract's words in the description. The paper prints voltages plainly (+20, +50, -100, -70 mV) and says the channels activate "when the membrane potential becomes more positive" (p. 1), but never writes "inside minus outside" for its inside-out patches: new question `q_voltage_convention` (kind `reading`, p. 1).
- Convention, other quantities: the record has no reversal, holding or step potential quantity of its own and no current or flux, so nothing else takes a convention. The free-energy changes are differences (mutant minus wild type, as their descriptions say), not values relative to a datum.
- `canonical_none` added to the 15 quantities that had neither field (quantities.yaml): `mean_open_duration`, `mean_openings_per_burst`, `mean_intraburst_closed_duration`, `mean_interburst_duration`, `mean_burst_duration`, `dwell_time`, `survival_probability`, `rate_open_to_inactivated`, `rate_inactivated_to_open`, `rate_open_to_closed`, `rate_closed_to_open`, `free_energy_change_inactivated`, `free_energy_change_transition`, `channel_index`, `box_position`. The registry holds no single-channel dwell-time or burst quantity, no rate of this scheme and no free energy. The existing `canonical` of `temperature` and `membrane_potential` are kept.
- `stat: mean` on `open_dur_control_text` and `open_dur_trypsin_text` (p. 1): the text calls them "the mean duration of the openings". No `n` or `spread`: the paper prints none.
- `stat: median` on the 16 box-plot data (`kappa_fig4b`, `gamma_fig4b`, `lambda_fig4b`, `delta_fig4b`, `kappa_box_fig3c`, `open_dur_box_fig1c`, `open_dur_box_fig3b`, `open_dur_box_fig5b`, `open_dur_fig5b_ch`, `burst_dur_box_fig5c`, `burst_dur_fig5c_ch`, `open_dur_box_fig6b`, `burst_dur_box_fig6c`, `interburst_box_fig6d`, `open_dur_box_fig7b`, `open_dur_fig7b_ch`; pp. 2-6): the Fig. 1 legend (p. 2) says the line in the box "marks the median of the data", and that line is what the readings take. No `n`: the paper says only "a number of patches".
- No `stat` on `open_dur_control_fig1c` and `open_dur_trypsin_fig1c` (p. 2): the labels stand beside the curves with no word for the statistic. New question `q_stat_of_printed_durations` (kind `reading`) records this, and that the text's mean is over openings, not patches.
- `n` and `spread`: the paper prints no number of patches, openings or trials and no SD, SEM or range for any value in the record. Nothing added. (`temperature_printed` is already a printed range, "19 to 21".)
- Specimen: the paper labels no preparation. Fig. 1 is "an inside-out patch containing two channels" with no number or name (p. 1), and the box plots pool unnamed patches. No `specimen` added, and no match to report for `specimens.yaml`.
- Scheme: `scheme` added to `coi_open_duration` and `coi_burst_curve` (p. 2): states C, O, I; O -> C gamma, C -> O delta, O -> I kappa, I -> O `lam` (the printed lambda), with no C-I step. The directions of gamma and delta follow the record's reading (`q_gamma_direction`). The scheme has no closed cycle, so the single point in `at` (all rates 1) only lets the rates be read; it is not a value of the paper.
- Referents: added on the rate inputs of `coi_open_duration` (gamma, kappa), `coi_burst_curve` (gamma, kappa, delta) and `coi_free_energy` (kappa, lam), in the paper's words (p. 2: "inactivation rate", "rate of return from inactivation", "rates into and out of the closed state"; p. 4, Fig. 4B legend), `known: measured` since the paper calculates them from measured burst statistics.
- Ranges: the paper prints no bounds for any rate or for the temperature of the energy estimate. No `range` added.
- Printed constants in `model.py`: the validator gives no such warning. The numbers in the code are the gas constant and unit factors (1e3 for ms), none of them printed in the paper. No `model.py` was touched.
- Fitted values (`fitted_to`, `basis`): the paper fits nothing in this record; the rates are calculated from burst statistics. Nothing added.

### Result

- `.venv/bin/boxgraph validate corpora/action_potential/records/hoshi1990`: SOUND, 0 errors, 6 warnings (the six listed above, all from `q_rate_estimators_inputs`). The warning about unmapped quantities is gone.

## Third reading (2026-12-22)

An independent reading of pp. 1-6 against the page images. No figure was rendered or re-read. No
printed value, `model.py`, run or comparison was changed.

### Audit: values, equations, comparisons

- Printed values, all as entered, no transcription error: `open_dur_control_text` "0.8" and `open_dur_trypsin_text` "2.2" ms (p. 1); `open_dur_control_fig1c` "0.9" and `open_dur_trypsin_fig1c` "2.2" ms (p. 2, Fig. 1C labels); `ddG_inactivated_printed` "≈ 3" ("approximately 3") and `ddG_transition_printed` "1.5" kcal/mol (p. 2); `temperature_printed` "19 to 21" degC (p. 6, ref. 7).
- Models against the page: the scheme on p. 2 (gamma and kappa above the arrows, delta and lambda below) and the four estimators of the Fig. 4B legend (p. 4) are as recorded; kappa = [nb x to]^-1 also matches the Fig. 3C legend (p. 3). No change.
- Printed results not yet compared: none found. The paper's remaining numbers (60 ms, 600 ms, 0.0025 percent trypsin, filter and sampling settings) are not results of a model.
- `temperature_added` (293 K; 292, 294 K): basis and alternatives are in place. No change.
- New question `q_l7r_vs_l7k` (`possible_error`; p. 4 text, p. 5 text, p. 6 Fig. 7): the text names the position-7 arginine mutant ShB-L7R, Fig. 7 and its legend name ShB-L7K and draw K in the sequence. The record keeps the figure's label for `open_dur_box_fig7b`.
- Disagreement, new question `q_scheme_durations_are_identities` (`reading`; p. 4, Fig. 4B legend): by the printed estimators gamma + kappa = 1/to identically, so `coi_open_duration` and `coi_burst_curve` run on the Fig. 4B rates return the burst statistics the rates were calculated from. The comparisons `cmp_coi_open_vs_fig5b`, `cmp_coi_open_vs_fig7b` and `cmp_coi_burst_vs_fig5c`, entered as `validation`, do not test the scheme independently. The first reader's models, roles and purposes are kept.
- `q_fig2_holding_voltage` checked against the page image (p. 3): the Fig. 2 legend does print "≤70 mV" with no minus sign (the page text has "570 mV"); Figs. 6 and 7 print "≤ -70 mV" (pp. 5, 6). The question stands as written.

## Repairs for cross-record comparison

- Registry mapping (quantities.yaml): every quantity already had `canonical` or `canonical_none`. Checked each `canonical_none` against the 55 entries of the registry, including the new ones: none fits. `dwell_time` is the abscissa of a dwell-time distribution, not the registry's `time` from the start of a step; the four rates belong to the C-O-I scheme of a Shaker K channel, not to the squid-axon gates; the registry has no single-channel duration, no free energy. No mapping was stretched. The record has no class labels, so nothing maps to `excitability_class`.
- New quantities for conditions (quantities.yaml; p. 2, Fig. 1 legend): `prepulse_potential` (`canonical: prepulse_potential`) and `holding_potential` (`canonical: holding_potential`), both with `convention: {sign: 1, reference: absolute}` on the same reading as `membrane_potential` (`q_voltage_convention`); `prepulse_duration` with `canonical_none` (the registry holds no duration of a conditioning pulse).
- Conditions on the Fig. 1 data at +20 mV, `open_dur_control_text`, `open_dur_trypsin_text`, `open_dur_control_fig1c`, `open_dur_trypsin_fig1c`, `tail_control_fig1c`, `tail_trypsin_fig1c` (p. 2, Fig. 1 legend; p. 6, ref. 7): added `prepulse_potential: "-100 mV"`, `prepulse_duration: "1 s"`, `holding_potential: "-70 mV"`, `temperature: "19 to 21 degC"` beside the existing `membrane_potential: "+20 mV"`. The legend prints this protocol for panel A and says panel B uses the same; it does not say so for panel C. The first reader took the Fig. 1C values as being of that patch at +20 mV; the protocol is added on the same reading, and the doubt about the two text values stays as `q_open_dur_text_conditions`.
- Conditions on the Fig. 4B rates, `kappa_fig4b`, `gamma_fig4b`, `lambda_fig4b`, `delta_fig4b` (p. 2 text "over the range -20 to +50 mV"; p. 6, refs. 7 and 9): added `membrane_potential: "-20 to +50 mV"` and `temperature: "19 to 21 degC"`. The pooled range was until now only in each datum's note.
- Conditions on `open_dur_box_fig1c` (p. 2, Fig. 1 legend, "(>-20 mV and <= +50 mV) were pooled"; p. 6, ref. 7): added `membrane_potential: "-20 to +50 mV"` and `temperature: "19 to 21 degC"`.
- Conditions on the other box-plot data, `open_dur_box_fig3b`, `kappa_box_fig3c`, `open_dur_box_fig5b`, `open_dur_fig5b_ch`, `burst_dur_box_fig5c`, `burst_dur_fig5c_ch`, `open_dur_box_fig6b`, `burst_dur_box_fig6c`, `interburst_box_fig6d`, `open_dur_box_fig7b`, `open_dur_fig7b_ch` (p. 6, ref. 7): added `temperature: "19 to 21 degC"` only. The paper prints no voltage for these box plots (their legends give voltages only for panel A), so none was invented: new question `q_pooled_voltage_other_boxes` (`unstated_input`; pp. 3, 5, 6).
- Not added, because not printed for any datum: specimen labels, numbers of patches, the solutions as conditions (ref. 7, p. 6, gives the internal and external solutions, but the registry's concentration quantities are of the squid-axon solutions per ion and no datum here varies with them; they are left in the paper's ref. 7 and not entered).
- The comparisons after the new conditions: `cmp_open_duration_rates_vs_text` and `cmp_open_duration_rates_vs_fig1c` now have differing `membrane_potential` on their two sides ("-20 to +50 mV" against "+20 mV"); both already carry `conditions_ok` saying why (pooled range, ref. 9). No number changed.
- Model roles (the guide: a model that reduces the paper's own data is `processing` or `fit`): `coi_free_energy` changed from `role: model` to `role: processing` (models/coi_free_energy/model.yaml; p. 2). It takes RT ln of ratios of the paper's own Fig. 4B rates, a reduction of data and not a prediction of another measurement. `tail_mean` and `coi_rate_estimators` were already `processing`. `coi_open_duration` and `coi_burst_curve` stay `role: model`, the first reader's choice: they state what the scheme gives for durations; see `q_scheme_durations_are_identities` for why their outputs are not independent of the rates.
- Model inputs holding a condition as a fixed number: none. The only temperature a model uses is the input `T` of `coi_free_energy` (`temperature_added`); no `model.py` fixes a potential or a temperature. No model has two inputs of one canonical quantity.
- The record-specific points of the repair notes name other records; none concerns hoshi1990.

### Result

- `.venv/bin/boxgraph validate corpora/action_potential/records/hoshi1990`: SOUND, 0 errors, 6 warnings, the same six as before (all from `q_rate_estimators_inputs`).
