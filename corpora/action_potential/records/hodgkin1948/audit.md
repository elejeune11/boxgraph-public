# Audit of hodgkin1948

Second reading, 2026-12-10, against the page images of every page that carries a
recorded number (pp. 2, 5-17, 18-19). Figures were not read (left to the figure pass).

## Checked, no change

- Every datum in `data.yaml` was checked against its page image: digits, decimal points
  (the OCR's "7-4" etc.), exponents (Table 2 "10-1" is 10^-9 on p. 14; Text-fig. 7 "10-A" is
  10^-9 on p. 15), units and pages. No transcription error was found.
- `table1_longest_intervals` (p. 8): all nine rows of both columns match the page.
- Table 2 (p. 14): all 23 entries match the page.
- Models `safety_factor` (p. 16), `log_correlation` (p. 8) and `refractory_only_frequency`
  (pp. 7-8, 13) are faithful to the paper's words (all `from_words`); `membrane_capacity` is
  correctly marked `reconstructed`. The paper states no equation, so there is no printed
  symbol, sign or factor to compare.
- `cmp_table1_corr`: recomputed independently, r = 0.870 over the nine rows (0.88 printed);
  the existing question `q_corr_rows` covers it.
- No unstated input feeds a current run, so an empty `added.yaml` is correct.

## Changes (transcription)

- `ref-fessard1936` (p. 19): printed volume is "II.", not "I.", and the title word is
  "rythmique", not "rythmiques"; corrected to the print.
- `ref-gasser1937` (p. 19): the book title is printed "Electrical Sign of Nervous
  Activity"; "Signs" corrected to the print.
- `ref-cajal1899` (p. 19): printed "sistema nervosa", not "nervoso"; corrected.

## Additions

- `ref-hodgkin-rushton1947` (p. 17): cited in the text, missing from the printed list;
  added with question `q_ref_hodgkin_rushton1947` (possible_error).
- `fig8_current_a`, `fig8_current_b` (p. 15, Text-fig. 8 caption): the propagating and
  non-propagating currents at about 6 hr, under a new quantity `stimulus_current` (an applied
  current, not a rheobase). Question `q_fig8_rheobase_bracket` (reading) notes that Table 2's
  24.8 x 10^-9 amp lies between them, unlike the 3 hr value, which equals a current applied.
- `class2_supernormal_increase`, `class2_supernormal_peak_time`,
  `class2_supernormal_end_time` (p. 13): the printed approximate features of the class 2
  recovery curve (nearly 30 %, about 3.5 msec, about 11 msec), measurements that a class 2
  model can be checked against; new quantities `supernormal_excitability_increase`,
  `supernormal_peak_interval`, `supernormal_end_interval`. They are approximate and get no
  verdict.
- `q_class2_excess_zero` (p. 13, unstated_input): the figure pass will need an excess of 0
  for the 540/sec run of `refractory_only_frequency`; the paper states it in words.

## Disagreements (recorded as questions, first reading left as it is)

- `q_sf_text_2_8` (p. 17): 36.6/12.9 = 2.837 rounds, not truncates, to 2.8; the conclusion
  stands. Recorded as `q_sf_text_2_8_rounding` (reading).

## Not added (judgement left with the first reader)

- The approximate rheobase magnitudes in the captions of Text-figs. 1, 4, 5, 6 (about 8, 4, 8
  and 6 x 10^-9 amp) and the 45 mV spike of Text-fig. 4 (p. 10), left out by the first reader
  as feeding no model.
- The text restatements of Table 2 on p. 14 (160 msec, about 120 msec, 9/sec, 89/sec, about
  70 impulses, "did not exceed 6 msec", "7 msec"): they agree with the table and add no check
  beyond those already made.

## Revision, batch 2

Nothing was deleted or changed in the earlier data, models, comparisons or questions.

1. Shared spike features: no change. No model of this record detects spikes or computes a rate,
   threshold, width, adaptation or f-I feature from a trace (the paper has no simulation; its
   models are arithmetic on printed values and recovery curves), so there is no own code to
   replace with `spikes.py`. The new `class_shared_rule` imports `spikes.excitability_class`.
