# Audit of armstrong1965

Second, independent reading against the page images (pp. 2, 3, 5, 9, 11 opened; the other pages'
text read in full). Figures were not read (not part of this job).

## Values checked: no transcription error found

- `temperature_range_all`, `tea_injectate_conc`, `injected_volume_usual`, `injected_length`,
  `tea_axoplasm_conc_printed` (p. 2): 3-6 degC, 0.25 M, "slightly less than a microliter", 3 cm,
  "about 40 mM" all match the image.
- `axon_diameter_range` (p. 3): 425 to 650 microns, matches.
- `asw_na`, `low_na_43`, `asw_k` (p. 3, Table I): 430, 43, 10 mM, match.
- `B33_*`, `B35_*`, `B44_*` gm rest / gm late / g leak and `temp_B39`, `temp_B41`, `temp_B35`,
  `temp_B37` (p. 3, Table II): all match. That g leak is larger than gm rest is as printed and
  agrees with the text on p. 7 ("gleak more than accounts for resting gm").
- `ena_early_asw`, `ena_early_low_na`, `ena_shift_printed`, `ena_shift_predicted`,
  `temperature_na_shift`, `ek_estimated` (p. 5): +56, +5, 51, 55 mV, 5 degC, -90 mV, match.
- `late_to_rest_ratio_printed` (p. 6): "two or three", matches.
- All Table III data (p. 9): `B39/B41/B35/B37_rp_vs_k` and every `t3_g_*` table (RP, gm at RP+100,
  gm at RP-100, the * rows at RP-80 for B39 440 and B41 100, the choline footnote on B45 100):
  every number and sign matches the image.

## Models checked

- `nernst_shift`, `nernst_ek`, `rest_equals_ek`, `reversal_shift`, `late_rest_ratio`,
  `tea_injection` (pp. 2, 5, 6, 11): the paper prints none of these as an equation. Each
  translates the words faithfully (from_words), with correct unit bookkeeping. No change.
- `diode_circuit_9c` (pp. 11-12): description matches the text of pp. 11-12 (diode in series with the
  n^4 rheostat, rectifying around EK, excluding outward current). Not runnable is right. No change.

## Additions

- `B32_rp_vs_k`, `B47_rp_vs_k`, `B33_rp_vs_k`, `B34_rp_vs_k`, `B40_rp_vs_k`, `B44_rp_vs_k`,
  `B45_rp_100K_choline`, `B45_rp_440K` (p. 9, Table III): the resting potentials of the seven
  axons not yet recorded, with their temperatures `temp_B32` ... `temp_B45` (p. 3, Table II),
  runs `run_rp_*` of `rest_equals_ek`, and `approximation` comparisons `cmp_rp_*`. The paper's RP = EK
  assumption (p. 11) covers every row with [K]o of 100 mM or more; the first reading compared only four.
  Question `q_rp_audit_extension`.
- `rp_normal_magnitude` (p. 3): normal resting potential "55 to 59 mV", printed as a positive
  magnitude; new quantity `resting_potential_magnitude` (-RP) so the sign convention is not blurred.
  Measured data for later validation.

## Disagreements and new questions

- `q_choline_axon_B41_vs_B45` (pp. 9, 11): the Fig. 7 caption puts B41 in 100 mM K+ with choline;
  Table III marks only B45 with choline. Kept the Table III conditions; recorded as a `reading` question.
- No disagreement with the first reader's added `k_internal_added` (400 mM, alternatives 340 and
  430): basis and alternatives are adequate.

## Re-read with the revised guide

Second audit against the page images (pp. 2, 3, 5, 9, 11, 12 opened; all page text read again).
No transcription error was found in `data.yaml` or in any model; no printed value, equation, run or
comparison was changed, and nothing was deleted or renamed. Figures were not read again.

### Conventions (`quantities.yaml`)

