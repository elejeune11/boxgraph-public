# Audit of drion2015 (second reading)

Auditor: boxgraph auditor, 2026-12-10. Page images and text of PDF pages 1-10 were checked against the
record. Figures were not read or rendered: the next job does that.

## Transcription checks (no changes needed)

- p. 8 (E5368), Methods: `Cm_1` (1), `VNa_55` (55), `VK_75` (-75), `VCa_120` (120), `Vleak_17` (-17),
  `gNa_120` (120), `gKd_20` (20), `gleak_03` (0.3), `tau_mCa_235` (2.35 ms), `Vth_50` (-50, "estimated"):
  each matches the page with its sign and unit.
- p. 8: `I_hopf_printed` (-9.81), `I_snic_printed` (-1.09), `I_sn_printed` (8.66), `gA_methods_7B_right` (0):
  as printed. The Methods do print gA = 0 for Fig. 7B Right.
- p. 7 (E5367), Fig. 7A titles: `gA_fig7_typeII` (0), `gA_fig7_typeI` (25), `gA_fig7_typeIIstar` (50); text
  `gA_critical_25` (~25): as printed.
- p. 2 (E5362): `gA_0` (Fig. 1 caption) and `gCa_0` (Fig. 2 caption): as printed.
- p. 6 (E5366): `sens_ratio_200` ("roughly 200-fold"; the IA bar in Fig. 6 Top is marked "x200"): as printed.
- No exponent or sign errors found. This paper is born-digital, so the text and images agree.

## Model checks (no changes needed)

- `cs_dic_slow` (p. 8): ICa = gCa mCa^2 (V - VCa), mCa,oo = 1/(1 + exp(-0.15(V + 50))), tau_mCa = 2.35 ms,
  tau_f = tau_mNa, tau_s = tau_mKd: the code matches the printed forms. The Connor-Stevens gating
  functions match those in record connor1977 (`hh_gates_shifted`, `ia_gates`, with tau_B unscaled).
  The DIC sign follows Eq. 1 and the text on pp. 3-4: gs(Vth) < 0 without IA and ICa (restorative), and
  > 0 at large gA or gCa (regenerative).
- `reduced_cs_bifurcation` (p. 8): the fit mKd,oo = 1/(1.05 + exp(-0.065(41.6 + V))) and the printed inverse
  -(200 log(1/V - 21/20))/13 - 208/5 are coded as printed (21/20 = 1.05, 13/200 = 0.065, 208/5 = 41.6).
  The reduction (mNa, mA instantaneous; mKd = w; hNa, hA evaluated at w_oo^-1(w)) matches the Methods.
- Running the models directly gives the values the first reader reports: sensitivity ratio about 184,
  onset currents about -9.00 (tau_w = tau_mKd), -1.082 and 8.658 uA/cm2. The saddle-node values do not
  depend on tau_w, and the Hopf value moves toward -9.81 for slower w (about -9.78 at 3.8 and -9.86 at 5).

## Unstated inputs

- `MSHFT_ref3`, `HSHFT_ref3`, `NSHFT_ref3`, `phi_ref3`, `tn_factor_ref3`, `tau_w_factor_1` (all added, p. 8 by
  reference): each has a basis and real alternatives. No change.

## Missing comparisons

- None added. The other numbers printed in the paper (Istep and initial Iapp values on p. 8, Fig. 4A step
  labels, parameter sweep ranges) are protocol settings for plotted results only, as the source notes say.
  `gA_critical_25` is approximate ("~") and has no model that computes it (see the new question below).

## Additions and disagreements

- Added question `q_onset_type_not_checked` (kind `reading`, p. 7): the reduced model tests the onset
  currents but not the SNIC vs. saddle-node/fold-limit-cycle types, or the critical gA of about 25.
- Further evidence for `q_fig7b_right_gA` (p. 7, not a change): the Fig. 7A Right FI curve's Iapp axis runs
  from 3 to 11 uA/cm2, which brackets 8.66 at gA = 50 and does not include the gA = 0 onset near -9.8.
