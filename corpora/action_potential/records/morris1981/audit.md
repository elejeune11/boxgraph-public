# Audit of morris1981

Second reading of the paper against the record. All 21 page images were checked for the equations and
printed values; figures were not read.

## Checked, no change

- Every value in `data.yaml` (Figs. 2b, 3b, 6, 9, 10, 11, 12b captions; pp. 5, 6, 13, 16, 17, 18) matches the
  page image: digits, signs and pages. This includes f9_V2 = -15 (p. 16; the minus sign is clear), f6_VCa = 100,
  f6_lamM = 1.0, f11_V1 = -1 and f9_VK = -70. Units match the list of abbreviations (p. 2).
- Eq. 2 (p. 4), Eq. 3 (p. 9), Eqs. 6-7 (pp. 10-11), Eq. 8 (p. 12) and Eq. 9 (p. 13) are entered as printed in
  k_system_eq3, ca_system_eq3_eq7, ca_accumulation_eq8 and vn_reduced_eq9. The `_ms` and `_corrected`
  variants state their corrections.
- Eqs. 13-17 (pp. 14-16): Eq. 15 follows from Eq. 14 applied to Eq. 9 (checked by hand). No numbers are
  printed from them, so nothing is compared.
- added.yaml: V0_rest_added, f6_I_added and V2_fig9_added each have a basis and real alternatives. No change.

## Changes

- **vmn_eq1 (p. 3, Eq. 1): transcription corrected.** Eq. 1 prints the leak term as `gL(VL)`, a constant
  current. The record had entered `gL(V - VL)`. vmn_eq1 now uses the printed `gL(VL)` in its `equation` and
  its code (`leak_printed=True`). The variant vmn_eq1_ms keeps `gL(V - VL)` and states this as a second
  correction, with Eqs. 3 (p. 9) and 9 (p. 13) as evidence. The runs and comparisons of vmn_eq1_ms are
  unchanged in substance. New question q_eq1_leak.
- **q_eq11_leak (p. 14, Eq. 11): new question, kind possible_error.** Eq. 11 prints `gL(Vs - VK)` in the
  numerator, where Eq. 9 gives `gL(Vs - VL)`. bistability_boundary counts the singular points of Eq. 9 and was
  left as it is.
- **q_fig2b_3c_text (p. 9): new question, kind reading.** The text cites "Figs. 2b and 3c" for the computed
  all-Ca++ and all-K+ responses. 3c is a measured record, and the computed all-Ca++ responses are Fig. 3b.
- **f10b_shift (p. 17): new datum, run run_f10b_shift, model v3_shift, comparison cmp_f10b_shift
  (consistency).** The caption's "13-mV depolarizing shift" is compared with V3 = 12 (Fig. 10b) minus
  V3 = -1 (Fig. 9). New quantity k_half_activation_shift.
- **f3d_I, f3d_gCa, f3d_gL, f3d_Co, f3d_VL, f3d_V1, f3d_V2, f3d_C, f3d_V0, f3d_Ci0 (p. 6): new data.** These are
  the printed inputs of Fig. 3d (Eq. 8), which the record had not entered. Eq. 8 is not runnable, so they feed
  no run. K = -10^-4 cm^-1 is not entered as a datum, because the parser cannot read a negative bare power of
  ten. Its value is already quoted in q_eq8_not_runnable.

## Disagreements and things not added

- Fig. 10a, c and d also state ratios in their panel labels ("GCA DOUBLED", "TAU K DOUBLED",
  "GL REDUCED BY 1/2", p. 17). They agree with the printed values (8 = 2 x 4, 1/30 against 1/15, 1 = 2/2).
  They were not entered, because the OCR text of the panel labels is too garbled to quote.
- Not entered: the measured stimulus currents of Figs. 2a, 3a and 4 (pp. 5-7), and gCa = 0 in Fig. 2b and
  gK = 0 in Fig. 3b. They are conditions that feed no model.
- No disagreement with the first reader's judgements (added values, variants, scope).

## Revision, batch 2

1. Shared spike features (`corpora/action_potential/shared/spikes.py`)
- No change. No model of this record detects spikes or computes a rate, threshold, width, adaptation or
  f-I feature with its own code. Every computed comparison is a whole voltage trace, a nullcline or a
  boundary, so nothing was moved to the shared code. Recorded in q_regime_rule.

2. Results printed as labels
- No Hodgkin class is stated (q_excitability_class, p. 19, kept unchanged), so no class datum was added and
  spikes.excitability_class is not used. The paper does state, in words, whether given parameter sets
  oscillate, and it gives its own rule: the eigenvalue character of the singular point of Eq. 9 (Eqs. 13,
  16, 17, pp. 14-16; Fig. 12 caption, p. 18). The labels are computed by that rule.
- New quantities: oscillation_regime, oscillation_range_pattern, oscillation_sequence (dimension category).
- New models: regime_eq9 (lambdabar_N per s, as printed), regime_eq9_ms (variant, per ms, the record's
  existing correction), regime_sweep_eq9 and regime_sweep_eq9_ms (the label along a current sweep;
  outputs `range` and `sequence`). All are `from_words: true`.
- New data (label data have origin predicted):
  - f9_I500 (p. 16, the upper end of Fig. 9's current range).
  - lbl_f9_range, "in and out of oscillation" (p. 16, Fig. 9 caption).
  - lbl_p19_sequence, the Discussion's sequence no / damped / limit-cycle / damped / no oscillation (p. 19).
  - lbl_f10_control, lbl_f10a, lbl_f10b, lbl_f10c, lbl_f10d, all "limit-cycle oscillation" (p. 17, Fig. 10
    caption: "sustained oscillations occur over a wide range of parameters").
  - lbl_f11, "limit-cycle oscillation" (p. 18, Fig. 11 "Pacemaker behavior").
  - lbl_f12b_I0, "no oscillation" (p. 18, Fig. 12b: "the system cannot oscillate").
- New runs: run_lamN_f10c (lambdabar_N = 1/30 from f10c_lamN_x, p. 17) and 25 label runs
  (run_lbl_*). Each Fig. 9/10/12b parameter set is run as printed, per ms, and per ms with the added
  V2 = 15, as the trace runs already are. Fig. 11 is run as printed and per ms.
- New comparisons: 26 cmp_lbl_*, purpose reproduction.
- New questions: q_regime_rule (choice: the rule, its limits, why the shared code is not used),
  q_f10b_focus (unexplained_difference, p. 17: per ms with V2 = 15, the Fig. 10b singular point is a
  stable focus while the trace keeps oscillating), q_p19_sequence_range (choice, p. 19: the Discussion's
  case is taken to be Fig. 9's range 100-500).
- Not labelled: Fig. 6 (full system; I not stated, f6_I_added) and the Fig. 12a regions (figure only).

3. Fits
- No change. The record has no fit_quality comparisons; no model is fitted to data, and the paper prints no
  uncertainty for any value.

- source.yaml notes: one paragraph added on this revision.
