# Audit of pospischil2008

Second reading against the page images (pp. 1-15). Figures were not rendered or read.

## Checked, no change

- `data.yaml`, every value from the first reading: checked against the page images of pp. 2-12. Every
  value matches in digits, sign, power of ten and unit: Sect. 2 defaults (p. 2-3), the captions of
  Figs. 1, 2a, 2b, 3, 4, 5, 6, 8 and 9 (pp. 6-12), and all 37 cell rows, MEAN and SD rows of Table 1
  (p. 5). No transcription errors found.
- Table 1 row identification `run_row_fig2a` (RS exc. row 2), `run_row_fig2b` (RS inh. row 10),
  `run_row_fig4` (FS row 10): confirmed against the captions (pp. 5, 7, 8).
- Models `cell_pulse` and `cell_held`: every rate function checked against Eq. 4 and Sect. 2.2.1-2.2.3
  (pp. 3-4): alpha/beta for m, h, n, p_inf, tau_p, the I_L gates and the I_T gates s_inf, u_inf and
  tau_u. All are as printed, including the bracket placement of tau_u (q_tau_u_brackets) and Eq. 1 (p. 2).
- `cell_geometry`, `leak_density`: area pi d L, unit factors correct (choice q_area kept).

## Added

- `Vx_default` (p. 4): the default V_x = 2 mV of Sect. 2.2.3 was not recorded.
- `Eleak_fig2a` (-70.3 mV), `Eleak_fig2b` (-56.2 mV) (p. 7), `Eleak_fig4` (-70.4 mV) (p. 8): caption
  values not recorded.
- Fig. 5 caption parameters (p. 9): `Eleak_fig5`, `gNa_fig5`, `gKd_fig5`, `gM_fig5`, `gL_fig5`,
  `gL_fig5_bottom`.
- Fig. 6 caption parameters (p. 10): `Eleak_fig6`, `gNa_fig6`, `VT_fig6`, `gKd_fig6`, `gM_fig6`,
  `tau_max_fig6` (printed "1, 000 ms", entered as "1000"), `gL_fig6`.
- Fig. 8 caption parameters (p. 11): `Eleak_fig8`, `gNa_fig8`, `gKd_fig8`, `gM_fig8`.
- Printed labels of the Fig. 5b model traces (p. 9): `Idc_fig5_zero` (0 nA), `Idc_fig5_dc` (0.05 nA),
  `Vheld_fig5_zero` (-85 mV), `Vheld_fig5_dc` (-70 mV); with added inputs `VT_fig5_added` and
  `gT_fig5_none`, runs `run_held_fig5_zero`, `run_held_fig5_dc` (cell_held, without I_L) and comparisons
  `cmp_fig5_held_zero`, `cmp_fig5_held_dc`. With the printed E_leak = -70 mV the model rests near
  -71 mV at 0 nA, not at the labelled -85 mV; recorded as a finding in `q_fig5_rest`.

## New questions

- `q_fig5_rest` (possible_error, p. 9): Fig. 5b labels vs the printed E_leak = -70 mV; Fig. 8 uses -85 mV.
- `q_fig6_rest` (reading, p. 10): Fig. 6a "-65 mV" label vs E_leak = -75 mV, not compared.
- `q_fig9_unstated` (unstated_input, p. 12): tau_max and E_Ca not given in the Fig. 9 caption.

## Disagreements with the first reader

- None on values or models. `q_held_difference` (p. 9) states that the Fig. 9 model "does not settle
  exactly" at -70/-60 mV; that is a verdict the build produces, left as written.

## Revision, batch 2

### 1. Shared spike features

- `cell_pulse` (model.py, model.yaml; Fig. 1 caption, p. 6): its own 0 mV crossing detector, stopped
  at the third spike, is replaced by `spikes.spike_times` (default threshold 0 mV, default hysteresis 10 mV)
  and `spikes.interspike_intervals` on the trace of the whole pulse. The pulse integration moved,
  unchanged, into a function `trace` that `cell_class` reuses. The paper defines the rate the same way
  (the inverse of the interspike interval), so the old code is not kept as a second model
  (`q_shared_spikes`). Checked directly: the RS model at 0.5 nA gives 43.3 Hz for the first ISI, as
  before (`q_fi_vt`). Every run of `cell_pulse` and `cell_held` (which loads it) runs again.
- `cell_held`, `cell_geometry`, `leak_density`, `table1_row`, `table1_stats` detect no spikes: no change.

### 2. Results printed as labels

- New quantity `cell_class` (dimension category; categories FS, RS, IB, LTS, the paper's classes, p. 2).
- New data `class_fig1c_model` ("RS", p. 6: "This model reproduces the typical firing characteristics of
  RS cells") and `class_fig3c_model` ("FS", p. 7: the Na/Kd model "reproduces well the intrinsic firing
  characteristics of FS cells"), and `I_fig1c` (0.5 nA, Fig. 1 caption, p. 6).
- New model `cell_class` (built from `cell_pulse`, `from_words`): the paper's criterion (1), presence or
  absence of spike-frequency adaptation (p. 2), applied with the shared `spikes.adaptation_index`;
  `a_fs = 0.001`, `a_rs = 0.005` are the reader's numbers, stated in its settings (`q_class_rule`, choice).
- New added input `I_fig3c_added` (0.7 nA; alternatives 0.5, 0.8): the Fig. 3c model's pulse is not printed
  (p. 8).
- New runs `run_class_fig1c`, `run_class_fig3c`, comparisons `cmp_class_fig1c`, `cmp_class_fig3c`
  (reproduction).
- Not added: no Hodgkin class of excitability (class 1/2/3, type I/II) is stated for any model, and the IB
  and LTS models (Figs. 5-9) are hand-fitted, shown only as traces and need Ca2+ currents that
  `cell_pulse` does not have (`q_class_rule`). `q_classes` (the classes as text) is kept.

### 3. Fits

- The fit_quality comparisons (`cmp_Rin_fig9_cell`, `cmp_fig4_f_low/mid/high`, `cmp_fig9_held_dc/pre`)
  rest on values printed without an uncertainty (captions of Figs. 4 and 9, pp. 8 and 12; Sect. 3.4, p. 9);
  the F/I panels of Figs. 1b and 3b carry no error bars. Nothing to add; purposes unchanged. The Table 1
  SD rows (p. 5) are spreads of fitted parameters across cells, not of data a model was fitted to.
