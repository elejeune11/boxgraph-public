# Audit of hodgkin1952_na_k

Second, independent reading against the page images (2026-12-10). Figures were not rendered or read.

## Checked, no change

- Table 1 (p. 6): all 4 rows (temperatures 6.3/8.5, ratios 0.3/0.1, VNa, V'Na, E'r - Er, observed and
  theoretical shifts) match the page image digit for digit and sign for sign.
- p. 7 values (`dEr_choline` 4, `dEr_30pct` 2.8, `VNa_fresh_mean` -109, `temp_fresh_mean` 8, `Er_taken` 50,
  `junction_sw_axoplasm` 10-15, `Er_absolute` 60-65, `ENa_absolute` -45 to -50, `Na_seawater` 460,
  `Na_internal_required` 60-70): match.
- Table 2 (p. 16): `t2_gNa` (18, 22, 23, 17), `t2_gK` (21, 20, 28, 23, 31), means 20 and 25, and the dashes
  in rows 1, 3 (Na) and 6 (K): match.
- pp. 15, 17 fresh-fibre conductances (28, 35, 30, 24, 30-35, about 30 ohm cm2) and e-fold steps (4, 5 mV): match.
- Fig. 13 caption and p. 20 (p. 21): VNa -106.8, -98.8, -93.8; f 1.20, 1.333, 1.60; temperatures 6 and 8.5 degC: match.
- Models against the printed equations: `nernst_shift_eq3` (Eq. 3, p. 6), `observed_shift_table1` (Table 1
  heading, p. 6), `nernst_eq1_internal` (Eq. 1, p. 3: ENa = RT/F ln([Na]i/[Na]o)), `absolute_sodium_potential`
  (VNa = ENa - Er, p. 6), `independence_eq12` (Eq. 12, p. 20, including the ratio [Na]'o/[Na]o multiplying the
  exponential in the numerator), and the from-words models (p. 7, p. 17): all as printed.
- `added.yaml` (`ratio_exact_03`, `ratio_exact_01`): basis and alternatives given; no change.

## Changes

- Added `Er_fresh_measured` (56 mV, measured with sea-water electrode, p. 7): printed but not recorded.
- Added `Na_axoplasm_fresh` (about 50) and `Na_axoplasm_kept` (about 100 mmol/kg), reported from Steinbach &
  Spiegelman 1943 (p. 7): the values the paper judges its 60-70 estimate against.
- Added `R_resting` (about 1000 ohm cm2, Cole & Hodgkin 1939) and `R_ap_peak` (about 25 ohm cm2, Cole & Curtis
  1939) (p. 17): reported values for later validation.
- Added `gNa_fig11_axon41` (16 mS/cm2, axon 41, 3.5 degC, Fig. 11 caption, p. 18): measured.
- Added `f12_gK_caption` (20 and 31 mS/cm2 for axons 17 and 21 at -100 mV, Fig. 12 caption, p. 18) and the
  consistency comparison `cons_f12_t2_gK` against Table 2 rows 2 and 5 (`t2_gK`).

## Questions added

- `q_audit_unrecorded_pairs` (reading; pp. 11, 23): the Fig. 5 caption's 56/60 and 84/88 mV pairs (a 4 mV
  resting-potential allowance, matching Table 1 rows 3-4) and the Summary's "depolarization of 110 mV" (vs the
  -109 mV mean) are printed as unsigned depolarizations; not entered, left to the next reader.

## Disagreements with the first reader

- None on values or models. No transcription errors were found.

## Re-read with the revised guide

Second audit and re-read against the page images (2026-12-21). Figures were not rendered or read;
`figures.yaml`, `readings.json`, `relations.yaml`, `validations.yaml` were not touched. Nothing was deleted
or renamed.

### Audit: checked again, no change

- Every printed value of `data.yaml` against the page images of pp. 3, 4, 6, 7, 15, 16, 17, 18, 20, 21:
  Table 1 (p. 6), the p. 7 chain (4, 2.8, -109, 8, 56, 50, 10-15, 60-65, -45 to -50, 460, 60-70, 50, 100),
  Table 2 (p. 16), the fresh-fibre conductances and resistances (pp. 15, 17), the Fig. 11 and Fig. 12
  legends (p. 18) and the Fig. 13 legend and factors (pp. 20, 21). All digits, signs and units match. No
  transcription error; no value changed.
- Every model against its printed equation: Eq. 1 (p. 3), Eq. 3 and the Table 1 heading (p. 6), VNa = ENa - Er
  (p. 6), Eq. 12 (p. 20), and the from-words models (pp. 7, 13, 15, 17). All as printed; no model changed.