2. Results printed as labels:
   - New quantity `excitability_class` (dimension category).
   - New label data: `class_pl2_axon` = class 1 (p. 5, the example of the Class I section),
     `class_fig6_axon` = class 2 (p. 12, the example of the Class 2 section), `class_t2_axon_3h`
     = class 1 (p. 14, "clearly falls into the first class"), `class_t2_axon_6h` = class 3
     (p. 14, the example of the Class 3 section; not said in so many words, question
     `q_class_6h_label`).
   - New data `t2_current_2x` (p. 14, Table 2: "twice the rheobase", the current of the impulse
     counts) and `t2_no_repeat_up_to_6h` (p. 14, "did not repeat ... up to 2.5 rheobase"; checked
     on the page image).
   - New models, the paper's definitions in its words (`from_words`, role processing):
     `class_by_lowest_rate` (lowest repetition frequency below 50/sec -> class 1, 75/sec or more
     -> class 2, between -> None; pp. 2, 13, 18) and `class3_by_failure` (at most one impulse from
     a long current above rheobase -> class 3, else None; pp. 5, 12). Rule and its limits in
     `q_class_rule_words` (choice).
   - New runs and comparisons (reproduction): `cmp_class_pl2` (input ~13/sec at 1.05 rheobase,
     p. 8), `cmp_class_fig6` (90/sec at rheobase, p. 13), `cmp_class_t2_3h` (Table 2 lowest
     frequency 9/sec, p. 14), `cmp_class_t2_6h` (Table 2: 1 impulse at twice rheobase, p. 14).
     All four give the paper's label.
   - New model `class_shared_rule` (the corpus's `spikes.excitability_class`, shared defaults)
     on the two printed rates of an axon, compared as consistency checks: `cmp_class_shared_fig6`
     (90 and 150/sec -> class 2, as printed) and `cmp_class_shared_t2_3h` (9 and 89/sec: fraction
     0.101, just above the shared 0.1 bound -> no label, against the paper's class 1). Why the
     paper's words, not the shared rule, are this record's rule: `q_class_shared_rule` (choice).
     The validator warns that the inputs of these two runs are at different currents; that is
     intended (a two-current sweep).
   - `q_classes_qualitative` is kept as written; source.yaml notes updated to say the classes are
     now compared as labels.
3. Fits: no change. The record has no comparison of purpose fit_quality and no fitted model; the
   paper prints no uncertainty (SD, SEM, ±) for any value.

## Re-read with the revised guide

Third reading, 2026-12-21. Nothing was deleted or renamed; `figures.yaml`, `readings.json` and
the models' code were not touched, so no result changes.

### Second audit of the existing record

- Numbers: the data of pp. 2, 6, 7, 8, 13, 14, 15, 16 and 17 were checked again on the page
  images (Table 1, Table 2, the captions of Text-figs. 7 and 8, the safety-factor text). No
  transcription error. In particular the OCR's "198" in Table 1 (p. 8) is "98" behind a
  bracket on the page, as `table1_longest_intervals` has it, and "9-3 x 10-1" in Table 2
  (p. 14) is 9.3 x 10^-9 (`t2_rheobase_3h`).
- Models: the paper prints no equation; the `from_words` models match the words on pp. 7-8,
  13 and 16, and `membrane_capacity` stays `reconstructed`. No change.
- Added inputs: still none needed; no `added.yaml`.
- `fig7_current_a`, `fig7_current_e` (p. 15, Text-fig. 7 caption) and `fig8_current_c` (p. 15,
  Text-fig. 8 caption): added. The first audit recorded only records b-d of Text-fig. 7 and a,
  b of Text-fig. 8; these are the remaining three applied currents (9.5 x 10^-9 amp cathodic;
  10.5 and 28.0 x 10^-9 amp anodic), measured data of the Table 2 axon. The anodic two are
  printed as magnitudes with the word "anodic"; each has a `note` saying so. No model of the
  record takes them, so no run or comparison was added.
- No printed result that the paper claims from a model is left uncompared: the remaining
  uncompared numbers are approximate or bounds (listed under "Not added" above).

### Fields of the revised guide

- Specimen (pp. 5-15): `specimen` added to 67 data. The paper numbers no axon and names each
  by its figure or table, so the labels are "axon of Text-fig. 2a and Pl. 2" (the paper's
  phrase, pp. 7-8: `class1_freq_pl2_1_4`, `class1_freq_pl2_1_05`, `class_pl2_axon`,
  `pl2_freq_if_refractory_only`, `current_excess_5pct`, `fig2a_recovery_curve`,
  `fig2a_recovery_points`); "axon of Text-fig. 6" (pp. 12-13: `class2_freq_rheobase`,
  `class2_freq_2_41`, `class2_subthreshold_oscillation`, `class2_supernormal_increase`,
  `class2_supernormal_peak_time`, `class2_supernormal_end_time`, `class_fig6_axon`,
  `class2_freq_if_recovery_only`, `current_excess_rheobasic`, `fig2b_recovery_curve`,
  `fig2b_recovery_points`); "axon of Text-fig. 1" (pp. 6-7: `fig1_subthreshold_depolarization`,
  `fig1_spike_amplitude`, `fig1_delay_A`); "axon of Table 2" (pp. 14-17: every `t2_*`,
  `fig7_*`, `fig8_*`, `text_*` and `end_*` datum, `class_t2_axon_3h`, `class_t2_axon_6h`);
  "axon of Text-fig. 3a" and "axon of Text-fig. 3b" (p. 9: the five `fig3a_*` / `fig3b_*`
  data). How the labels were formed, and which data have none: `q_specimen_labels`
  (bookkeeping). Runs take their specimen from their inputs; none needed a label of its own.
  No match with a specimen of another record was found.
- Conventions (pp. 2, 6, 15, 16): none declared. The potentials of this record
  (`action_potential_height`, `critical_depolarization`, `subthreshold_depolarization`) are
  externally recorded sizes of a change from the resting level, reduced by an approximate
  short-circuit factor, with no resting potential printed, so printed = sign x (value -
  reference) does not hold for them: `q_convention_potentials` (reading). The currents
  (`stimulus_current`, `rheobase_current`) are printed as magnitudes with "cathodic" or
  "anodic", with no direction named positive: `q_convention_currents` (reading).
- Kind of value (`stat`, `n`, `spread`): nothing added. The paper prints no mean, median,
  SD, SEM or number of axons or trials ("about 50 % of the axons studied", p. 5, has no
  count). Its ranges are already the `printed` values (`class1_frequency_range`,
  `class2_frequency_range`, `passive_time_constant_range`, `temperature_range`). Tables 1
  and 2 give extremes ("longest", "lowest ... observed") and single readings of one axon
  without saying so in a word the field has; left unset rather than guessed.
- Printed constants inside `model.py`: the validator gives no such warning for this record.
  The bounds 50/sec and 75/sec of `class_by_lowest_rate` are settings with their pages, as
  the first reader chose; left as they are.
- Reaction schemes: none. No model of the record is a set of states with transition rates.
- Ranges and referents on model inputs: none. The paper gives no bounds for, and no account
  of what stands behind, any input of these models beyond the definitions already quoted.
- Registry mapping: `canonical` / `canonical_none` left as found (5 of 30 mapped); the
  validator's warning about the other 25 is for the registry job, not this pass.

## Re-read for cross-record comparison

Fourth reading, 2026-12-22. Nothing was deleted or renamed, no printed value was changed, and
no `model.py`, `figures.yaml` or reading code was touched, so no computed result changes.
The validator says SOUND (0 errors; the two remaining warnings are the intended two-current
inputs of `run_class_shared_fig6` and `run_class_shared_t2_3h`).

### Second audit of the existing record

- Numbers: every printed datum was checked again on the page images of pp. 2, 6, 7, 8, 9, 13,
  14, 15, 16 and 17 (digits, decimal points, exponents, units, page). No transcription
  error. Checked in particular: Table 1 (p. 8), nine rows, "98" behind a bracket where the
  OCR has "198"; Table 2 (p. 14), 9.3 x 10^-9 and 24.8 x 10^-9 amp, 1.0 and 0.97 uF cm^-2;
  the captions of Text-figs. 7 and 8 (p. 15), all six currents x 10^-9 amp; 7.4 mV, 53 mV,
  7.15 and 1/2.5 (p. 16); "from 53 to 37 mV", "7.4 to 12.9 mV", "from 7.4 to 2.8" (p. 17);
  "14 and 16° C" (p. 2); "lasting 17/sec." (p. 6) is as printed (`q_stimulus_17_sec`).
- Models: the paper prints no equation. The `from_words` models match the words of pp. 2, 5,
  7-8, 12-13 and 16; `membrane_capacity` stays `reconstructed`. No equation was changed.
- Added inputs: none is needed by any run; there is still no `added.yaml`.
- Disagreements with the first reader: the role of two models (below, `q_roles_processing`).
  No other.

### Additions

- `class1_highest_initial_frequency` (p. 5): "started at a frequency which might be as high
  as 80/sec.", the upper value that goes with the recorded "lower limit of about 6/sec."; a
  measured firing frequency not yet in the record. No model takes it.
- `cmp_refr_vs_actual_pl2` (p. 8) and `cmp_refr_vs_actual_fig6` (p. 13), purpose validation:
  the paper's own test of the refractory-only frequency (240/sec. and 540/sec., read from the
  recovery curves) against the rate the same axon actually gave at the same current (about
  13/sec.; 90/sec. at rheobase). The paper makes both comparisons in its text and reports the
  hypothesis as failing; the record had only the reproductions of 240 and 540. Neither
  measured rate prints a spread, so neither gets a verdict word.

### Repairs for cross-record comparison

- Registry mapping (`quantities.yaml`): all 31 quantities now have `canonical` or
  `canonical_none`.
  - `repetition_frequency` -> `firing_frequency` (pp. 2, 5, 6, 8, 13, 14, 18): the frequency of
    impulses of a repetitive discharge, 1/[time].
  - `impulse_count` -> `spike_count` (p. 14, Table 2).
  - `excitability_class` -> `excitability_class` (pp. 2, 5, 12, 14, 18). The record's quantity
    is a label (dimension category) and the registry's entry is written dimensionless; the
    validator accepts the mapping and the labels stay as printed: `q_class_registry_dimension`
    (bookkeeping).
  - `canonical_none`, with the reason on each: `action_potential_height`,
    `critical_depolarization`, `subthreshold_depolarization` (externally recorded sizes of a
    change, not absolute potentials and not the 1952 displacement; p. 2, p. 16),
    `safety_factor`, `specific_membrane_resistance` (ohm cm^2, not an input resistance),
    `response_time`, `longest_response_time`, `longest_repetition_interval`,
    `repetition_interval`, `local_response_crest_time`, `subthreshold_oscillation_frequency`
    (oscillations of the potential, not impulses; p. 13), `log_correlation_coefficient`,
    `current_over_rheobase`, `current_excess_over_rheobase`, `log10_current_over_rheobase`
    (a ratio to rheobase is neither `injected_current` nor `rheobase_current`), `excitability`,
    `shock_interval`, the three `supernormal_*` features, `time_after_isolation`, and
    `passive_charging_time_constant` (pp. 10-11: "a time constant of 5-15 msec." of the passive
    charging at the electrode; the paper does not say it is Table 2's membrane time constant,
    so it is not stretched onto `membrane_time_constant`).
  - Conventions: none added. The mapped quantities are frequencies, counts and labels, whose
    sign and zero do not matter; the potentials and currents stay as `q_convention_potentials`
    and `q_convention_currents` left them (first reader's judgement, pp. 2, 15, 16).
- `stat` on the firing data (pp. 6, 8, 13, 14): `stat: single` and a `note` with the paper's
  words on the ten values that are of one axon at one current (`class1_freq_pl2_1_4`,
  `class1_freq_pl2_1_05`, `class2_freq_rheobase`, `class2_freq_2_41`,
  `pl2_freq_if_refractory_only`, `class2_freq_if_recovery_only`, `t2_lowest_freq_3h`,
  `t2_initial_freq_2x_3h`, `t2_impulses_2x_3h`, `t2_impulses_2x_6h`). The four values said of
  a whole class (`class1_frequency_range`, `class2_frequency_range`,
  `class1_lowest_frequency_adapted`, `class2_lowest_frequency`) and the new 80/sec. have a
  `note` and no `stat`: they are ranges or limits over axons, which the field has no word for.
  Which statistic each rate is (initial, maintained, lowest observed, or not said):
  `q_firing_frequency_statistic` (reading).
- Conditions on the datum: `temperature: "14 to 16 degC"` (p. 2, "The experiments were made at
  temperatures between 14 and 16° C") added to the 74 data that are measurements of the
  experiments or values the paper derives from them, including the figure readings and the
  class labels. Not added to `temperature_range` itself, to the three values that are only a
  current setting (`t2_current_2x`, `current_excess_5pct`, `current_excess_rheobasic`) or to
  `table1_log_correlation` (a statistic). The paper prints one range for all experiments and
  no temperature for any single axon. Current strength, time after isolation and specimen were
  already on the data and are unchanged.
- Not added, because the source does not support it: an absolute stimulus current as a
  condition of the frequencies and counts. The paper gives each current as a multiple of
  rheobase; the absolute rheobase is exact only for the Table 2 axon (p. 14), approximate in
  the captions of Text-figs. 1, 4, 5, 6 and absent for Pl. 1 and Pl. 2, and it is a current
  through an axon across external electrodes, with no membrane area. `q_current_only_relative`
  (reading).
- Model inputs holding a condition as a fixed number: none. No `model.py` of the record holds a
  temperature or any other condition; no model output is a registry quantity that requires one.
- Roles (models that reduce the paper's own data): `safety_factor` (p. 16, a ratio of two
  readings) and `membrane_capacity` (p. 14, C from the measured time constant and resistance;
  its output is the registry's `specific_membrane_capacitance`) changed from `role: model` to
  `role: processing`, so that neither is listed as predicting another record's measurement.
  Their runs and comparisons are unchanged. `log_correlation`, `supernormal_features` and the
  three class rules were already `processing`. `refractory_only_frequency` stays `model`: it
  is the hypothesis the paper states and tests (pp. 7-8, 13). `q_roles_processing` (reading)
  records the change and that the first reader had entered both as `model`.
- Two inputs of one canonical quantity: `class_shared_rule` takes two firing frequencies;
  `f_onset` and `f_strong` now each have a `description` saying which is which. `f_low` of
  `class_by_lowest_rate` has one too (the lowest rate the axon gives, not a rate at any current).
- A helper script used to make the edits to `data.yaml` and `quantities.yaml` was left in
  `figwork/_audit_edit.py` (an ignored folder); it is not part of the record and can be deleted.