- Note (p. 8, no change): `models/cs_common.py` is a leftover file that no model loads. Its own comment says
  it may be deleted. It was left in place, since the audit does not delete files.
- No disagreements with the first reader's judgements.

## Revision, batch 2

Reviser: boxgraph auditor, 2026-12-11. Nothing was deleted; every earlier datum, model, run, comparison
and question is kept.

### 1. Shared spike features

- `cs_fi` (p. 8, Methods FI protocol): its own 0 mV crossing detector and rate now come from the shared
  `spikes.spike_times` (defaults: 0 mV, 10 mV hysteresis) and `spikes.steady_rate`. The settings state
  the departures from the defaults: `rate_skip: 0` (the rate over every interval after `t_skip`, since
  `t_skip` already removes the transient) and `min_spikes: 3` (fewer spikes after `t_skip` is no
  repetitive firing, as before). The simulation is unchanged; `simulate` became `trace`, which returns
  the trace. On twelve test points (gA 0-210, gCa 0-0.8, V0 -65 and -25, including depolarization block)
  the rates equal the old code's to about 1e-14 relative, so no second model was kept. `cs_f_iapp` and
  the new `cs_type` use this code.
- `reduced_cs_fi` (p. 8, reduced model): the solver's event detection is replaced by the shared
  `spike_times` on the trace sampled every `sample_dt` = 0.01 ms (new setting), and the shared
  `steady_rate` with the same `rate_skip: 0` and `min_spikes: 3`. On nine test points (gA 0, 25 and 50)
  the rates equal the old code's to about 1e-6 relative; no second model kept.
- The paper prints no spike or rate definition of its own beyond "firing frequency measured at steady
  state" (p. 1), so there is no paper definition that differs from the shared one.
- `cs_dic_slow`, `cs_dic_slow_v`, `cs_dic_fast_v`, `cs_iv_shifted`, `reduced_cs_bifurcation` and
  `reduced_w_nullcline` detect no spikes; they are unchanged.

### 2. Results printed as labels

- New quantity `excitability_type` (dimension category; categories "Type I", "Type II", "Type II*").
- New datum `gA_180` (p. 2, Fig. 1 caption, "(Right) gA= 180 mS·cm−2"), an input that was not yet
  recorded and that run_type_cs_gA180 needs.
- New labels (origin predicted): `type_cs_gA0` = Type II (p. 1, on Fig. 1 Left), `type_cs_gA90` = Type I
  and `type_cs_gCa04` = Type I (p. 2, "switches to Type I (gA = 90 ... or gCa = 0.4 ...)"),
  `type_cs_gA180` = Type II* (p. 2, Fig. 1 caption and the Right label), `type_reduced_gA0` = Type II,
  `type_reduced_gA25` = Type I, `type_reduced_gA50` = Type II* (p. 7, Fig. 7 caption and Fig. 7A titles).
  The Type II* for gA = 210 and gCa = 0.8 is implied by the figures but not stated in words, so it was
  not entered.
- New model `cs_type` (full model): the FI sweep of cs_fi over the Fig. 2A axis (-10 to 80 uA/cm2 for gA,
  -20 to 0 for gCa) plus the threshold to 0.001 uA/cm2; `spikes.excitability_class` (defaults) gives
  class 1 -> Type I; for class 2 the paper's criterion (p. 4) on the sign of gs(Vth) at Vth = -50 mV gives
  Type II (< 0) or Type II* (> 0); None otherwise.
- New model `reduced_cs_type` (reduced model): the FI sweep of reduced_cs_fi over each Fig. 7A axis plus
  the threshold; class 1 -> Type I; for class 2 the onset bifurcation of reduced_cs_bifurcation (Fig. 7):
  Hopf -> Type II, saddle node -> Type II*.
