# Audit of armstrong1973

Second reading against page images 1-3 (2026-12-10). Figures were not rendered or read; that is left to the figure job.

## Values checked, no change needed

- Every datum in the first reading matches the page image in digits, sign, power of ten, unit and page: `charge_density_100` (about 300 e/um^2, p. 3), `charge_per_channel_hh` (six, p. 3), `channel_density_printed` (50, p. 3), `channel_density_chandler_meves` (less than 100, p. 1), `gating_peak_fig2` (0.13 pA um^-2, p. 2), `rise_time_fig2` / `rise_points_fig2` / `point_interval_fig2` (80 us, four points, 20 us, p. 2), `na_to_gating_ratio` (about 300, p. 2), `on_off_difference_exp1/2` (2 %, 8 %, p. 3), `ttx_conc` (2 x 10^-7 M, p. 1; the OCR reads "10- 7", the image shows 10^-7), `pulse_interval` (12 ms, p. 2), the window delays (10-30, 30, 20 us, pp. 1-2), the pulse counts (4,000 and 2,000), the holding potentials (-50, -70, -100 mV), the temperatures (3.5 degC and 2 degC, p. 2), `csf_internal` (550 mM, p. 2).
- `temperature_fig2`: the quote comes from the Na-current (lower trace) part of the Fig. 2 caption. The gating-current part reads "3S C" in the OCR, and the image shows 3.5 degC for it too, so the value holds for `gating_peak_fig2`'s conditions. No change.
- Models `channel_density` (Q/z, p. 3) and `rise_time` (n x dt, p. 2) match the arithmetic the paper describes in words. No change.
- References 1-7 (p. 3) match the image, including ref. 3's printed year 1965 (already a question, `q_ref3_year`).
- `added.yaml` is empty. The record needs no unstated input: both models use only printed values.

## Changes (additions only)

- Added `pulse_amp_fig2` (70 mV, p. 2): the pulse amplitude of the Fig. 2 gating trace.
- Added `pulse_amp_fig3_hold50` (80 mV, p. 2, Fig. 3b label "-50, ±80").
- Added `pulse_amp_hold100` (100 mV, p. 3): the pulse amplitude behind the 300 e/um^2 charge.
- Added `point_interval_fig1d` (10 us per point in the Fig. 1d test, p. 2).
- Added `window_delay_fig3d` (20 us after the *end* of the pulses, Fig. 3d caption, p. 2).
- Added `csf_internal_fig3d` (275 mM CsF, with 138 mM KF + 200 mM sucrose in the note; Fig. 3d caption, p. 2).
- Added `calib_fig1d_lower` (2.5 pA/um^2) and `calib_fig1d_upper` (0.05 pA/um^2) (Fig. 1 caption, p. 1), with a new quantity `current_density_calibration`.

## Disagreements and new questions

- `q_audit_fig3_panel_ids` (p. 2): ids `holding_fig3a` (-50 mV) and `holding_fig3b` (-70 mV) swap the Fig. 3 panels. On the page, panel a is "-70, ±70" and panel b is "-50, ±80". The values are right. The ids are kept, because renaming would delete data.
- `q_audit_fig2_window_arrow` (p. 2, possible_error): the text says the Fig. 2 window opened "at the arrow on the right", but the caption says the left arrow.
- `q_audit_amplifier_gain` (p. 1): Fig. 1a prints a gain of x2700. It is not in the OCR text, so it is not recorded as a datum.
- `q_figures_unread` gives its scale bars as "0.05 and 10 pA/um^2, 0.02 and 0.05 pA/um^2". These are the bars of Fig. 2 and Fig. 3; Fig. 1d's bars are 2.5 and 0.05 pA/um^2 (now data). Recorded here only; the question itself is not changed.
- No further printed model result was found to compare. The paper's only arithmetic is the 300/6 = 50 quotient, and that is already compared. The other claims (gating current about 100x faster than Schneider and Chandler's, TTX has no effect) are qualitative and print no numbers.

## Re-read with the revised guide

Third reading against page images 1-3 (2026-12-21). Figures were not rendered or read. No datum, quantity, model, run, comparison, question, figure reading or relation was deleted or renamed; no result changed.

### Audit again: values and models

