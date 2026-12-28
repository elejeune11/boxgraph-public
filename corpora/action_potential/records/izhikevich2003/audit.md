# Audit of izhikevich2003

Second reading against the page images (PDF pp. 1-4).

## Checked, no change
- Every datum in `data.yaml` checked against the page images (pp. 1-3): v_peak, a/b/c/d typical (p. 1-2), c_rs, d_rs, a_fs, b_lts (p. 2), b_tc (Fig. 2 tick 0.25, p. 2), b_rz (p. 3), I_fig2 (p. 2), rest_range, threshold_range (p. 1), tc_rest_approx, tc_label_63 (p. 2), and all network values Ne, Ni, a/b/c/d with spans, w_exc, v0_net, noise_exc, noise_inh, net_rate_printed (p. 3). Digits, signs and units agree; no transcription error found.
- Models against the printed equations: rest_eq1_2 and saddle_threshold (Eqs. 1-2, p. 1), neuron_dc_step (Eqs. 1-3, p. 1), network_pcnn against the printed MATLAB program (p. 3: spike check before the update, two 0.5 ms v steps, one u step, `u=b.*v`, re^2 for c and d, ri for a and b, `S=[0.5*rand, -rand]`). All as printed.
- `added.yaml`: I_rest has a basis and alternatives.

## Added
- `tc_hyper_approx` (p. 3): the printed "v is around -90 mV" of the hyperpolarized TC cell, origin predicted, not compared.
- `tc_label_87` (p. 2): the "-87 mV" label at the hyperpolarized baseline of the right TC panel of Fig. 2, origin predicted, not compared.
- `q_tc_hyper_current` (unstated_input, pp. 2-3): the negative current for the TC rebound regime is not printed, so the two values above cannot be produced without fitting I.

## Disagreements
- None that change a verdict. The FS run (run_fs_step) takes c and d from the typical values (-65, 2); Fig. 2 (p. 2) places FS at c = -65, d = 2, which agrees.

## Revision, batch 2

### 1. Shared spike features
- `neuron_dc_step`, `step_spike_times`, `step_trace` (p. 2) and `network_pcnn` (p. 3) count a spike at the reset of Eq. (3) (v >= 30 mV), the paper's own definition and the printed program's; kept unchanged, with no code edited.
- New model `neuron_step_shared` (pp. 1-2): Eqs. (1)-(3) under the Fig. 2 step, spikes drawn to +30 mV before the reset (Fig. 3 caption, p. 3), spike times, `first_rate`, `steady_rate` and `adaptation_index` from `spikes.py` with defaults. It sits beside `neuron_dc_step` because its rate definitions differ (steady_rate as against the last interval); `q_shared_spike_rule` (choice) says why.
- New model `fi_class_shared` (p. 3): the class of excitability from the model's own f-I sweep with `spikes.excitability_class`.
- Both models generalize the quadratic of Eq. (1) to 0.04v^2 + k1 v + k0, so the printed 5 and 140 and the p. 3 alternative 4.1 and 108 are inputs. New data `k1_eq1`, `k0_eq1` (p. 1), `k1_class1`, `k0_class1`, `b_class1` (p. 3), checked on the page images.

### 2. Results printed as labels
- New data (p. 2, text and Fig. 2): `pattern_rs`, `pattern_ib`, `pattern_ch`, `pattern_fs`, `pattern_lts`, categories [RS, IB, CH, FS, LTS], quantity `firing_pattern` (dimension category).
- New data `c_ib` (-55), `d_ib` (4), `c_ch` (-50), `d_ch` (2) (p. 2). These were printed but not entered before. Checked on the page image; Fig. 2's parameter panels agree.
- New runs `run_rs_pattern`, `run_ib_pattern`, `run_ch_pattern`, `run_fs_pattern`, `run_lts_pattern` (I = 10, dt = 0.1 ms, t_max 500 ms as before), and comparisons `cmp_pattern_*`. A type's parameters that the text does not give are taken where Fig. 2's parameter panels place it, as the first reader did for FS.
- The rule's thresholds are the reader's (gap ratio 3, adaptation ratio 2, 50 Hz). The RS and FS labels sit within a factor of about 1.2 of these thresholds: `q_pattern_rule` (choice) records the margins. All five labels come out as printed.
- New datum `class_rs_alt` ("Class 1", p. 3), run `run_class_rs_alt` and comparison `cmp_class_rs_alt`. The paper prints no current range, so the sweep is the reader's (I 0-20, t_max 2000 ms; `q_class_sweep`, choice). The result is Class 1: onset about 1.8 Hz, top rate about 46 Hz.
- New run `run_class_rs_printed`, with the printed quadratic, as a contrast. It is not compared because the paper states no class for it. The shared rule leaves it undecided (onset fraction 0.16).
- New datum `ch_interburst_max` ("as high as 40 Hz", p. 2), not compared: the current and the definition are not printed (`q_ch_interburst`, unstated_input).
- The paper states no Hodgkin class for the printed model and no "fires repetitively" outcome beyond these patterns. TC and RZ are not in the label set: their protocols (hyperpolarizing current, brief pulses) are not printed (`q_fig2_protocol`, `q_tc_hyper_current`).

