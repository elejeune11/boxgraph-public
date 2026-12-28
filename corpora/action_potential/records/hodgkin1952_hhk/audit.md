# Audit of hodgkin1952_hhk

Second reading against the page images (2026-12-10). Figures were not rendered or read.

## Checked, no change

- Table 1 (p. 12): every row of sections A, B and C (diameter, anodic and cathodic capacity, Rs, rs, rs/rcd), the averages, the choline row 25*, and all-methods averages match the page image digit for digit.
- `shock_*`, `coupling_condenser` (p. 8): 10 V, 700 µµF, 0·3 cm² (1·5 cm × π × 0·06 cm), 0·3 µF, 23 mV match.
- `Cm_axon41`, `Ii_max_inward_axon41`, `Ii_peaks_minus65`, `Ii_plus65`, `depol_rate_printed` (p. 14): 0·8, 600, +600/−1300, 30, 750 match; Fig. 11 legend gives axon 41 at 3·8 °C.
- `fig16_*` (pp. 19–20): 6·8, 0·159, 4·5, 0·04, 50 µs, 60 µs, 35 mµC/cm², 40 mV, 0·9, 7 Ω, 1 µs, about 6 µs match; the legend equation `I* = 6·8 [exp(−0·159t) − exp(−t)]` matches `fig16_equation` and `fig16_current` as printed.
- p. 21 values (1000 Ω cm², 7 Ω cm², 76°, 50 µs, 0·89 → 1·03 at 1 kc/s, Curtis & Cole 1·1 and 76°, Cole & Curtis 1·8) and p. 22 values (61 Ω, 30 %, 25 %, 45 %, 23 %, 3·5 %, 80 %, 0·68, 20 %, 2·5 %, eightfold) match.
- p. 7 (rs about 52 Ω, rcd 74 Ω at 20 °C), p. 8 (ratio about 0·7), p. 9 (74 Ω) match.
- pp. 11, 13, 16, 17, 18, 19 measured features (15 and 12 mV thresholds, 100 mV, zero crossings 0/−12/−110 and −12/−106, negative-slope ranges −76…−6 and −70…−7, −117 mV, 2500/35/30/2300/650 Ω cm², 107/103/55 mV, sixfold over 16 °C, Q10 3 and 2·7–3·5, 1·5-fold, 1·3 per 10 °C) match, with their signs in the paper's convention.
- Fig. 13 legend (p. 16) confirms curve A = 0·63 ms ("short times") and curve B = steady state, as `slope_R_0_short`/`slope_R_0_steady` take them.
- Models checked against the printed equations: `eq11_depolarization_rate` (Eq. 11, p. 12, `Ii = −C_M ∂V/∂t`), `rc_charging_with_lag` (RC charge through 7 Ω cm² seen through a 1 µs exponential lag; gives 6·79 and 0·159), `fig16_equation`, `external_fraction`, `choline_resistance_changes`, `shock_displacement`, `q10_amplitude`, `average_all_methods`. No transcription error found.
- `added.yaml`: the single added input `Cm_for_shock_capacity` (1 µF/cm²) has a basis and the alternatives 0·9 and 0·91.
- `q_axon29_Rs` recomputed: 42 Ω × π × 0·054 cm × 0·7 cm = 4·99 Ω cm², against the printed 6·4. The finding stands.

## Changes (additions only; nothing was corrected)

- Added datum `shortshock_Cm_p434` (p. 11): "capacity of about 0·9 µF/cm²" from the short-shock displacements. Compared with the Table 1 B average as `cmp_shortshock_Cm` (consistency).
- Added datum `fig10_Cm` (p. 13): Fig. 10 legend, axon 17, C_M = 0·74 µF/cm², 6·3 °C. It equals the cathodic Table 1 B entry for axon 17. Not compared, because no model picks out one table row for a scalar comparison.
- Added datum `fig16_phase_angle` (p. 20): the Fig. 16 records are "roughly consistent with a constant phase angle of 80°".
- Added datum `summary_Cm` (p. 24): Summary 3 gives an average capacity of 0·9 µF/cm². Compared with the all-methods average as `cmp_summary_Cm` (consistency).
- Added datum `summary_q10_rate` (p. 24): Summary 4 says "about threefold for a rise of 10° C". Compared with `q10_rate_calc` as `cmp_summary_q10` (consistency).

