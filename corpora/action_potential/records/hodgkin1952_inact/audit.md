# Audit of hodgkin1952_inact

Second reading against the stored page images (about 80 dpi; no PDF rendering in this job).

## Checked, no change

- Table 1 (p. 7): every entry of the h*, h-double-dagger, tau_h double-dagger and tau_h section-sign rows
  (`h_star_38`, `h_star_39`, `h_star_39t`, `h_dd_38`, `h_dd_39`, `h_dd_39t`, `h_dd_37`, `tau_dd_*`,
  `tau_s_*`), their column positions and the bracketed interpolated entries agree with the page image.
  The section-sign rows also agree with the Q10 = 3 conversion by hand, at the printed precision.
- Two-pulse rows (p. 7): `tau_tp_45`, `tau_tp_6`, `tau_tp_m44`, `T_axon31`, `T_ref_6C` agree.
- Temperatures (p. 7): `T_axon38` 5, `T_axon39` 19, `T_axon39t` 3, `T_axon37` 3 degC agree.
- Eq. 1 (p. 5): `h_eq1` is `1/(1 + exp((V_h - V)/7))` as printed; sign and slope factor agree.
- Fig. 7 expression (p. 8): the page image reads `1 - 0.63 exp(-t/tau_h)`, tau_h = 12 msec (the OCR's
  "1-463" is a garble); `recovery_fig7`, `A_fig7`, `tau_fig7` agree.
- p. 5-6 values: `Vh_fig5` (-2.5), `Vh_used_fibre` (+7.5), `Vh_fresh_a`/`_b` (-1.5, -3.5),
  `h_rest_fresh_a`/`_b` (0.55, 0.62), `h_rest_used_fibre` (about 0.25), choline values (4 mV;
  0.6 -> 0.73; 0.25 -> 0.37) agree.
- p. 1-3, 8-10: `V1_fig1` (-8), `V1_fig2` (+31), `reduction_fig1` (about 40 %), `increase_fig2`
  (about 70 %), `y0_fig7` (0.37), `t_pulse_tp` (1.8 msec), `reduction_summary` (about 60 %),
  `increase_summary` (about 50 %) agree.
- Added inputs: `Vh_fresh_added` has a basis and the printed range ends as alternatives. The four
  added inputs without alternatives (`V_rest`, `V_depol_10`, `V_rise_10`, `t_zero`) are definitions or
  the paper's own wording; no real alternative, so no change.

## Added

- `rest_decline_long_expt` (p. 6): the printed 10-15 mV decline of the resting potential in a long
  experiment, with new quantity `resting_potential_decline`.
- Model `vh_shift_decline` (p. 6, from words): the paper's claim that the V_h shift of the used fibre
  "arose solely from" that decline; runs `run_vh_shift_decline` (Fig. 5 V_h), `_a`, `_b` (range ends)
  and consistency comparisons `cmp_vh_shift_decline`, `_a`, `_b`.
- Question `q_vh_shift_decline_edge` (p. 6): the printed V_h values give a 9-11 mV shift, at or below
  the lower end of the printed 10-15 mV.
- Question `q_inact_limits_text_vs_summary` (p. 5 vs p. 10): the text puts near-complete inactivation
  at V < -20 mV, Summary 4 at a 30 mV reduction.

## Corrections

- None. No transcription error was found.

## Not added (noted)

- Summary 5 (p. 10) time constants at 6 degC ("about 10", "about 1.5", "about 5" msec) and the
  Discussion's "about 1.5 msec at 6 degC" (p. 9) restate Table 1 with "about" and would get no verdict.
- Fig. 6 text (p. 6): peak inward current "about 0.25 mA/cm2" and the second-pulse current "about one
  half" (record B); no model in the record predicts them.

## Re-read with the revised guide

Second independent reading (2026-12-21) against the stored page images of all ten pages, then the
fields the revised guide adds. No figure was rendered or read.

### Audit: checked, no correction

