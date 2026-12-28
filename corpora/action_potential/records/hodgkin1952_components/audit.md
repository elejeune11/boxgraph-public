# Audit of hodgkin1952_components

Second, independent reading against the page images (pp. 1-24). Figures were not read (next job).

## Values and equations checked, no change needed

- Eq. 1 and the Fig. 4 legend (pp. 5-6): `vna_fig4` (-112), `v_pulse_51`, `divisor_61`, `divisor_112`, `factor_092`, `factor_099`. Correct as printed.
- Fig. 7 legend independence-principle equations (p. 9): `independence_ratio` matches the printed forms (0.1 exp(V - VNa)/24 - 1 over exp(V - VNa)/24 - 1, and -1 over the same); `vna_axon25` (-110), `rtf_24`. Correct. `ratio_97` (p. 5) correct.
- Eq. 2 and its evaluations (pp. 15-16): `ik_m84` (-1.83), `ik_0` (-0.22), `v_m84`, `gk_19`, `gk_18`, `vk_12`, `vk_13`; `eq2_gk` matches the printed gK = IK/(V - VK). Correct.
- p. 22: `v_hold_13`, `i_leak_13` (8 uA/cm2), `v_hold_84`, `i_leak_84` (24), `vl_m22`, `gl_023`, `gkr_039`; `leak_two_point` and `resting_gk` (Vl gl + VK (gK)r = 0) match the printed equations. Correct.
- Table 1 (p. 11): all 14 rows (temperature, average rate constant, rate at 6 degC, asterisks) checked against the image. Correct.
- Table 2 (p. 19): all 35 rows and the four group averages checked against the image. Correct.
- Table 3 (p. 20): all rows and the four averages checked against the image. Correct.
- Table 4 and its legend (p. 21): all 12 entries, the 1K solution, the listed 5, 10, 20, 50 concentrations, and +17, -17, -41 mV. Correct.
- `added.yaml`: `rtf_fig4_added` and `t_cell_added` both have a basis and real alternatives. No disagreement.

## Additions

- `dk_m96`, `dk_m12` (p. 16): the printed denominators -96 mV and -12 mV of the two Eq. 2 evaluations were not recorded. Added the data, the model `eq2_driving_force` (V - VK, Eq. 2), runs `run_dk_m84` and `run_dk_0`, and comparisons `cmp_dk_m96` and `cmp_dk_m12`. New quantity `potassium_driving_force`. The OCR drops "-12 mV"; I read it from the page image.
- `divisor_112_fig10` (p. 13, Fig. 10 legend): a second printed use of the 112 mV divisor for axon 17. Compared with the existing `divisor_after_calc` (`cmp_divisor_112_fig10`).
- `t3_text_s_warm` (≈ 19), `t3_text_c_warm` (≈ 13), `t3_text_s_cold` (13), `t3_text_c_cold` (8) (p. 18): the text's summary of Table 3. Compared with the Table 3 averages as consistency checks (`cmp_t3_text_*`).

## New open questions

- `q_t3_text_vs_table` (possible_error, p. 18 vs p. 20): the text says 13 mV in sea water at 6-11 degC, but Table 3 prints an average of 11 mV, the mean of its rows 14, 10 and 9.
- `q_t4_units_mm` (reading, p. 22): p. 494 calls the same solutions "from 5 to 20 mM.". This supports the missing-milli reading of q_t4_units, and the labels 1/2K and 2K over the listing read in order (q_t4_listing).
- `q_axon31_vna` (reading, pp. 8 and 11): for axon 31, Fig. 8 divides by "V + 100 mV" (V_Na = -100) while Fig. 6 puts the sodium-potential intersection at -106 mV. Matters when those figures are read.

## Disagreements with the first reader

- None about values, models or added inputs. Its exclusion of approximate statements and of Table 5's ranges is a judgement I leave as it is.

## Re-read with the revised guide

A further independent reading of pp. 1-24 against the page images, and a pass for the fields the guide gained.
Figures were not rendered or read; `figures.yaml`, `readings.json`, `relations.yaml` and `validations.yaml` are untouched.
Nothing was deleted or renamed, and no `model.py` of an existing model was edited.

