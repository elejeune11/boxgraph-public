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

## Re-read with the revised guide

Second independent reading, 2026-12-21, against the page text of pp. 2-13 and the page images of
pp. 3-12. Figures were not rendered or read; `figures.yaml`, `readings.json` and `relations.yaml` were not
touched. Nothing was deleted or renamed, no `model.py` was edited, no printed value was changed, and no
run or comparison was added or edited. The validator says SOUND (verdicts were not compared one by one
with a build from before this pass; nothing a comparison reads was changed in value or spread).

### Audit: checked again, no transcription error

- `data.yaml`, every printed value (pp. 3-12): digits, sign, power of ten, unit and page match the page
  images, including all 37 cell rows and the MEAN and SD rows of Table 1 (p. 5), the caption exponents
  (10^-4, 10^-5 on pp. 6-12), the um and MOhm the text layer drops, and "1, 000 ms" (p. 10). Nothing
  corrected.
- `cell_pulse`, `cell_held`, `cell_class` (pp. 2-4): Eq. 1, Eq. 4 and the rate functions of Sect. 2.2.1-2.2.3
  are as printed in `cell_pulse/model.py`, including the printed brackets of tau_u (p. 4,
  `q_tau_u_brackets`). `cell_geometry`, `leak_density`, `table1_row`, `table1_stats`: unchanged.
- Printed results not yet compared: none found beyond those already entered. The cited peak amplitudes of
  I_T (p. 11) are now data (below) but no model of the record computes them.
- `added.yaml`: every added input has a basis; `gT_fig5_none` has no alternative because the Fig. 5 model
  has no I_T by the caption (p. 9). No disagreement with the first reader's added values.

### Conventions (`quantities.yaml`)

- `membrane_potential`, `leak_reversal_potential`, `na_reversal_potential`, `k_reversal_potential`,
  `ca_reversal_potential`, `held_potential` (pp. 2, 3, 6, 12): `convention: {sign: 1, reference: absolute}`.
  The paper says only "V is the membrane potential" (p. 2); the sense follows from the printed values
  (E_Na = 50 mV, E_K = -90 mV, E_Ca = 120 mV). New question `q_convention_potentials` (reading).
- `threshold_shift` (p. 3): the same convention, because Eq. 4 uses V - V_T, a level on the scale of V.
- `t_voltage_shift` (p. 4): none declared; V_x is a difference added to V, not a level
  (`q_convention_potentials`).
