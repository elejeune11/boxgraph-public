# Audit of armstrong1977

Second reading against the page images (pp. 1, 3-6, 9, 11, 13, 16-18, 20-23). Date: 2026-12-10.

## Checked, no change needed

- Table V A, B, C (p. 18): every value in `data.yaml` (`tauh_*`, `tauoffon_*`, `tauhrec_*`, `tauQ_*`, `tauoff_*`, `tau1_*`, `tau2_*`) matches the page image, with its potential, experiment, temperature (8 degC; 5 degC for AU176A and JL215A) and the ditto marks.
- Table II B (p. 5): `If_*`, `tauf_*`, `Is_*`, `taus_*` for SE135C, AU216A, SE016C and SE046A match, with their pulse potentials.
- Table III (p. 13): `offon_table3`, all ten ratios and pulse potentials match; `offon_excess_printed` (19%) and `offon_sd_printed` (15%) match.
- Text values: `tauhrec_m150_text` and `tauoff_fig7a_text` (p. 9), `Q_min_fig6_text` (p. 9), `INa_min_fig6_text`, `immobilized_fraction` (p. 6), `tau_fig8_text` and `tauh_fig8_axon` (p. 11), `INa_noninact_discussion` and `free_charge_printed` (p. 16), `fast_fraction_printed` (p. 17), `g_single_channel` (p. 20: the image shows 10^-11 S), `tauh_m40_noise`, `fc_HH_printed`, `tau_gate_present_*`, `fc_present_*` (p. 23). All match.
- Models: the identity models (`immobilization_tracks_inactivation`, `charge_recovery_tracks_recovery`, `slow_off_tracks_recovery`), `corner_frequency` (1000/(2 pi tau[ms]) Hz), `fast_charge_fraction` (amplitude x time constant) and `offon_mean_sd` follow the words they cite. `free_charge_extrapolation` is marked reconstructed, as it should be. No added inputs are needed beyond what the questions already record. `added.yaml` is empty, and that is correct.

## Changes

- `state_diagram_fig12` (p. 22): the model's equation only described the microscopic-reversibility condition in words. I added the condition as printed: alpha1*gamma1*kappa1*beta0*delta2*lambda2 = kappa2*gamma2*alpha0*lambda1*delta1*beta1. The model is still not runnable.
- Added `tau1_AU176A` and `tau2_AU176A` (p. 18, Table V C), printed as the bounds "< 1.5" and "< 1" ms. The first reader mentioned them only in a note.
- Added `tauhrec_m140_text` (≈ 0.5 ms at -140 mV) and `tauh_0_text` (≈ 2.5 ms at 0 mV) (p. 11). Added the run `run_slowoff_text_m140` and the comparisons `cmp_slowoff_Se036A_m140` and `cmp_slowoff_AU216A_m140`, which set the text's value against the slow OFF time constants at -140 mV, as the paper does on p. 11.
- Added `inact_midpoint_fig6` (≈ -35 mV, pp. 6/9), the midpoint of the Fig. 6 (upper) inactivation curve, for cross-paper comparison with h_inf.
- Added Table IV (p. 17): all twelve tail time constants (`tauNa_tail_*`, `tauIg_tail_*`). The OCR reads "2o6" where the image shows 206. I also added the text's restatement on p. 16 (`tauNa_tail_text_*`, `tauIg_tail_text_*`) and six consistency comparisons (`cmp_tableIV_*`). I added the quantities `pulse_duration`, `sodium_tail_time_constant`, `gating_tail_time_constant` and `inactivation_midpoint_potential`.
- Added the question `q_table4_max_compared` (p. 16). It ties the existing `q_table4_text` (175/204 vs 171/224 us) to the new comparisons.

## Disagreements

- None that need a `reading` question. The first reader's scope choices (Table I, the Table II A ranges, the pronase rows and the K-current half-times on p. 11 are left out) are judgements and are left as they are.

## Re-read with the revised guide

Third reading, 2026-12-21, against the page images of pp. 4-7, 9, 11, 13, 16-20, 22 and 23. No figure was rendered or read.