- Every value of `data.yaml` was read again on the page image: Table 1 (p. 7) entry by entry with
  its column, the two-pulse rows, the temperatures, and the values of pp. 1-3, 5, 6, 8-10. Digits,
  signs, units and pages agree. No transcription error was found; nothing was corrected.
- Models against the print: Eq. 1 (p. 5), the Fig. 3 caption's expression (p. 4) and the Fig. 7
  caption's expression (p. 8) agree in symbols, signs and factors. One reading is now recorded as a
  question (`q_eq1_bracket`, below).
- Comparisons: no printed result that the paper claims from its models is left uncompared, beyond
  the 'about' values the first audit lists under "Not added"; none was added.
- Added inputs: unchanged. The five without alternatives (`V_rest`, `V_depol_10`, `V_rise_10`,
  `t_zero`, `dV_seawater_zero`) are definitions; the validator still warns on them.

### Added

- `q_fig4_steps_vs_table1` (pp. 4, 7), kind `unexplained_difference`: Fig. 4 labels its
  conditioning steps +8 and +1 mV where Table 1's h* row for the same axon has columns 9 and 0.
- `q_eq1_bracket` (p. 5), kind `reading`: Eq. 1 is printed as 1/(1 + exp(V_h - V)/7), the bracket
  closing before the '/7'; the record's `h_eq1` reads exp((V_h - V)/7), as the definition of V_h
  (p. 6) and Fig. 5 require. No literal variant model was entered.
- `T_most_experiments` (p. 6): "Most of the experiments were made at 3-7° C." (the OCR reads
  "347° C."), as a printed range; feeds no run.