- Every `printed` value in `data.yaml` was checked again against the page images (pp. 1-3): digits, sign, power of ten, unit and page all match. No transcription error found, none corrected.
- Models `channel_density` (p. 3), `rise_time` (p. 2) and the processing models `gating_peak`, `na_peak`, `peak_ratio`, `charge_integral` (pp. 2-3) match the paper's words; the paper prints no equation. No change to any `model.py`.
- Added `calib_fig2_upper` (0.05 pA/um^2) and `calib_fig2_lower` (10 pA/um^2): the calibration bars of Fig. 2 (p. 2). The labels are on the figure and not in the page text, so the citation quotes the caption and `where` gives the label.
- Added `calib_fig3a` (0.02), `calib_fig3b` (0.02), `calib_fig3c` (0.05), `calib_fig3d` (0.05 pA/um^2): the calibration bars of Fig. 3 (p. 2), checked on the page image (the OCR garbles them: "0.02 PA/pm21", "0,05 pit/pm"), cited by the caption with the label in `where`.
- Disagreement, `on_off_difference_exp1` (p. 3): it carries `pulse_amplitude: 70 mV`, but the paper gives ±70 mV only "for example" and does not print the conditions of the two experiments. Left as entered; new question `q_reread_onoff_conditions`.
- No further printed result of a model was found to compare (as in the first audit). `added.yaml` stays empty: no model needs an unstated input.

### Fields of the revised guide

- Convention, `holding_potential` (pp. 1-2): `{sign: 1, reference: absolute}`. Printed plainly and signed, depolarization positive. The paper does not say "inside minus outside" in words; question `q_reread_potential_convention` says what the declaration rests on.
- Convention, `pulse_amplitude` (p. 2, Fig. 2 and 3 captions): `{sign: 1, reference: relative}` with no `relative_to`, because each pulse is a step from the holding potential of its own record (three different data). The validator warns about the missing single reference; that warning is left standing. Same question.
- Convention, `gating_current_density_peak`, `gating_current_density`, `na_current_density` (pp. 1-2): `{sign: 1, reference: absolute}`, outward positive ("yielding an outward current", "a negative (inward) current"). The zero level is less plainly given; question `q_reread_current_zero`.
- No convention declared for `rc_test_current_density` and `rc_test_summed_current_density` (Fig. 1d, p. 1): the paper gives no direction or zero for the test circuit's current (said in `q_reread_current_zero`). None for `na_current_amplitude_peak` or `gating_charge_density`, which are sizes without a sign.
- Kind of value: `stat: single` on `gating_peak_fig2`, `rise_time_fig2`, `na_to_gating_ratio` (one record of one axon, p. 2) and on `on_off_difference_exp1`, `on_off_difference_exp2` ("2 % in one experiment and 8 % in the other", p. 3). The paper prints no mean, no number of axons and no spread, so no `n` or `spread` anywhere. `charge_density_100` ("in our experiments is about 300", p. 3) is left without a kind: the paper does not say whether it is a mean or one experiment's value.
- Specimen: none entered. The paper prints no label for any axon, only "from the same axon" (Fig. 2) and "a, b, c, from one axon, d, from another" (Fig. 3), p. 2. Question `q_reread_specimens`. No match to report for `specimens.yaml`.
- Referents, model `channel_density` (p. 3): `Q` is the net gating charge movement measured in the authors' experiments (`known: measured`); `z` is the net charge of the gating particles that activate each Na channel, taken from ref. 1 (`known: mapped`). The paper prints no bounds for either, so no `range`.
- Printed constants in `model.py`: the validator gives no such warning. The only number in the code is the elementary charge in `charge_integral`, which the paper does not print.
- Reaction schemes: none. The paper states no states-and-rates model (open and closed positions of the gating particles are described in words only, with no rates).
- `fitted_to`, `basis`: nothing in the paper is fitted or set for a model.
- Registry: gave `canonical_none` with the reason to the 21 quantities that had neither mapping (p. 1-3; the three existing `canonical` mappings are unchanged).
- New questions: `q_reread_potential_convention` (p. 1), `q_reread_current_zero` (p. 2), `q_reread_onoff_conditions` (p. 3), `q_reread_specimens` (p. 2).

## Audit for the cross-record repairs

Fourth reading against page images 1-3 (2026-12-22). Figures were not rendered or read. No datum, quantity, model, run, comparison, question or figure reading was deleted or renamed; no printed value and no `model.py` was changed, so no result changed.

### Values, models, unstated inputs

