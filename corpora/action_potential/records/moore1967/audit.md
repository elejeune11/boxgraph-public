# Audit of moore1967

Second reading against the page images (pp. 1-11). Figures were not read (left to the figure job).

## Checked, no change

- Table I (p. 3), all 31 data in the `asw_*`, `na_sw_*`, `li_sw_*`, `k_sw_*`, `cs_sw_*`, `rb_sw_*` and `nak_sw_*` rows: digits and the rows they belong to match the page image. `na_sw_cl` = 636 is right: the image shows 636 where the OCR reads 656.
- `ttx_conc_range` (p. 1, "100 to 150 nM"), `temperature_range` (p. 2, "5-10 degC"), `leak_tau` (p. 2, 0.4 ms), `peak_ina_sw_control` (p. 3, "about 1.5 ma/cm2"), `na_reversal_shift_cs` (p. 5, "some 75 mv"), `pna_over_pk_early` (p. 8, "one-twelfth"), `lobster_erev_initial` / `lobster_erev_ttx` (p. 9, +57 and +30 mV, 3.5 min, 90 nM): all match the page images.
- Model `electroneutrality`: it is the reader's charge balance (marked reconstructed); signs and valences are correct. Model `reversal_shift_ghk`: a reconstructed constant-field stand-in (no equation is printed); `run` and `symbolic` agree, and the sign convention (E1 - E2, positive toward a more negative inside) matches the p. 5 wording.
- The paper states no other model producing a printed number; no reproduction is missing.
- Added inputs: `temperature_added` and `pcs_over_pna_added` have a basis and alternatives. The added zeros for blank Table I cells have no alternatives (validator warnings); a blank cell can only mean zero, so this is acceptable.

## Changes

- Added `leak_final_fraction_printed` (p. 2, "about one-half", I_inf/I_0 of the leakage current) and its quantity `leak_final_fraction`. It is a printed measurement that was only mentioned in a note.

## Disagreements and doubts (recorded as questions; nothing changed)

- `q_shift_from_fig4` (p. 5): the "some 75 mv" may be a shift observed in Fig. 4 (INa in Cs sea water reaches zero only near -30 to -40 mV) rather than a computed one, so the constant-field comparison `cmp_shift_na_to_cs` may test something other than what the paper printed.
- `q_pcs_alternative_source` (p. 5): the alternative PCs/PNa = 0.016 in `pcs_over_pna_added` gives no source; the value is kept.
- `q_ttx_per_figure` (p. 7): the note of `ttx_conc_range` assigns 150 nM to Fig. 6, but its K sea water panels use 100 nM and only the Rb panel uses 150 nM.

## Re-read with the revised guide

Third reading against the page images (pp. 1-11), 2026-12-21. Figures were not rendered or read; `figures.yaml`, `readings.json`, `relations.yaml` and `validations.yaml` are untouched. Nothing was deleted or renamed.

### Audit: checked again, no transcription error found

- Table I (p. 3): all 31 cells again match the page image, including `na_sw_cl` = 636 (OCR 656) and `cs_sw_k` = 10 (OCR "lO").
- Text values `ttx_conc_range` (p. 1), `temperature_range`, `leak_tau`, `leak_final_fraction_printed` (p. 2), `peak_ina_sw_control` (p. 3), `na_reversal_shift_cs` (p. 5), `pna_over_pk_early` (p. 8), `lobster_erev_initial`, `lobster_erev_ttx` and their conditions 90 nM, 3.5 min (p. 9): digits, signs and units match the page images.
- Models: the paper prints one equation only, the leakage formula IL = (I0 - Iinf) e^(-t/tau) + Iinf (p. 2), which produces no printed number and is not a model of the record (as the first reader chose). `electroneutrality`, `reversal_shift_ghk` and `transient_reduction` are all marked reconstructed; none claims to be a printed equation. No printed result that the paper claims from a model is left uncompared.
- Disagreement, `leak_tau` (p. 2): entered as "0.4" where the paper says "in the neighborhood of 0.4 ms", chosen per experiment. Left as it is; question `q_reread_leak_tau_approximate`.

### Kind of value (`stat`, `n`, `spread`)

