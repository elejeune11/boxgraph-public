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

## Re-read with the revised guide

Second independent reading (2026-12-21). Every value of `data.yaml` and every equation (Eqs. 1-3, 6-9, 11)
was checked again against the page images of pp. 3-7 and 9-18; figures were not rendered or read.

Audit: checked, no transcription error found

- All printed values, signs and pages of `data.yaml` agree with the page images, including f9_V2 = -15
  (p. 16), f5a_VL = 50 (p. 10, no minus sign), f11_V1 = -1 (p. 18), f6_lamM = 1.0 and f6_lamN = 0.1 (p. 13),
  f3d_V0 = +28 and f3d_Ci0 = 0.001 (p. 6). No value was changed.
- The models agree with the equations as printed: vmn_eq1 with Eq. 1 and its printed leak term gL(VL) (p. 3),
  Eq. 2 (p. 4), k_system_eq3 and nullclines_eq3 with Eqs. 3-4 (p. 9), ca_system_eq3_eq7 with Eq. 6
  (ICa = -gCa* M R, p. 10) and Eq. 7 (p. 11), ca_accumulation_eq8 with Eq. 8 (p. 12, including the starred
  gL), vn_reduced_eq9 with Eq. 9 (p. 13). No model was changed in its equation or code.
- added.yaml (V0_rest_added, f6_I_added, V2_fig9_added): each has a basis and real alternatives. No change.
- No disagreement with the earlier readers' judgements.

Conventions (`quantities.yaml`)