- No printed result of a model is left without a comparison, other than those the first audit listed in
  `q_audit_unrecorded_pairs`.
- `added.yaml`: the three ratios keep their basis and alternatives; no change.

### Kind of value (`stat`, `n`, `spread`)

- `VNa_fresh_mean` (p. 7): `stat: mean`, `n: 10`, `spread: {range: ["-119", "-95"]}` ("ten axons with a range
  of -95 to -119 mV").
- `temp_fresh_mean` (p. 7): `stat: mean`, `n: 10` ("at an average temperature of 8 degC", the same ten axons).
- `Er_fresh_measured` (p. 7): `stat: mean`, `n: 10` ("The average resting potential in these fibres").
- `dEr_choline` (p. 7): `stat: mean` ("on the average"); the paper gives no number of axons, so no `n`.
- `gK_fresh_cold_mean` (p. 15): `stat: mean`, `n: 9`, `spread: {range: ["22", "41"]}`.
- `gK_fresh_warm_mean` (pp. 15, 17): `stat: mean`, `n: 5`, `spread: {range: ["33", "37"]}`.
- `gNa_fresh_cold_mean` (p. 17): `stat: mean`, `n: 5`, `spread: {range: ["22", "48"]}`.
- `gNa_fresh_warm` (p. 17): `stat: single`, `n: 1` ("a single fibre").
- `t2_gNa_mean`, `t2_gK_mean` (p. 16): `stat: mean`, `n: 4` and `n: 5` (the rows of Table 2 that print a value).
- `t2_gNa_axon20`, `t2_gK_axon20` (p. 16), `gNa_fig11_axon41` (p. 18): `stat: single`.
- `d_fig13a_circles`, `d_fig13b_circles`, `d_fig13b_circles_atA`, `d_fig13c_crosses` (p. 21): `stat: mean`,
  `n: 2` ("Circles are average values from runs (1) and (3)"; in (c) the crosses are).
- Table 1 (p. 6): no `stat` entered; the paper does not say which value of each row is the mean of the first
  and third determinations (`q_reread_table1_kind`).
- The paper prints no SD, SEM or confidence interval anywhere.

### Specimen

- `specimen: "axon 20"` on: `t1_temp_axon20` and every Table 1 value of rows 1 and 2 (`t1_r1_*`, `t1_r2_*`,
  p. 6); `f13a_VNa`, `f13a_f`, `f13a_temp` and the six `d_fig13a_*` (pp. 20, 21); `d_fig9_circles`,
  `d_fig10_circles` (p. 16); `d_fig8a_peaks`, `d_fig8a_peak_m99`, the seven `d_fig8b_*` (p. 14);
  `t2_gNa_axon20`, `t2_gK_axon20` (p. 16); the seven `d_fig6a_*` (p. 11); the 28 `d_fig3a_*`, `d_fig3b_*`,
  `d_fig3c_*` (p. 5).
- `specimen: "axon 21"` on: `t1_temp_axon21` and every Table 1 value of rows 3 and 4 (`t1_r3_*`, `t1_r4_*`,
  p. 6); `f13b_VNa`, `f13b_f`, `f13c_VNa`, `f13c_f`, `f13bc_temp` and the `d_fig13b_*` and `d_fig13c_*`
  (p. 21); `d_fig9_tri_up`, `d_fig9_tri_down`, `d_fig10_triangles` (p. 16); `d_fig12_triangles` (p. 18); the
  eight `d_fig6b_*` (p. 11); the twelve `d_fig4a_*`, `d_fig4b_*`, `d_fig4c_*` (p. 5).
- `specimen: "axon 17"` on `d_fig9_squares`, `d_fig10_squares` (p. 16), `d_fig12_circles` (p. 18).
- `specimen: "axon 15"` on `d_fig10_plus`, `specimen: "axon 18"` on `d_fig10_diamonds` (p. 16).
- `specimen: "axon 41"` on `gNa_fig11_axon41`, `d_fig11_circles`, `d_fig11_crosses` (p. 18).
- The paper prints "Axon no. 20"; the label is written "axon 20", the form the other 1952 records use.
- Not labelled: `t1_ratio_03`, `t1_ratio_01` (a solution, not an axon), the tables `t2_gNa`, `t2_gK`,
  `f12_gK_caption` (several axons in one datum), the dashed lines `d_fig9_dash`, `d_fig10_dash`, and the
  averages over unnamed fibres of pp. 7, 15, 17.
- No run was given a `specimen`: each run on an axon's data takes it from its inputs.
- The corpus has no `specimens.yaml`. Axons 15, 17, 18, 20, 21 and 41 carry the same numbers in
  hodgkin1952_hhk, hodgkin1952_components, hodgkin1952_inact and hodgkin1952d (one series of experiments);
  whether each number is one specimen across the four papers is for a person to enter there.

### Conventions (`quantities.yaml`)

- `membrane_potential_displacement` (pp. 16, 20): `{sign: -1, reference: relative, relative_to:
  resting_potential_added}`: "V = E - Er", "depolarization negative".
- `sodium_potential_displacement` (p. 6): the same: "VNa = ENa - Er".
- `resting_potential_absolute`, `resting_potential_measured` (p. 7), `sodium_potential_absolute` (pp. 3, 7):
  `{sign: -1, reference: absolute}`: E is "positive, i.e. in the same direction as the resting potential"
  (p. 3), outside minus inside.
- `ionic_current_density`, `sodium_current_density`, `potassium_current_density` (pp. 3, 19):
  `{sign: -1, reference: absolute}`, inward current positive. That outward is the plain sign of a current is
  my reading of the guide (`q_reread_current_sign`).
- New quantity `resting_potential_inside` (`{sign: 1, reference: absolute}`, canonical `resting_potential`) and
  new added input `resting_potential_added` = -60 mV, alternative -65 (p. 7: the paper's 60-65 mV with the
  sign reversed), the reference of the two displacements; question `q_reread_resting_reference`. It is the
  value hodgkin1952_components and hodgkin1952d add for the same reference.
- `resting_potential_change`, `sodium_potential_shift` (p. 6): no convention declared, the signs are stated in
  their descriptions; question `q_reread_change_conventions` says why (a difference, taken as a value of V by
  hodgkin1952d).
- `junction_potential` (p. 7): no convention declared, the paper does not say which side is positive;
  question `q_reread_junction_sign`.
- `conductance_efold_step` (p. 15): an unsigned step of depolarization; nothing to declare.

### Registry (`canonical`, `canonical_none`)

- `resting_potential_absolute` -> `resting_potential`; `sodium_potential_absolute` ->
  `sodium_reversal_potential` (p. 7).
- `canonical_none` with its reason on the 25 other quantities that were unmapped (the validator's warning);
  in particular `peak_na_conductance` and `peak_k_conductance` are peaks reached in one clamp, not the
  registry's maximal conductances. The three existing `canonical` entries are unchanged.

### Ranges and referents

- New data `VNa_fresh_range_low` (-119 mV) and `VNa_fresh_range_high` (-95 mV) (p. 7), the two ends of the
  printed range over ten axons; they are the bounds (`independent_measurement`) of input `VNa` of
  `absolute_sodium_potential`, with `referent` known: measured.
- Input `Ej` of `absolute_resting_potential` (p. 7): `range` with both ends from `junction_sw_axoplasm`
  (10 to 15 mV, `other_preparation`: taken from Curtis & Cole 1942 and Hodgkin & Katz 1949) and `referent`
  known: assumed.
- No other input: the paper gives bounds for no other parameter of a model in the record.

### Fields the paper gives nothing for

- Printed constants inside `model.py`: the validator gives no such warning; R and F are not printed in the
  paper, and the other numbers in the code are unit factors. No model code was changed, so no result changed.
- Reaction schemes: none. No model of the record is a set of states with transition rates (Eqs. 7-11, p. 19,
  are two one-way fluxes, not a state graph).
- `fitted_to`: not added. The factors f of Fig. 13 are chosen to fit the circles (p. 20), which
  `fit_f13*_C_circles` already treat as fit quality. f is an input of the same runs that give curve B, which
  does not depend on it, so naming the circles on `f13a_f`, `f13b_f`, `f13c_f` could turn the validations of
  B (`val_f13*_B_circles`) into fit quality too; left for a person to decide.

### Questions added

- `q_reread_resting_reference` (unstated_input, p. 7), `q_reread_change_conventions` (reading, p. 6),
  `q_reread_current_sign` (reading, p. 19), `q_reread_junction_sign` (reading, p. 7), `q_reread_table1_kind`
  (reading, pp. 4, 7).

### Disagreements with the first reader

- None on values or models.
- Scope, not changed: the measured "15-20 % less" (p. 2) and "10 or 20 %" (p. 8) drop of the late outward
  current in low-sodium solutions, and the Summary's "of the order of 30 m.mho/cm.2" (p. 23), are printed
  and not entered; the first reader left them out and no model of the record gives them.

## Third reading (2026-12-22)

Independent reading of the text of pp. 1-23 and of the page images of pp. 3, 6, 7, 15, 16, 17, 18, 20, 21
against the record. Figures were not rendered or read; `figures.yaml`, `readings.json`, `runs.yaml`,
`comparisons.yaml`, `validations.yaml`, `relations.yaml`, `added.yaml` and every `model.py` were not
touched. Nothing was deleted or renamed. The validator says SOUND, with the same 8 warnings as before.

### Audit: checked, no change

- Every printed value of `data.yaml` against the page image: Table 1 (p. 6; the OCR's "6-3", "6*3", "03",
  "01", "+28-9" are 6.3, 0.3, 0.1, +28.9 on the page), the p. 7 chain (4, 2.8, -109, -95 to -119, 8, 56, 50,
  10-15, 60-65, -45 to -50, about 460, 60-70, about 50, about 100), Table 2 and its means (p. 16), 28 and
  22-41 at 3-11 degC (p. 15), 35 and 33-37, 30 and 22-48 at 3-9 degC, 24 at 22 degC, 30-35, about 30, about
  1000, about 25 (p. 17; the OCR's "220 C" and "30 D." are 22 degC and 30 ohm), 16 at 3.5 degC, 20 and 31
  (p. 18), -106.8, -98.8, -93.8, 1.20, 1.333, 1.60, 6 and 8.5 degC (pp. 20, 21; the OCR's "1F333" is 1.333).
  Digits, signs, units and pages match. No transcription error; no value changed.
- Every model against its printed equation: Eq. 1 (p. 3), Eq. 3 and the heading of Table 1 (p. 6),
  VNa = ENa - Er (p. 6), gNa = INa/(E - ENa) with (E - ENa) = (V - VNa) (p. 13), Eq. 12 (p. 20: the ratio
  [Na]'o/[Na]o multiplies the exponential of the numerator only; V = E - Er), and the from-words models
  (pp. 7, 15, 17). All as printed; no model code changed.
- Printed results of the paper's models without a comparison: none found beyond those the earlier audits
  list. Printed and not entered, now said in `q_repair_na_ratio_5_10` (reading; pp. 3, 4): "[Na]o is 5-10
  times greater than that inside" and the unsigned depolarizations 79, 108, 79 and 105, 49, 98 mV at which
  the sodium potential is reached in Figs. 3 and 4.
- `added.yaml`: each of the five added inputs has a basis and real alternatives; no change.

### Repairs for cross-record comparison

Registry (`quantities.yaml`):

- `time` (p. 9): was `canonical_none` ("the registry has no time"); the registry now has it. Now
  `canonical: time`, with its zero said in the description: the beginning of the voltage change ("time
  intervals after the beginning of the voltage change", p. 9).
- `k_conductance` (Fig. 8b, p. 14; defined p. 13): was `canonical_none` ("the registry holds only maximal
  conductances"); now `canonical: potassium_conductance`. It is the conductance as it varies in time, the
  registry's entry; all seven of its data (`d_fig8b_*`) already state the temperature the entry requires
  (6.3 degC) and the potential.
- `na_conductance` (p. 13): the same, now `canonical: sodium_conductance`. It has no datum; it is the output
  of `chord_conductance_na`.
- `peak_na_conductance`, `peak_k_conductance` (pp. 15-17): left `canonical_none`, the reason extended to
  say why they are not the two new entries either (the largest value over one clamp, at a time the paper
  does not print). `max_conductance`, `relative_peak_*_conductance`: unchanged. Bookkeeping question
  `q_repair_peak_conductances` says what a person would have to decide.
- `resting_potential_change` (p. 6): its description said "No convention is declared" while the quantity
  carries `convention: {sign: -1, reference: difference}`; the sentence is corrected to say what is
  declared. The convention itself was not changed.
- Disagreement, not changed: `sodium_potential_shift` (p. 6) still declares no convention. As E'Na - ENa
  with E outside minus inside it would be `{sign: -1, reference: difference}` like `resting_potential_change`,
  but armstrong1965 declares its own shift `{sign: 1, reference: absolute}` as an unsigned size, and
  `val_eq3_na_shift_armstrong` is judged between the two: declaring -1 here alone would turn its +51 mV into
  -51 mV (`q_reread_change_conventions`). It is unmapped, so the instruction (conventions of mapped
  quantities) does not reach it; the two records should be settled together.
- No other quantity of the record is one of the registry's new entries: the paper has no prepulse, no
  recovery from inactivation, no onset delay, no gating exponent, no firing measure and no class label.
- Every mapped quantity whose sign or zero matters already declares its convention
  (`membrane_potential_displacement`, `resting_potential_absolute`, `sodium_potential_absolute`,
  `ionic_current_density`, `resting_potential_inside`); `time`, `temperature` and the two conductances need
  none.

Conditions on the datum (`data.yaml`):

- `t2_gNa`, `t2_gK`, `t2_gNa_mean`, `t2_gK_mean` (Table 2, p. 16) and `f12_gK_caption` (Fig. 12 legend,
  p. 18): added `conditions: {membrane_potential_displacement: "-100 mV"}`, printed as "Peak conductances
  at -100 mV" and "At -100 mV"; it was only in the citation and the notes.
- New datum `t2_temp` (p. 16): the temperature column of Table 2 by row (11, 6, 21, 6, 8.5, 8.5 degC), the
  condition of each row of `t2_gNa` and `t2_gK`, which a table datum cannot carry row by row. Row 3 prints
  21 where the legend of Fig. 10 prints 22 (`q_axon18_temperature`, already recorded).
- `t2_gNa_axon20`, `t2_gK_axon20` (p. 16): one row of Table 2 entered as its own datum; the row's index is
  repeated as a condition, `table_row: "4"`.
- Checked and already on the datum: temperature, potential and solution of every curve of Figs. 3, 4, 6 and
  8b (pp. 5, 11, 14); temperature of Figs. 8a, 9-13 and of the values of pp. 7, 15, 17, 18; the specimen
  wherever the paper names the axon. The potential of `d_fig8a_peaks`, `d_fig8a_peak_m99` and of the Fig. 9-13
  data is their index (the x axis), not a condition.
- Not added, because not printed: a temperature for the E'r - Er column of Table 1 and for `dEr_choline`
  (an average rule, p. 7); a potential for `gNa_fig11_axon41` ("at high strengths of depolarization",
  p. 18); a resting potential of any named axon.
- Not changed: `gNa_fresh_cold_mean` and `gNa_fresh_warm` carry `membrane_potential_displacement: "-60 mV"`
  where the paper prints "a depolarization of about 60 mV" (p. 17); a condition has to be one value, and
  the note keeps the "about".
- Not changed: the sea-water data of Table 1 and Fig. 13 (VNa, crosses, curve A) carry no
  `na_concentration_ratio`, while the sea-water curves of Figs. 3b, 4a, 4c carry "1". The quantity is not
  in the registry, so nothing is lost to the matrix; left as the earlier readers entered it.

Model inputs and roles (`model.yaml`; no `model.py` changed, so no run is repeated and no result changes):

- No model holds a condition as a fixed number in its code: temperature is an input (`T`) of
  `nernst_shift_eq3`, `nernst_eq1_internal`, `independence_eq12`, `independence_ratio_eq12`; the only numbers
  in code are R, F and unit factors. Nothing to declare.
- No model has two inputs of one canonical quantity. (`observed_shift_table1` takes VNa and V'Na, both of the
  unmapped `sodium_potential_displacement`, and each input's description already says which is which.)
- `role: model` -> `role: processing` on five models that reduce the paper's own measurements and predict
  none, so that the matrix does not list them as predicting other records' measurements:
  `chord_conductance_na` (p. 13; gNa from a measured INa: its output is now the registry's
  `sodium_conductance`), `observed_shift_table1` (p. 6; arithmetic on the measured columns of Table 1),
  `absolute_resting_potential` (p. 7; a measured resting potential plus a junction correction; output mapped
  to `resting_potential`), `absolute_sodium_potential` (pp. 6, 7; the measured VNa on the absolute scale;
  output mapped to `sodium_reversal_potential`), `resistance_from_conductance` (p. 17; a reciprocal).
- Kept `role: model`: `nernst_shift_eq3` (Eq. 3), `nernst_eq1_internal` (Eq. 1, solved for [Na]i and judged
  by the paper against independent measurements), `resting_shift_proportional` (an assumed rule, p. 7),
  `independence_eq12` and `independence_ratio_eq12` (Eq. 12). The six curve, mean and slope models were
  already `processing`.

Not applicable to this record: none of the points listed for particular records names it, and it has no
`run_rates_rest`, no row whose potential is only in its id, and no class label.

### Questions added

- `q_repair_peak_conductances` (bookkeeping, p. 16), `q_repair_na_ratio_5_10` (reading, pp. 3, 4).

### Disagreements with the earlier readers

- None on values or models. On `sodium_potential_shift`, see above: no change made.
