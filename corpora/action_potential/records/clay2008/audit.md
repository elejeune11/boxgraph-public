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

## Re-read with the revised guide

Third reading (2026-12-21), against the page text of pp. 1-8 and the page images of pp. 2, 3, 4 and 6. Figures
were not rendered or read; `figures.yaml`, `readings.json`, `reading_requests.yaml`, `relations.yaml`,
`validations.yaml` and `cited.yaml` are untouched. Nothing was deleted or renamed. No `model.py` was edited, so
no earlier result changes.

### Audit (items 1-5)

- Data against the pages (pp. 2, 3, 4, 6, 7): every printed value agrees with the page image (digits, signs,
  units; uA and uF where the text layer reads "mA", "mF"). No transcription error, no printed value changed.
- Models against the pages: Eq. 3.1 / 3.3 and the Fig. 3 caption (p. 3), alpha_n and beta_n (p. 4), the Fig. 5
  caption formula (p. 4), Eq. A1 and the six rate functions (p. 6) agree with the models' `equation` and code,
  including the printed sign of I_stim in `hh_membrane`. No change.
- Printed values the record did not hold, **added** to `data.yaml`: `T_exp_range` (6 to 8 degC, p. 2),
  `T_fig2` (6.8 degC, p. 2), `dur_max_exp` (2 s, p. 2), `I_max_exp` (50 uA cm^-2, p. 2), `ttx_fig2` (1 uM,
  p. 2; the text layer reads mM), `Vstep_range_fig2` (-55 to +35 mV, entered "-55 to 35", p. 2),
  `rest_interval_fig2` (3 s, p. 2), `Vh_fig3` (-90 mV, p. 3), `EK_cells_range` (-70 to -90 mV, p. 2),
  `Vfoot_sim` (-70 mV, p. 5). New quantities `ttx_concentration` (canonical) and `rest_interval`.
- Printed result not yet compared, **added**: "the foot of the spike, -70 mV" (p. 5). Runs `run_rev10` and
  `run_hh10` now also name their `V_undershoot` output (`vund_rev10_pred`, `vund_hh10_pred`); comparisons
  `cmp_vfoot_rev10` and `cmp_vfoot_hh10` (reproduction). Question `q_reread_foot` (reading): the paper does not
  say which model, how the foot is defined, or how exact the number is. Their verdicts were not inspected in
  this pass; the build reports them.
