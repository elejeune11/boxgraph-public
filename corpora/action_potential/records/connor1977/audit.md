# Audit of connor1977

Second, independent reading against the page images (pp. 81-102). Figures were not re-read.

## Values checked (no transcription errors found)

- Appendix parameters, p. 101 (PDF 21): `mshft_appendix` (-5.3), `hshft_appendix` (-12), `phi_38` (3.8), `gNa_120` (120), `ENa_55` (+55), `x_appendix_027` (0.27): all as printed.
- Appendix parameters, p. 102 (PDF 22): `nshft_appendix` (-4.3), `tn_factor_2` (2), `gK_20` (20), `EK_72` / `EK_as_EA` (-72), `gA_477` (47.7), `EA_75` (-75), `CM_1` (1), `gL_03` (0.3), `EL_17` (-17): all as printed.
- p. 85 (PDF 5): `x_original_02` (0.2), `x_fig1a_03` (≈ 0.3), `mshft_fig1a` (9 mV to the left): as printed; the sign convention (left = positive MSHFT) checked against the alpha_m expression.
- p. 91 (PDF 11): `I_74` (7.4), `I_75` (7.5), `n_spikes_74` (one spike), `freq_min_4b_77` (≈ 77), `gA_zero`: as printed.
- p. 92 (PDF 12): `EL_494` (-49.4), `rest_normalEL_72` (≈ -72), `rest_std_68`, `rest_4b_68`, `V_start_68` (-68): as printed.
- p. 93 (PDF 13): `I_816` (8.16), `I_818` (8.18): as printed.
- p. 96 (PDF 16): `I_700` (7.00), `I_711` (7.11), `I_72` (7.2), `tB_factor_3` (3), `tauB3_max_10` (10 ms): as printed.

## Models checked (all match the printed equations)

- `hh_gates_shifted`, p. 101-102: alpha/beta for m, h, n with MSHFT, HSHFT, NSHFT; tau_m, tau_h = (1/3.8)/(alpha+beta), tau_n = (2/3.8)/(alpha+beta): code matches symbol for symbol, signs and constants.
- `ia_gates`, p. 102 and p. 88: A_oo (cube root of the bracket), tau_A, B_oo (fourth power of the denominator), tau_B: constants 0.0761, 94.22, 31.84, 1.17, 28.93, 0.3632, 1.158, 55.96, 20.12, 53.3, 14.54, 1.24, 2.678, 50, 16.027 all as printed. t_p = tau_A ln(1 + 3 tau_B/tau_A) re-derived from the g_A(v,t) expression of p. 88: correct.
- `five_branch`, p. 101 and p. 83: governing equation, Heun integration at 25 us as described; the gA(V-EK) vs E_A = -75 mV discrepancy is already recorded (`q_EA_battery`).
- `mh_intersection`, `ia_leak_ramp`: built on the above; consistent with pp. 85 and 96.

## Changes

- Added datum `freq_max_350` (p. 94, PDF 14): the model's maximum firing rate, printed "approximately 350 spikes/s", not recorded before. Not compared: approximate and its current is not printed.
- Added question `q_max_rate_not_compared` (p. 94; also the "over 100:1" frequency range of p. 96).

## Disagreements

- None with the first reader's judgements (added inputs `mshft_zero`, `hshft_zero`, `tB_factor_one`; rate definition; window choices). The validator warns that these three added inputs have no alternatives; they are definitional (the unshifted axon, the unscaled tau_B), so none was added.

## Validation

- `boxgraph validate`: SOUND (0 errors, 4 warnings: the three added inputs above, and `freq_max_350` not compared, by design).

## Revision, batch 2

Shared spike features (`corpora/action_potential/shared/spikes.py`):

- `five_branch` (model.py, model.yaml; Appendix p. 101 / PDF 21, integration p. 83 / PDF 3): its own 0 mV crossing detector is replaced by `spikes.spike_times` (threshold 0 mV, hysteresis 10 mV, the defaults), and the rate is computed with `spikes.steady_rate`, skipping all but the last interval of the first four spikes, so the record's rate rule (1/last interval, `q_rate_definition`) is unchanged. The departure from the default skip is stated in `settings` (`rate_skip`), with `spike_threshold` and `spike_hysteresis` also stated. Checked against the old code at 7.4, 7.5, 8.16, 8.18, 20, 60 and 100 uA/cm2: rates differ by under 0.2%, spike counts are identical, so the model was changed in place rather than doubled. Question `q_shared_spike_rate` (choice).
- `five_branch_trace`, `ia_leak_ramp`, `vclamp_ka` and the gate models detect no spikes and compute no rates: unchanged.

