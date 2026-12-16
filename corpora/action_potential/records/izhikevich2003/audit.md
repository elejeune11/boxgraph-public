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