- `Vo_revised` (p. 4): added `fitted_to: [gkv_fig4]` ("fitting the HH (1952d) model of n_oo^4(V) to the results
  in figure 4 with Vo as the only adjustable parameter").
- `ghk_current_fig3` (p. 3): added `fitted_to: [ik_fig3]` on the model (the curve is "a fit to these results",
  phi "the only adjustable parameter"; phi is not an input).
- Disagreement, `dur_fig1`, `dur_50` (added, p. 2): their one alternative is 200 ms, while the paper prints
  pulses "up to 2 s". Not changed; question `q_reread_dur_alternatives`.
- Question `q_reread_fig2_family` (pp. 2-3): the step family, the four averaged points and the two wordings of
  where the relation saturates.
- Not recorded, as before (first reader's scope): d1 = 0.07 and d2 = 0.18 of Eq. 3.2 (p. 3), which feed no
  printed number (`q_eq32`).
- 19 quantities had neither `canonical` nor `canonical_none` (validator warning): each now has
  `canonical_none` with its reason (`ghk_factor`, `k_current_density`, `k_current_per_ghk`,
  `k_current_saturation_scale`, `k_activation_steady`, `beta_n_voltage_constant`, `activation_midpoint`,
  `pulse_duration`, `spike_peak_potential`, `spike_amplitude`, `undershoot_potential`,
  `steady_pulse_potential`, `crossing_time`, `alignment_shift`, `spike_ordinal`, `peak_time_after_first`,
  `time_after_first_peak`, `time_after_step`, `excitability_type`). No existing `canonical` was changed.

### Kind of value (`stat`, `n`, `spread`)

- `nspk_exp_fig1`, `Vrest_exp_fig1`, `Vpeak_exp_fig1`, `Vund_exp_fig1`, `Vsteady_exp_fig1` (p. 2):
  `stat: single` ("of this preparation", the Fig. 1 axon).
- `Io_ghk_example` (p. 3), `Io_15_fig2`, `Io_m5_fig2`, `Io_m25_fig2` (p. 2), `T_fig2` (p. 2): `stat: single`
  (each the end-of-step current, or the temperature, of one record).
- `Isat_ghk` (p. 3): `stat: mean`, `n: 4` ("The points at 5, 15, 25 and 35 mV were averaged", Fig. 4 caption).
  Its spread is not printed.
- `type_axon` (p. 2): `n: 20` ("all experiments (n = 20 axons)").
- `T_exp_range` (p. 2): the one printed range, entered as a range value.
- The paper prints no SD, SEM or confidence interval anywhere. No `spread` entered.

### Specimen

- The paper labels no preparation: the Fig. 1 axon is "this preparation", the Fig. 2 family is from "a squid
  giant axon preparation (Clay & Shlesinger 1983)" and Fig. 3 is "taken from Clay (1989)". No axon number or
  name is printed, so no `specimen` is entered. Neither cited source is a record of the corpus as far as this
  record's references show, so no match is reported for `specimens.yaml`.

### Conventions

- `convention: {sign: 1, reference: absolute}` declared, each with the place the paper prints it in its note,
  on `membrane_potential` (pp. 2, 6), `k_reversal_potential` (pp. 2, 3, 6), `na_reversal_potential` (p. 6),
  `leak_reversal_potential` (pp. 6-7), `holding_potential` (pp. 2, 3), `resting_potential` (p. 2),
  `spike_peak_potential` (p. 2), `undershoot_potential` (p. 2), `steady_pulse_potential` (p. 2) and
  `activation_midpoint` (p. 4). The paper never writes "inside minus outside"; the sign follows from rest at
  -61 mV and E_K = -72 mV being the K+ Nernst potential with [K+]i much greater than [K+]o (p. 2), as the
  note on `membrane_potential` says.
- `k_current_density`, `k_current_per_ghk`, `k_current_saturation_scale` (pp. 2, 3): sign 1, absolute, outward
  positive (I_K = gK (V - E_K); current above E_K "carried principally by intracellular K+").
- `stimulus_current_density` (pp. 1, 2, 6): sign 1, absolute, positive = depolarizing, as the amplitudes are
  printed in words. Eq. A1 has the opposite sense; question `q_reread_stim_convention` (reading).
- No quantity is printed relative to a reference or with a reversed sign; `spike_amplitude` (a difference whose
  definition the paper does not give, `q_amplitude_fig1`) and `beta_n_voltage_constant` get none.

### Printed constants inside `model.py`

- `hh_membrane`, `ik_kinetics_fig5`, `ninf4` (pp. 4, 6): the validator's warning (the code holds 50, which the
  record prints as `I_50` and now `I_max_exp`; and for `hh_membrane` -90, now printed as `Vh_fig3`) is a match
  by chance. In the code 50 is the voltage offset of alpha_n and -90 the lower end of the bisection bracket for
  the resting potential. Feeding the models from those data would be wrong, so no `model.py` was edited and
  the warnings stay. Question `q_reread_code_constants` (bookkeeping).

### Reaction schemes

- None added. The paper writes the gates as rate equations (dn/dt = -(alpha_n + beta_n) n + alpha_n, p. 6) and
  names no states; its one mention of a state model ("multi-state Markov chain", p. 6) is of a model it does
  not use.

### Ranges and referents

- `hh_membrane`, `hh_membrane_stim_sign`, input `EK` (pp. 2, 4): `range` from `EK_cells_range` (-70 to -90 mV,
  "for most biological cells"; kind `other_preparation`) and `referent` (the K+ Nernst potential; `mapped`,
  "all parameters as in the HH (1952d) model").
- `io_revised`, input `Isat` (p. 3): `referent` (delta q N_K as the paper defines it; `measured`, the average of
  the normalized currents above 0 mV).
- No other bounds are printed. V_o has two values (HH's 80 mV and the fitted 19.7 mV) on one port, so it gets
  no referent; the fit is recorded by `fitted_to` on `Vo_revised`.

Validator: SOUND (0 errors, 3 warnings: the three chance matches above).

## Fourth reading (2026-12-22)

An independent reading against the page images of pp. 2-7 and the text of pp. 1-8. No figure was rendered or
read; `figures.yaml`, `readings.json`, `relations.yaml` and every `model.py` are untouched. Nothing was deleted
or renamed.

### Audit (items 1-5)

- Values (pp. 2-7): every printed value of `data.yaml` agrees with the page image in digits, sign, exponent,
  unit and page, including the ten added on 2026-12-21. The text layer's "mA", "mF", "mM" are µA, µF, µM on the
  images (pp. 2, 4, 6), as the data already say. No transcription error; no printed value changed.
- Models (pp. 3, 4, 6): Eq. 3.1/3.3 and the Fig. 3 caption, alpha_n and beta_n (p. 4), the Fig. 5 caption
  formula, Eq. A1 with its printed sign and the six rate functions agree with the models' `equation` and code.
  No equation changed.
- Printed claims not compared, and why (no change): "beta_n is greater than alpha_n at this potential"
  (V_h = -75 mV, p. 4) is an inequality with no printed number (it holds for both V_o from the printed rate
  functions); d1 = 0.07 and d2 = 0.18 of Eq. 3.2 (p. 3) stay unrecorded, the first reader's scope (`q_eq32`).
- Added inputs: `dur_fig1`, `dur_50` unchanged (`q_reread_dur_alternatives` stands). One added input is new,
  `EL_hh1952d_unrounded` (below).
- Disagreement, `ghk_normalization` (p. 3), no change: its `ratio` output (I_o / GHK) reduces a measured
  current, which the guide now calls `role: processing`; its other output, the GHK factor, is Eq. 3.3 itself.
  Both outputs are unmapped (`canonical_none`), so the model is never listed as predicting another record's
  measurement, and the role is left as the first reader set it.

### Repairs for cross-record comparison

For every record:

- Mapping, `excitability_type` (pp. 1, 2, 4): `canonical_none` ("the registry has no excitability class")
  replaced by `canonical: excitability_class`, now in the registry; the description says the labels are written
  "type 1/2/3" and what the printed and the computed labels rest on. The three label data and the two `fi_type`
  models use it unchanged.
- Mapping, `time_after_step` (pp. 2, 4): `canonical: time`, with its zero stated (the start of the voltage step;
  the figures mark no onset, so the readings count from the left end of each record).
- `time_after_first_peak` (p. 4): stays `canonical_none`, reason rewritten: its zero is the first spike's peak,
  not the start of a step or stimulus. `crossing_time`, `peak_time_after_first`, `pulse_duration`,
  `rest_interval` likewise stay unmapped (event times and protocol intervals, not the registry's time index).
- Not mapped, checked against the registry's new entries: `k_activation_steady` is n_oo^4 normalized to 1, not
  `potassium_conductance` (a conductance per area) nor `potassium_activation_steady_state` (n_oo);
  `k_current_density` is not mapped because the registry keeps `ionic_current_density` to the 1952 papers;
  `beta_n_voltage_constant` is a parameter of beta_n, not the rate. No entry was stretched.
- New quantities `prepulse_potential` (`canonical: prepulse_potential`, convention sign 1, absolute, p. 3) and
  `prepulse_duration` (`canonical_none`), with data `Vpre_fig3` (-30 mV) and `tpre_fig3` (30 ms), Fig. 3
  caption, p. 3.
- Conditions put on the data, all as printed:
  - `Io_15_fig2`, `Io_m5_fig2`, `Io_m25_fig2`, `Io_ghk_example`, `fig2_15_d`, `fig2_m5_d`, `fig2_m25_d` (p. 2),
    `fig5a_data_d`, `fig5b_data_d` (p. 4): the step potential as `membrane_potential` (15, -5, -25 mV; before
    only in the id or the note) and `ttx_concentration: "1 uM"` (Fig. 2 caption).
  - `Io_fig2`, `Isat_ghk` (pp. 2, 3): `ttx_concentration: "1 uM"`.
  - `ghk_example`, `ratio_example` (p. 3): `membrane_potential: "-25 mV"`.
  - `fig5a_hh_d`, `fig5a_rev_d`, `fig5b_hh_d`, `fig5b_rev_d` (p. 4): step potential and `holding_potential:
    "-75 mV"` (Fig. 5 caption).
  - `ik_fig3` (p. 3): `prepulse_potential: "-30 mV"` beside its holding potential.
  - `gkv_fig4` (p. 3): temperature 6.8 degC, holding -75 mV, TTX 1 uM, the conditions of the Fig. 2 family, on
    the first reader's reading of the caption's "figure 1" as Fig. 2 (`q_figure1_references`), as `Isat_ghk`
    already had them.
  - `nspk_revised_10`, `peaks_fig6a`, `level_fig6b`, `fig7a_peak2_d` (pp. 4, 5): `stimulus_current_density:
    "10 uA/cm^2"`, `pulse_duration: "80 ms"` (Fig. 6 caption); `Vfoot_sim` (p. 5): 10 uA/cm^2;
    `nspk_revised_50` (p. 4): 50 uA/cm^2.
  - Not printed, so not entered (`q_repair_conditions_unprinted`, bookkeeping): the temperature and solution
    of the Fig. 3 preparation, the pulse duration of Fig. 1, the temperature of the simulations.
- Model inputs: no model of this record computes a registry quantity that requires a condition (no rate, time
  constant or conductance is an output), and no `model.py` holds a temperature: Appendix A (p. 6) has no
  temperature factor (`q_sim_temperature`). Nothing to declare; no `model.py` edited.
- Roles: `spike_amplitude` and `shift_fig7` are already `processing`, `fit_vo` is `fit`; the others state
  equations of the paper. See the disagreement on `ghk_normalization` above.
- Two inputs of one quantity: `shift_fig7` (`t_hh`, `t_rev`, both `crossing_time`): a description on each says
  which model it is. No other model has two inputs of one quantity (`ik_kinetics_fig5` takes its step under
  `membrane_potential` and its holding level under `holding_potential`).

For this record (the two points reported by the analyses):

- Printed stimulus sign (pp. 1, 2, 4, 5, 6): checked on the page images. Eq. A1 (p. 6) prints
  C dV/dt = -(I_K + I_Na + I_L + I_stim); every amplitude is printed positive and the pulses are called
  depolarizing (abstract p. 1; Fig. 1 caption p. 2; Fig. 6 caption p. 4; p. 5). The record already holds this
  correctly: `hh_membrane` is Eq. A1 as printed, `hh_membrane_stim_sign` the variant, `q_eqA1_stim_sign` and
  `q_reread_stim_convention` the questions. Nothing changed. New question `q_repair_stim_sign_where` (reading)
  lists what is printed where, and adds that the source Appendix A names (Hodgkin and Huxley 1952d, eqn. 1,
  I = C_M dV/dt + I_i, inward positive) has the variant's form on this paper's axis. The paper cites no
  released code, so there was no code to check.
- Leak potential (p. 7): the paper prints E_L = -49 mV, once; `EL_app` is right as entered and unchanged.
  -49.387 mV is not printed in this paper: it is Hodgkin and Huxley's V_l = -10.613 mV (hodgkin1952d,
  `Vl_chosen`) on this paper's axis (-60 + 10.613), where E_K and E_Na are HH's values exactly. Recorded as an
  added input `EL_hh1952d_unrounded` (-49.387 mV; alternatives -49, -49.4), with runs `run_hh10_el_hh` and
  `run_rev10_el_hh` (the Fig. 6 simulations, depolarizing variant) and comparisons `cmp_nspk_rev10_el_hh`,
  `cmp_peaks_fig6a_el_hh`, `cmp_level_fig6b_el_hh`, `cmp_fig7a_peak2_el_hh`. Run directly: rest -59.90 mV with
  -49 and -60.00 mV with -49.387 (HH), spike counts unchanged (HH 6, revised 1 at 10 uA cm^-2), the HH train's
  second to fourth peaks 0.06 to 0.19 ms later. Question `q_repair_EL_printed` (reading). The new comparisons'
  verdicts were not inspected; the build reports them.

Validator: SOUND (0 errors, 3 warnings: the chance matches of `q_reread_code_constants`; the 30 of
`tpre_fig3` now also matches the 30 of beta_h's V + 30 in `hh_membrane`, likewise by chance).
