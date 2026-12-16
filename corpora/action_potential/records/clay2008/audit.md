# Audit of clay2008 (second reading)

Checked against the page images of PDF pages 2, 3, 4 and 6 and the text of pages 1-8. Figures were not
rendered or read (left to the figure job).

## Values (data.yaml)

- All printed values checked against the page images, no transcription errors found: T_fig1 8 degC,
  I_fig1 15 uA cm^-2 (image prints µA; OCR "mA"), Vrest -61, Vpeak 31, Vund -68, Vsteady -58 mV (p. 2);
  Io_fig2 0.8 / 1.8 / 3.0 mA cm^-2 at Vstep -25 / -5 / 15 mV, as labelled on Fig. 2 (p. 2); kTq 24 mV at
  7 degC, EK_ghk -72 mV, ghk_example 9.8, ratio_example 0.082, Isat_ghk 0.151 (p. 3); Vo_hh 80, Vo_revised
  19.7, mid_hh -14.2, mid_revised -36 mV, I_fig6 10 uA cm^-2, dur_fig6 80 ms, I_50 50 uA cm^-2 (p. 4);
  C_m 1 uF cm^-2, gK 36, gNa 120, gL 0.3 mS cm^-2, EK -72, ENa 55 mV (p. 6); EL -49 mV (p. 7);
  V_terminate_fig7 ~-59 mV and the 1.2 ms shift (p. 5).
- **Added** `amp_exp_fig1` (p. 6): "an action potential amplitude of 100 mV (figure 1), or higher", a printed
  measurement of the Fig. 1 axon that the record did not hold.

## Models

- `hh_membrane` (p. 6, Eq. A1 and rate functions): matches the page image term by term (alpha_n, beta_n with
  V_o, alpha_m, beta_m = 4 exp(-(V+60)/18), alpha_h = 0.07 exp(-(V+60)/20), beta_h = 1/(exp(-0.1(V+30))+1),
  the printed stimulus sign). No change.
- `hh_membrane_stim_sign`: a variant with stated evidence; the printed model is kept. No change.
- `ninf4`, `ninf4_midpoint` (p. 4), `ghk_normalization`, `ghk_current_fig3`, `io_revised` (p. 3, Eqs 3.1, 3.3),
  `thermal_voltage`, `fit_vo`: consistent with the printed equations. No change. Re-running the midpoints
  gives -13.9 mV (HH) and -35.4 mV (revised), as `q_midpoints` already records.
- **Added** `spike_amplitude` (processing, A = V_peak - V_rest), with runs `run_amp_fig1` (printed overshoot
  and rest of p. 2) and `run_amp_rev15` (the revised model at 15 uA cm^-2).

## Comparisons

- **Added** `cmp_amp_fig1` (consistency: 31 - (-61) mV against the printed 100 mV, p. 2 vs p. 6) and
  `cmp_amp_rev15` (validation of the revised model's amplitude against the axon).

## Questions

- **Added** `q_amplitude_fig1` (p. 6): the printed 100 mV vs 92 mV from rest or 99 mV from the undershoot;
  amplitude is not defined by the paper.

## Disagreements (no change made)

- `figures.md` leaves out Fig. 5 partly because the record's I_o "is not printed for these panels beyond
  Fig. 2". The Fig. 5 caption (p. 4) says its data are the same records as Fig. 2 (Vstep -5 and -25 mV), so
  I_o = 1.8 and 0.8 mA cm^-2 are printed for both panels, and the caption prints the model
  I1[n_oo - (n_oo - n_o(V_h)) exp(-(alpha_n+beta_n) t)]^4 with V_h = -75 mV. The panels have only scale bars
  (0.4 mA cm^-2, 3 ms), so a reading by the figure job may still be possible at higher resolution; left to
  that job.
- `Isat_ghk` is recorded with origin `reported`; it is the paper's average of its own normalized
  measurements (closer to `derived`). A judgement of the first reader; left as is.

## Revision, batch 2

### 1. Shared spike features

- `hh_membrane` (p. 6, Appendix A; also `hh_membrane_stim_sign`, which runs its code): its own spike count
  (upward 0 mV crossings) and peak finder (local maxima above 0 mV) are replaced by the shared
  `spikes.spike_times` and `spikes.spike_peaks` (threshold = the model's `spike_threshold` 0 mV, default
  hysteresis 10 mV), and `V_undershoot` is now the first spike's trough by `spikes.spike_shapes`. The
  record's parabolic refinement of peak times is kept. Checked directly: the revised model at 15 and
  50 uA cm^-2 still fires 1 spike, the HH model at 10 uA cm^-2 still 6, the HH peak times and the
  single-spike undershoot are unchanged. No second model was kept: the paper defines none of these features,
  so there is no paper definition to keep beside the shared one. New question `q_shared_spike_code` (choice);
  `q_spike_definitions` kept unchanged.
- `spike_amplitude`, `shift_fig7` and the other models do no spike detection; unchanged.

### 2. Types printed as labels

- New quantity `excitability_type` (dimension category).
- New data (labels, categories "type 1"/"type 2"/"type 3"): `type_hh_model` = type 2 (predicted, p. 4,
  "i.e. type 2 excitability"; also p. 1), `type_revised_model` = type 3 (predicted, p. 4),
  `type_axon` = type 3 (measured, p. 2, Fig. 1 and all 20 axons).
- New models `fi_type` (Eq. A1 as printed) and `fi_type_stim_sign` (variant_of fi_type, the same stimulus-sign
  correction as hh_membrane_stim_sign): each runs the hh_membrane membrane over 1-50 uA cm^-2 (the paper's
  printed range, Fig. 6 caption and p. 2) for 80 ms pulses (`dur_fig6`) and labels the sweep with
  `spikes.excitability_class` (defaults), spikes by `spikes.spike_times`, rate by `spikes.steady_rate`.
- New runs `run_type_hh_printed`, `run_type_rev_printed`, `run_type_hh`, `run_type_rev` and comparisons
  `cmp_type_hh_printed`, `cmp_type_rev_printed`, `cmp_type_hh`, `cmp_type_rev` (reproduction) and
  `cmp_type_rev_axon`, `cmp_type_hh_axon` (validation against the axon). Direct runs: the variant gives
  type 2 for HH (repetitive from 7 uA cm^-2, onset 59/s against 117/s at 50) and type 3 for the revised
  model (one spike from 4 to 50 uA cm^-2); the printed Eq. A1 fires no spike, so its label is None.
- New question `q_type_sweep` (choice: range, duration, shared rule standing in for the paper's qualitative
  type 1/2 wording). `q_excitability_class` kept unchanged.

### 3. Fits

- The two fit_quality comparisons, `cmp_fig3_ghk` (Fig. 3 circles, p. 3) and `cmp_fig4_revised` (Fig. 4
  circles, p. 3), are against points that the page image shows without error bars, and the captions print no
  SD/SEM. No uncertainty to add; their purpose is unchanged, so under the new rule they give no verdict and
  report residuals.

Validator: SOUND with every model run.