- `stat: single` on `peak_ina_sw_control` (p. 3) and on all 42 figure data `d_fig1_*` to `d_fig7_*` (pp. 3-7): each figure shows one axon's records, "a representative example was chosen for illustration" (p. 2).
- `n`: not entered. The paper gives "Three to six consistent and reproducible experiments ... for each experimental situation" (p. 2), a range per situation and not a count for any value.
- `spread`: the paper prints no mean, SD, SEM or error bar anywhere; nothing to enter. The two printed ranges (`ttx_conc_range` "100 to 150", `temperature_range` "5-10") were already entered as ranges.
- The lobster values `lobster_erev_initial` / `lobster_erev_ttx` (p. 9) are given without saying whether they are of one axon or a summary ("experiments on lobster axons"); no `stat` entered.

### Specimen

- `specimen: "axon 7-7-65"` on `peak_ina_sw_control`, `d_fig1_ctrl`, `d_fig1_ttx_last`, `d_fig1_late` (Fig. 1, p. 3).
- `specimen: "axon 7-16-65"` on `d_fig2_iss_li`, `d_fig2_ip_li`, `d_fig2_iss_li_ttx`, `d_fig2_ip_li_ttx` (Fig. 2, p. 4).
- `specimen: "axon 7-12-65"` on the twelve `d_fig3_cs_*` (Fig. 3, p. 4) and the four `d_fig4_*` (Fig. 4, p. 5, "plotted from Fig. 3").
- `specimen: "axon 7-14-65"` on the five `d_fig5_*` (Fig. 5, p. 6), `d_fig6a_*` and `d_fig6b_*` (Fig. 6 upper and centre, p. 7, "on same axon") and the four `d_fig7_*` (Fig. 7, p. 7, same label).
- `specimen: "axon 8-11-65"` on `d_fig6c_m35`, `d_fig6c_m55`, `d_fig6c_m45` (Fig. 6 lower, p. 7). The Rb panel carries its own label, 8-11-65, which the first reading had not recorded.
- The figures print the bare date; the text prints "axon 7-14-65" (p. 6). The form "axon <date>" is used for all five; question `q_reread_specimen_labels` says so, and that Fig. 7 is taken as the same axon as Figs. 5 and 6 from its label alone.
- Runs: `run_fig1_reduction` takes two data of axon 7-7-65 and needs nothing more. `run_shift_na_to_cs` and the Table I runs are of no named axon.
- No match with a specimen of another record was found (the lobster axon of p. 9 is unpublished and unlabelled).

### Conventions (`quantities.yaml`)

- `membrane_potential`: `{sign: 1, reference: absolute}`; "The absolute value of the voltage-clamped membrane potential" (Fig. 3 legend, p. 4), a potential of the inside (p. 5).
- `early_reversal_potential`: `{sign: 1, reference: absolute}`; printed with its sign, +57 and +30 mv (p. 9).
- `membrane_current_density`, `late_steady_current_density`, `early_transient_peak_current_density`: `{sign: 1, reference: absolute}`, outward positive; "The early downward transient (inward current)" (Fig. 1 legend, p. 3) and the Fig. 2 legend (p. 4).
- `peak_transient_current_density` (p. 3) and `early_reversal_shift` (p. 5): `{sign: 1, reference: absolute}` as plainly printed positive sizes whose direction is given in words; question `q_reread_size_conventions`.
- `clamp_step_size` (pp. 6-7): nothing declared. The paper gives neither the direction of the step nor the holding level it starts from (the absolute potential of axon 7-14-65 "was uncertain"); question `q_reread_step_convention`.

### Registry mapping (`quantities.yaml`)