### 3. Fits
- The record has no comparison with purpose fit_quality, and the paper prints no uncertainty (no SD, SEM, ± or error bars). Nothing changed.

### Disagreements
- None with the first reading.

## Re-read with the revised guide

Second, independent reading against the page images (pp. 1-4), then the new fields.

### Audit
- Every datum of `data.yaml` checked again on the page images, including those added since the first audit (`c_ib`, `d_ib`, `c_ch`, `d_ch`, `ch_interburst_max`, p. 2; `k1_eq1`, `k0_eq1`, p. 1; `k1_class1`, `k0_class1`, `b_class1`, `class_rs_alt`, p. 3; `a_tc`, `c_tc`, `d_tc`, `tc_label_63`, `tc_label_87`, Fig. 2, p. 2; `tc_hyper_approx`, p. 3). Digits, signs (the OCR prints every minus as "0": 065, 00:05, 090), units and pages agree. No transcription error; no value changed.
- Models checked against Eqs. (1)-(3) (p. 1) and the MATLAB program (p. 3) on the page images: signs, factors and the order of the program's steps are as printed. No equation changed.
- New model `exc_heterogeneity` (p. 3): (c_i, d_i) = (-65, 8) + (15, -6) r_i^2. New data `r_rs` ("ri = 0", p. 3) and `r_ch` ("ri = 1", p. 3); runs `run_het_rs`, `run_het_ch`; comparisons `cmp_het_rs_c`, `cmp_het_rs_d`, `cmp_het_ch_c`, `cmp_het_ch_d` (consistency) of the paper's statement that r = 0 is the RS cell and r = 1 the CH cell with the RS and CH values of p. 2 (`c_rs`, `d_rs`, `c_ch`, `d_ch`).
- New model `network_composition` (p. 3, from words): Ne/Ni and Ne + Ni. New data `exc_inh_ratio` ("4 to 1", entered as 4, p. 3) and `n_total` ("1000", p. 3); run `run_network_composition`; comparisons `cmp_exc_inh_ratio`, `cmp_n_total` (consistency) with the program's Ne = 800 and Ni = 200.
- New quantities `heterogeneity_variable`, `neuron_ratio` (p. 3) for these.
- `added.yaml`: `I_rest` has a basis and alternatives; nothing else is unstated that is not already a setting with a question (`q_fig2_protocol`, `q_class_sweep`, `q_pattern_rule`).
- New question `q_quadratic_fit` (unstated_input, p. 1): the quadratic of Eq. (1) is said to be fitted to a cortical neuron whose data are not printed.
- Disagreements with the earlier readings: none.

### Kind of value (`stat`, `n`, `spread`)
- `net_rate_printed` (p. 3): `stat: mean` ("mean firing rates around 8 Hz"). The paper gives no number of neurons or trials for this mean and no spread.
- Nothing else: the paper prints no mean with a spread, no number of cells or trials and no measured range. The "typical" values of a, b, c, d (pp. 1-2) are parameter choices, not statistics, and are left without `stat`; `rest_range` and `threshold_range` (p. 1) were already entered as printed ranges.
- `k1_eq1`, `k0_eq1` (p. 1): a note says the paper calls the quadratic fitted; no `fitted_to`, since the fitted data are not printed (`q_quadratic_fit`).

### Specimen
- None. No datum is tied to a named preparation: the only recordings (Fig. 1, p. 1, "rat's motor cortex") carry a cell type and no cell label, and are not read (`q_fig1_recordings`, bookkeeping). No specimen match with another record to report.