### Audit: checked again, no transcription error found

- Tables II B (p. 5), III (p. 13), IV (p. 17) and V A, B, C (p. 18): every value, sign, unit, potential, temperature and experiment number in `data.yaml` matches the page image. Table IV's last entry is 206 on the image (the OCR reads "2o6").
- Text values on pp. 4, 6, 9, 11, 13, 16, 19, 20 and 23 match, including `g_single_channel` (10^-11 S on the image, "10-HS" in the OCR) and `fc_HH_printed` (19.9 Hz).
- `state_diagram_fig12` (p. 22): the loop condition in `equation` matches the printed line, alpha1 gamma1 kappa1 beta0 delta2 lambda2 = kappa2 gamma2 alpha0 lambda1 delta1 beta1. The other models follow the words they cite. No value or equation was corrected.

### Kind of value (`stat`, `n`, `spread`)

- `stat: single` on the 54 per-experiment values of Table V A, B, C (p. 18: `tauh_*`, `tauoffon_*`, `tauhrec_*`, `tauQ_*`, `tauoff_*`, `tau1_*`, `tau2_*` that carry an experiment number), the 16 values of Table II B (p. 5: `If_*`, `tauf_*`, `Is_*`, `taus_*`) and the 12 values of Table IV (p. 17: `tauNa_tail_p*`, `tauIg_tail_p*`; "a typical result", one axon, p. 16).
- `offon_excess_printed` (p. 13): `stat: mean`, `n: 10`, `spread: {sd: "15"}`, from "If all the values are averaged, OFF charge movement exceeds ON by 19%, with a standard deviation of 15%". The 10 is the number of rows of Table III; the text does not print it. `offon_sd_printed` is kept. `cmp_table3_excess` is now judged against 19 with that sd instead of the printed digits; the computed mean (18.8%) reproduced 19 before and does so now.
- Added `tauh_range_20`, `taus_range_20`, `tauh_range_80`, `taus_range_80` (p. 5, Table II A): the printed ranges of tau_h and of the slow ON time constant with their `n` (5 and 3 experiments). They were named only in `q_table2A_ratio` before. Table II A prints no temperature, so the two tau_h ranges carry none and `validate` warns of it (question `q_table2A_temperature`).
- Added `tauoff_range_text` (p. 9): "they range from ~0.4 to 0.7 ms", the text's summary of the slow OFF column of Table V C.
- Added `tauh_large_depol_text` (p. 19): tau_h "approximately 0.5 ms" during very large depolarizations. No potential or temperature is printed with it (`validate` warns of the missing temperature; `q_table2A_temperature`).
- Added `Q_lost_fig5_text` (p. 6): "About half of the charge is lost" in P2 after a 10-ms prepulse (Fig. 5).
- The paper prints no mean with SEM, no confidence interval and no median. Figs. 3, 6, 8, 9 and 10 carry no error bars.

### Specimens

- `specimen` on the same 70 per-experiment values of Tables II B (p. 5) and V (p. 18), with the paper's experiment number as the label: AU276C, SE016C, SE036A, SE056A, SE135D, JL235B, SE135C, AU216A, AU266A, Se106A, Se036B, Se096D, AU015A, AU146A, AU176A, JL215A, SE046A.
- The paper prints one experiment in two spellings: SE036A in Table V A (p. 18), Se036A in Table V C (p. 18) and Table III (p. 13). `tauoff_Se036A`, `tau1_Se036A` and `tau2_Se036A` carry the label "SE036A", so the seven values of that experiment are of one specimen; their notes give the spelling printed beside them. SE056A (Table V A) and Se056A (Table III) are the same case; only `tauoffon_SE056A_p20` carries that label. Question `q_specimen_labels` records this, and that the paper does not say an experiment number is one axon.
- Specimens measured in more than one table: SE135C (Tables II B and V B), AU216A (II B, V B, V C), SE016C (II B, V A), SE036A (V A, V C), SE135D (V A; its Table II B rows are after pronase and are not in the record).
- No label is given to `offon_table3` (p. 13: one table over eight experiment numbers), to the Table IV values (p. 17: the axon is not named), or to any figure datum (no figure names its axon). No run needed a `specimen` of its own.
- `corpora/action_potential/specimens.yaml` does not exist. No match with a specimen of another record was found: no other record uses these experiment numbers as far as this paper says.