## Disagreements and new questions

- `q_audit_phase_80` (reading; pp. 20, 21): the 1 kc/s conversion uses the Curtis & Cole angle of 76°, while the paper's own Fig. 16 records suggest 80°. The record follows the paper's 76° and this is left as the first reader had it.
- `q_audit_summary_110` (reading; p. 24): the summary's unsigned "about 110 mV", where the inward phase disappears, is not recorded as a datum. It summarizes −110, −106 and −117 mV, which are already recorded.
- Not a disagreement: the first reader left out the shock-calibration values on p. 10 (95 % complete in 8 µs, peak about 50 mA/cm²). They feed no model, and I agree with leaving them out.

## Re-read with the revised guide

Second audit and re-read against the page images (2026-12-21). Figures were not rendered or read. Nothing was deleted, renamed or corrected; no `model.py` was touched, so no result changes.

### Audit: checked again, no transcription error

- Table 1 (p. 12) re-checked digit by digit against the page image: all rows, averages and the choline row 25* match.
- pp. 14, 17, 19, 20, 21, 22 re-checked against the page images (0·8, 600, +600/−1300, 30, 750; 2500, 35, 30, 2300, 650, −117; 6·8, 0·159, 4·5, 0·04, 50; 35, 40, 0·9, 7, 1, 6, 80°; 1·1, 0·66–1·60, 76°, 64–85°, 0·89, 1·03, 1·8, 1000, 7; 61, 30 %, 25 %, 45 %, 23 %, 3·5 %, 80 %, 0·68, 20 %, 2·5 %): all match `data.yaml`.
- Every `model.py` re-read against its printed equation or words (Eq. 11 p. 12; Fig. 16 legend p. 19; pp. 8, 18–22): symbols, signs and factors as printed.

### Audit: printed values added (item 3)

- `q10_amp_range` (p. 19): "Temperature coefficients of the order of 1·0–1·5 were also obtained ... with other axons", not recorded before. Compared with the Fig. 15 coefficient as `cmp_q10_amp_range` (consistency), as `cmp_q10_rate_range` does for the rate.
- `fig9_shock_157`, `fig9_dV_157_printed` (p. 11): the Fig. 9 legend gives "about 200 mV" for the initial displacement of the uppermost curve, labelled 157 mµcoulomb/cm² (label read from the page image; not in the OCR text). Runs `run_fig9_dV157_074` and `run_fig9_dV157_09` (model `displacement_from_charge`) and comparisons `cmp_fig9_dV157_074`, `cmp_fig9_dV157_09` (consistency). Question `q_reread_fig9_157` (reading): the paper does not say whether the 200 mV was read or computed.
- `curtis_cole_phase_range` (p. 21): "range 64–85°", entered as its own datum so that a model input's bounds can cite it (see ranges below).

### Conventions (`quantities.yaml`)

- `membrane_potential_displacement` (p. 2): `{sign: -1, reference: relative, relative_to: resting_potential_added}`; "V = E − Er ... with signs taken in the sense outside potential minus inside potential".
- `shock_depolarization` (pp. 10–11): `{sign: 1, reference: relative, relative_to: resting_potential_added}`; Figs. 8 and 9, "Depolarizations shown upwards".
- `ionic_current_density` (p. 2): `{sign: -1, reference: absolute}`; "+I for inward current density".
- `capacity_current_density` (p. 19): `{sign: -1, reference: absolute}`; Fig. 16 legend, "inward current taken as positive".
- `clamp_step` (p. 19): `{sign: -1, reference: absolute}`; Fig. 16 legend, a change of the potential difference "between external and internal electrodes", +40 mV for the anodal step.
- `resting_potential` (p. 2, p. 18): `{sign: -1, reference: absolute}`; "we shall regard the resting potential as a positive quantity" in the sense outside minus inside; printed 55 mV.
- `action_potential_amplitude` (pp. 11, 18), `threshold_depolarization` (p. 11): `{sign: 1, reference: absolute}`; printed plainly as positive sizes. Question `q_reread_amplitude_sign` (reading) records that p. 2 calls the action potential a negative variation.
- New quantity `resting_potential_reference` (inside minus outside, `{sign: 1, reference: absolute}`, canonical `resting_potential`) and new added input `resting_potential_added` (−55 mV; alternatives −60, −65) in `added.yaml`: the reference of V. The paper prints a resting potential only for axons 17 and 18 (55 mV at 22 °C, p. 18). Question `q_reread_resting_reference` (unstated_input).
- No convention declared, because the paper does not say (question `q_reread_conventions_undeclared`, reading): `shock_displacement`, `shock_voltage_step` (p. 8); `electrode_potential_change`, `current_electrode_potential_change`, `membrane_potential_change` (Fig. 17, p. 23: which direction is drawn upward is not stated); `charge_density` (pp. 10–11, 20); `rate_of_depolarization` (p. 14).