- New runs `run_type_cs_gA0`, `run_type_cs_gA90`, `run_type_cs_gA180`, `run_type_cs_gCa04`,
  `run_type_reduced_gA0`, `run_type_reduced_gA25`, `run_type_reduced_gA50` and the matching comparisons
  `cmp_type_*` (purpose reproduction).
- Results when tested directly: the reduced model gives Type II, Type I and Type II* as printed. The full
  model gives Type I at gA = 90 and at gCa = 0.4, and Type II* at gA = 180. At gA = 0 it gives None: the
  onset rate (about 69 Hz) is about 0.2 of the highest rate in the sweep, between the rule's bounds.
  The bounds were not changed (question `q_type_cs_gA0_undecided`).
- `q_type_classes` (the earlier text-only record of the classes) is kept as it was.
- New question `q_type_rule` (choice): the rule and the numerical choices of the sweeps.
- New question `q_hopf_vs_fi_onset` (reading, p. 8): the reduced model's FI onset from rest at gA = 0 is
  about -9.81 uA/cm2, the printed IHopf, below its Hopf point (-9.00). The printed value may be the FI
  onset of the subcritical Hopf, not the Hopf point. cmp_I_hopf is unchanged.

### 3. Fits

- The record has no comparison with purpose fit_quality. Every model is the paper's model run on the
  paper's own inputs, and the paper reports simulations only, with no measured data and no printed
  uncertainties. Nothing to change.

## Re-read with the revised guide

Auditor: boxgraph auditor, 2026-12-21. Pages 1-10 were read again (text, and the image of p. 8 for every
number of the Methods). Nothing was deleted or renamed; `figures.yaml`, `readings.json` and `relations.yaml`
were not touched. No model code was changed, so no result changes.

### Second audit (no transcription changes)

- p. 8 (E5368), page image: every printed datum of the Methods (`Cm_1`, `VNa_55`, `VK_75`, `VCa_120`,
  `Vleak_17`, `gNa_120`, `gKd_20`, `gleak_03`, `tau_mCa_235`, `Vth_50`, `V0_65`, `V0_25`, `I_hopf_printed`,
  `I_snic_printed`, `I_sn_printed`, `gA_methods_7B_right`) matches in digits, sign and unit. The printed
  forms of ICa, mCa,oo, the exponential fit of mKd,oo and its inverse match the `equation` of `cs_dic_slow`
  and `reduced_cs_bifurcation`.
- pp. 2, 3, 5, 6, 7 (page text; the figure labels are for the figure job): `gA_0`, `gCa_0`, `gA_180`,
  `sens_ratio_200`, `gA_fig7_typeII`, `gA_fig7_typeI`, `gA_fig7_typeIIstar`, `gA_critical_25` and the seven
  `type_*` labels match the text.
- No new comparison: the remaining printed numbers (current steps and initial currents of Fig. 1, the
  step labels of Fig. 4A, the sweep steps, the parameters of the STG, DCN and VCN models on p. 9) set up
  plotted results or models this record does not have, as the first audit found.

### Changes

- Conventions (`quantities.yaml`), `{sign: 1, reference: absolute}` with the quote in each `note`:
  `membrane_potential` (pp. 2, 3, 8), `spike_threshold_potential` (p. 8), `na_reversal_potential`,
  `k_reversal_potential`, `ca_reversal_potential`, `leak_reversal_potential` (p. 8),
  `initial_membrane_potential` (p. 8), `common_resting_potential` (added input, Fig. 2B axis, p. 2),
  `onset_bifurcation_potential` (model output, Fig. 7B axis, p. 7), `applied_current_density`
  (positive = depolarizing, Fig. 1 axis label p. 2 and text p. 4), `onset_bifurcation_current` (p. 8),
  `current_threshold`, `current_at_130hz` (p. 2), `applied_current` (Fig. 6, p. 6).
- New question `q_conventions` (reading, pp. 2, 3, 8): the paper never states its sign conventions in
  words; what each declaration rests on, and why none is declared for `steady_state_current_shifted`
  (Fig. 2B: shifted by an unprinted amount, sign not stated) or for the added shifts `m_voltage_shift`,
  `h_voltage_shift`, `n_voltage_shift`.
