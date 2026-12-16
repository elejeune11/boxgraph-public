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