### Conventions
- `resting_potential`, `membrane_potential`, `threshold_potential`, `reset_potential`, `spike_peak_potential`, `initial_potential` (pp. 1, 3): `convention: {sign: 1, reference: absolute}`, each with a note quoting where the values are printed. The paper never writes "inside minus outside"; the declaration rests on the printed rest of -70 to -60 mV and apex of +30 mV. New question `q_convention_potentials` (reading, p. 1) says so.
- `input_current` (pp. 1, 3): `convention: {sign: 1, reference: absolute}`: I enters Eq. (1) with a plus sign and "a negative current step" hyperpolarizes.
- `reset_potential_span` (p. 3) is a difference of two potentials and gets no convention.

### Registry mapping
- Every quantity that had neither now has `canonical_none` with the reason (25 quantities, and the two new ones). The existing `canonical` entries (`resting_potential`, `membrane_potential`, `firing_rate` to firing_frequency, `spike_count`) are unchanged. `input_current` is not mapped to the registry's injected_current: it is dimensionless with no printed conversion to a current (`q_units`).

### Printed constants inside `model.py`
- `saddle_threshold`, `neuron_dc_step`, `step_spike_times`, `step_trace` (Eq. 1, p. 1) and `network_pcnn` (program, p. 3): the printed 5 and 140 are now the inputs `k1`, `k0`, fed by `k1_eq1`, `k0_eq1` in runs `run_threshold_typical`, `run_rs_step`, `run_fs_step`, `run_tc_left_times`, `run_tc_right_times`, `run_tc_right_tail`, `run_network`. The arithmetic is the same, with the same numbers; the equations as printed are unchanged.
- `neuron_dc_step`, `neuron_step_shared`, `fi_class_shared`: the validator took the `0.08` in the root formula for `a_inh_span`; it is 2 x 0.04, the quadratic's coefficient, and is now written `(2 * 0.04)`. The same number, no new input.
- `rest_eq1_2` keeps 5 and 140 in its code, and its warning stays: `validations.yaml` runs it with inputs b and I only and was not to be touched (`q_rest_constants_in_code`, bookkeeping).
- The coefficient 0.04 (Eq. 1) stays in the code of every model: it is no datum of the record and is the same in both printed quadratics (`q_quadratic_fit`).
- Full validation run after the change: SOUND. Single runs could not be printed in this session to show the outputs side by side with the earlier ones; that they are unchanged rests on the arithmetic being identical.

### Reaction schemes
- None. The model is two differential equations with a reset (Eqs. 1-3, p. 1), not states joined by transition rates.

### Ranges and referents
- Referents on the inputs `a`, `b`, `c`, `d`, `I` of `neuron_dc_step` and `neuron_step_shared`, in the paper's words (pp. 1-2: "time scale of the recovery variable u", "sensitivity of the recovery variable u to the subthreshold fluctuations", "after-spike reset value of the membrane potential v caused by the fast high-threshold K+ conductances", "after-spike reset of the recovery variable u caused by slow high-threshold Na+ and K+ conductances", "synaptic currents or injected dc-currents"), `known: assumed` (values set per cell type, neither measured nor fitted).
- Referents on `k1`, `k0` of `saddle_threshold`, `neuron_dc_step`, `neuron_step_shared` (p. 1), `known: fitted` ("obtained by fitting the spike initiation dynamics of a cortical neuron").
- No `range`: the paper prints no bounds for any parameter. The network's spreads of c, d, a, b (p. 3) are how its cells are drawn, not bounds on a parameter, and stay inputs of `network_pcnn`.

## Repairs for cross-record comparison

Third reading against the page images (pp. 1-3; p. 4 holds only the references and the next article), then the repairs asked for. No printed value and no equation was changed, and no id removed.