### Checked again, no transcription error found

- Every printed value of `data.yaml` against its page image: text values (pp. 1, 2, 5, 9, 10, 14-18, 22), Table 1 (p. 11, 14 rows), Table 2 (p. 19, 35 rows and 4 averages), Table 3 (p. 20), Table 4 and its legend (p. 21). Digits, signs, units and pages agree. No value was changed.
- Every model against its printed equation: Eq. 1 (p. 5), the two Fig. 7 legend equations (p. 9), Eq. 2 and its two evaluations (pp. 15-16), the two leakage equations and `Vl gl + VK (gK)r = 0` (p. 22), the legend arithmetic of Figs. 4, 8, 10 and 13. All are as printed. No equation was changed.
- `added.yaml`: every added input has a basis and alternatives. No disagreement.

### Kind of value (`stat`, `n`, `spread`)

- `t1_r01_b`, `t1_r02_b`, `t1_r03_b`, `t1_r04_b`, `t1_r13_b`, `t1_r14_b` (p. 11): `stat: mean`. The column is headed "Average rate constant" and these rows give the pulse duration as a range. `n` is not printed. The eight rows with one duration are left without a kind (question `q_table1_average`).
- `t2a_avg`, `t2b_avg`, `t2c_avg`, `t2d_avg` (p. 19): `stat: mean` with `n` 16, 7, 5, 7, the rows of each group.
- `t3_s_warm_avg`, `t3_s_cold_avg`, `t3_c_warm_avg`, `t3_c_cold_avg` (p. 20): `stat: mean` with `n` 2, 3, 6, 4.
- `t5_gl_avg`, `t5_vl_avg`, `t5_gkr_avg`, `t5_vk_avg` (p. 22, Table 5): new data, `stat: mean`, `n: 5`, `spread: {range: ...}`. The first reading left Table 5 out because its individual values are not printed; the averages with their ranges are what these fields record. The range of V_l is printed "-4 to -22" and entered lower end first in `spread`.
- `t5_gl_range`, `t5_vl_range`, `t5_gkr_range`, `t5_vk_range` (p. 22): the Range column as printed, so that a model input's range can cite it.
- `vk_13pm1` (p. 16): new datum, "13 ± 1 mV", the paper's estimate of V_K with its uncertainty; compared with `vk_13` (`cmp_vk_13pm1`).
- The paper prints no sd, sem or confidence interval anywhere, and no median.

### Specimens

- 275 data carry `specimen: "axon N"`, the paper's own axon number (lower case, as the text prints it and as hodgkin1952_inact labels the same axons): the rows of Table 1 (p. 11), Table 2 (p. 19) and Table 4 (p. 21), temperature included; the scalars of the worked examples (axon 17: `vna_fig4`, `divisor_61`, `divisor_112`, `divisor_112_fig10`, `factor_092`, `factor_099`, pp. 5-6, 13; axon 25: `vna_axon25`, `ratio_97`, `t_085_fig1`, `i_14_fig1`, `tau_tail_027`, `i_tail_22`, pp. 2, 5, 9; axon 26: `vk_12`, `ik_m84`, `ik_0`, `gk_19`, `gk_18`, `dk_m96`, `dk_m12`, `vk_13`, `v_cross_13`, `i_leak_13`, `vl_m22`, `gl_023`, `gkr_039`, pp. 15-16, 22; axon 31: `v_cross_29`, `v_cross_106`, p. 8; axon 41: `vna_fig5`, p. 5); and every figure datum (`fig1_*` to `fig14_*`), by the axon its legend names.
- No run needed a label of its own: a run's outputs take the one specimen of its inputs.
- Not labelled: `i_leak_84` (p. 22), because the paper does not say which axon the 24 uA/cm2 at +84 mV was measured on (question `q_table5_axon26`); table data listing several axons (`t3_*`, `t2*_b6_column`); protocol values printed without an axon (`v2_*`, `c_fig8`, `vk_fig13`, `gl_fig13`, `c_leak_fig13`, `v_fig13`, `t_end_fig13`, `v_pulse_51`, `v_m84`, `v_hold_13`, `v_hold_84`).
- A match to report: the corpus has no `specimens.yaml`, and the same axon numbers recur in the other 1952 papers (question `q_specimen_labels`).