Results printed as labels:

- New quantities `excitability_class` and `firing_outcome` (dimension category).
- New data `class_fig9` ("class I", p. 96 / PDF 16) and `class_fig11` ("class II", p. 96 / PDF 16, sentence continuing on p. 97).
- New model `fI_class`: the five-branch membrane (tau_B scaled as in `five_branch_trace`) run over an f-I sweep, class by `spikes.excitability_class`, rates by `spikes.steady_rate` (defaults), returned as "class I/II/III". Runs `run_class_std`, `run_class_fig11a` (gbar_K = 10), `run_class_fig11b` (tau_B x 3); comparisons `cmp_class_std`, `cmp_class_fig11a`, `cmp_class_fig11b`. Sweep range a choice, `q_class_sweep`. The standard model gives class I as printed; both Fig. 11 variants give class I against the printed class II: `q_class_fig11` (unexplained_difference).
- New data `outcome_74` ("one spike", Fig. 7 caption, p. 91 / PDF 11), `outcome_75` (printed "fired an infinite train", entered as "repetitive firing", p. 91 / PDF 11), `outcome_816` ("subthreshold response", p. 93 / PDF 13), `outcome_818` ("repetitive firing", p. 93 / PDF 13).
- New model `firing_pattern` (label from the five-branch membrane's spikes over a window, reader's rule); runs `run_outcome_74`, `run_outcome_75` (40 ms, four-branch), `run_outcome_816`, `run_outcome_818` (1500 ms, standard); comparisons `cmp_outcome_74/75/816/818`. Rule a choice, `q_outcome_rule`. The 7.4 and 8.16 uA/cm2 outcomes come out "repetitive firing", in line with the existing count findings (`q_four_branch_one_spike`, `q_threshold_five_branch`).
- The existing text question `q_excitability_class` is kept unchanged.
- The four-branch circuit (the A-current-free contrast) is not classified: the paper prints no class for it (`q_class_sweep`).

Fits:

- The fit_quality comparisons (`fit_fig3a_tauB`, `fit_fig3a_tp`, `fit_fig3b_B`, `fit_fig3b_A3`, `fit_fig5_taun`, `fit_fig1a_h`, `fit_fig1a_m`, `fit_fig1b_h`, `fit_fig1b_m`) rest on points with no error bars and no printed uncertainty (page images PDF 4, 7, 9 checked): no uncertainty to add, purposes unchanged; they now report residuals without a verdict. Question `q_fit_uncertainty` (reading).

Nothing deleted; no datum, model, comparison or question removed.

- `five_branch.simulate` keeps its `record_at` argument and `(spikes, rec)` return, which `ia_leak_ramp` (Fig. 12) uses; `ia_leak_ramp` is unchanged.
- `boxgraph validate` with every model run: SOUND (0 errors, 11 warnings, all present before this revision: six added inputs without alternatives, `freq_max_350` and the four Fig. 10 currents not compared).

## Re-read with the revised guide

A second, independent audit against the page images (PDF 1-22), and a re-read for the fields the guide gained.
Figures were not rendered or re-read; `figures.yaml`, `readings.json`, `relations.yaml` and `validations.yaml` are
untouched. Nothing was deleted or renamed; no `model.py` of an existing model was edited, so no result changed.

### Audit: values and models