### Specimen labels (`data.yaml`, `runs.yaml`), spelled "axon N" as in the paper's text and legends

- "axon 17" (Fig. 9 p. 11, Fig. 10 p. 13, Fig. 15 p. 18): `threshold_fig9`, `fig9_dV`, `fig9_shock_157`, `fig9_dV_157_printed`, `fig10_Cm`, `fig10_zero_threshold`, `fig10_zero_reversal`, `fig10_negslope_lo`, `fig10_negslope_hi`, `fig10_iv`, `fig10_inset_iv`, `ap_amp_axon17`, `fig15_iv_6C_m50/m88/m100/m113`.
- "axon 18" (Fig. 8 p. 10, Fig. 15 p. 18): `threshold_fig8`, `fig8_dV`, `ap_amp_axon18`, `fig15_iv_22C_m50/m88/m100/m113`.
- "axon 25" (Table 1 p. 12, Fig. 16 p. 19, p. 22): `tab1A_axon25choline_Cm_anodic`, `_Cm_cathodic`, `_Rs`, `_rs`, `_ratio`; `fig16_charge`, `fig16_step`, `fig16_Cm_printed`, `fig16_peak_measured`, `fig16_steady_current`, `fig16_tau_printed`, `Rs_fig16_p444`, `fig16_phase_angle`, `fig16_A_trace_iv`, `fig16_B_trace_iv`; `choline_rcd_increase`, `choline_ratio_reduction`; run `run_choline_table`.
- "axon 41" (Fig. 11 p. 14, Fig. 12 p. 15 "Experimental details as in Fig. 11", Fig. 13 p. 16 "from the records reproduced in Fig. 12", Fig. 14 p. 17): `Cm_axon41`, `Ii_max_inward_axon41`, `Ii_peaks_minus65`, `Ii_plus65`, `depol_rate_printed`, `fig11_A_iv`, `fig11_B_iv`, `fig13_zero_threshold`, `fig13_zero_reversal`, `fig13_negslope_lo`, `fig13_negslope_hi`, `slope_R_anodal`, `slope_R_m110_A`, `slope_R_m110_B`, `slope_R_0_short`, `slope_R_0_steady`, `fig13_A_iv`, `fig13_B_iv`, `fig13_inset_A_iv`, `fig13_inset_B_iv`, `fig14_hump_reversal`, `fig14_iv_m91/m104/m117/m130/m143`.
- "axon 34" (Fig. 17 p. 23): `fig17_err_C`, `fig17_err_gamma`, `fig17_A`, `fig17_B`, `fig17_C`, `fig17_alpha`, `fig17_beta`, `fig17_gamma`.
- Not given a specimen: the Table 1 tables (indexed by axon number, many axons each), `resting_potential_fig15` (55 mV "in both cases", axons 17 and 18), the Fig. 15 temperature factors (a pair of axons), the dotted (calculated) curves and assumed values of Fig. 16.
- Possible matches with other records, for `specimens.yaml` (not edited): hodgkin1952_components labels data "axon 17", "axon 25" and "axon 26", the same serial numbers as this paper's Table 1.

### Kind of value (`stat`, `n`, `spread`)