### Conventions

- `membrane_potential`, `pulse_potential`, `prepulse_potential`, `inactivation_midpoint_potential`: `convention: {sign: 1, reference: absolute}`, with the quote in each description (pp. 5, 6, 11). The paper gives V_m as absolute potentials (holding potential -70 mV, pulses to +50 mV) but never says "inside minus outside" in words, and its voltages are not corrected for liquid junction potentials (p. 2). Question `q_convention_potentials` says so.
- `sodium_current_density`: `convention: {sign: -1, reference: absolute}`. The ordinate of Fig. 4b (p. 7) is labelled "-I_Na"; Fig. 4a plots I_Na as negative values.
- `fast_on_amplitude`, `slow_on_amplitude`: `convention: {sign: 1, reference: absolute}`. ON gating current is outward and printed positive (p. 4: "the upward trace is ON gating current ... the inward tails are OFF gating currents").
- No convention on `slow_tail_charge`, `fast_tail_charge`, `on_charge`, `charge_after_activation`, `charge_after_inactivation`: the paper does not state the sign of the plotted charges, nor the amount by which curve A of Fig. 10 is translated (p. 13). Question `q_convention_charges`.
- The paper prints no value relative to a resting potential or a holding level, so no `relative_to` and no added reference.

### Printed constants inside `model.py`

- `charge_span_ratio`: the potentials of the span, -70 and +20 mV (p. 13), were defaults in the code and settings of the model. They are now the inputs `V_lo` and `V_hi`, fed by the new data `span_V_lo` and `span_V_hi` (p. 13); `run_span_fig10b` names them and the two settings are gone. The arithmetic is the same. The validator's warning (it took the 20 mV for the 20% of `INa_noninact_discussion`) is gone. I could not print the run's value from this session to set it beside the earlier one (the `boxgraph run` command was refused); the validation ran it without error.

### Reaction scheme

- `state_diagram_fig12` (pp. 19, 22): no `scheme` added. The paper names a rate constant for each step of the loop on p. 22 but prints no value for any, and a scheme needs numerical points at which to check its cycles. The step-by-step assignment of the twelve symbols is written out in the bookkeeping question `q_scheme_fig12`.

### Ranges and referents

- `referent` on `immobilization_tracks_inactivation.tau_h`, `charge_recovery_tracks_recovery.tau_h` and `slow_off_tracks_recovery.tau_h` (measured; Table V footnotes, p. 18, and p. 9), and on `corner_frequency.tau` (p. 23: the time constant with which the inactivation gates open and close).
- No `range`. The one printed pair of bounds, "roughly 0.5-1 ms" for 1/(kappa_1 + lambda_1) (p. 23; `tau_gate_present_lo`, `tau_gate_present_hi`), holds for one of the two uses of `corner_frequency.tau`; the same port takes the Hodgkin-Huxley 8 ms. The Table II A ranges are of measured outputs, not of a model input.

### Not changed

- The 36 quantities with no `canonical` or `canonical_none` are left as they are (a warning of `validate`); mapping them is not part of this pass.
- `figures.yaml`, `readings.json`, `relations.yaml`, `comparisons.yaml`, `added.yaml` and `references.yaml` are untouched. Nothing was deleted or renamed.

## Fourth reading

2026-12-22, against the page images of pp. 2-14 and 16-23. No figure was rendered or read.

### Audit: checked again, no transcription error found

