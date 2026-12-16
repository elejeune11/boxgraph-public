# Audit of xaplanteris2018

Second, independent reading against the page images (pp. 1-7) on 2026-12-02. Figures were not read here.

## Checked, no change

- data.yaml: every value checked against the page images: Fig. 1 display (p. 3: Pd 91, Pa 108, FFR 0,84, Qi 20,
  Ti -4,44, T -0,66, Q 0,146, Qnorm 0,174, R 622), safety counts and percentages (p. 3, abstract p. 1),
  haemodynamics (p. 3), ranges (p. 3), Tables 1-3 (p. 4), CVs, ICCs, Spearman coefficients and Bland-Altman biases
  (p. 4), catheter effect (p. 4, Fig. 5 caption p. 6). Digits, signs, units and pages are all as printed; no
  transcription error found.
- Models: thermo_flow_full, thermo_flow_relative, thermo_flow_simplified, resistance_ohm (p. 2) and
  thermo_flow_fig1_inset (p. 3, Q = 1.08 T/Ti Qi as printed in the inset) match the printed equations; the
  corrected inset variant sits beside the printed form, as required. infusion_correction, qnorm_ffr,
  ffr_pressure_ratio and percent_of_total are faithful to the words they translate. No change.
- added.yaml is empty; no input used by a run is unstated (the Table 3 runs use the protocol rates printed on
  p. 2, with q_rca_infusion_rate already recording the RCA ambiguity). No change.
- Existing questions (Fig. 1 inset inversion, Table 2 percentages, Pd/Pa Bland-Altman SD 0.67, abstract ICC,
  CV definition, heart-rate ±1, Qnorm definition) are confirmed by my reading.

## Added

- T_depression_recommended, Ti_depression_recommended (p. 4, Table 3 footnote): recommended T 0.4-1.0 degC and Ti
  3-8 degC below blood temperature, previously unrecorded; two new quantities (mixture_temperature_depression,
  saline_temperature_depression) because the footnote prints them as positive depressions below blood, not as
  the signed relative temperatures of T and Ti.
- q_recommended_temperature_ranges (p. 4, kind reading): the measured T and Ti ranges (p. 3) fall outside the
  recommended ranges; the paper does not say how many measurements did or whether they were kept.
- pct_brady_discussion (p. 5) and cmp_pct_brady_discussion: the Discussion restates bradycardia as "8.1% of
  measurements".
- q_brady_denominator (p. 5, kind reading): 8.1% is 11/135 patients; per artery it would be 11/203 = 5.4%.

## Disagreements with the first reader

- None that call for a question. (Minor: the Table 2 male/female percentage quote "102/43/2/55/1 (75%/25%)
  Ramus/RCA/SVG" mixes OCR columns of Tables 1-2, but it is findable on p. 4 and the value is right.)