- `curtis_cole_Cm`, `curtis_cole_phase` (p. 21): `stat: mean`, `n: 22`, `spread: {range: ["0.66", "1.60"]}` and `{range: ["64", "85"]}`; "in twenty-two experiments: average ... range ...".
- Table 1 averages (p. 12): `stat: mean` on `tab1A_avg_*`, `tab1B_avg_*`, `tab1C_avg_*`, `tab1_all_avg_*`; `n: 2` on the section C averages only ("This analysis was made with two axons", p. 22). The paper prints no count for sections A and B (section A has twelve capacity rows from ten axons), so no `n` there.
- `ratio_avg_fig17` (p. 22, "its average value of 0·68") and `summary_Cm` (p. 24, "an average capacity of 0·9"): `stat: mean`.
- `stat: single` on the scalar measurements tied to one axon (listed under the specimen labels above, the measured ones).
- The paper prints no SD, SEM or confidence interval anywhere. `q10_rate_range` (p. 18) and `q10_amp_range` (p. 19) are printed as ranges without a number of axons and are kept as printed ranges.
- `fig10_Cm` (0·74, p. 13) equals the Table 1 B cathodic entry of axon 17, which the table's footnote calls a mean over shock strengths; the Fig. 10 legend itself does not say so, and no `stat` was set.

### Printed constants in `model.py`

- The validator gives no warning of this kind. `fig16_equation/model.py` holds `K2 = 1.0`, the unwritten rate of the printed `exp(−t)`; the equation as printed has no number there, so it was left in the code.

### Reaction schemes

- None: the paper states no kinetic model (no states joined by rates).

### Ranges and referents

- `cpe_capacity_conversion`, input `phi` (p. 21): `referent` (the constant phase angle, `known: assumed`: "If the phase angle is assumed to be 76°") and `range` 64° to 85° from `curtis_cole_phase_range` (`independent_measurement`).
- No other input has printed bounds: the ranges 2·7–3·5 and 1·0–1·5 (pp. 18–19) are of model outputs (Q10), and 0·66–1·60 µF/cm² (p. 21) is another laboratory's capacity, not a bound of an input of this record's models.

### Left as it was

- 43 quantities are still not mapped to the corpus registry (validator warning, present before this pass); which of them the registry holds is left to the mapping job. No `canonical` or `canonical_none` was removed.

## Third audit (2026-12-22)

An independent reading of the text and of the page images of pp. 7, 8, 10 to 14 and 16 to 23. Figures were not rendered or read. No printed value, id, datum, model or question was removed or changed; no existing `model.py` was touched.

### Checked, no transcription error

- Table 1 (p. 12): every capacity, diameter, Rs, rs and rs/rcd entry of sections A, B and C, the averages (0·88, 0·90, 0·89, 7·3, 60, 0·68; 0·90, 0·91, 0·91; 1·13, 9·2, 67, 0·73; 0·91, 7·6, 61, 0·68) and the choline row 25* match `data.yaml`.
- p. 7 (74 Ω and about 52 Ω at 20 °C), p. 8 (0·7, 700 µµF, 0·3 cm², 1·5 cm × π × 0·06 cm, 0·3 µF, 23 mV, 10 V), p. 11 (0·9, 15, 12, about 100, about 200; the curve label 157), p. 13 (0, −12, −110, −76, −6; 0·74, 6·3 °C, 0·29 ms), p. 14 (65, 30, +600, −1300, 0·8, 600, 750, 3·8 °C), p. 16 (−106, −12, −70, −7, 0·63 ms, 3·8 °C), p. 17 (2500, 35, 30, 2300, 650, −117, 3·5 °C), p. 18 (107, 103, 55, 6 and 22 °C, sixfold, 16 °C, 3, 2·7 to 3·5), p. 19 (1·5-fold, 1·3, 1·0 to 1·5, 6·8, 0·159, 50 µs, 4·5, 0·04, 8 °C), p. 20 (60 µs, 35, 40, 0·9, 6 µs, 1 µs, 0·9 µF, ±40 mV, 7 Ω, 80°), p. 21 (1·1, 0·66 to 1·60, 76°, 64 to 85°, 50 µs, 0·89, 1·03, 1·8, 1000, 7), p. 22 (61, 30 %, 25 %, 45 %, 23 %, 3·5 %, 80 %, 0·68, 20 %, 2·5 %, eightfold), p. 23 (C = A − 0·68B, 4 °C, axon 34): signs, digits, units and pages as in `data.yaml`.
- Models against the printed equations: Eq. 11 (p. 12, `Ii = −C_M ∂V/∂t`), the Fig. 16 legend equation (p. 19), `C = A − 0·68B` (p. 23), the short-shock arithmetic (p. 8). As printed.
- `added.yaml`: the three added inputs each have a basis and alternatives.