### Audit
- Every datum of `data.yaml` checked again on the page images (pp. 1-3), with the Fig. 2 tick labels and the "-63 mV" and "-87 mV" labels (p. 2) and the MATLAB program (p. 3). Digits, signs, units and pages agree; no transcription error.
- Models checked against Eqs. (1)-(3) (p. 1) and the program (p. 3): as printed.
- `a_rz` (p. 3): new datum, the printed "a = 0.1" of the resonator, which was not entered before (its b is `b_rz`). It feeds no run: the RZ protocol is not printed (`q_fig2_protocol`).
- `rest_bifurcation` (new model, pp. 1, 3), `bif_typical` (p. 1), `bif_rs_alt` (p. 3), runs `run_bif_typical`, `run_bif_rs_alt`, comparisons `cmp_bif_typical`, `cmp_bif_rs_alt`: the printed statement "b < a (b > a) corresponds to saddle-node (Andronov-Hopf) bifurcation of the resting state" (p. 1) and "saddle-node on invariant circle" for the alternative quadratic (p. 3) were recorded only as text; they are now labels compared with a linear stability analysis of Eqs. (1)-(2). The paper cites [10] for the statement and gives no analysis, so the model is `reconstructed`. Both labels come out as printed. New quantity `rest_bifurcation_type` (category). `q_bifurcation_rule` (choice) says what is the reader's: the rule entered as a label at the typical a and b, and only the local kind "saddle-node" tested.
- `q_tc_hyper_quantity` (reading, pp. 2-3): disagreement with the earlier readers, nothing changed. `tc_hyper_approx` ("around -90 mV") and `tc_label_87` are potentials of a cell held by an unprinted negative current, entered under `resting_potential`, which is mapped to the registry; they should not be taken as resting potentials across records.

### 1. Registry mapping
- `time_after_step` (Fig. 2, p. 2): `canonical: time` (was `canonical_none`, written before the registry had the entry); its description says what its zero is.
- `excitability_class` (p. 3): `canonical: excitability_class` (was `canonical_none`, for the same reason). The description says the printed "Class 1" rests on the bifurcation of the resting state, the computed one on the shared f-I rule.
- `reset_potential_span` (p. 3): `convention: {sign: 1, reference: difference}`; it is a difference of two values of c.
- `rest_bifurcation_type`: `canonical_none` (a kind of bifurcation is not Hodgkin's class).
- Checked and left: `resting_potential`, `membrane_potential`, `firing_rate` (firing_frequency), `spike_count` were mapped already; every other quantity has `canonical_none` with its reason. `threshold_potential`, `spike_time`, `firing_pattern`, `adaptation_index` and `interburst_frequency` have no registry entry. `mean_firing_rate` (network mean, p. 3) is not the registry's firing_frequency of one cell.
- `input_current` (pp. 1-2): **the current has no unit.** Checked on the page images: Eq. (1) and "a step of dc-current I = 10" (Fig. 2 caption, p. 2) print none, and the paper calls v and u "dimensionless variables" (p. 1). The quantity keeps `canonical_none` (no printed conversion to a current), and its description now says that no unit is printed and none is supplied. No unit was invented; `q_units` stands.

### 2. Conditions on the datum
- `pattern_rs`, `pattern_ib`, `pattern_ch`, `pattern_fs`, `pattern_lts` (p. 2): `conditions: {input_current: "10"}`, the caption's step, which was only in a note.
- `tc_left_apex_fig`, `tc_left_spike_times_fig` (Fig. 2, p. 2): the same condition, with a note that the left TC panel's spike times do not follow from it (`q_fig2_tc_left_current`).
- Not added, because not printed: the current of the right TC panel (`tc_right_*`; its hyperpolarizing step and the level it returns to are drawn, not given, `q_tc_hyper_current`); the current of `class_rs_alt` and `ch_interburst_max` (pp. 2-3); any temperature, solution or specimen (the paper prints none). `q_no_temperature` (bookkeeping) records this.
- The condition sits under `input_current`, which cannot be mapped (no unit), so these results stay not comparable with another record's by the engine; that is what the paper supports.

### 3. Model inputs
- No model of the record computes a quantity for which the registry requires a condition, and none holds a temperature or another registry condition as a number in its code. Nothing to change.
- No model has two inputs of one canonical quantity (the only mapped input quantities are `v_hold`, resting_potential, in `step_spike_times` and `step_trace`, and `t`, time, in `step_trace`).
- Roles: every model simulates or solves the paper's equations or states a printed rule; none reduces measured data, so none is `role: processing` or `fit`. `spike_apex_drawn` and `network_composition` are printed rules in words, not reductions of data. No role changed.

### Validation
- `boxgraph validate`: SOUND, 0 errors, 4 warnings, all known: `rest_eq1_2` holds 140 in its code (`q_rest_constants_in_code`); `tc_hyper_approx`, `tc_label_87` and `ch_interburst_max` are printed results with no run (`q_tc_hyper_current`, `q_ch_interburst`).