- Tables II A and II B (p. 5), III (p. 13), IV (p. 17) and V A, B, C (p. 18): every value, sign, unit, potential, temperature and experiment number in `data.yaml` matches the page image.
- Text values on pp. 4, 6, 9, 11, 13, 16, 17, 19, 20 and 23 match. `g_single_channel` is 10^-11 S on the image (p. 20). The ordinate labels 0.23 and 0.35 of Fig. 6 lower (`fig6l_left_ref`, `fig6l_right_ref`, p. 8) match.
- Models: the loop condition of `state_diagram_fig12` matches the printed line (p. 22). The other models follow the words they cite; none is a corrected form. No model holds a printed constant in its code.
- Roles: the three identity models, `corner_frequency`, `recovery_same_time_course` and `free_charge_extrapolation` predict a value from other values and stay `role: model`. The models that reduce the paper's own data already say so (`fig4b_semilog_decay` and `fig8_exponential_fits` are `fit`; `fig6_minima`, `long_pulse_offon`, `charge_span_ratio`, `fast_charge_fraction` and `offon_mean_sd` are `processing`). No role was changed.
- `added.yaml` stays empty: no run needs an input the paper does not print.
- Printed results not compared: none found beyond those already entered.

### Disagreements (no value changed)

- `tauhrec_m140_text`, `tauh_0_text` (p. 11): the earlier audit gave them `temperature: "8 degC"`. The sentence prints no temperature; "(8°C)" stands in the next sentence with the I_K half-time. Kept as a judgement; question `q_text_tauh_temperature` (kind `reading`).
- `tauh_m40_noise` (p. 23) is the Hodgkin-Huxley tau_h but sits under `inactivation_gate_time_constant` with 1/(kappa_1 + lambda_1). Kept; question `q_gate_time_constant_mapping` (kind `reading`).
- The I_K half-times of p. 11 (4.7 ms at 0 mV, 8 °C; ~0.4 ms at -140 mV) remain out of the record, as the first reader chose.

## Repairs for cross-record comparison

### Quantities mapped to the registry (`quantities.yaml`)

- `pulse_potential` → `canonical: membrane_potential` (p. 5: "a pulse from -70 to +50 mV"; Table V A, p. 18, heads the column V_m). Its convention was already `{sign: 1, reference: absolute}`. The values of tau_h in Table V A can now be reached by a model that takes a displacement, through the conventions. Where a datum carries both `pulse_potential` and `membrane_potential`, two conditions fall under one registry quantity; none of those data is of a mapped quantity. Question `q_pulse_potential_mapping`.
- `inactivation_recovery_time_constant` → `canonical: sodium_inactivation_recovery_time_constant`. It is the two-pulse quantity: recovery of peak I_Na in P2 against the interval after P1 (p. 9; Table V footnote B, p. 18).
- `prepulse_potential` → `canonical: prepulse_potential` (p. 6: V_P1, absolute).
- `membrane_potential`, `temperature` and `inactivation_time_constant` were already mapped.
- `canonical_none`, each with its reason, on the other 33 quantities. Most are gating-charge or gating-current quantities, which the registry does not hold. Those that come near a registry entry and are not mapped to it:
  - `charge_recovery_time_constant` (p. 18): recovery of charge, not of the conductance.
  - `inactivation_gate_time_constant` (p. 23): covers both the HH tau_h and 1/(kappa_1 + lambda_1).
  - `normalized_sodium_current_p2`, `residual_sodium_fraction` (pp. 6, 8): "something analogous to" h_inf, measured 0.7 ms after P1 and relative to no prepulse; not the steady-state variable.
  - `sodium_current_density` (p. 7): the sodium current alone, not the registry's ionic current.
  - `fast_on_time_constant`, `sodium_tail_time_constant` (pp. 3, 16): not tau_m.
  - `pulse_duration`, `recovery_interval`: lengths of a pulse and of a gap, not the running time of a time course.
  - `inactivation_midpoint_potential`, `single_channel_conductance`, `noise_corner_frequency`: no entry.
- `validate` no longer warns of unmapped quantities.

### Conditions put on the data (`data.yaml`; no printed value changed)