### Printed values and equations added

- `tab1A_temperature`, `tab1B_temperature`, `tab1C_temperature` (p. 12): the "Temperature" column of Table 1, one table per section, indexed by axon number. Left out before as feeding no model; they are the temperature of each capacity and resistance row.
- `tab1A_step_anodic`, `tab1A_step_cathodic` (p. 12): the "Change in potential" column of section A (+36 −36 … +40 −42), in the row order of the capacity tables.
- `tab1B_axon13_dV_anodic`, `tab1B_axon13_dV_cathodic` (p. 12): the +58 and −50 mV of the short-shock row of axon 13.
- `Cm_about_1_p444` (p. 21): "a capacity of about 1 µF/cm²", printed twice on the page and not recorded (it was only the basis of the added `Cm_for_shock_capacity`). Comparison `cmp_Cm_about_1` (consistency, against the all-methods average; approximate, no verdict expected).
- Model `vbc_constant_current` (p. 21): the unnumbered equation `v_bc = (rs/rcd) v_cd + (1/(rcd c)) ∫ v_cd dt`, by which the section C values of Table 1 were fitted. It was not in the record. It is runnable but has no run, because the paper prints neither the records nor rcd and c for axons 29 and 41: validator warning "never run", question `q_audit3_vbc_not_run` (unstated_input).

### Disagreements and new questions

- `q_audit3_clamp_step_convention` (reading; pp. 12, 19): `clamp_step` is declared `{sign: -1, reference: absolute}` though a step is a change. Left as the first reader had it.
- `q_audit3_fig17_step` (reading; pp. 22, 23): the step of Fig. 17 is given only as "a depolarization of about 30 mV … typical curves in this region"; not entered as a condition. The page image shows A, α, C and γ stepping downward, which suggests but does not state the drawing direction; no convention declared.
- `q_audit3_fig8_unlabelled` (reading; p. 10): the shock strengths of the unlabelled curves of Fig. 8 (29, 23, 19·2, 17·3, 16·7, 15·3, 9·6) are not data; assigning them needs the figure.
- Not a disagreement: p. 8 "a setting of p = 0·6", p. 9 action potential "less than about 85 mV" (rejection limit), p. 6 the 1 µs lag and 1–2 % accuracy of the feed-back, and the Fig. 17 conversion 11·9 Ω cm² remain left out, as `source.yaml` says; none is a result of a model.

## Repairs for cross-record comparison (2026-12-22)

### 1. Quantities mapped to the registry (`quantities.yaml`)