- Every `printed` value in `data.yaml` was checked again against the page images: digits, sign, power of ten, unit and page match (p. 1: `ttx_conc` 2 x 10^-7 M, `channel_density_chandler_meves` less than 100, `window_delay_fig1d` 30 us, `pulses_fig1d` 4,000, `calib_fig1d_lower` 2.5 and `calib_fig1d_upper` 0.05 pA/um^2; p. 2: `gating_peak_fig2` 0.13 pA/um^2, 80 us, four points, 20 us and 10 us per point, about 300, 12 ms, 10-30 us, 20 us, 2,000, -50/-70/-100 mV, 70 and 80 mV, 3.5 and 2 degC, 550 and 275 mM CsF, bars 0.05, 10, 0.02, 0.02, 0.05, 0.05 pA/um^2; p. 3: about 300, six, 50, 2 %, 8 %, 100 mV). No transcription error found, none corrected.
- Models `channel_density` (p. 3) and `rise_time` (p. 2) match the arithmetic the paper states in words; the paper prints no equation. `gating_peak`, `na_peak`, `peak_ratio`, `charge_integral` are reductions of the paper's own records and are already `role: processing` (`charge_integral` also `reconstructed`). `rise_time` is `role: processing` too. `channel_density` stays `role: model`: it is the paper's own inference of a channel density from a charge, not a reduction of a record.
- No further printed result of a model was found to compare. `added.yaml` stays empty: no model needs an unstated input.
- Disagreement kept from the earlier audits, unchanged: `on_off_difference_exp1` (p. 3) carries `pulse_amplitude: 70 mV`, which the paper gives only "for example" (`q_reread_onoff_conditions`).

## Repairs for cross-record comparison

- Registry, `time_after_window_opening` (pp. 1-2): its `canonical_none` said "the registry holds no time axis"; the registry now has `time`. Replaced by `canonical: time`, with a description that gives the zero (the opening of the window: 20 us after the beginning of the pulses in Fig. 2 and 3a-c, 30 us in Fig. 1d, 20 us after the end of the pulses in Fig. 3d). No convention is declared: the offset from the step differs between records. New question `q_repair_time_zero`.
- Registry, the other new entries (prepulse_potential, sodium_inactivation_recovery_time_constant, conductance_onset_delay, gating_exponent, potassium_conductance, sodium_conductance, frequency_current_slope, spike_time_explained_variance, excitability_class): none is a quantity of this letter. It prints no prepulse, no conductance, no recovery, no firing and no class label. Every other quantity keeps its `canonical` or `canonical_none` as entered. `gating_current_rise_time` is the time to the peak of a gating-current record, not the delay of a conductance, so it is not mapped to `conductance_onset_delay`.
- New quantity `k_concentration_internal` (`canonical: internal_potassium_concentration`) with data `kf_internal_fig2` (275 mM KF, Fig. 2 caption, p. 2) and `kf_internal_fig3d` (138 mM KF, Fig. 3 caption, p. 2). The sucrose concentrations (400 and 200 mM) stay in notes; the record has no quantity for them.
- Conditions, `rise_time_fig2` (p. 2): added `temperature: 3.5 degC`. It is the same Fig. 2 trace as `gating_peak_fig2`, whose caption prints the temperature.
- Conditions, `na_to_gating_ratio` (p. 2): added `holding_potential: -70 mV`, `pulse_amplitude: 70 mV`, `temperature: 3.5 degC`, the conditions the Fig. 2 caption and labels print for both traces, with a note that the solutions differ between the two traces.
- Conditions, `gating_peak_fig2` and `gating_fig2_curve` (Fig. 2 caption, p. 2): added `cs_concentration_internal: 550 mM`. No TTX condition: the caption says only "Tris seawater" for this trace, and the text says TTX was used "in many experiments" (p. 1).
- Conditions, `na_fig2_curve` (Fig. 2 caption, p. 2): added `k_concentration_internal: 275 mM`.
- Conditions, `gating_fig3a_curve`, `gating_fig3b_curve`, `gating_fig3c_curve` (Fig. 3 caption, p. 2): added `ttx_concentration: 2 x 10^-7 M` and `cs_concentration_internal: 550 mM`.
- Conditions, `gating_off_fig3d_curve` (Fig. 3 caption, p. 2): added `ttx_concentration: 2 x 10^-7 M`, `cs_concentration_internal: 275 mM`, `k_concentration_internal: 138 mM`.
- Conditions not added because the paper does not print them: the temperature and solutions of `charge_density_100` and `channel_density_printed` ("in our experiments", p. 3); every condition of `on_off_difference_exp1/2` (p. 3); the absolute potential during any pulse (pp. 2-3); a number for the external potassium of "K-free" Tris seawater (p. 2); a label for any axon. New question `q_repair_pulse_potential`.
- `pulse_amplitude` (p. 2): not mapped. It is a step from the holding potential of its own record, not a membrane potential and not a displacement from rest. The validator's warning about its missing `relative_to` is left standing: the holding potential differs between records, so no single datum is the reference.
- Model inputs: no model of the record gives a registry quantity that requires a condition, and no `model.py` holds a temperature or other condition as a fixed number. Nothing to declare.
- No model has two inputs of one canonical quantity. No class labels. Nothing of the list "for particular records" names this record.