- `membrane_potential`, `resting_potential`, `potassium_equilibrium_potential`,
  `early_current_reversal_potential` (pp. 3, 5, 7, 9): `convention: {sign: 1, reference: absolute}`.
  The paper never writes "inside minus outside"; the sense follows from what it prints ("-RP"
  positive in Table II, EK "-90 mv", "a hyperpolarized value (-113 mv)", depolarizing steps "+20 to
  +100 mv"). Question `q_convention_potentials`.
- `resting_potential_magnitude` (p. 3): `{sign: -1, reference: absolute}`; Table II heads the column
  "-RP" and the text prints "55 to 59 mv".
- `sodium_potential_shift` (p. 5): `{sign: 1, reference: absolute}`; printed as the unsigned size of a
  change ("a change of 51 mv"), not a value of a potential.
- `voltage_step_from_rest` (p. 9, Table III "RP + 100 mv", "RP - 100 mv") and `potential_minus_ek`
  (p. 11, "Vm - EK (where EK is taken as the resting potential ...)"): `{sign: 1, reference: relative}`
  with no `relative_to`, because the reference differs for every row or curve and no single datum
  holds it. The validator warns for both, rightly: they cannot be converted for another record as
  they stand. Question `q_convention_relative_steps`.
- `membrane_current_density_200us`, `membrane_current_density_peak_early`,
  `membrane_current_density_late`, `leak_current_density`,
  `membrane_current_density_instantaneous_na` (p. 4 Fig. 1 legend, p. 5 Fig. 2 ordinate):
  `{sign: 1, reference: absolute}`, outward positive. The ordinates print unsigned magnitudes with OUT
  up and IN down; the sign is the direction the paper marks. Question `q_convention_current_sign`.
- Conductances, concentrations, lengths and the conductance ratio have no sign or reference to declare.

### Specimens (`data.yaml`)

- `specimen` with the paper's axon label as printed in the "Axon" column of Tables II and III and in
  the figure legends ("B33", "B35", ...), the same spelling throughout:
  - Table II (p. 3): `B33_gm_rest`, `B33_gm_late`, `B33_g_leak`, `B35_gm_rest`, `B35_gm_late`,
    `B35_g_leak`, `B44_gm_rest`, `B44_gm_late`, `B44_g_leak`; and the eleven `temp_B32` ... `temp_B47`.
  - Table III (p. 9): the twelve resting-potential tables `B32_rp_vs_k` ... `B47_rp_vs_k`,
    `B45_rp_100K_choline`, `B45_rp_440K`; the single values `B37_rp_100K`, `B37_rp_440K`,
    `B39_rp_440K`, `B35_rp_100K`, `B35_rp_440K`; the sixteen `t3_g_*` tables.
  - Figures: `fig5_B37_*` "B37", `fig5_B47_100K` "B47", `fig5_B39_440K` "B39" (p. 8 legend);
    `fig7_B41_gm` "B41", `fig7_B39_gm` "B39", `fig7_B40_gm` "B40", `fig7_B44_gm` "B44" (p. 11 legend);
    `fig8a_B35_*`, `fig8b_B35_*` "B35" (p. 12 legend, "Circles, axon B35"); `fig2a_B33_*` "B33",
    `fig2b_B27_*` "B27" (p. 5 legend); `fig3b_B42_*` "B42" (p. 6 legend).
- No `specimen` on `ena_early_asw`, `ena_early_low_na`, `ena_shift_printed` (p. 5): the text names no
  axon for the +56 and +5 mV. None on runs: each run that is of one axon takes that axon's data.
- The corpus has no `specimens.yaml`; no label of this paper was matched to another record's. The
  B-numbered axons are this paper's own (the cited Armstrong and Binstock 1964 is not in the record).

### Kind of value (`data.yaml`)

- `stat: single` on every measured datum that carries a `specimen` (the Table II and III values and the
  figure curves of a named axon; not on the `temp_*` conditions): each is one axon's value.
- `late_to_rest_ratio_printed` (p. 6): `n: 3` ("In three experiments").
- The paper prints no mean, SD, SEM or confidence interval anywhere, so no `spread` was added; the
  ranges it prints ("3 to 6", "425 to 650", "55 to 59", "2 to 3") were already entered as printed
  ranges. Question `q_value_kinds` says what is left without a kind and why.

### Ranges and referents (`model.yaml`)

- `tea_injection`, input `d` (p. 3): `range` with both ends from `axon_diameter_range` ("ranged from
  425 to 650 microns"), kind `independent_measurement`.
- `nernst_ek`, input `T` (p. 2): `range` with both ends from `temperature_range_all` ("3-6C"), kind
  `independent_measurement`.
- `nernst_ek`, input `K_i` (p. 5): `referent` "the internal K+ concentration of the axoplasm",
  `known: assumed` ("the usual figure for internal K+ concentration", not printed and not measured
  here). No range: the paper prints no bounds for it (the alternatives of `k_internal_added` are the
  first reader's, not the paper's).
- No other input has bounds or a stated meaning in the paper beyond its quantity.

### Nothing to add

- Printed constants in `model.py`: the validator gives no such warning; the codes hold only the gas
  and Faraday constants and unit factors, none of them printed in the paper. No model code was edited.
- Reaction schemes: the paper states no kinetic scheme (states with transition rates); the diode
  circuit of Fig. 9c is an equivalent circuit without a law. No `scheme` added.
- Printed results not yet compared: none found beyond those already in the record.
- Unstated inputs: `k_internal_added` remains the only one, with basis and alternatives; no change.

### Validator

- SOUND. Two new warnings, both intended: `voltage_step_from_rest` and `potential_minus_ek` are
  relative to a reference no single datum holds (`q_convention_relative_steps`). The warning that 23
  quantities are not mapped to the registry and the one on `run_na_shift_observed` were there before
  and are left: the `canonical` mapping was not part of this pass.

## Third reading (2026-12-22)

Independent reading against the page images (pp. 2, 3, 5, 6, 9, 11 opened; all page text read).
Figures were not rendered or read.

- Values: every printed value of `data.yaml` checked again (Tables I, II, III, pp. 3 and 9; the text
  values of pp. 2, 3, 5, 6): digits, signs, units and pages all match. No transcription error; no
  printed value changed.
- Models: none is a printed equation (all `from_words`); each still follows the words it cites (pp. 2,
  5, 6, 8, 11). No `model.py` was edited.
- Printed results not yet compared: none found.
- Unstated inputs: `k_internal_added` (p. 5) remains the only one, with basis and alternatives.
- Disagreement, `sodium_potential_shift` (p. 5): the earlier re-read declared it `reference: absolute`.
  It is "a change of 51 mv" between two solutions, which the guide declares as `reference: difference`.
  Changed to `{sign: 1, reference: difference}`; no value, run or comparison is affected.
- Disagreement, `tea_concentration_axoplasm` conditions (pp. 2, 4, 9): "about 40 mM" and "0 mM" are on
  every datum of an injected or uninjected axon, but the paper prints neither for a named axon. Left as
  the first reader's; new question `q_tea_condition_per_axon`.
- New question `q_table3_measurement_time` (pp. 2, 8): the time after the step for Table III is not
  printed (20 microseconds in the Methods, 200 microseconds for Fig. 5); the record's 200 is a reading.

## Repairs for cross-record comparison

### 1. Quantities mapped to the registry (`quantities.yaml`)

All 32 quantities now carry `canonical` or `canonical_none`.

- `early_current_reversal_potential` -> `sodium_reversal_potential` (p. 5): the paper calls it ENa, an
  absolute potential; convention `{sign: 1, absolute}` was already declared.
- `potassium_equilibrium_potential` -> `potassium_reversal_potential` (p. 5, "-90 mv"); convention
  already declared.
- `resting_potential_magnitude` -> `resting_potential` (p. 3), with its declared convention
  `{sign: -1, absolute}` ("-RP" printed positive), so the engine can turn "55 to 59" into -55 to -59 mV.
- `potassium_conductance_instantaneous` -> `potassium_conductance` (p. 12, Fig. 8 "Instantaneous gK").
  The limits of this mapping are in the new question `q_gk_instantaneous_mapping`. The registry
  requires a temperature: all four Fig. 8 data carry one.
- New `time_after_step` -> `time` and `prepulse_potential` -> `prepulse_potential` (convention
  `{sign: 1, absolute}`), added for the conditions below; new `prepulse_duration`, `canonical_none`.
- `canonical_none`, with the reason on each quantity:
  - `voltage_step_from_rest` (p. 9): a displacement from rest with depolarization positive and a
    different resting potential for every row; not stretched onto `membrane_potential_displacement`,
    which the registry keeps for the 1952 convention.
  - `potential_minus_ek` (p. 11): measured from EK, and the EK used is not printed.
  - `sodium_potential_shift` (p. 5): a change, not an absolute potential.
  - `membrane_conductance_resting`, `membrane_conductance_late`, `membrane_conductance_steady`,
    `instantaneous_conductance_chord`, `conductance_ratio_late_to_rest` (pp. 3, 6, 9, 11): conductances
    of the whole membrane (printed gm), not the registry's leak, sodium or potassium conductance.
  - `membrane_current_density_200us`, `membrane_current_density_peak_early`,
    `membrane_current_density_late`, `leak_current_density`,
    `membrane_current_density_instantaneous_na` (pp. 5, 6, 8): the registry's `ionic_current_density` is
    mapped only within the 1952 papers.
  - `na_concentration_external`, `tea_concentration_injectate`, `tea_concentration_axoplasm`,
    `injected_volume`, `injected_axon_length`, `axon_diameter` (pp. 2, 3): no registry entry. A person
    may want to add an external sodium concentration and a TEA+ concentration: both are conditions of
    this record's measurements that the matrix cannot see as they stand.

### 2. Conditions on the datum (`data.yaml`)

- The sixteen `t3_g_*` tables (Table III, p. 9): `resting_potential` of the same row (the reference of
  the "RP + 100 mv" / "RP - 100 mv" index) and `temperature` of the axon from Table II (p. 3).
- `B37_rp_100K`, `B37_rp_440K`, `B39_rp_440K`, `B35_rp_100K`, `B35_rp_440K` (p. 9): `temperature` of
  the axon from Table II (p. 3), as the `*_rp_vs_k` tables already had.
- The six `fig5_*` curves (p. 8): `time_after_step: "200 us"` ("measured 200 microseconds after steps
  from the unclamped resting potential", caption), until now only in the quantity's name.
- `fig2a_B33_late_15ms` and `fig2b_B27_late_25ms` (p. 5): `time_after_step` "15 ms" and "25 ms", from
  the legends "LATE (15 msec.)" and "LATE (25 msec.) ASW", until now only in the ids. `fig3b_B42_late`
  (p. 6): the legend says only "LATE", no time is printed, none added.
- `fig7_B40_gm` (pp. 9, 10, 11): `prepulse_potential: "-113 mV"`, `prepulse_duration: "100 ms"`. Not
  added to the other three Fig. 7 curves, whose conditioning potential is not printed
  (`q_fig7_prepulse`).
- `fig7_B41_gm` (p. 11): `na_concentration_external: "205 mM"`, since the caption puts this fiber in
  "100 mM K+ and choline" (Table I, p. 3: Na+ 205). The Table III rows of B41 are left without it
  (`q_choline_axon_B41_vs_B45`).
- Not added, because not printed: the holding potential of Fig. 8, the conditioning step of Figs. 2
  and 3 ("a hyperpolarizing step", no value), the time of Table III (`q_table3_measurement_time`), the
  solution of the Table II conductances, a resting potential for the Fig. 5 curves (Table III's rows
  are "similar experiments", and the Fig. 5 chords do not all agree with them, `q_fig5_vs_table3`).

### 3. Model inputs and roles (`models/`)

- No `model.py` holds a condition as a fixed number: the three Nernst models take the temperature as
  an input already. Nothing to change.
- Two inputs of one canonical quantity: `reversal_shift` (`E_high`, `E_low`, now both
  `sodium_reversal_potential`) and `shift_to_ek` (`g`, `at`, both `potassium_conductance`) now say
  which is which in each input's `description`. `nernst_shift` (`Na_o`, `Na_o_low`) already did.
- Roles checked: `chord_from_iv`, `late_rest_ratio`, `leak_slope`, `reversal_shift`, `shift_to_ek`
  reduce the paper's own data and are `role: processing` already; `nernst_shift`, `nernst_ek`,
  `rest_equals_ek`, `tea_injection` predict and stay `role: model`. No change.

### Validator

- SOUND, 0 errors. No value, run, comparison or model code was touched.
- Warnings left, all intended: `voltage_step_from_rest` and `potential_minus_ek` have no single
  reference datum (`q_convention_relative_steps`); `run_na_shift_observed` takes the two Na+ solutions
  by design; `run_chord_B37_100K` and `run_chord_B37_440K` now report "4 degC | 4.0 degC", the same
  temperature printed with different digits in the Fig. 5 caption (p. 8) and Table II (p. 3), both
  kept as printed.