### Conventions

- `membrane_displacement`, `sodium_potential`, `potassium_potential`, `leak_potential` (p. 5, Table 3 p. 20, p. 22): `convention: {sign: -1, reference: relative, relative_to: resting_potential_added}`. Printed values are unchanged.
- `resting_potential_added` (added.yaml; basis p. 18): the reference, -60 mV inside minus outside, with alternatives -65, -64, -69. The paper gives no resting potential of its own axons, only "60-65 mV" taken from the preceding paper (question `q_resting_reference`).
- `resting_potential_change`, `applied_potential_change_ik_zero`, `ek_change` (Table 4 legend, p. 21): `convention: {sign: -1, reference: absolute}`, "outside potential minus inside potential".
- New quantities `resting_potential` (for the added reference), `resting_potential_magnitude` and `potassium_potential_absolute` (pp. 18-19, printed positive, outside minus inside; `sign: -1`, mapped to the registry's `resting_potential` and `potassium_reversal_potential`).
- The 26 quantities the validator listed as unmapped now each have `canonical_none` with the reason. The six existing `canonical` mappings are kept as they were.

### Printed constants inside `model.py`

- The validator gives no such warning for this record: every constant the paper prints (61, 112, 0.92, 0.99, 24, 100, 12, 0.5, 4, 3, 3.5) is already an input fed by a datum. Nothing to change.

### Reaction schemes

- None. The paper has no model made of states joined by rates; b_Na and b_K are rate constants of fitted exponentials.

### Ranges and referents

- `eq1_gna`, `eq1_na_driving_force` (p. 5): `referent` on V and VNa, in the paper's words under Eq. 1.
- `eq2_gk`, `eq2_driving_force` (pp. 15-16): `referent` and `range` on VK, bounds from `t5_vk_range` (p. 22).
- `resting_gk` (p. 22): `referent` and `range` on Vl, gl and VK, bounds from `t5_vl_range`, `t5_gl_range`, `t5_vk_range`.
- `fig13_gk` (p. 17): `range` on VK and gl from the same data.
- All bounds are of kind `other_preparation` (five nerves in choline sea water). They are not independent of axon 26, whose values are three of the range ends (question `q_table5_axon26`).
- The paper gives bounds for no other model input.

### Which data set a value (`fitted_to`)

- `q10_t2` (p. 19): `fitted_to` the measured rate constants of groups A and C (`t2a_r01_b` to `t2a_r16_b`, `t2c_r01_b` to `t2c_r05_b`), from "a Q10 of 3.5, which was found suitable for groups A and C".
- `q10_t1` (p. 11): no `basis` added. The paper says only that the column "is calculated on the assumption that" Q10 is 3.

### Printed results added and compared

- `ek_theory_91`, `ek_theory_87`, `t_ek_warm`, `t_ek_cold` (pp. 18-19); model `ek_temperature_scaling` (marked `reconstructed`), run `run_ek_cooling`, comparison `cmp_ek_87`: "the theoretical potassium potential would be reduced from 91 to 87 mV" on cooling from 20 to 8 degC. The paper does not say how (question `q_ek_cooling_model`).
- `e_rest_60_65`, `ek_abs_warm`, `ek_abs_cold` (pp. 18-19): the resting potential and the absolute potassium potentials, as printed ranges. Not recomputed: no run takes a range as input (question `q_ek_absolute`). The validator warns that these two are never compared.
- `i_leak_008` (p. 16): "about 0.008 mA/cm2", compared with the 8 uA/cm2 of p. 22 (`cmp_i_leak_text`; approximate, so no verdict).
- `b_fig8_v2_0`, `b_fig8_v2_p28`, `b_fig8_v2_p57`, `b_fig8_v2_m14` (p. 10): the four rate constants the text gives for Fig. 8 (axon 31). `cmp_b_fig8_table1` sets the first against Table 1's 4.2 for the same axon and pulse. Their ratios are not yet compared with Fig. 9 (question `q_fig8_rates_vs_fig9`).

### New open questions

- `q_resting_reference` (unstated_input, p. 18), `q_ek_absolute` (reading, pp. 18-19), `q_ek_cooling_model` (unstated_model, p. 19), `q_table5_axon26` (reading, p. 22), `q_table1_average` (reading, p. 11), `q_fig8_rates_vs_fig9` (bookkeeping, p. 10), `q_specimen_labels` (bookkeeping).

### Disagreements with the first reader and the first audit

- None about a value, an equation or an added input.
- The first reading left out Table 5, the 13 ± 1 mV estimate, the 0.008 mA/cm2 leak and the absolute potassium potentials as feeding no model. I left that judgement's wording in `source.yaml` and added the data beside it, since the new fields are what record them.
- OCR differences noted on the new data, values taken from the page image: "13 + 1" is 13 ± 1 (p. 16), "0x008" is 0.008 (p. 16), "80 C." is 8 degC (p. 19).

## Repairs for cross-record comparison

A third reading of pp. 1-24 (text of every page; page images of pp. 9, 11, 16, 19, 20, 21), made to let the
engine compare this record's measurements with models of other records. No printed value, unit, sign or
equation was changed; no id was removed or renamed; no `model.py` was edited. Figures were not rendered or
read; `figures.yaml`, `readings.json`, `relations.yaml`, `validations.yaml`, `added.yaml` and `runs.yaml` are
untouched. The validator says SOUND, and a build gives the same count of comparisons with no error.

### Checked again against the page, no transcription error found

- Table 1 (p. 11, 14 rows with their pulse potentials and durations), Table 2 (p. 19, 35 rows and 4 averages),
  Table 3 (p. 20), Table 4 and its legend (p. 21), the two evaluations of Eq. 2 and "13 ± 1 mV" (p. 16), the two
  equations of the Fig. 7 legend with V_Na = -110 mV (p. 9): digits, signs and units agree with `data.yaml`.
- Text values of pp. 1, 2, 5, 8, 10, 14-19, 22 against the page text: agree. No value was changed.
- Models against their equations (Eq. 1 p. 5, Fig. 7 legend p. 9, Eq. 2 pp. 15-16, the leakage equations and
  `Vl gl + VK (gK)r = 0` p. 22): as printed. No equation was changed.

### 1. Quantities mapped to the registry (`quantities.yaml`)

- `time` (abscissa of Figs. 1-5, 8, 10, 13): now `canonical: time`; it said `canonical_none` because the registry
  had no time. Its zero (the start of the first step, Fig. 4 legend p. 6) is in the description.
- `potassium_conductance` (Eq. 2, pp. 15-17): now `canonical: potassium_conductance`.
- `sodium_conductance` (Eq. 1, pp. 5-6, 11, 13): now `canonical: sodium_conductance`.
- `resting_potassium_conductance` (p. 22): now `canonical: potassium_conductance`. It is g_K at the resting
  potential, so each datum of it carries `membrane_displacement: "0 mV"`. It is an estimate from
  `Vl gl + VK (gK)r = 0`, not from a current by Eq. 2; the description says so. A judgement of this re-read.
- `resting_potential` (the quantity of the added reference): `convention: {sign: 1, reference: absolute}` added;
  it was mapped without one.
- New quantities, for conditions only: `first_step_displacement` and `first_step_depolarization` (the potential
  of the first step V1, p. 1 and Tables 1-2; both `canonical: prepulse_potential`, with conventions sign -1 and
  sign +1 relative to `resting_potential_added`), `depolarization` (a potential printed as the size of a
  depolarization; `canonical: membrane_potential_displacement`, convention sign +1 relative), and
  `pulse_duration` (`canonical_none`: the registry holds no protocol durations). Mapping the first step to
  `prepulse_potential` is a judgement of this re-read (question `q_first_step_as_prepulse`).
- Left as they were, the reason still holding: `sodium_potential`, `potassium_potential`, `leak_potential`
  (displacements, not absolute potentials), the two driving forces, the ratios and factors, `na_decline_rate`,
  `k_decline_rate`, `tail_time_constant` (rate and time constants of fitted exponentials, not of a gate),
  `external_k_concentration` (per kg of water, another dimension than the registry's), the three changes of
  Table 4, the offsets, `axon_number`, `external_k_fold`.
- The record has no class labels, so nothing maps to `excitability_class`.

### 2. Conditions put on the data (`data.yaml`, 234 data; values as printed)

- Table 1 (p. 11), `t1_rNN_b` and `t1_rNN_b6`: `temperature` (the row's, or 6 degC for the last column),
  `membrane_displacement: "0 mV"` ("following repolarization to resting potential"), `first_step_displacement`
  (the "Membrane potential during pulse" column) and `pulse_duration` (the "Duration of pulse" column, ranges as
  "0.4 to 1.1 ms"). The potential and duration were only in the note before.
- Table 2 (p. 19), `t2x_rNN_b` and `t2x_rNN_b6`: `temperature`, `membrane_displacement: "0 mV"`,
  `first_step_depolarization` (the "Depolarization" column). `t2x_b6_column` and `t2x_avg`: 6 degC, 0 mV.
- p. 15-16, axon 26 (Fig. 11 legend, 20 degC): `ik_m84`, `gk_19` (20 degC, V = -84 mV, t = 0.63 msec); `ik_0`,
  `gk_18` (20 degC, V = 0 after a first step of -84 mV lasting 0.63 msec); `vk_12`, `vk_13`, `vk_13pm1`,
  `v_cross_13` (20 degC); `i_leak_008` (20 degC, +13 mV).
- p. 22: `i_leak_13` (20 degC, +13 mV), `i_leak_84` (+84 mV; no temperature, its axon is not stated),
  `vl_m22`, `gl_023` (20 degC), `gkr_039` (20 degC, 0 mV); Table 5 data `t5_*` (`temperature: "6 to 22 degC"`,
  and 0 mV on the two `t5_gkr_*`).
- p. 5-6, 9: `vna_fig4` (6 degC), `vna_axon25` (5 degC). p. 8: `v_cross_29`, `v_cross_106` (4 degC).
- p. 18, 20: the 6-11 degC groups of Table 3 and the text's figures for them (`t3_s_cold`, `t3_s_cold_avg`,
  `t3_c_cold`, `t3_c_cold_avg`, `t3_text_s_cold`, `t3_text_c_cold`): `temperature: "6 to 11 degC"`.
- Table 4 (p. 21), `t4_rN_*`: `external_k_fold` of the row's medium (1/2, 2, 2, 5; the table prints ½K, 2K, 5K).
- p. 2, Fig. 1 (axon 25, 5 degC): `depolarization: "41 mV"` on the records during the pulse and on `i_14_fig1`
  (with t = 0.85 msec); 0 mV after a first step of 41 mV lasting 0.85 msec on `fig1_B_after_d`,
  `fig1_Bstar_tail_d`, `tau_tail_027`, `i_tail_22`.
- p. 3, Fig. 2 (97.5 mV; 0.19, 0.32, 0.91, 1.6, 2.6 msec) and p. 6, Fig. 5: the tails C-G and the two
  after-repolarization curves of Fig. 5 at 0 mV with first step and duration; the records during the pulse and
  `fig5_common_d` at `depolarization: "97.5 mV"`.
- p. 4, Fig. 3 (110 mV, 0.28 msec); p. 6, Fig. 4 (51 mV, cut short at 1.1 msec, p. 5); p. 13, Fig. 10 (32 and
  51 mV): during-pulse data at `depolarization`, after-pulse data at 0 mV with the first step.
- p. 7, Fig. 6 (4 degC; first step -29 mV, 1.53 msec), p. 9, Fig. 7 (5 degC; 110 mV, 0.28 msec), p. 17, Fig. 12
  (20 degC, "as in Fig. 11"; first step -84 mV, 0.63 msec; curve alpha at t = 0.63 msec): temperature added to
  these figure data, which had none, and the first step on the instantaneous-current data.
- p. 10-11, Fig. 8 (first step -29 mV, 1.53 msec): each pair of records at its V2 (+57, +28, 0, -14, -57 mV; E
  and epsilon at -29 mV throughout); the four rate constants `b_fig8_*` gained the first step and its duration.
- p. 12, Fig. 9 and p. 20, Fig. 14: `first_step_displacement` from the legends (V1 per axon).
- Not put on a datum, with the reason: question `q_conditions_not_recorded` (the solution; the whole-trace curves
  of Fig. 13 and `fig5_upper_d`; the records C of Fig. 1; no temperature for Figs. 9, 14 and `i_leak_84`).
- Consequences in `comparisons.yaml`, numbers unchanged: `conditions_ok` on the 49 comparisons `cmp_t1_rNN`
  and `cmp_t2x_rNN` (the run's input is at the row's temperature, its output and the printed value at 6 degC),
  on `cmp_gkr` (inputs at +13 and +84 mV, result at rest) and on `cmp_b_fig8_table1` (1.5 against 1.53 msec).
  The validator now warns that `run_leak`'s inputs disagree on `membrane_displacement` (+13 | +84 mV): that
  is what the two-point calculation of p. 22 is.

### 3. Model inputs

- No `model.py` of this record holds a condition that the registry requires (temperature) as a fixed number:
  the models that give `potassium_conductance` or `sodium_conductance` divide a current by a potential and do
  not depend on temperature; `concentration_cell`, `concentration_cell_fold`, `q10_na`, `q10_k` and
  `ek_temperature_scaling` already take their temperatures as inputs. Nothing to change.

### Models that reduce the paper's own data: `role: processing`

- `eq1_gna`, `eq1_na_driving_force` (p. 5), `eq2_gk`, `eq2_driving_force` (pp. 15-16), `fig4_na_current`,
  `fig4_na_conductance` (p. 6), `fig8_conductance` (p. 11), `peak_tail_conductance` (p. 13), `tail_conductance`
  (p. 5), `fig13_gk` (p. 17), `leak_two_point`, `resting_gk` (p. 22): `role: model` changed to
  `role: processing`. Each turns measured currents into a conductance or a parameter estimate by a definition;
  none predicts a measurement. With the conductances now mapped, `role: model` would have listed them as
  predicting other records' conductances.
- Kept `role: model`: `independence_ratio`, `independence_curve`, `choline_factor` (the independence principle
  predicts a current in another solution), `concentration_cell`, `concentration_cell_fold`,
  `ek_temperature_scaling`.
- The cross-record validations `val_eq2_nak_fig8b_*` run `fig13_gk`; their own basis already says they test
  the conversion across the two papers and not an independent measurement. They are unchanged.

### Two inputs of one canonical quantity

- `q10_na`, `q10_k` (T, Tref), `ek_temperature_scaling` (T1, T2), `leak_two_point` (Va, Vb; Ia, Ib),
  `curve_crossing` (I1, I2), `concentration_cell` (K_test, K_ref): a `description` on each input says which is
  which. The other models with two such inputs already had one.

### Points of the notes that do not apply to this record

- The repairs listed for particular records name other records; none names this one.

### New open questions

- `q_table1_vs_figure_conditions` (reading, pp. 2-4, 6, 9, 11): Table 1 gives axon 25 at 4 degC with pulses of
  1.0 and 0.3 msec, the figures of axon 25 give 5 degC with 0.85 and 0.28 msec; axon 41 is 3 degC in the table
  and 3.5 degC in Figs. 2 and 5; axon 31's pulse is 1.5 msec in the table and 1.53 msec in the text.
- `q_first_step_as_prepulse` (choice, p. 1): the first step is recorded under the registry's
  `prepulse_potential` although it is a brief activating pulse.
- `q_conditions_not_recorded` (bookkeeping).

### Disagreements

- None about a value, an equation or an added input.
- With the earlier readings' `role: model` on the twelve reduction models, and with `canonical_none` on the three
  conductances and on time: changed as the notes for this re-read ask, and listed above.
- Printed results not yet compared: none found beyond those the earlier audits list as approximate.
- Two one-off scripts used for these edits are in the ignored `figwork/` folder (`repair_conditions.py`,
  `check_build.py`); they are not part of the record.
