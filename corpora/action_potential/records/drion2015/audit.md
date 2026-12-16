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
