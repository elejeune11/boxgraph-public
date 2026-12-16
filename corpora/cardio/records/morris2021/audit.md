# Audit of morris2021

A second reading of `corpus/cardio/2021_Morris_with_SI.pdf` (PDF pp. 1-18) against the record, made on
2026-12-02. No figure was rendered or read (that is the next job).

## What was checked and found right (no change)

- **Table 1 (p. 7)**: all 40 cases x 20 columns (Pa, Pd, dP, Pd/Pa, Q_CFD, MVR, SR at baseline and hyperaemia, FFR,
  the three % deltas, CFR Dop, CFR Q_CFD, CFR P-D) were compared cell by cell with the text layer, which is
  born-digital, not OCR. They match exactly. The page image was spot-checked: case 16 baseline dP "17", case 9
  "-1", case 18 Dop "2", and cases 19-20 Dop "F". The Doppler column (cases 1-18) is right.
- **Tables S2 and S3 (pp. 16-17)**: all 140 MEAN/DIFFERENCE pairs match the text layer. On the page images, the
  split between shaded (Re > 500) and unshaded cells matches the record for every model: shading starts at row 8
  for models 1 and 2, row 5 for model 3, row 11 for model 4 and row 9 for model 5, in both tables.
- **Table S1 (pp. 13-14)**: the inlet and stenosis diameters and the % stenosis of all five models are right.
- **Text values, pp. 1, 4, 5, 6, 8**: every bias, SD, limit, half-width, R2, mean and SD in data.yaml matches the
  printed digits and signs. The MVR/SR unit is printed "mmHg·s·mL-1" on the p. 6 image, as the record says. The
  fluid properties (0.0035 Pa·s, 1082 kg·m-3, p. 4) are right.
- **Equations (p. 3 and p. 4 images)**: MVR = Pd/Q_CFD, SR = (Pa - Pd)/Q_CFD, CFR = Q^Hyp_CFD/Q^BL_CFD,
  CFR_P-D = sqrt(Pa-Pd hyperaemic)/sqrt(Pa-Pd baseline), and Re = rho V D/mu. The models `mvr`, `sr`, `cfr`,
  `cfr_pd` and `reynolds_stenosis` and their `*_cases` forms are as printed. The /60 in `mvr` and `sr` puts the
  result in the printed unit and does not change the equation (q_mvr_sr_unit keeps the factor-60 finding).
- **Findings re-derived independently**: the hyperaemic Q_CFD mean from Table 1 is 94.2 mL/min, against the
  printed 92.4 (the SD of 45.7 matches the printed 46). Case 1 Pd/Q is 3.50 in mmHg·min/mL, against the printed
  3.49 "mmHg·s·mL-1". For the 18 Doppler pairs, CFR_P-D - CFR_Dop has mean -0.31 and SD 0.47, and r = 0.32
  (printed: R2 0.32). The audit agrees with q_q_hyp_mean, q_mvr_sr_unit and q_dop_cfr_stats.
- **Relations**: the target models (fearon2003/tmr, fearon2003/cfr_flow, debruyne2021/rm_hyper_eq2,
  cfr_flow_ratio, ffr_pressure_ratio, pd_pa_ratio) exist.
- **added.yaml** is empty. The audit found no input the record's runs need that the paper does not state.

## Transcription errors corrected

- None found. No datum, model or question was changed or deleted.

## Additions (printed results not compared yet)

- `design_q_bl_60`, `design_q_max_180`, `design_cfr_3` (p. 3), run `run_design_cfr` (model `cfr`), comparison
  `cmp_design_cfr` (consistency): "Flow rates were varied from 50 to 180 mL/min ... Assuming a baseline flow of
  60 mL/min and a CFR of up to three". 180/60 = 3.
- `ffr_example_075`, `flow_reduction_25` (p. 7, sentence ends on p. 8), new model `flow_reduction_from_ffr`
  (% reduction = (1 - FFR) x 100, from words), new quantity `percent_flow_reduction`, run
  `run_ffr_flow_reduction`, comparison `cmp_ffr_flow_reduction`: "An FFR of 0.75 indicates a 25% reduction of
  flow".
- `dp_min_4`, `pa_assumed_90`, `ffr_limit_095` (p. 9), new model `ffr_from_gradient` (FFR = (Pa - dP)/Pa, built
  from `ffr` and `pressure_gradient`), run `run_ffr_limit`, comparison `cmp_ffr_limit`: "a pressure gradient of
  at least 4 mmHg ... Assuming a mean arterial pressure of 90 mmHg, Q_CFD will be accurate in cases where FFR is
  ≤0.95". The value is recorded as printed, "≤ 0.95": a bound, so no verdict. 86/90 = 0.956; see
  q_ffr_limit_rounding.

## New open questions

- `q_ffr_limit_rounding` (possible_error, p. 9): the bound from 4 mmHg and 90 mmHg is FFR ≤ 0.956, not ≤ 0.95.
- `q_cfr_consistently_greater` (overstated_claim, pp. 6 and 8): CFR_P-D > CFR_QCFD in cases 19 and 24, and the two
  are equal in cases 9, 12 and 16. CFR_Dop > CFR_P-D in only 13 of 18 cases.
- `q_abstract_ci_label` (reading, p. 1): the abstract calls the limits of agreement a "95% confidence interval".

## Disagreements with the first reader (recorded as questions, nothing changed)

- `q_thermo_loa_source` (reading, p. 8): the attribution of "-37 to +24" to ref. 43 (xaplanteris2018) is
  uncertain. Xaplanteris prints a repeat-measurement Q bias of -3 ± 36 mL/min (its p. 4), which gives limits of
  -39 to +33. The values may come from ref. 41 or ref. 42.
- `q_r2_table_s4` (reading, p. 18): Table S4 was left out as a duplicate of S2, but it is the only data that can
  test Fig. 4's "R2 0.999". Q_CFD against the nominal flow gives R2 of 0.998-0.9997 per model and 0.995 pooled
  (computed by the audit outside the record). Recording Table S4 would let the build test q_invitro_r2's
  alternative reading.
- `q_fig1_values` (reading, pp. 2 and 4): figures.md says Fig. 1 and the graphical abstract carry no values. Their
  pressure panel prints FFR 0.73, Pd 91, Pa 125, Pd/Pa 0.73. These are for the figure pass.
- Minor, no question: Table 1's MVR for case 1 (3.49, against Pd/Q = 3.498) looks truncated rather than rounded.
  It is within the "close" range of the existing comparison, so it needs no separate entry.

## Validation

`.venv/bin/boxgraph validate corpora/cardio/records/morris2021`: SOUND (0 errors, 30 warnings). The warnings are
the first reader's: the scalar index models are not run on their own (they carry the relations), and the S2-S3
points and the in vivo biases and SDs are inputs, not results. The audit's run of `cfr` removed one "never run"
warning.