- Table V B (p. 18), `tauhrec_*` and `tauQ_*`: each row already carried the recovery potential (`membrane_potential`) and `temperature: "8 degC"` (footnote B). The report that they have no temperature does not hold for the record as it stands. **The prepulse is not printed**: not the potential or duration of P1, nor the potential of P2, in the table, its footnote, the text of p. 9 or the caption and inset of Fig. 6 lower (p. 8). Nothing was added. Question `q_tableVB_prepulse` (kind `unstated_input`).
- Table V C (p. 18), `tauoff_Se036A`, `tauoff_AU015A`, `tauoff_AU146A`, `tauoff_AU176A`, `tauoff_AU216A`, `tauoff_JL215A`: `pulse_duration: "10 ms"` (footnote: "Determined at the end of a 10-ms pulse").
- Table V C (p. 18), `tau1_*` and `tau2_*` (ten values): the tail potential of the row as `membrane_potential` ("-140 mV" or "-150 mV"). It was only in the notes.
- `tauoff_fig7a_text` (p. 9): `pulse_duration: "10 ms"` ("After a pulse to +10 mV for 10 ms").
- `offon_table3` (p. 13): `pulse_duration: "10 ms"` (footnote: "Pulse duration in all cases was 10 ms"). The return potential differs by row (-150 or -140 mV) and stays in the note: a table datum has one index.
- `Q_lost_fig5_text` (p. 6): `pulse_duration: "10 ms"`, `recovery_interval: "0.7 ms"` ("applied 0.7 ms after termination of a 10-ms prepulse").
- `tau_fig8_text` (p. 11): `membrane_potential: "-150 mV"` (caption of Fig. 8: "-150 → 0 → -150 mV").
- `offon_long_pulse_m140` (p. 13, with Fig. 9b, p. 12): `pulse_potential: "0 mV"`.
- `INa_p2_fig6u`, `Q_p2_fig6u` (p. 8, the inset of Fig. 6 upper): `pulse_potential: "30 mV"` (P2), `recovery_interval: "0.7 ms"`, `membrane_potential: "-70 mV"`. They were in a note. The duration of P1 is not printed for this figure and is not entered.
- `ON_fig10a` (p. 13): `pulse_duration: "10 ms"` ("ON is the integral of current during a 10-ms pulse"). `A_fig10a`: `prepulse_potential: "+20 mV"`; `I_fig10b`: `prepulse_potential: "-20 mV"` (pp. 13, 14). The 0.6 ms and 15 ms of those first pulses stay in the figure readings' `what`: the record has no quantity for the duration of a prepulse.
- Not added, because not printed: a temperature for Tables II A, II B, III and IV (pp. 5, 13, 17) and for `tauh_large_depol_text` (p. 19). `validate` still warns of three values of tau_h without a temperature (`tauh_range_20`, `tauh_range_80`, `tauh_large_depol_text`; question `q_table2A_temperature`).
- Effect on the record's comparisons, checked by going through each one's two sides (not by a build before and after, which this session could not make): the only pairs whose new conditions differ are `cmp_fig8_slow_tau1_Se036A` and `cmp_fig8_fast_tau2_Se036A` (-150 against -140 mV), and both already said why in `conditions_ok`. In every other comparison the added condition is on one side only or equal on both. The validation ran every run and comparison without error.

### Model inputs

- No model of the record computes a quantity for which the registry requires a condition while holding that condition as a number in its code. The only model with an output of a mapped quantity is `fig4b_semilog_decay` (tau_h from the points of Fig. 4b, `role: fit`); its temperature comes from the conditions of its input curves. Nothing to change.
- `charge_span_ratio` has two inputs of `pulse_potential`, now the registry's `membrane_potential`. Their descriptions already say which is which (`V_lo`: lower potential of the span; `V_hi`: upper). It is `role: processing`.

### Other files

- `questions.yaml`: added `q_tableVB_prepulse`, `q_pulse_potential_mapping`, `q_gate_time_constant_mapping`, `q_text_tauh_temperature`.
- `source.yaml`: `notes` extended.
- No model, run, comparison, figure reading or reference was changed. Nothing was deleted or renamed.