- `injected_current`, `dc_current` (pp. 6, 11, 12): `{sign: 1, reference: absolute}`, positive =
  depolarizing, from the captions ("depolarizing current pulse (0.7 nA)", "hyperpolarizing current pulse
  (-0.1 nA)", "-0.11 nA to bring the cell to -70 mV"); not stated in words. New question
  `q_convention_current` (reading).
- No quantity of the record is printed relative to a resting or holding level, or with a reversed sign.

### Kind of value (`stat`, `n`, `spread`)

- The 18 MEAN data of Table 1 (p. 5: `t1_rsexc_mean_*`, `t1_rsinh_mean_*`, `t1_fs_mean_*`): `stat: mean`
  with `n: 13`, `10`, `14` (caption and rows of the table; the text's 11 RS-inh is `q_rsinh_count`). No
  `spread` was put on them: it would replace the printed digits as what the reproduction of the mean is
  judged against, changing 18 results. The SD rows stay data of their own. `q_reread_mean_spread`
  (bookkeeping).
- `tau_max_rsexc_text` (p. 7): `stat: mean`, `n: 13`; its "± 500.5" stays in `printed`.
- The 18 cell-row tables of Table 1 (p. 5: `t1_rsexc_*`, `t1_rsinh_*`, `t1_fs_*` without `mean`/`sd`):
  `stat: single` ("For each cell ... the parameters for the Hodgkin-Huxley type model that most optimally
  fit the data of that cell").
- Caption parameters of the single-cell models of Fig. 2a, Fig. 2b (p. 7) and Fig. 4 (p. 8)
  (`gleak_`, `gNa_`, `VT_`, `gKd_`, `gM_`, `tau_max_`, `Eleak_`, `d_` of `fig2a`, `fig2b`, `fig4`):
  `stat: single`. The model frequencies `f_mod_fig4_*` and the lengths `L_fig2a`, `L_fig2b`, `L_fig4`
  (printed once as "L = d") are left without.
- Measured values of one cell: `f_exp_fig4_low`, `f_exp_fig4_mid`, `f_exp_fig4_high` (p. 8),
  `Rin_lts_cell` (p. 9, "for this particular cell"), `Vheld_fig9_dc`, `Vheld_fig9_pre` (p. 12),
  `fig1b_isi1_rate`, `fig1b_isi2_rate` (p. 6, "for this neuron"), `fig3b_isi1_rate` (p. 8): `stat: single`.
- The paper prints no SEM, range of a measurement, confidence interval, number of trials or median.

### Specimens

- None set. The paper labels no cell ("this neuron", "this particular cell"; the rows of Table 1 are not
  numbered). `q_reread_specimens` (bookkeeping) says which data are of the same unlabelled cell. No match
  with a specimen of another record was found.

### Which data set a value

- `gleak_fig9` (p. 12): `fitted_to: [Rin_lts_cell]`, from "changed the parameters such that it matches
  the input resistance of this LTS neuron (which was 210 MΩ ...)" (p. 9). `cmp_Rin_fig9_cell` was already
  `fit_quality`.
- `gT_text` (p. 9) and `gL_fig6` (p. 10): `basis` with the paper's words for what each was adjusted to
  (voltage-clamp amplitude of I_T in pyramidal neurons; the response of the cat cell of Fig. 6). The data
  they were matched to are not printed, so no `fitted_to`.
- The Table 1 fits and the caption parameters of Figs. 2 and 4 were fitted to recordings that are not
  printed (features of Eq. 5, p. 4): nothing to name.

### New data

- `tau_max_span_low` ("≈ 500" ms) and `tau_max_span_high` ("2" s, printed "more than 2 s") (p. 7): the span
  of fitted tau_max values the text gives, entered as the bounds of the range below.
  `q_reread_tau_max_range` (reading).
- `IT_peak_pyramidal` ("0.4 to 0.8" nA, from de la Peña and Geijo-Barrientos 1996) and `IT_peak_thalamic`
  ("5.8 ± 1.7" nA, from Destexhe et al. 1998) (p. 11), with the new quantity `t_current_peak_amplitude`
  (`canonical_none`). The first reading left them out because no model computes them; they are
  measurements another record's model may predict. The paper does not say what the ± is, so no spread
  kind is declared.

### Printed constants in `model.py`

- `cell_pulse` (pp. 3-4): the validator names -75, 3.2, 13, 50 and 500. None was made an input. Each is a
  coincidence: -75 is in beta_q ("exp[(-75 - V)/17]"), 3.2 in tau_u ("(V + Vx + 84)/3.2"), 13 in alpha_m
  ("V - VT - 13"), 50 in alpha_r ("(-13 - V)/50"), all kinetic constants of the equations as printed, and
  500 is the default of the setting `t_pulse`. Feeding them from `Eleak_fig6`, `t1_rsexc_sd_VT`,
  `n_rsexc_caption`, `ENa` or `tau_max_span_low` would change what the printed equations are. E_Na, E_K,
  E_Ca, C_m and every conductance are already inputs. No other model draws the warning.

### Reaction scheme

- `cell_pulse` (p. 3): `scheme` added for Eq. 3, "C <-> O" with rates alpha(V) and beta(V): three separate
  two-state gates m, h, n with the rates of Eq. 4 and Sect. 2.2.1, checked at V = -70, -40, 0 mV with
  V_T = -56.2 mV. No closed cycle. The gate p of I_M is printed as p_inf and tau_p, not as rates, and is
  not in the scheme; the q, r gates of I_L are printed as rates but no run of the record uses them.

### Ranges and referents

- `cell_pulse` input `tau_max` (pp. 4, 7): `range` from `tau_max_span_low` to `tau_max_span_high`, both
  `author_fit`; the upper end is printed "more than 2 s" (`q_reread_tau_max_range`).
- `cell_pulse` referents (pp. 2-4): `Cm`, `ENa`, `EK` (assumed: set "unless stated otherwise"); `gleak`,
  `gNa`, `gKd`, `VT`, `gM`, `tau_max` (fitted: "The adjusted parameters were ...", p. 4).
- `cell_held` referents (pp. 3, 4, 9): `gT` (fitted by hand), `ECa`, `Vx` (assumed).
- No referent for `Eleak`, `L`, `d`: the paper does not say how they were set (E_leak is not among the
  adjusted parameters of p. 4, yet differs from cell to cell in the captions). No range for `gleak`: its
  fitting bounds (a third and three times the leak conductance "extracted from experiment", p. 4) rest on
  a value that is not printed. The paper gives bounds for no other parameter.

### Disagreements

- None with a value or a model of the first reader.

## Repairs for cross-record comparison

A further independent re-read, 2026-12-22, for the repairs asked by the analyses that used the corpus. Page
images opened in this pass: PDF 3-12 (pp. 429-438); pp. 2 and 13 were read as text. Figures were not rendered
or re-read (`figures.yaml`, `figures/`, `readings.json` untouched). Nothing printed was changed, no id was
removed or renamed, no `model.py` was edited. The validator says SOUND. The verdicts of the comparisons were
not listed one by one in this pass (the session could run `validate` only); the two new runs were tested
directly on `cell_held`.

### Audit (values and equations)

- `data.yaml`, every printed value (pp. 2-12) checked once more against the page images: the defaults of
  Sect. 2 (pp. 2-3), `Vx_default` (p. 4), all 37 cell rows and the MEAN and SD rows of Table 1 (p. 5), and
  the captions of Figs. 1-6, 8 and 9 (pp. 6-12) with their exponents (10^-4, 10^-5), signs and units (um,
  MOhm, which the text layer drops). No transcription error found; no value changed.
- `cell_pulse/model.py` (pp. 2-4): Eq. 1, Eq. 4, the I_Kd, I_M, I_L and I_T functions are as printed,
  including "exp[(V + Vx + 113.2)/5]" inside the numerator of tau_u and "3.7 (1 + exp[(V + Vx + 84)/3.2])"
  below it (`q_tau_u_brackets`). `cell_held`, `cell_class`, `cell_geometry`, `leak_density`, `table1_row`,
  `table1_stats`: nothing to correct.
- `added.yaml`: every added input has a basis; alternatives are given except for the two "no I_T" zeros
  (`gT_fig5_none`, `gT_fig1_none`), where the captions say the current is absent.

### Printed results not yet compared: the baseline labels of the model traces

- New data (text labels printed in the figures, not readings): `Vbase_fig1c_model` ("-65" mV, Fig. 1c, p. 6)
  and `Vbase_fig3c_model` ("-65" mV, Fig. 3c, p. 8), the labels at the baseline of the RS and FS model
  traces; `Vbase_fig1a_cell` ("-75" mV, Fig. 1a, p. 6) and `Vbase_fig3a_cell` ("-66" mV, Fig. 3a, p. 8), the
  labels at the baseline of the two recorded cells (measured, `stat: single`; no DC current is printed, so
  no condition).
- New added inputs: `Idc_fig1_added`, `Idc_fig3_added` (0 nA: no DC current is printed for either model;
  alternative, the current that would hold the model near the label, the reader's arithmetic) and
  `gT_fig1_none` (0: neither model has I_T, pp. 6, 8).
- New runs `run_held_fig1c`, `run_held_fig3c` (`cell_held`) and comparisons `cmp_fig1c_base`,
  `cmp_fig3c_base` (reproduction, `explained_by: q_repair_baseline_labels`). With the printed
  E_leak = -70 mV and no DC current both models rest close to E_leak, about 5 mV below the printed
  "-65 mV": a miss, kept as a finding. New question `q_repair_baseline_labels` (unexplained_difference,
  pp. 6, 8), which also says how an unprinted holding current would bear on `q_fi_vt`, and that the Fig. 8
  labels (-60, -70, -80 mV, p. 11) cannot be compared because their DC currents are not printed.

### 1. Quantities mapped to the registry (`quantities.yaml`)

- `canonical` added: `time` -> `time` (p. 2; no datum uses it); `dc_current` -> `injected_current` (a
  current injected into the cell, pp. 9, 12; convention already declared); `held_potential` ->
  `membrane_potential` (an absolute steady level of V under the DC current of its conditions, p. 12;
  convention already declared); `first_isi_rate`, `second_isi_rate` (Fig. 1 caption, p. 6) and
  `steady_firing_frequency` (Fig. 4 caption, p. 8) -> `firing_frequency`, each description saying which
  statistic it is, as the registry entry asks.
- New quantity `temperature` -> `temperature` (p. 3).
- `canonical_none` added, with the reason: `cell_length`, `cell_diameter` (the registry has an area, no
  length or diameter); `leak_conductance_total` (Table 1, p. 5: a whole-cell conductance in nS; the
  registry's `leak_conductance` is per unit area, and it was not stretched); `threshold_shift`,
  `t_voltage_shift`, `adaptation_tau_max` (parameters of this model family, pp. 3-4); `cell_number`,
  `cell_count`; the six `*_sd` quantities (spreads across cells, p. 5); `cell_class`.
- `cell_class` is **not** mapped to `excitability_class`: the note for records with class labels does not
  apply here. FS, RS, IB and LTS are firing types after Connors and Gutnick (p. 2); the paper states no
  Hodgkin class (1/2/3, type I/II) for any model or cell.
- Every quantity of the record now has `canonical` or `canonical_none`. No convention was added: the
  mapped potentials and currents had theirs from the last re-read; `t_voltage_shift` (unmapped) is left
  without one, as that re-read decided (`q_convention_potentials`).

### 2. Conditions on the datum (`data.yaml`)

- New datum `T_kinetics` (36 degC, p. 3: "All kinetics given below correspond to a temperature of 36 °C").
- `conditions: {temperature: "36 degC"}` on the printed model firing rates: `fig1d_isi1_rate`,
  `fig1d_isi2_rate` (p. 6), `fig3d_isi1_rate` (p. 8), `f_mod_fig4_low`, `f_mod_fig4_mid`, `f_mod_fig4_high`
  (p. 8). The models use the printed kinetics unchanged.
- No temperature on any measured datum: the paper prints none for any recording (methods "were given in
  previous papers", p. 4). Not invented.
- Already on the datum and now under a mapped quantity: `dc_current` on `Vheld_fig9_dc`, `Vheld_fig9_pre`
  (p. 12), `Vheld_fig5_zero`, `Vheld_fig5_dc` (p. 9); `injected_current` on `class_fig1c_model` (p. 6) and as
  the index of the F/I readings.
- Not printed, so not added: the pulse amplitudes of Fig. 4 (`f_exp_fig4_*`, `f_mod_fig4_*`,
  `q_fig4_currents`), the pulse of Fig. 3c, the DC level of Figs. 1, 3, 6 and 8, the clamp potentials of the
  cited I_T amplitudes (`IT_peak_*`, p. 11), any specimen label.

### 3. Model inputs

- No model output of the record is a registry quantity that requires a condition (`firing_frequency`,
  `membrane_potential`, `input_resistance`, `membrane_capacitance`, `leak_conductance` require none), and no
  `model.py` holds a temperature: the rate functions are printed for 36 degC only, with no Q10 (p. 3). So
  no temperature input was declared; `cell_pulse/model.yaml` says so in a comment.
- Roles: `leak_density` changed from `role: model` to `role: processing` (it converts a fitted value of
  Table 1, in nS, with the caption's L and d: a reduction of the paper's own data, p. 5). `table1_row` and
  `table1_stats` were already `processing`. `cell_pulse`, `cell_held`, `cell_class`, `cell_geometry` stay
  `model`.
- Two ports of one canonical quantity: the outputs `f1` and `f2` of `cell_pulse` are both
  `firing_frequency`; each now has a `description` saying which interval it is. `I` of `cell_pulse` and
  `I_dc`, `V` of `cell_held` are described too. No model has two inputs of one canonical quantity.

### For this record: Table 1 tau (ms), g_leak in nS, V_T, tau_max and E_K of the class models

Checked against pp. 2-8; the source supports each point. Nothing printed was changed; what is printed and
what is added is now said on the runs and in `q_repair_class_models` (unstated_input).

- tau_max: printed "4 s" as the default of Sect. 2.2.2 (p. 3, `tau_max_default`), in ms in Table 1 (p. 5,
  500.0 to 2997.0) and in the captions of Figs. 2, 4, 6 (pp. 7-10), and once as "1123.5 ±500.5 s" in the
  text (p. 7, `q_tau_units_text`). The Fig. 1 caption prints no tau_max, so `run_pulse_fig1`,
  `run_pulse_fig1_isi2` and `run_class_fig1c` use the printed default, 4 s; that is the paper's rule
  ("unless stated otherwise"), not an addition, but the paper never says the Fig. 1 model used it. The
  units are handled by the ports (ms), no value is mixed. Left as the first reader set it.
- g_leak: Table 1 prints it in nS for the whole cell and gives no L, d or area (p. 5). `leak_conductance_total`
  is therefore `canonical_none`, and only the three rows whose captions print L = d (Figs. 2a, 2b, 4) are
  turned into a density (`leak_density`). No area was added: no run needs one.
- V_T: no default is printed (p. 3) and the captions of Figs. 1, 3, 5 and 8 print none; it is in
  `added.yaml` (`VT_fig1_added`, `VT_fig3_added`, `VT_fig5_added`) with alternatives, as before.
- E_K: printed once, as the default -90 mV (p. 3, `EK`); no caption prints it. The runs use the datum.
- The Table 1 class means are not a runnable model by themselves (no area, no E_leak): said in
  `q_repair_class_models`; no such run was added.

### Disagreements

- `leak_density` (p. 5): the first reader's `role: model` is changed to `processing`, as this re-read's
  notes ask for models that reduce the paper's own data. Its code, ports, runs and comparisons are unchanged.
- `held_potential` -> `membrane_potential` and the three rates -> `firing_frequency` are this reader's
  mappings; `q_repair_mapping` (bookkeeping) says what each rests on, for the owner's review.