- membrane_potential (pp. 5, 13): `convention: {sign: 1, reference: absolute}`. The paper prints V plainly
  ("The resting potential was taken to be -50 mV", Fig. 6 caption, p. 13; "shoots rapidly to about +20 mV
  and remains in a depolarized state", p. 5). It has no sentence saying inside minus outside; this is said
  in the convention's note and in the new question q_convention_potential (kind reading).
- initial_membrane_potential (p. 13), leak_equilibrium_potential (p. 9), ca_equilibrium_potential (p. 3),
  k_equilibrium_potential (p. 3), ca_half_activation_potential and k_half_activation_potential (p. 2):
  `{sign: 1, reference: absolute}`, as values on the scale of V.
- applied_current_density (pp. 3, 9, 13): `{sign: 1, reference: absolute}`, positive when depolarizing, from
  the printed form I = C dV/dt + ionic currents of Eqs. 1, 3 and 9.
- applied_current (pp. 5, 6, 7): `{sign: 1, reference: absolute}`. The measured stimuli are printed as
  magnitudes with no sign; they are taken as depolarizing because the records depolarize (noted in
  q_convention_potential).
- Not declared: the slope parameters V2 and V4 and k_half_activation_shift (differences of potential, with no
  zero), and the ionic currents IL, ICa, IK, of which no value is printed (no quantity exists for them).
- No quantity is printed relative to rest or with a reversed sign, so no `relative_to` is used.

Registry mapping (`quantities.yaml`)

- ca_equilibrium_potential (p. 2): `canonical: calcium_reversal_potential` added (VCa, "equilibrium potential
  corresponding to ... Ca++"). The other unmapped quantities were left as the earlier jobs left them; the
  validator still warns about them.

New quantities and data

- temperature; temp_room = ~22 degC (p. 3, Methods). The OCR reads "-220C"; the page image shows ~22 degC.
- internal_k_concentration, external_k_concentration; sol_K_internal = 180 mM, sol_K_external = 10 mM,
  sol_Ca_asw = 10 mM, sol_Ca_high = 100 mM (p. 3, Methods: the perfusate and the salines of the records).
- transition_threshold_potential, plateau_potential; thr_ca_activation = ~-17 mV, plateau_ca = ~20 mV
  (printed "about +20 mV"), thr_ca_return = ~0 mV (p. 5). Measured, approximate, no verdict; not compared
  (new bookkeeping question q_measured_statements_p5).
- stimulus_duration; f3c_duration = 100 ms (p. 6, Fig. 3c caption).
- accumulation_compartment_thickness; f3d_compartment = 1 um (p. 12), with `basis`: what K of Eq. 8 "was
  chosen to represent". It feeds no run (Eq. 8 is not runnable).
- f5a_lamN_x = 15 (lambdabar_N = 1/15), f5a_C = 20 (p. 10, Fig. 5a caption).
- f5b_I0 = 0, f5b_I100 = 100 (p. 10, Fig. 5b caption); f5c_I = 0 and the table f5c_Ci_by_gCa (gCa* = 40, 30,
  25, 20, 10 with [Ca++]i = 0.001, 0.1, 0.5, 1.0, 10; p. 10, Fig. 5c caption), with `basis`: the caption and
  the text (p. 12) call these values arbitrarily chosen. Figs. 5b and 5c are not read (figures.md), so these
  feed no run.

Kind of value (`stat`, `n`, `spread`)

- V_fig2a_I480, V_fig2a_I960, V_fig2a_I1200 (p. 5), V_fig3a_I60, V_fig3a_I240, V_fig3a_I60_post,
  V_fig3a_I240_post, V_fig3c_first, V_fig3c_second (p. 6), V_fig4ai, V_fig4aii, V_fig4aiii, V_fig4bi, V_fig4bii,
  V_fig4biii, V_fig4biv (p. 7): `stat: single`. The captions say each is the record "of a fiber" (Figs. 2a,
  3a, 3c, 4a) or "from two different fibers" (Fig. 4b). Fig. 4c's caption does not say, so its six traces
  are left without `stat`.
- The paper prints no mean, no number of fibres or trials and no spread anywhere. No `n` or `spread` added.
- f2b_gL (p. 5): `basis` added, the caption's reason for gL = 3 instead of 2.

Specimen

- None added. The paper labels no fibre: each record is "a fiber", and Fig. 4b says only that "i, ii and
  iii, iv are from two different fibers" (p. 7). There is no label to copy, and nothing to match in
  specimens.yaml.

Printed constants inside `model.py`

- The validator gives no warning of this kind for this record. The 12.5 of exp(V/12.5) stays in the code of
  ca_system_eq3_eq7 as part of Eq. 7 as printed (p. 11). No model code was touched, so no run was repeated
  and no result changed.

Reaction schemes

- None added. The gates M and N obey first-order relaxations, d(mu)/dt = lambda(V)[mu_inf(V) - mu] (Eqs. 1-3,
  pp. 3-4, 9). The paper prints the relaxation rate and the steady state, not an opening and a closing rate,
  and draws no state diagram.

Ranges and referents (`model.yaml`)

- Referents added to the inputs of the four printed trace models, 42 ports: k_system_eq3 (gK, gL, VK, VL,
  lamN, C, V3, V4), ca_system_eq3_eq7 (gCa, gL, Ci, Co, VL, lamM, C, V1, V2), vmn_eq1 and vn_reduced_eq9 (gL,
  gCa, gK, VL, VCa, VK, lamM in vmn_eq1 only, lamN, V1-V4, C). `what` is the definition in the list of
  abbreviations (pp. 2-3). `known: mapped` rests on "Values for the parameters were drawn from the
  voltage-clamp literature or from our own voltage-clamp data" (p. 4); the paper does not say which value
  comes from where, and each note says so. Exceptions: Ci of ca_system_eq3_eq7 is `assumed` ("close to zero
  internal Ca++", p. 10), and Co is `mapped` to the 100 mM of the high-Ca++ ASW (p. 3).
- ca_accumulation_eq8, input K (p. 12): referent `assumed`, "chosen to represent a Ca++-accumulating
  compartment of 1 um".
- The variant models (`_ms`, `_corrected`) and the nullcline, regime and boundary models were not given
  referents: their inputs are the same parameters, described on the printed models.
- No `range` added. The paper prints no bounds for a parameter. The spans it does print are sweeps of its
  own (I from 100 to 500 in Fig. 9, p. 16; gCa and gK from 0 to 20 on the axes of Fig. 12, p. 18), not limits
  on what a parameter may be. Eq. 10 (p. 14) bounds the variable V in symbols only.

Questions

- q_convention_potential (reading, p. 13) and q_measured_statements_p5 (bookkeeping, p. 5) added. No
  question was changed or removed.

Left as found

- gCa = 0 (Fig. 2b) and gK = 0 (Fig. 3b) are still not data, as the first audit decided.
- A helper script used for the referent edits, `figwork/_ref_tmp.py`, is left in the record's scratch
  folder (ignored by git); it can be deleted.

## Third reading (2026-12-22)

An independent reading of the page images of pp. 2-7 and 9-18 (text of pp. 1, 8, 19, 20) against
`data.yaml`, the models, `added.yaml` and `questions.yaml`. Figures were not rendered or read.

Checked, no change

- Every printed value, sign, unit and page of `data.yaml` agrees with the page images. Checked one by one:
  Fig. 2b (p. 5), Figs. 3b and 3d (p. 6), Fig. 4 currents and concentrations (p. 7), Fig. 5 (p. 10), Fig. 6
  (p. 13), Fig. 9 (p. 16), Fig. 10 (p. 17), Figs. 11 and 12 (p. 18), Methods (p. 3), text values (p. 5).
- The two points reported doubtful by the analyses, checked against the paper:
  - **Unit of lambda (p. 2).** The list of abbreviations prints "(s^-1)" for lambda_M(V), lambda_N(V) and
    for lambdabar_M, lambdabar_N; the page image is clear. The record enters the unit as printed (1/s) and
    carries the per-ms reading as variant models (q_rate_units). Nothing to correct. No caption prints a
    unit for a lambdabar; Figs. 2b, 3b, 6, 9, 10 and 11 give time in ms, Figs. 3c and 3d in s.
  - **Sign of V2 (p. 16).** The Fig. 9 caption prints "V2 = -15", with a clear minus sign; Figs. 3b and 3d
    (p. 6), 6 (p. 13) and 11 (p. 18) print V2 = 15. f9_V2 = -15 is as printed; V2_fig9_added = 15 is
    declared as added, with -15 as its alternative (q_fig9_V2). Nothing to correct.
- Models against the equations on the page images: Eq. 1 with its printed leak term gL(VL) (p. 3), Eq. 2
  with cosh([V - V1]/2V2) (p. 4), Eq. 3 and Eqs. 4a-b (p. 9), Eq. 6 with its minus sign (p. 10), Eq. 7 with
  12.5 (p. 11), Eq. 8 (p. 12), Eq. 9 (p. 13), Eq. 11 with its printed VK (p. 14). Eqs. 14-15 (pp. 14-15)
  were derived again by hand from Eq. 9 and agree as printed. No model was changed.
- `added.yaml`: the three added inputs have a basis and real alternatives. No change.
- Roles: `reciprocal` and `v3_shift`, the two models that only do arithmetic on printed inputs, already
  have `role: processing`. No model of the record reduces a measurement.

Changes

- **V_fig4bii (p. 7): note corrected (a reading error that came from the OCR).** The note said "the
  caption's saline list puts bii in ASW although the text raises [Ca++]o to 100 mM". The page image reads
  "ASW (ai, aii, aiii, bi, biii, cii)"; the OCR text has "bii" for "biii". bii is therefore among "all
  others, high Ca++ ASW", and the caption does not contradict itself. The condition (100 mM) was already
  right and is unchanged. Checked on an enlarged crop of the existing page image
  (`figwork/_audit_p7_caption.png`, scratch).
- **f12a_I (p. 18): new datum.** I = 300, the current of the Fig. 12a map, a printed input not entered
  before. The map is drawn only, so it feeds no run.
- **q_lambdabar_maximum (pp. 2, 4): new question, kind reading.** The list calls lambdabar the "maximum
  rate constant", but in Eq. 2 lambda(V) = lambdabar cosh(...) has lambdabar as its minimum.
- **q_eq7_constant (p. 11): new question, kind reading.** The 12.5 of Eq. 7 is RT/2F near 17 degC; the
  Methods give ~22 degC (p. 3). See "Model inputs" below.

Disagreements

- None with the earlier readers' added values, variants or scope. The 12.5 held in the model code is
  noted as a question (q_eq7_constant), not changed.

## Repairs for cross-record comparison

1. Quantities mapped to the registry (`quantities.yaml`). The validator's warning of 20 unmapped
   quantities is gone.

- time (pp. 5-7, 13, 16-18): `canonical: time`. Its description now says what its zero is in each figure.
- k_conductance_max (pp. 1, 2): `canonical: max_delayed_rectifier_conductance`. A judgement: see
  q_gK_registry (new, kind choice) for what it rests on and when it should be undone.
- ca_conductance_max (p. 1): `canonical_none`. The registry's calcium conductances are L-type and T-type;
  the paper names its Ca++ conductance neither.
- ca_conductance_constant (pp. 10-11): `canonical_none`. It multiplies R of Eq. 7, not V - VCa.
- ca_half_activation_potential, k_half_activation_potential (p. 2): `canonical_none`, no such entry.
- ca_activation_slope_potential, k_activation_slope_potential (pp. 2, 4): `canonical_none`, and
  `convention: {sign: 1, reference: difference}`: V2 and V4 are spans of potential whose sign matters
  (positive: activation rises with depolarization, Eq. 2), which is what the V2 = -15 of Fig. 9 turns on.
- k_half_activation_shift (p. 17): `canonical_none`; `convention: {sign: 1, reference: difference}`.
- ca_max_rate_constant, k_max_rate_constant, k_rate_reciprocal (pp. 2, 4): `canonical_none`. lambdabar is
  the relaxation rate at V = V1 or V3 only (Eq. 2), neither an alpha nor a beta; its reciprocal is not the
  registry's tau_n, which needs a potential and a temperature the paper does not give for it.
- internal_ca_concentration, external_ca_concentration (p. 3): `canonical_none`. The registry has no
  calcium concentration. A person may want to add one: the Fig. 4b records differ only in it.
- accumulation_layer_constant (p. 3): `canonical_none`.
- initial_membrane_potential (pp. 5, 6, 13): `canonical_none`. An initial condition set for a
  computation, not the resting potential of a preparation.
- k_gate_fraction (pp. 2, 10): `canonical_none`. N is a first-order variable and the ordinate of a phase
  plane; not the n_inf of the squid model.
- oscillation_regime, oscillation_range_pattern, oscillation_sequence (pp. 16-19): `canonical_none`. These
  are the paper's own labels. The paper names no excitability class (q_excitability_class, unchanged), so
  nothing in this record is mapped to `excitability_class`.
- Conventions were already declared on every mapped quantity whose sign or zero matters (potentials,
  equilibrium potentials, applied currents); checked, unchanged.

2. Conditions on the datum (`data.yaml`). Added from the source; q_conditions_solutions (new, kind
   choice) says how each was read.

- V_fig2a_I480, V_fig2a_I960, V_fig2a_I1200 (p. 5; Methods p. 3): external_ca_concentration "0 mM"
  (Ca++-free ASW), external_k_concentration "10 mM", internal_k_concentration "180 mM" (K+ perfusate),
  temperature "~22 degC".
- V_fig3a_I60, V_fig3a_I240, V_fig3a_I60_post, V_fig3a_I240_post (p. 6): external_k_concentration "10 mM",
  temperature "~22 degC". No internal K+: the Cs/TEA/EGTA perfusate prints none.
- V_fig3c_first, V_fig3c_second (p. 6): stimulus_duration "100 ms", temperature "~22 degC". The caption
  names no saline, so none was added.
- V_fig4ai, V_fig4aii, V_fig4aiii, V_fig4cii (p. 7): external_ca_concentration "10 mM" (ASW).
  V_fig4ci, V_fig4ciii, V_fig4civ, V_fig4cv, V_fig4cvi (p. 7): external_ca_concentration "100 mM" (high-Ca++
  ASW). These were in the notes only. All thirteen Fig. 4 records: external_k_concentration "10 mM",
  internal_k_concentration "180 mM", temperature "~22 degC".
- thr_ca_activation, plateau_ca, thr_ca_return (p. 5): temperature "~22 degC".
- Not added, because not printed: the membrane area of any fibre (so the uA of Figs. 3c and 4 stay whole
  -fibre currents), the resting or holding potential of any measured fibre, a fibre label.
- The temperature is printed as approximate ("~22 degC") and is entered so. It is therefore not one value
  that a model's temperature input can be set to; `boxgraph matrix` will say so for a model that has one.
- Conditions were not added to the computed (predicted) traces: their currents are inputs of the runs
  that produce them.

3. Model inputs.

- No model of this record computes a quantity that the registry says requires a condition: the outputs
  are membrane potentials, a gate fraction, a conductance at a boundary and labels. So no input was added.
- The one temperature-like number held in code is the 12.5 of Eq. 7 (p. 11) in ca_system_eq3_eq7 and its
  corrected variant. It was left in the code: it is a printed constant of the equation, the paper does
  not call it a thermal voltage or give a temperature for it, and making it an input would give it a
  meaning the paper does not print. Recorded as q_eq7_constant.
- Two inputs of one canonical quantity: regime_sweep_eq9 and regime_sweep_eq9_ms take I_lo and I_hi, both
  applied_current_density. Each now has a `description` saying which end of the range it is (p. 16).
  v3_shift's V3_new and V3_old got descriptions too (p. 17). Only `model.yaml` was edited; no `model.py`
  was touched, so no run was repeated for this.

4. The points listed for this record.

- "The unit of lambda and the sign of V2 were reported doubtful": both are as printed in the record; see
  "Third reading" above. The doubt is the paper's (q_rate_units, q_fig9_V2), not a transcription error.

New questions: q_lambdabar_maximum, q_eq7_constant (reading); q_gK_registry, q_conditions_solutions
(choice). No question was changed or removed; no datum, model or id was removed.