- `time` → `canonical: time` (pp. 13, 16): its zero is the start of the voltage step, or the application of the shock for Fig. 10; said in its description.
- `q10_rate` → `canonical: q10` (p. 18): "a Q10 of 3 for the rate at which ionic current changes with time", the coefficient the series then uses for rates; hodgkin1952_components maps its Q10 the same way.
- `shock_depolarization` → `canonical: membrane_potential_displacement` (pp. 10–11): a displacement from rest with depolarization positive; its convention `{sign: 1, reference: relative, relative_to: resting_potential_added}` was already declared, which is what the registry asks before such a quantity is mapped.
- `canonical_none`, each with its reason, on the other 40: `specific_series_resistance`, `series_resistance`, `channel_resistance`, `series_resistance_ratio`, `specific_membrane_resistance` (a slope or resting resistance times area: not `input_resistance`, not the reciprocal of `leak_conductance`), `axon_number`, `axon_diameter`, `membrane_length`, `rate_of_depolarization`, `shock_voltage_step`, `coupling_capacitance`, `total_membrane_capacitance` (the 0·3 cm² stretch of p. 8, not a cell's `membrane_capacitance`), `shock_displacement` (a size without direction, p. 8), `charge_density`, `clamp_step` (a step, not a level), `capacity_current_density`, `charging_rate_constant`, `charging_time_constant` (Rs × C_M, not the passive `membrane_time_constant`), `amplifier_time_constant`, `temperature_rise`, `rate_temperature_factor`, `amplitude_temperature_factor`, `q10_amplitude` (of an amplitude, not a rate), `relative_change_channel_resistance`, `relative_reduction_resistance_ratio`, the four `fraction_rs_*`, `potential_error_uncompensated`, `potential_error_compensated`, `error_amplification`, `phase_angle`, `measuring_frequency`, `integration_time`, `action_potential_amplitude`, `threshold_depolarization`, `electrode_potential_change`, `current_electrode_potential_change`, `membrane_potential_change` (Fig. 17, p. 23: drawing direction not stated).
- Conventions: none added or changed. Every mapped quantity whose sign or zero matters already declares one (`membrane_potential_displacement`, `shock_depolarization`, `ionic_current_density`, `resting_potential`, `resting_potential_reference`).
- The validator's "not mapped" warning is gone.

### 2. Conditions put on the datum (`data.yaml`)

- `fig10_zero_threshold`, `fig10_zero_reversal`, `fig10_negslope_lo`, `fig10_negslope_hi` (p. 13): `time: "0.29 ms"` (Fig. 10 legend, "0·29 msec. after application of shock"), which was only in a note.
- `fig13_zero_threshold`, `fig13_zero_reversal`, `fig13_negslope_lo`, `fig13_negslope_hi`, `slope_R_m110_A`, `slope_R_0_short` (pp. 16–17): `time: "0.63 ms"`, the time the Fig. 13 legend gives for curve A, which was only in `where`. The text says "at short times" for the 2300 Ω cm²: question `q_audit3_short_times` (reading).
- `fig16_charge`, `fig16_peak_measured` (pp. 19–20): `clamp_step: "40 mV"` (Fig. 16 A, the +40 mV step).
- `tab1A_axon25choline_Cm_anodic`, `tab1A_axon25choline_Cm_cathodic` (p. 12): `clamp_step: "39 mV"` and `"-41 mV"`, from the row's "Change in potential".
- Not added, because not printed: a temperature for `ap_amp_shock`, `shortshock_Cm_p434`, `resting_resistance_printed`, `ratio_about_07` and the p. 22 shares; the time of each steady-state point of Fig. 13 curve B as one value; a potential for `slope_R_anodal` (a range, V > 30 mV); the step of Fig. 17 (see `q_audit3_fig17_step`); the external solution (sea water or choline sea water) has no registry quantity and stays in the notes.

### 3. Model inputs

- No model of this record gives a quantity for which the registry requires a condition, and no `model.py` holds a temperature or another condition as a fixed number (the one constant in code, `K2 = 1.0` of `fig16_equation`, is the unwritten rate of the printed `exp(−t)`). Nothing to change.

### Roles and ambiguous inputs (`models/`)

- `role: processing` set on the models that reduce the paper's own measurements: `capacity_from_charge` (p. 20), `area_series_resistance` (p. 21), `cylinder_area` (p. 8), `error_amplification` (p. 22), `external_fraction` (p. 22), `ohmic_resistance` (p. 21), `q10_rate` (p. 18), `q10_amplitude` (p. 19), `rs_from_ratio` (p. 21), `series_resistance_correction` (p. 23), `sheath_remainder` (p. 22). Validated with runs: SOUND, no comparison lost. Question `q_audit3_roles` (bookkeeping) lists them, the models left as `role: model`, and notes that `val_q10_rate_vs_components_t2` still runs `q10_rate` against another record.
- Two inputs of one canonical quantity (`specific_membrane_capacitance`): `average_capacity` (`anodic`, `cathodic`) and `average_all_methods` (`Cm_A_anodic`, `Cm_A_cathodic`, `Cm_B_anodic`, `Cm_B_cathodic`, `Cm_C`) now say in each input's description which column of Table 1 (p. 12) it is.

### Points of the notes that do not concern this record

- The particular repairs listed for other records (hodgkin1952d, vandenberg1991, armstrong1977, hodgkin1952_inact, cole1960, clay2008, connor1977, hodgkin1948, morris1981, pospischil2008, izhikevich2003, drion2015, wahl2026, goncalves2020, hh1952_cellml) were not acted on here: nothing outside this record was edited. This record has no class labels, firing frequencies, prepulses or recovery time constants.

Validator after this pass: SOUND, 0 errors, 1 warning (`vbc_constant_current`: never run).