- `y0_fig7`, `t_pulse_tp` (p. 8; temperature from the Fig. 6 caption, p. 7): `conditions:
  {temperature: "4.5 degC"}`, which the canonical time constant requires on both sides of
  `cmp_tau_twopulse` (the validator's warning is gone). No value changed.

### Kind of value (`stat`, `n`, `spread`)

- `h_star_38`, `h_star_39`, `h_star_39t`, `h_dd_38`, `h_dd_39`, `h_dd_39t`, `h_dd_37` (Table 1,
  p. 7) and `h38_m29`, `h38_m8`, `h38_0`, `h38_16`, `h38_31`: `stat: single`; each row is one
  axon's own measurement.
- `Vh_used_fibre`, `h_rest_used_fibre` (p. 6): `n: 2` ("two experiments with a fibre which had
  been used for some time"). The paper does not say whether the values are means, so no `stat`.
- New `h_rest_fresh_range` ("0.55 to 0.62") and `Vh_fresh_range` ("-3.5 to -1.5", printed as
  "between -1.5 and -3.5") (p. 6): the printed ranges as one datum each with `n: 5` ("Five
  experiments with three fresh fibres"). The existing range ends (`h_rest_fresh_a`/`_b`,
  `Vh_fresh_a`/`_b`) are kept as they were; an end is not a summary of five, so they carry no `n`.
- The paper prints no mean with a spread, no SD, SEM or confidence interval anywhere: no `spread`.
  The bracketed "interpolated" entries of Table 1 stay printed ranges inside their tables.

### Specimen

- `specimen: "axon 38"` (Fig. 1 caption, p. 2; Table 1, p. 7; Figs. 2-5 by "Experimental details
  as in Fig. 1"): `h_star_38`, `h_dd_38`, `tau_dd_38`, `tau_s_38`, `T_axon38`, `Vh_fig5`,
  `V1_fig1`, `V1_fig2`, `reduction_fig1`, `increase_fig2`, `h38_*` (5), `tau38_*` (4),
  `fig5_points_h`, `fig5_curve_h`, `fig3_*` (8).
- `specimen: "axon 39"` (Table 1, p. 7): `h_star_39`, `h_dd_39`, `tau_dd_39`, `tau_s_39`, `T_axon39`.
- `specimen: "axon 39†"` (Table 1, p. 7, dagger rows): `h_star_39t`, `h_dd_39t`, `tau_dd_39t`,
  `tau_s_39t`, `T_axon39t`.
- `specimen: "axon 37"` (Table 1, p. 7): `h_dd_37`, `tau_dd_37`, `tau_s_37`, `T_axon37`.
- `specimen: "axon 31"` (Table 1 and Fig. 6 caption, p. 7; Fig. 7, p. 8): `tau_tp_45`, `tau_tp_6`,
  `tau_tp_m44`, `T_axon31`, `A_fig7`, `tau_fig7`, `y0_fig7`, `t_pulse_tp`, `fig7_points_y`,
  `fig7_curve_y`.
- No run was given a `specimen`: each run on Table 1 or figure data has inputs of one specimen,
  which the build takes. `q_specimen_labels` (bookkeeping, p. 7) records that "axon 39" and
  "axon 39†" are one axon under two printed labels, that the text's "fibre which had been used for
  some time" (p. 6) is not named and so carries no specimen, and that `run_vh_shift_decline` is
  listed under axon 38 although it is a difference between two fibres.
- Possible matches for `specimens.yaml` (not edited): the axon numbers 31, 37, 38 and 39 are
  those of the same series of experiments in the companion 1952 papers; whether another record
  carries the same numbers was not checked here.

### Conventions

- None declared; see `q_convention_not_declared` (bookkeeping; Fig. 1 caption p. 2, Fig. 5 caption
  p. 5). The paper prints V relative to the resting potential with depolarization negative, but
  `membrane_displacement` is mapped to the registry's `membrane_potential_displacement`, which is
  that convention itself, and hodgkin1952d and hh1952_cellml run their models on this record's
  Table 1 curves in that convention: a `sign: -1, reference: relative` convention would convert
  those curves to absolute potentials and change their results. The paper prints no absolute
  resting potential, so a reference would have had to be added. Left to the owner.

### Printed constants inside `model.py`

- The validator gives no such warning for this record. The only printed number held in code is the
  7 (mV) of Eq. 1, in `h_eq1`, `h_shift_eq1`, `relative_current_eq1` and `vh_from_h_eq1` (p. 5);
  it is part of the equation as printed (see `q_slope_7`) and was left where it is. No `model.py`
  was edited.

### Reaction schemes

- None: the paper gives no set of states with transition rates (h is described by its steady
  state and one time constant only).

### Ranges and referents

- `h_eq1` and `relative_current_eq1`, input `Vh` (p. 6): `referent` "the value of V at which
  h = 1/2 in the steady state", known `fitted`; `range` from `Vh_fresh_b` (-3.5 mV, the most
  negative of the fresh fibres, `author_fit`) to `Vh_used_fibre` (+7.5 mV, `other_preparation`).
- `q10_to_6C`, input `Q10` (p. 6; Table 1 footnote, p. 7): `referent` "the Q10 of the rate
  constants of inactivation", known `assumed`. No range: the paper prints no bounds ("of the order
  of 3").
- `recovery_fig7`, input `tau` (p. 8) and `time_course_fig3`, input `tau` (p. 4): `referent`
  only, known `fitted`. No range is printed for either.

### Other fields of the revised guide

- `Vh_fig5` (p. 5-6): `fitted_to: [fig5_points_h]`; the caption draws the curve with this V_h
  through the circles of Fig. 5 and the text calls it a fit. The Fig. 3 and Fig. 7 constants were
  left without `fitted_to`: the paper says the curves were "drawn according to" the expressions,
  not that the constants were fitted to the circles.
- `quantities.yaml`: `h_steady` now has `canonical: sodium_inactivation_steady_state` (the same
  quantity as hodgkin1952d's h_inf, which is already validated against it); the ten other unmapped
  quantities have `canonical_none` with the reason. No `canonical` was removed.

### Disagreement with the first reading

- None that changes a value. `q_eq1_bracket` records where the first reader's Eq. 1 departs from
  the literal print.

## Third reading (2026-12-22)

Independent reading of all ten pages against the stored page images (pp. 4-8 on the image, entry by
entry; pp. 1-3, 9, 10 on the text, which agrees with the record). No page was rendered and no figure
read. The validator runs the models; single runs and verdicts could not be inspected in this
session (`boxgraph run` was refused), so "no result changed" below rests on no input value, run
wiring or `model.py` having been touched, and on the validator staying SOUND.

### Audit: checked, no correction

- Table 1 (p. 7): all entries of `h_star_38`, `h_star_39`, `h_star_39t`, `h_dd_38`, `h_dd_39`,
  `h_dd_39t`, `h_dd_37`, `tau_dd_*`, `tau_s_*`, `tau_tp_45`, `tau_tp_6`, `tau_tp_m44`, the `T_*`
  temperatures, `q10_3`, and the scalar copies `h38_*`, `tau38_*` agree with the image in digits,
  column and row. No transcription error; nothing corrected.
- p. 5: `Vh_fig5` (-2.5 mV), `h_rest_about_06`; Eq. 1 as `q_eq1_bracket` describes it. p. 6:
  `Vh_fresh_a`/`_b`/`_range`, `Vh_used_fibre` (+7.5), `h_rest_*`, `rest_decline_long_expt` (10-15 mV),
  `dV_choline`, the choline h values, `T_most_experiments` (3-7 degC on the image), `t_pulse_tp`
  (1.8 msec). p. 8: `y0_fig7` (0.37), `A_fig7` (0.63), `tau_fig7` (12 msec). pp. 1-3, 9-10:
  `V1_fig1`, `V1_fig2`, `reduction_fig1`, `increase_fig2`, `reduction_summary`, `increase_summary`.
  All agree.
- Models (pp. 4, 5, 8): `h_eq1`, `time_course_fig3`, `recovery_fig7` agree with the print in symbols,
  signs and factors (Fig. 3 caption on the image: y = y_inf - (y_inf - 1) exp(-t/tau_h); Fig. 7:
  1 - 0.63 exp(-t/tau_h)). No `model.py` was edited.
- Added inputs: unchanged; the five without alternatives are definitions, as the earlier audits say.

### Added by the audit

- `tau_low_potential_6C` ("about 1.5" msec at 6 degC, p. 9), `tau_na_decline_na_k` ("1 to 2" msec,
  quoted from Hodgkin & Huxley 1952a, p. 9), `tau_tp_6_m44` (the -44 mV entry of `tau_tp_6` as a
  scalar, p. 7), and comparison `cmp_tau_low_vs_na_k` (consistency): the Discussion's claim that the
  two time constants are "clearly consistent". Question `q_tau_na_k_no_conditions` (p. 9): the
  quoted value has no temperature or potential here (two validator warnings follow from that).

### Disagreement with the first reading

- `tau_fig7`, `tau_tp_45` (pp. 7, 8): the 12 msec is a two-pulse recovery time constant, entered
  as tau_h because the paper prints it so. Not changed; `q_recovery_is_tau_h` (kind `reading`) and
  the new datum `tau_recovery_tp` (below).

## Repairs for cross-record comparison

- `tau38_m29`, `tau38_m8`, `tau38_16`, `tau38_31` and `h38_m29`, `h38_m8`, `h38_0`, `h38_16`,
  `h38_31` (Table 1, p. 7, column heads "-29", "-8", "0", "16", "31" under "Displacement of membrane
  potential (mV.)"): the column's potential added to `conditions` as `membrane_displacement`, the
  record's displacement quantity (mapped to `membrane_potential_displacement`). Values unchanged.
- `fig3_V31_pts`/`_crv`, `fig3_V16_pts`/`_crv`, `fig3_Vm8_pts`/`_crv`, `fig3_Vm29_pts`/`_crv`
  (Fig. 3, p. 4, curve labels "V1 = 31 mV.", "16 mV.", "-8 mV.", "-29 mV."): `membrane_displacement`
  added to `conditions`; it was only in the id and the note.
- `run_fig3_*` (8 runs): the validator now warns "inputs disagree on membrane_displacement", because
  the Fig. 3 expression takes h at V1 and h at rest. Expected; `conditions_ok` added to the eight
  `cmp_fig3_*` comparisons, and `q_fig3_runs_two_potentials` (bookkeeping).
- `fig7_points_y`, `fig7_curve_y` (Fig. 7, p. 8; pulses p. 6; Table 1 "at V = 0", p. 7):
  `membrane_displacement: "0 mV"` (the interval is spent at rest),
  `conditioning_pulse_displacement: "-44 mV"`, `pulse_duration: "1.8 ms"`. `y0_fig7` (p. 8): the
  pulse's amplitude and duration likewise (no `membrane_displacement`: it is the zero-interval
  ordinate). `t_pulse_tp` left as it was (another record takes it as an input).
- `h_rest_fresh_a`, `h_rest_fresh_b`, `h_rest_fresh_range`, `h_rest_used_fibre` (p. 6),
  `h_rest_about_06` (p. 5): `membrane_displacement: "0 mV"`. The paper says "resting" / "at the
  resting potential", not "V = 0"; 0 follows from the definition of V (`q_rest_is_zero_displacement`,
  kind `reading`).
- Not added, because not printed: a temperature for `reduction_summary`, `increase_summary`
  (pp. 9-10), `Vh_used_fibre`, `Vh_fresh_*`, `h_rest_*` (p. 6), and a specimen for the "fibre which
  had been used for some time".
- New datum `tau_recovery_tp` ("about 12" msec, p. 8, axon 31, 4.5 degC, interval at V = 0, first
  pulse -44 mV for 1.8 msec) under new quantity `recovery_time_constant`, `canonical:
  sodium_inactivation_recovery_time_constant`: the two-pulse quantity of the registry.
- `quantities.yaml`: `conditioning_duration` and `pulse_interval` (abscissae of Figs. 3 and 7,
  pp. 4, 8) changed from `canonical_none` to `canonical: time`, each with its zero in the
  description; `pulse_duration` stays `canonical_none` (reason reworded: a pulse length is not the
  index of a time course). New `conditioning_pulse_displacement`, `canonical: prepulse_potential`,
  `convention: {sign: -1, reference: relative, relative_to: resting_potential_added}` (p. 6: "Two
  pulses of amplitude -44 mV."). Conventions declared on `half_inactivation_displacement` (the same
  as V, p. 6) and `resting_potential_decline` (`sign: 1, reference: difference`, p. 6). All other
  quantities already had `canonical` or `canonical_none`; none was stretched (V_h, the changes of the
  resting potential, the current ratios and the Fig. 7 amplitude stay `canonical_none`).
- `membrane_displacement` was found already declared `sign: -1, reference: relative` against the
  added `resting_potential_added` (-60 mV, with alternatives); the "Conventions: none declared"
  paragraph above and `q_convention_not_declared` are out of date (`q_convention_now_declared`).
- `tau_from_pulse` (p. 8): `role: processing` instead of `model`, as asked: it reduces the measured
  zero-time ordinate to a time constant. The same for `q10_to_6C` (Table 1 footnote, p. 7: converts
  the paper's own measured time constants) and `vh_from_h_eq1` (p. 6: Eq. 1 inverted on a measured
  resting h). `vh_shift_decline`, `h_shift_eq1`, `relative_current_eq1`, `h_eq1`,
  `time_course_fig3`, `recovery_fig7` left as `model`. `q_roles_processing` (bookkeeping).
- Two inputs of one canonical quantity: `q10_to_6C` `T` / `T_ref` (two temperatures) and its `tau`
  / `tau_ref`; `time_course_fig3` `h1` / `h0`; `vh_shift_decline` `Vh_fresh` / `Vh_used`;
  `h_shift_eq1` `h0` / `h1`: each port now has a `description` saying which is which.
- Model inputs (point 3): no `model.py` holds a temperature, or any other condition the registry
  requires, as a fixed number; the temperatures of `q10_to_6C` are inputs with their printed data.
  The numbers held in code are the 7 (mV) of Eq. 1 (`q_slope_7`) and V = 0 for rest in
  `relative_current_eq1`; neither is a registry condition, so nothing was changed.
- Not checked: the validations of other records that take `h38_*`, `tau38_*` as targets
  (connor1977, vandenberg1991) now see a `membrane_displacement` on them; they were not rerun here.