- `early_reversal_potential` given `canonical: sodium_reversal_potential` (absolute, "the apparent sodium equilibrium potential", p. 9).
- The 21 other unmapped quantities given `canonical_none` with the reason (no such quantity in the registry; the registry's `ionic_current_density` is mapped only within the 1952 papers). The four existing `canonical` entries are unchanged.

### Model inputs

- `reversal_shift_ghk`, input `r_NaK`: `referent` added (permeability to Na relative to K during the early transient period, known: measured, from Chandler and Meves as quoted on p. 8).
- `reversal_shift_ghk`, input `T`: `range` added, both ends from `temperature_range` ("5-10", p. 2), kind `other_preparation` (the span over all the paper's experiments).
- No other input has a bound or a stated meaning in the paper: PCs/PNa is not printed, and the concentrations are single printed values.
- Printed constants in `model.py`: the validator gives no such warning. `reversal_shift_ghk` holds R, F and 273.15, none of them printed in the paper; no model code was changed, and no result changed.
- Reaction schemes: none. The paper has no model with states and transition rates.

## Fourth reading (2026-12-22)

Independent reading against the page images of pp. 1-11. Figures were not rendered or read; `figures.yaml`, `readings.json`, `validations.yaml` and `relations.yaml` are untouched. Nothing was deleted or renamed; no printed value and no `model.py` was changed.

### Checked, no transcription error found

- Table I (p. 3): all 31 cells again match the page image (`na_sw_cl` = 636 where the OCR reads 656; `cs_sw_k` = 10 where it reads "lO"; `asw_cl` = 504.9 where it reads ".504.9"). Each row balances in charge to the printed chloride.
- Text values: `ttx_conc_range` (p. 1), `temperature_range`, `leak_tau`, `leak_final_fraction_printed` (p. 2), `peak_ina_sw_control` (p. 3), `na_reversal_shift_cs` (p. 5, "some 75 mv"), `pna_over_pk_early` (p. 8, "one-twelfth"), `lobster_erev_initial` / `lobster_erev_ttx` with 90 nM and 3.5 min (p. 9): digits, signs and units as printed.
- Trace labels used as conditions: Fig. 3 +110 to +10 mv in both panels (p. 4); Fig. 5 (140 mv pulse), (120), (90) (p. 6); Fig. 6 upper (90 mv pulse), (75), (60), centre (55), (85), (75), (65), lower -35 mv, -55, -45 (p. 7); TTX 150 nM in Figs. 1, 3, 4 and 6 lower, 100 nM in Figs. 2, 5, 6 centre and 7: all as printed.
- Models: the only printed equation is the leakage formula of p. 2, IL = (I0 - Iinf) e^(-t/tau) + Iinf, which gives no printed number and is not a model of the record (the first reader's scope). The three models are reconstructed and say so; none stands for a printed equation, so there is nothing to check symbol by symbol. No result that the paper claims from a model is left uncompared.
- Printed numbers not entered as data, noted only: records "at 15 sec intervals" and the "7 min" washout of Fig. 1 (p. 3), "about 30 sec intervals" of Fig. 7 (p. 7), the leakage-shaped early current "at about 0.5 msec" (p. 8), "Three to six" experiments per situation (p. 2). None is a result of a model or a measurement a model could be judged against.
- Added inputs: unchanged. `temperature_added` and `pcs_over_pna_added` have a basis and alternatives; the eight added zeros for blank cells of Table I have none (validator warnings), as before.

### Disagreements (nothing changed)

- `ttx_conc_range` (p. 7): its note still assigns 150 nM to all of Fig. 6; only the Rb panel is 150 nM. Already question `q_ttx_per_figure`; the data of Fig. 6 carry the right concentrations.
- `leak_tau` (p. 2): "0.4" for "in the neighborhood of 0.4 ms". Already question `q_reread_leak_tau_approximate`.
- `peak_transient_current_density` (p. 3): declared `{sign: 1, reference: absolute}` for the positive size of an inward current. Left; said in `q_repair_shift_convention` and `q_reread_size_conventions`.

## Repairs for cross-record comparison

Each point of the repair notes was checked against the source (2026-12-22).

### Registry mapping

- `time` (pp. 3-7): was `canonical_none: "the registry holds no time axis"`; the registry now has `time`. Given `canonical: time` and a description saying its zero is the start of the clamp step (the origin of each figure's time axis).
- `early_reversal_shift` (p. 5): convention changed from `{sign: 1, reference: absolute}` to `{sign: 1, reference: difference}`. Its own note says it is "a difference of two potentials, not a value of the potential", which is the guide's `difference`; armstrong1965's `sodium_potential_shift`, which `val_ena_shift_low_na_armstrong` maps to it, is declared the same way. The sense (positive toward a more negative inside potential) is unchanged. Question `q_repair_shift_convention`.
- Every other quantity already had `canonical` or `canonical_none`; each was checked against the 55 entries and left: no external Na, Li, Cs, Rb, Ca, Mg, Cl, SO4 or HCO3 concentration, permeability ratio, reversal-potential shift or leakage quantity is in the registry; `time_in_ttx` is a time since a drug was applied, not the registry's time from the start of a step; `clamp_step_size` is a step from an unprinted holding level, not the 1952 displacement from rest; the four current densities are not mapped because `ionic_current_density` is kept to the 1952 papers. `k_ext_conc`, `ttx_concentration`, `temperature`, `membrane_potential` and `early_reversal_potential` keep their mappings and conventions.
- No class labels, firing frequencies or spike counts are in this paper; nothing to map to `excitability_class`, `firing_frequency` or `spike_count`.

### Conditions on the datum

- Temperature (p. 2, "The experiments were done at a temperature of 5-10°C"): `temperature: "5 to 10 degC"` added to the 45 measured squid data: `leak_tau`, `leak_final_fraction_printed`, `peak_ina_sw_control` and all 42 `d_fig*`. It is the range printed for all experiments, not a value per axon: question `q_repair_temperature_range`. Not added to `lobster_erev_initial` / `lobster_erev_ttx` (p. 9): unpublished lobster experiments, no temperature printed.
- Bathing solution ("The solutions used to bathe the node are given in Table I", p. 2), the printed cations of the row each figure names:
  - `d_fig2_*` (4, p. 4, "lithium sea water"): `li_ext_conc: "526 mM"`, `k_ext_conc: "10 mM"`, `ca_ext_conc: "50 mM"`.
  - `d_fig3_*` (12, p. 4) and `d_fig4_*` (4, p. 5), "cesium sea water": `cs_ext_conc: "526 mM"`, `k_ext_conc: "10 mM"`, `ca_ext_conc: "50 mM"`.
  - `d_fig5_*` (5, p. 6), `d_fig6a_*` (3) and `d_fig6b_*` (4) (p. 7), "potassium sea water": `k_ext_conc: "460 mM"`, `ca_ext_conc: "50 mM"`.
  - `d_fig6c_*` (3, p. 7), "rubidium sea water": `rb_ext_conc: "460 mM"`, `ca_ext_conc: "50 mM"`. The K cell of that row is blank, so no external K is entered.
  - `d_fig7_*` (4, p. 7), 1/2 Na + 1/2 K: `na_ext_conc: "216 mM"`, `k_ext_conc: "216 mM"`, `ca_ext_conc: "50 mM"`.
  - Fig. 1 (`d_fig1_*`, `peak_ina_sw_control`, p. 3): no solution added. "S.W." could be the "Artificial sea water" row, the "Na" row or natural sea water; the source does not settle it. Question `q_repair_fig1_solution`.
  Of these only `k_ext_conc` is a registry quantity (`external_potassium_concentration`); the others are conditions under unmapped quantities.
- Time in TTX (Fig. 3 legend, p. 4, "taken 2-3 min after addition"): `time_in_ttx: "2 to 3 min"` added to the six `d_fig3_cs_ttx_*` and to `d_fig4_iss_cs_ttx`, `d_fig4_ina_cs_ttx` (p. 5, "plotted from Fig. 3").
- Not printed, so not added: the potential of the step of Figs. 1 and 7; the holding and resting potentials of any axon; the time in TTX of Figs. 2 and 5 ("a few minutes") and of each Fig. 7 trace; the direction and reference of the steps of Figs. 5 and 6 (`q_reread_step_convention`). The potentials of Figs. 2 and 4 are the index of those curves and need no condition.
- Specimens were already on every figure datum (`axon 7-7-65` and the others); unchanged.

### Model inputs and roles

- No model holds a condition as a fixed number: `reversal_shift_ghk` already takes its temperature as the input `T`; the constants in its code are R, F and 273.15. `electroneutrality` and `transient_reduction` have no temperature. No output of any model is a registry quantity that requires a condition. Nothing to do.
- `reversal_shift_ghk` has two inputs of one canonical quantity (`K1`, `K2`, both `external_potassium_concentration`) and two of `na_ext_conc`: a `description` was added to `Na1`, `K1`, `Na2`, `K2` and `Cs2` saying which solution each is (1 before the change, 2 after). `model.yaml` only; `model.py` is untouched and the runs give the same values.
- Roles: `transient_reduction` reduces two measured traces and is already `role: processing`. `electroneutrality` and `reversal_shift_ghk` compute a value from inputs and are not reductions of a measurement; they stay `role: model` (both marked reconstructed).

### Points of the notes that do not apply to this record

- The record-specific points name other records; none names moore1967. It has no run of rates at a fixed temperature, no time-constant or class-label data, and no shared code.

### Validation

- `.venv/bin/boxgraph validate corpora/action_potential/records/moore1967`: SOUND, 0 errors, the same 9 warnings as before (eight added zeros without alternatives; `run_fig1_reduction` takes inputs at 0 and 150 nM TTX, which is what it is for).