- Every scalar of `data.yaml` checked again against the page image: Appendix parameters (PDF 21-22, pp. 101-102), `EL_494`, `rest_*`, `V_start_68` (PDF 12, p. 92), `I_74`, `I_75`, `freq_min_4b_77` (PDF 11, p. 91), `I_816`, `I_818` (PDF 13, p. 93), `freq_max_350` (PDF 14, p. 94), `I_84`, `gK_10` (PDF 15, p. 95), `I_700`, `I_711`, `I_72`, `tB_factor_3`, `tauB3_max_10` (PDF 16, p. 96), `gA_33`, `Vh_100`, `Vc_*` (PDF 10, p. 90), `x_original_02`, `x_fig1a_03`, `mshft_fig1a` (PDF 5, p. 85): digits, signs, units and pages as printed. No transcription error found; no value changed.
- Models checked against the printed equations (PDF 21-22, pp. 101-102; PDF 8, p. 88): `hh_gates_shifted`, `ia_gates`, `five_branch` and the models built on them match the Appendix symbol for symbol. The governing equation's `gA(V-EK)` against E_A = -75 mV stays as recorded (`q_EA_battery`). No equation changed.
- Added inputs: no disagreement. The ten added inputs without alternatives are definitional (an unshifted or unscaled function) or changes of convention for another record's values, as the first audit found.

### Audit: printed values and results added

- `freq_818_under2` (p. 93, PDF 13): the printed bound "under 2 spikes/s" at 8.18 uA/cm2, with comparison `cmp_freq_818` against the existing `freq_818_pred` of `run_818` (no new run).
- `tau_relax_under5` (p. 97, PDF 17): "relaxation times of less than 5 ms". New model `max_relaxation_time` (from words: the largest of tau_m, tau_h, tau_n, tau_A, tau_B over a voltage range that is a setting), run `run_tau_max`, comparison `cmp_tau_max`; new quantity `gating_relaxation_time`. Question `q_relaxation_bound` (reading): which time constants and voltages is not printed.
- `gK_36` (p. 89, PDF 9; also p. 101): the squid gbar_K that 20 replaces, from ref. 22.
- `rest_squid_60` (p. 92, PDF 12): "the normal -60 mV".
- `mshft_fig1b` (p. 84, PDF 4): the shift "about 6 mV" for Cancer, `fitted_to: [minf_fig1b]`; not run (no direction and no result printed for it).
- `x_anisodoris_03` (p. 85, PDF 5): the intersection "approximately 0.3" the authors read from ref. 9's data; origin reported, `from_source: ref-9`.
- `ttx_3e7` (p. 84, PDF 4): TTX 3 x 10^-7 M; new quantity `ttx_concentration` (canonical `ttx_concentration`).
- `Vh_fig4_50` (p. 89, PDF 9): the holding potential of Fig. 4, "approximately - 50 mV".
- `gL_2_gap`, `EL_115_gap` (p. 97, PDF 17): the sucrose-gap variant's inputs; its results are in words only. Question `q_qualitative_variants_not_run` (also tau_A and tau_B divided by 10, p. 98, and gbar_A = 33, p. 90).
- `slope_increase_05`, `isi_max_100_200` (p. 98, PDF 18): the I-V slope remark; new quantities `iv_slope_increase`, `max_interspike_interval`. Not run, the first reader's scope: question `q_slope_isi_not_run` (unstated_input).

### Re-read: the new fields

