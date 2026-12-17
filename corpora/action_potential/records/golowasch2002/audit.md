# Audit of golowasch2002 (second reading, 2026-12-16)

Checked against the page images (PDF pp. 1-3) and the text layer.

## Values checked, no transcription error found

- Uniform ranges `gNa_range_hi` 800, `gKd_range_hi` 200, `gCa_range_hi` 5, `gA_range_hi` 75, `gKCa_range_hi` 300, `gleak_printed` 0.01 (mS/cm2), `ca_ratio_printed` 1.25, `tau_Ca_printed` 200 ms (p. 1): match.
- `n_models_printed` 2000, `n_one_spike_printed` 164, `pct_ellipse_printed` 28% (p. 2): match.
- Averaged model `avg_gNa` 283, `avg_gKd` 38.0, `avg_gCa` 3.45, `avg_gA` 26.2, `avg_gKCa` 146 (Fig. 2B caption, p. 2): match.
- SDs `sd_gNa` 241, `sd_gKd` 50.6, `sd_gCa` 1.18, `sd_gA` 20.1, `sd_gKCa` 88.6 (Fig. 3 caption, p. 2): match.
- Examples 1-3 (`ex1_*`, `ex2_*`, `ex3_*`, `ex123_*`: 400/20.0, 50.0/20.0, 50.0/100, Ca 4.0, A 5.0, KCa 250; Fig. 2A caption, p. 2): match, and agree with the Fig. 2A bar charts (Na and 4 x Kd).
- Examples 4 and 5 (`ex4_*` 229, 60.2, 2.72, 36.0, 158; `ex5_*` 296, 26.4, 2.89, 15.5, 90.6; Fig. 3B caption, p. 2): match.
- Activity labels `ex1_label` to `ex5_label`, `avg_label` (p. 2): match.

## Models

- `stg_liu_burster` (p. 1): the paper prints no equations; the model is marked `reconstructed`. Its gating functions were checked line by line against the prinz2003 record's `stg_neuron` (Table 1): identical apart from the `tau_factor` scaling and the absent H current (this paper names five voltage-dependent conductances and a leak, as the model has). gCaS = gCaT / 1.25 follows the record's reading (q_ca_ratio_direction). No change.
- `stg_population`, `stg_ellipse` (p. 2): sampling ranges and the ellipse definition match the text. The examples 4 and 5, said to lie "within 1 SD of the mean", have summed squared z-scores of 0.88 and 0.95 over the five conductances, so they lie inside the record's 5-D ellipsoid, which supports its reading. No change.

## Added by the audit

- Data from Fig. 1 caption, p. 2 (measured, previously left out): `n_prep_fig1` (22), `gKd_meas_fig1` (0.77 ± 0.27 nS), `gKCa_meas_fig1` (6.05 ± 2.15 nS), `gA_meas_fig1` (1.58 ± 0.50 nS), `fold_gKd_fig1` (3.1), `fold_gKCa_fig1` (4.0), `fold_gA_fig1` (2.9). Also `clamp_V_printed` (+20 mV, p. 1), used as their condition. The quantities for these are new in quantities.yaml. No model predicts them; they are there for validation by other records and for the Fig. 1 figure reading.
- Question `q_fold_range_wording` (reading, p. 2): the text says "three- to fourfold", but the caption gives 2.9 for gA.
- Question `q_ca_buffer_audit` (reading, p. 1): only the buffering time constant is stated to differ from Liu et al.; whether the other Ca2+ constants from prinz2003 are Liu et al.'s is unchecked.

## Disagreements

- `f_added`, `Ca_out_added`, `EK_added` (added, no page; the paper prints none of them): they have no alternatives, but they set the Ca2+ drive that the paper links to one- versus multi-spike bursting (p. 3), so they could change the label verdicts. Recorded as question `q_added_alternatives_audit` (reading). The values themselves are left unchanged.
- The other added inputs all have a basis. The ones without alternatives (area, C, Ca0, V0, Ca_init) should not change the activity, as their bases explain.