- New data `gA_range_methods` ("0 to 210") and `gCa_range_methods` ("0 to 1") (p. 8, "gA ∈ [0, 210]
  mS·cm−2, and gCa ∈ [0, 1] mS·cm−2"), which the record did not hold.
- New question `q_parameter_ranges_not_bounds` (reading, p. 8): these two intervals are the ranges the
  simulations sweep, not evidence of any kind a `range` bound takes, so no `range` was put on a model input.

### Fields for which the paper gives nothing

- `stat`, `n`, `spread`: nothing. Every value is a model parameter or a simulation result; the paper
  reports no measurement, mean, number of cells or spread.
- `specimen`: nothing. No value is tied to a named preparation; the "crab motor axon" and the other rows
  of Fig. 6 (p. 6) name published models, not specimens.
- `scheme`: nothing. The models are Hodgkin-Huxley-type gates (by reference to ref. 3) and a planar
  reduction; the paper prints no set of states with transition rates.
- `range`, `referent`: nothing declared. The only printed intervals are the swept ranges above; the paper
  does not say how any parameter value is known beyond "described in ref. 3" (p. 8).
- `fitted_to`: nothing. The "exponential fit" of mKd,oo (p. 8) is fitted to the Connor-Stevens function
  of ref. 3, not to data.
- Printed constants in `model.py` (validator warnings): none is the printed value it is matched with, so
  no input was made. `cs_dic_slow`: the 20 is a divisor in the rate functions of ref. 3, not gKd; the 50
  is the V + 50 of ref. 3's functions and of the printed mCa,oo (p. 8), not gA = 50.
  `reduced_cs_bifurcation`: the 20 and 200 are in the printed inverse -(200 log(1/V - 21/20))/13 - 208/5
  (p. 8), not gKd or the 200-fold ratio. `cs_type`, `reduced_cs_type`: the 0.3 is the default upper bound
  of the shared classification rule (the setting `high`), not gleak. `reduced_w_nullcline`: the 105 is
  the printed 1.05 of the fit written as the fraction 105/100 in the symbolic form; the validator matches
  it with the new `gA_range_methods` (0 to 210), which it is not. The constants of the printed mCa,oo
  and of the fit of mKd,oo (0.15, 50, 1.05, 0.065, 41.6) stay in the code as parts of the equations as
  printed.

## Third reading and repairs for cross-record comparison

Auditor: boxgraph auditor, 2026-12-22. Pages 1-9 were read again in the text, and pp. 8 and 9 on the page
images. No figure was rendered or read; `figures.yaml`, `readings.json` and every `model.py` are
untouched, so no run and no verdict changes. Nothing was deleted or renamed. The validator says SOUND
(0 errors); the 23 warnings left are the ones the earlier sections explain (constants that belong to
printed equations, and Fig. 6 readings of models this record does not have).

### Audit of the numbers and equations (no value changed)

- p. 8 (E5368), page image: every printed datum of the Methods matches in digits, sign, exponent and
  unit (`Cm_1`, `VNa_55`, `VK_75`, `VCa_120`, `Vleak_17`, `gNa_120`, `gKd_20`, `gleak_03`,
  `tau_mCa_235`, `Vth_50`, `V0_65`, `V0_25`, `gA_range_methods`, `gCa_range_methods`,
  `gA_methods_7B_right`, `I_hopf_printed`, `I_snic_printed`, `I_sn_printed`). The printed inverse
  -(200 log(1/V - 21/20))/13 - 208/5 is the exact inverse of the printed fit, and both are coded as
  printed in `reduced_cs_bifurcation` and `reduced_w_nullcline`.
- pp. 1-7 (text): `gA_0`, `gA_180`, `gCa_0`, `gA_40` to `gA_210`, `gCa_02` to `gCa_08`, `gCa_05`,
  `f_line_130`, `sens_ratio_200`, the Fig. 7 values and the seven `type_*` labels match.
- `I_sn_printed` (p. 8) carries no gA condition although the Methods print gA = 0 beside it. That is
  the first reader's choice, explained in `q_fig7b_right_gA`; not changed.
- Models: no role changed. Every model is the paper's model run on the paper's inputs (a simulation,
  a DIC, a bifurcation point, a label from the model's own FI sweep); none reduces a measurement, so
  none is `role: processing` or `fit`.

### Transcription corrections

- `relations.yaml`, `rel_cs_from_connor1971c`, third step (p. 8): "gCa mCa (V - VCa)" corrected to
  "gCa mCa^2 (V - VCa)", as printed ("ICa = gCa m2Ca (V − VCa)") and as every model of the record has it.
- `questions.yaml`, `q_no_validation_hodgkin1952d` and `q_no_validation_hodgkin1952d_batch2` (p. 6,
  p. 9 ref. 3): "gastropod neurons, ref. 3" and "gastropod parameters" corrected to crab walking-leg
  axons. Ref. 3 is Connor, Walter and McKown 1977, "... experimental results from crustacean axons",
  and Fig. 6 labels the row "Crab motor axon (Connor et al., 1977)". The conclusions of the two
  questions do not depend on the word.

### Repairs for cross-record comparison

1. Quantities mapped to the registry (`quantities.yaml`; all 42 now have `canonical` or
   `canonical_none`):
   - `max_ca_conductance` -> `max_l_calcium_conductance` (pp. 1, 2: "L-type-like", "L-type calcium
     current"), with the doubt recorded in the new question `q_gca_l_type` (reading): the printed
     activation is half-maximal at -50 mV (p. 8), which is not "high-threshold".
   - `reduced_slow_variable_steady` -> `potassium_activation_steady_state` (p. 8: "We set w∞(V) ≡
     mKd,∞(V)").
   - `excitability_type` -> `excitability_class` (p. 1), as the notes ask for every record with class
     labels. Type I and Type II are Hodgkin's class 1 and 2; Type II* is the paper's own second jump
     regime, class 2 by Hodgkin's criterion and not class 3. The labels stay as printed; new question
     `q_excitability_class_mapping` (reading) says what a comparison across records must assume.
     Disagreement logged: point (1) of `q_no_validation_hodgkin1948_labels` held the two label sets
     to be different quantities; that question is kept unchanged.
   - `firing_frequency` (already mapped): its statistic is now in the description (p. 1: "firing
     frequency measured at steady state in response to current injection"). No `stat` was put on the
     data: the guide's `stat` (single, mean, median) describes measurements, and these are simulations.
   - `canonical_none`, each with its reason: `spike_threshold_potential`, `initial_membrane_potential`,
     `common_resting_potential`, `onset_bifurcation_potential` (single levels, not the running
     potential, a rest or a holding potential); `current_threshold`, `onset_bifurcation_current`,
     `current_at_130hz` (critical currents per unit area: the registry's rheobase is a whole-cell
     current, its applied current density a stimulus); `minimum_firing_frequency`,
     `reference_firing_frequency` (a feature of an FI curve and a line on a figure, not the frequency
     at a stated current); `slow_dic`, `fast_dic`, `slow_dic_at_threshold` and the five sensitivity
     quantities (dynamic input conductances, not conductances of one ionic pathway: not stretched to
     `potassium_conductance` or `sodium_conductance`); `ca_activation_time_constant`; the added
     `m_`, `h_`, `n_voltage_shift`, `temperature_scaling_factor` (a whole speed-up factor of 3.8, not
     a Q10 and not a temperature), `tau_n_multiplier`, `tau_w_multiplier`;
     `steady_state_current_shifted`; `figure_bar_position`.
   - Conventions: every mapped quantity whose sign or zero matters already declares one (the
     2026-12-21 section); the two newly mapped numeric quantities are a maximal conductance and a
     dimensionless gate, which need none.
   - New question `q_registry_gaps` (bookkeeping): the conditions of this record that the registry
     cannot hold (Vth, V0, minimum frequency, threshold per area, DIC).
2. Conditions on the datum (`data.yaml`):
   - `sens_ratio_200` (p. 6): added `spike_threshold_potential: "-50 mV"` (p. 8, "The threshold
     potential Vth is estimated to be −50 mV"), the potential its run is made at.
   - `fig6_stg_fi_black_curve`, `fig6_stg_fi_blue_curve`, `fig6_stg_fi_orange_curve` (p. 6): added
     `max_a_conductance` 0, 40 and 0 mS/cm^2 from p. 9 ("gCa,T = 0.8 mS · cm−2 and gA = 0 mS · cm−2
     (black curve) ... gA = 40 mS · cm−2 (blue curve) ... gCa,T = 1.2 ... (orange curve)"); the gCa,T
     values are quoted in the notes, since the record has no quantity for a transient calcium
     conductance.
   - `fig6_dcn_fi_*`, `fig6_vcn_fi_*` (p. 6): the conductances printed for each curve on p. 9 are
     quoted in the notes and not entered as conditions: the record has no quantity for gKIS, gKIF or
     gLT, and the page prints the same numbers once in nS and once in mS·cm−2. New question
     `q_fig6_p9_units` (possible_error, p. 9).
   - `fig6_cs_fi_black_curve` (p. 6): its conditions gA = gCa = 0 are the first reader's inference,
     not printed (the Methods give no conductances for the Connor-Stevens row of Fig. 6). Kept; new
     question `q_fig6_cs_control_conditions` (reading).
   - Not added, because the paper does not print them: temperature, solution and specimen (every
     value is a simulation; the kinetics are speeded by ref. 3's factor, an added input), and a gA
     condition on the reduced-model labels beyond the ones already there.
   - Note, no change: `q_no_validation_golowasch2002` says the conductances of the STG row "are not
     printed"; p. 9 does print them (gNa = 900, gKd = 90, gleak = 0.01, gCa,T = 0.8 or 1.2, gA = 0 or
     40 mS·cm−2, Cm = 0.628 μF·cm−2). The question's conclusion (the readings are predictions, not
     measurements) does not rest on that clause.
3. Model inputs: no model of the record outputs a registry quantity that requires a condition
   (`firing_frequency`, `potassium_activation_steady_state` and `excitability_class` require none),
   and no `model.py` holds a temperature: the temperature dependence enters only through the added
   input `phi_ref3`. Nothing to declare. No model has two inputs of one canonical quantity (V0, Vth
   and V_rest are separate record quantities, each `canonical_none`).

### The points raised for this record

- "It uses a superseded `cs_common.py`": not supported by the record. `models/cs_common.py` is a
  two-line stub that says it is superseded, and no `model.py` loads it (each loads
  `models/cs_dic_slow/model.py`). It is left in place (an audit deletes nothing). Nothing changed.
- "'Connor-Stevens' there is connor1977's crab model": confirmed against the source (p. 8, "Model
  equations are described in ref. 3"; p. 6, Fig. 6, "Crab motor axon (Connor et al., 1977)") and
  against the code: the A-current functions and the shifted squid rates in `cs_dic_slow/model.py`
  are, constant for constant, those of `connor1977/ia_gates` and `connor1977/hh_gates_shifted`. The
  record already says so in `references.yaml` (ref-3 -> connor1977), in `described_from: ref-3` and
  in `relations.yaml`; the two places that said "gastropod" are corrected above. New question
  `q_cs_code_and_name` (bookkeeping) states both points.

### Missing comparisons

- None added. The numbers of p. 9 belong to the STG, DCN and VCN models, which the first reader left
  out of scope (given by reference to refs. 34-37); they are now quoted on the Fig. 6 data they
  belong to. The other unrecorded numbers (current steps of Figs. 1 and 4A, sweep steps) set up
  plotted results, as the earlier sections found.