- Conventions (`quantities.yaml`): `convention: {sign: 1, reference: absolute}` with the place the paper shows it, on `membrane_potential`, `resting_potential` (p. 92), `na_reversal_potential` (p. 101), `k_reversal_potential`, `a_reversal_potential`, `leak_reversal_potential` (pp. 92, 102), `holding_potential`, `clamp_potential` (p. 90), on the shifts `m_voltage_shift`, `h_voltage_shift`, `n_voltage_shift` (pp. 101-102: the signed constant added to Vm, negative = to the right), and on the currents `stimulus_current_density`, `steady_state_total_current`, `steady_state_ia_current`, `steady_state_ik_current`, `steady_state_ina_current`, `steady_state_leak_current`, `clamp_potassium_current`, `ia_current`, `ik_current`, `ina_current`, `leak_current`, `delayed_k_current_total` (outward positive, from the governing equation, p. 101, and Fig. 8A, p. 92). The paper states neither sense in words: questions `q_convention_potentials` and `q_convention_currents` (reading) say what the declarations rest on.
- Convention, relative: `voltage_step_size` (Fig. 4, p. 88) is `{sign: 1, reference: relative, relative_to: Vh_fig4_50}`: a step from the holding potential, printed only as approximate (p. 89). Question `q_fig4_holding`.
- Kind of value: `stat: single` on the thirteen measured figure data (`hinf_fig1a`, `minf_fig1a`, `hinf_fig1b`, `minf_fig1b`, p. 84; `tauB_fig3a`, `tp_fig3a`, `Binf_fig3b`, `A3inf_fig3b`, p. 87; `taun_fig5`, p. 89; `ik_fig4_73/62/52/39`, p. 88): points of separate preparations pooled on one graph. The paper prints no mean, n or spread for any value, so no `n` or `spread` is entered. Question `q_pooled_points`.
- Specimen: the paper labels no preparation (no axon or cell number; "a model axon", "a walking leg axon"), so no `specimen` is entered and there is no match to report for `specimens.yaml`.
- Which data set a value: `fitted_to` on model `ia_gates` (the Fig. 3 points, pp. 87-89: "Fitting expressions"), on `mshft_fig1a` (`minf_fig1a`, p. 85) and `mshft_fig1b`; `basis` on the values the authors set: `mshft_appendix`, `hshft_appendix` (p. 101), `nshft_appendix` (p. 89), `tn_factor_2` (p. 89), `gK_20` (p. 89), `EA_75` (p. 102), `EL_17` (pp. 92, 102), `rest_4b_68` (p. 92).
- Referents: on every parameter input of `five_branch` (C, gNa, gK, gA, gL, ENa, EK, EA, EL, MSHFT, HSHFT, NSHFT, phi, tn_factor), in the paper's own words (pp. 83-102). The same inputs of the other models are left bare.
- Ranges: one, on `gA` of `five_branch`: lower `gA_33` (other_preparation, "intermediate fibers"), upper `gA_477` (independent_measurement), p. 90. The paper does not call them bounds: question `q_gA_range` (reading). The paper gives bounds for no other input.
- Scheme: none. The paper gives first-order relaxations tau_x(dx/dt) + x = x_oo and prints no states joined by rates.
- Printed constants in `model.py`: the validator warns that `hh_gates_shifted` holds 20, which the record prints as `gK_20` and `Vc_20`. The 20 in the code is the divisor of alpha_h (p. 101), part of the equation as printed and a coincidence with those data, so it stays in the code (`q_reread_fields`, bookkeeping).

### Disagreements and notes (nothing changed)

- `fI_class/model.yaml` (settings comment) names a question `q_class_sweep_range`; the question's id is `q_class_sweep`. A comment only; left.
- `freq_min_4b_77` (p. 91) and `freq_max_350` (p. 94): the quotes locate the sentence but stop before the number, which is on the next line of the page text. Left as the first reader entered them.
- A datum for the 40 ms conditioning step of the h_oo protocol (p. 85) was entered and withdrawn in this pass: it is a protocol duration no model uses, and the validator matched it to the 40 ms default of `five_branch`'s counting window.

### Validation

- `boxgraph validate` with every model run: SOUND (0 errors, 18 warnings). Sixteen were there before this pass (thirty quantities not mapped to the registry, ten added inputs without alternatives, the 20 in `hh_gates_shifted`, `freq_max_350` and the four Fig. 10 currents not compared). One is new: `isi_max_100_200` is not compared, by design (`q_slope_isi_not_run`).

## Repairs for cross-record comparison

A further re-read against the source for the repairs asked by the analyses that used the corpus. Page images
opened in this pass: PDF 12 (p. 92), PDF 21 (p. 101), PDF 22 (p. 102); the other pages were read as text. Figures
were not rendered or re-read. Nothing printed was changed, no id was removed or renamed, no `model.py` was edited.

### Audit (values and equations)

- Appendix parameters and equations (PDF 21-22, pp. 101-102) checked once more on the page images: `mshft_appendix`, `hshft_appendix`, `nshft_appendix`, `phi_38`, `tn_factor_2`, `gNa_120`, `ENa_55`, `gK_20`, `gK_36`, `EK_72`, `gA_477`, `EA_75`, `CM_1`, `gL_03`, `EL_17`, `x_appendix_027`, and the expressions of `hh_gates_shifted` and `ia_gates`: as printed. `EL_494`, `rest_std_68`, `rest_normalEL_72`, `rest_4b_68`, `rest_squid_60`, `V_start_68` (PDF 12, p. 92): as printed. No transcription error found; no value or equation changed.

### 1. Quantities mapped to the registry (`quantities.yaml`)

- `canonical` added: `time` -> `time` (zero: the start of the stimulus current; Figs. 7, 9-12, pp. 91-96); `time_after_step` -> `time` (zero: the start of the clamp step; Figs. 4 and 6, pp. 88, 90); `clamp_potential` -> `membrane_potential` (the absolute potential of the test step of Fig. 6, p. 90; convention already declared, and the description now says which potential it is beside `holding_potential`); `excitability_class` -> `excitability_class` (p. 96).
- `canonical_none` added, each with its reason: `m_voltage_shift`, `h_voltage_shift`, `n_voltage_shift` (shifts of a curve, pp. 101-102); `temperature_scaling_factor` (a factor for one change of temperature, not a Q10, p. 101); `tau_n_multiplier` (p. 102), `tau_B_multiplier` (p. 96); `a_reversal_potential` (E_A is held apart from E_K, p. 102); `A_inf_cubed`, `B_inf`, `tau_A`, `tau_B`, `ia_time_to_peak` (gating of the A-conductance, pp. 87-88, 102); `mh_intersection_value` (pp. 85, 101); `steady_state_total_current`, `steady_state_ia_current`, `steady_state_ik_current`, `steady_state_ina_current`, `steady_state_leak_current` (Fig. 8, p. 92), `ia_current`, `ik_current`, `ina_current`, `leak_current` (Fig. 10, p. 94), `clamp_potassium_current` (Fig. 6, p. 90): the registry's `ionic_current_density` is kept to the 1952 squid-axon papers and holds no current of a single branch; `delayed_k_current_total` (nA of unprinted area, Fig. 4, p. 88); `voltage_step_size` (a displacement from the holding potential, depolarization positive, Fig. 4, pp. 88-89); `firing_outcome` (a label of one response, pp. 91, 93).
- Every quantity now has `canonical` or `canonical_none` (the validator's warning is gone). Conventions were already declared on every mapped potential and current; none was changed.
- Not stretched: `tau_B` is not mapped to `sodium_inactivation_time_constant`, `ia_time_to_peak` not to `conductance_onset_delay`, `temperature_scaling_factor` not to `q10`, `voltage_step_size` not to `membrane_potential_displacement`.
- `excitability_class`: the record keeps the paper's Roman numerals ("class I" ...), hodgkin1948 has "class 1" ...; the same quantity under two spellings. `fI_class` returns the Roman form and is not changed (a model). Question `q_class_label_sets` (reading).

### 2. Conditions put on the datum (`data.yaml`), each as printed

- `x_appendix_027` (p. 101, PDF 21): `m_voltage_shift: -5.3 mV`, `h_voltage_shift: -12 mV`.
- `x_fig1a_03` (p. 85, PDF 5): `m_voltage_shift: 9 mV` (the leftward shift, positive in the Appendix's convention, as `mshft_fig1a`).
- `rest_std_68` (p. 92, PDF 12): `leak_reversal_potential: -17 mV`. `rest_normalEL_72` (p. 92): `leak_reversal_potential: -49.4 mV`, `leak_conductance: 0.3 mmho/cm^2`.
- `n_spikes_74` (Fig. 7 caption, p. 91, PDF 11): `stimulus_current_density: 7.4 uA/cm^2`, `max_a_conductance: 0 mmho/cm^2`. `freq_min_4b_77` (p. 91): `max_a_conductance: 0 mmho/cm^2`; the current at which the minimum holds is not printed, so none is entered.
- `V_fig12_700`, `V_fig12_711`, `V_fig12_72` (Fig. 12 caption, p. 96, PDF 16): `stimulus_current_density` 7.00, 7.11 and 7.2 uA/cm^2, until now only in the ids.
- `tauB3_max_10` (p. 96, PDF 16): `tau_B_multiplier: 3`. `taun_squid2_fig5` (Fig. 5, p. 89, PDF 9): `tau_n_multiplier: 2`.
- Already on the datum and left as they were: the temperature of every measured datum (8 degC for the sodium steady states, 18 degC for the potassium data, p. 83, PDF 3), the step sizes of Fig. 4, the clamp, holding potential and gbar_A of Fig. 6, the currents and parameters of Figs. 7, 9 and 11.
- Not added, because not printed as one value: the holding potential of Fig. 4 is "approximately - 50 mV" (p. 89), which is not a value a model can be put at; it stays as the datum `Vh_fig4_50` that `voltage_step_size` is relative to (`q_fig4_holding`). `class_fig11` covers both variants of Fig. 11 under one label, so it carries neither's parameters (`q_class_label_sets`). `freq_max_350`: its current is not printed. No specimen label is printed anywhere in the paper.

### 3. Temperature as a model input

- Checked `hh_gates_shifted`, the one model whose outputs (`tau_m`, `tau_h`, `tau_n`) the registry says require a temperature: its code holds no temperature. Temperature enters only through the input `phi`, printed as 3.8 with no Q10 and no rule (p. 101, PDF 21); the datum `phi_38` carries `temperature: 18 degC`, which the build passes to the outputs. A temperature input would need a rule from temperature to phi that the paper does not print, so none was declared and no model was changed. `ia_gates` has no temperature in the paper's expressions (p. 102). Question `q_temperature_not_an_input` (bookkeeping).
- No model has two inputs of one canonical quantity: with `clamp_potential` mapped, `vclamp_ka` takes `V` (`membrane_potential`) and `Vh` (`holding_potential`), which are different registry entries.

### 4. Roles

- No model of the record reduces a measurement: all thirteen compute from the paper's equations and parameters (`fI_class`, `firing_pattern` and `max_relaxation_time` label or summarize the model's own simulations, not data). All stay `role: model`.

### 5. The reported misses, and `EL_4b_pred`

- Fig. 11 "class II" (p. 96, PDF 16-17): the comparisons that show the miss exist, `cmp_class_fig11a` and `cmp_class_fig11b` (computed "class I" against the printed "class II", not reproduced), with `q_class_fig11`. Checked against the source: the paper gives the label "in appearance", from a long utilization time and a high minimum repetitive rate at one current, not from an f-I relation. Nothing changed; the difference of criterion is restated in `q_class_label_sets`.
- The single spike at 7.4 uA/cm2 (Fig. 7 caption, p. 91, PDF 11): the comparisons that show the miss exist, `cmp_4b_one_spike` and `cmp_outcome_74` (not reproduced), with `q_four_branch_one_spike`. Run directly, the record's four-branch model with the rest at -68 mV does fire one spike and then a train as the current rises, but a few per cent below the printed 7.4 and 7.5 uA/cm2.
- New, a printed claim not compared before (p. 92, PDF 12: "Nearly identical results to Fig. 7 were obtained with EL adjusted to give a rest potential of -60 mV"): runs `run_EL_4b_rest60` (`leak_for_rest` at `rest_squid_60`), `run_4b_74_rest60`, `run_4b_75_rest60`; comparisons `cmp_4b_one_spike_rest60` (against `n_spikes_74`) and `cmp_4b_min_freq_rest60` (against `freq_min_4b_77`, approximate, no verdict). At this rest the model fires a train at 7.4 uA/cm2: a miss, recorded as `q_four_branch_rest60` (unexplained_difference).
- `EL_4b_pred`: checked in the existing build (`build/action_potential/records/connor1977.json`): it is there, as the output value of `run_EL_4b`, and the four-branch runs take it from that run. It is not a printed or added value, which is why a reading of `data.yaml` and `added.yaml` alone does not find it. The paper prints no E_L for the four-branch circuit, so it has no printed value to be compared with. Added instead the check the paper does allow of the model that produces it: run `run_EL_squid_normal` (`leak_for_rest` on the unmodified squid membrane: `gK_36`, no I_A, zero shifts, at `rest_squid_60`) and comparison `cmp_EL_normal` (consistency) against `EL_494`, the "normal value, -49.4 mV" (p. 92, PDF 12). Question `q_EL_4b_in_build` (bookkeeping).
- Not taken up here: the same analysis notes that the model's time constants are nowhere compared with hodgkin1948's; that is a comparison across records, left to the cross-validation job.

### Disagreements (nothing changed)

- None new with the first reader's judgements. The added inputs without alternatives stay as the earlier audits left them.

### Validation

- `boxgraph validate` with every model run: SOUND (0 errors, 17 warnings). The warning for unmapped quantities is gone; the seventeen left were all there before this pass (ten added inputs without alternatives, the 20 in `hh_gates_shifted`, `freq_max_350`, the four Fig. 10 currents and `isi_max_100_200` not compared).

