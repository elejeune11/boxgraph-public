# Audit of cole1960

Second reading against the page images (pp. 1-12), 2026-12-10. Figures were not read.

## Checked, no change
- All 17 original data in `data.yaml` checked against the page images: digits, signs, exponents, units and pages agree. That includes Table I (p. 11, every row, the tau/tau_x label), Eq. 5 exponent 25 (p. 8), I = 0.5 I_inf (p. 10), tau = 0.18 msec (p. 7), and the p. 12 arithmetic: 10^-6/0.6 x 10^-3, 1.7 x 10^-3, 0.12/10^-6, 1.2 x 10^5, 1.4 x 10^-8, 2 x 10^-5, 8 x 10^-4, 10^-5, plus the abstract's 10^-5 (p. 1). The OCR misreadings `10-8` and `8- 104` were already corrected to the page image and logged (q_field_exponent).
- Models checked against the printed equations: `half_rise_eq5` (Eq. 5, p. 8), `table1_matching` (Eqs. 6, 7, p. 9, and t0 = tau ln[n_inf/(n_inf - n0)], Eq. 3, p. 2; I re-derived the equal-t and equal-dI/dt algebra and it is right), `eq3_initial_fraction` (p. 2), `repol_eq8_eq9` (Eq. 8 as printed, I_inf[n0/n_inf + (1 - n0/n_inf) exp(-t/tau)]^25, and Eq. 9 as printed, I_inf exp(-x t/tau), p. 10), `transit_velocity`, `membrane_field`, `ion_mobility`, `mobility_ratio` (p. 12). Each matches the printed form. The variant `repol_eq8_eq9_taux` stands beside the printed model as required, with its evidence stated.
- No added inputs: every input in the runs is printed. The repolarization runs' time grid (dt, t_max) is an analysis choice, stated in the run notes and refined.

## Changes
- **Added data `t0_fig3b`, `tau_fig3b`** (p. 5, Fig. 3b legend: t0 = 0.29 msec, tau = 0.2 msec, 20 degC) and **`t0_fig4b`, `tau_fig4b`** (p. 6, Fig. 4b legend: t0 = 1.3 msec, tau = 0.9 msec, 5 degC). These are printed Eq. 6 parameters, origin `fitted`, with their temperatures as conditions. The figure job needs them to check the Eq. 6 circles against the traces. Added quantities `k_delay_time` and `temperature` for them.
- **Added question `q_diffusion_rise`** (p. 12, unstated_model): "the rate of rise observed is about a tenth that expected by diffusion" is a printed result with no stated model.

## Disagreements
- None with the first reader's choices. The first reader decided to leave out the Fig. 3b/4b parameters because they feed no printed number. I added them only as data, with no runs, so the figure job can use them; this does not reverse that decision.

## Re-read with the revised guide

Second independent reading against the page images (pp. 1-14), 2026-12-21, with the revised guide. Figures were not rendered or read; `figures.yaml`, `readings.json`, `relations.yaml` were not touched. Nothing was deleted or renamed, and no `model.py` of an existing model was edited.

### Audit: checked, no change
- All printed data in `data.yaml` checked again against the page images: Table I, all three rows (p. 11); exponents 4 (Eq. 2, p. 2), 6 (Eq. 4, p. 4), 25 (Eq. 5, p. 8), 4, 6, 10, 15 (Fig. 7a legend, p. 10); `match_level` 0.5 (p. 10); `repol_agreement` 5 per cent (p. 10); `tau_fig5b` 0.18 msec (p. 7); `t0_fig3b` 0.29 and `tau_fig3b` 0.2 msec (p. 5); `t0_fig4b` 1.3 and `tau_fig4b` 0.9 msec (p. 6); the p. 12 arithmetic (`thickness_nominal` 100 A, `half_rise_time_printed` 0.6 x 10^-3, `velocity_printed` 1.7 x 10^-3, `effective_potential_printed` 0.12, `field_printed` 1.2 x 10^5, `mobility_printed` 1.4 x 10^-8, `water_mobility` 8 x 10^-4, `mobility_ratio_text` about 2 x 10^-5, `mobility_ratio_earlier` 10^-5); `mobility_ratio_abstract` 10^-5 (p. 1). No transcription error found; the two OCR exponent errors of p. 12 (`10-8`, `8- 104`) are recorded as the page shows (q_field_exponent).
- All models checked again against the printed equations: Eq. 2 and the definition of t0 under Eq. 3 (p. 2), Eq. 4 (p. 4), Eq. 5 (p. 8), Eqs. 6 and 7 (p. 9), Eqs. 8 and 9 (p. 10). Each is as printed; `eq9_repol` keeps the printed tau, with its tau_x variants beside it.
- `added.yaml`: there is none, and none is needed; every run input is a printed value. The time grid of `run_repol` and `run_repol_taux` is a setting, noted and refined.

### Audit: changes
- **Added datum `n0_bounds_eq3`, model `eq3_n0_at_delay`, run `run_n0_bounds`, comparison `cmp_n0_bounds`** (p. 2): the paper says that the values of n0 corresponding to t0 < 0.1 tau and t0 < 0.01 tau are n0 < 0.1 n_inf and n0 < 0.01 n_inf. This is a printed result of the definition of t0 under Eq. 3 that was not compared. It is entered as a table of two bounds (so no verdict, as for `repol_agreement`) and run through the same relation as `eq3_initial_fraction`, written as a scalar model because that model's ports are curves over the exponent x. The HH part of the sentence (which hyperpolarizations reach these n0) stays unchecked under q_hh_n0_bounds.
- **Added question `q_eq6_eq7_few_percent`** (p. 10, bookkeeping): "maximum differences of a few per cent of I_inf between equations (6) and (7)" prints no number, so nothing is compared beyond the Fig. 7a curves.
- **Added question `q_hill_form_unchecked`** (p. 11, unstated_input): the form 1/[1 + (t/tau_y)^-y] with y = 4 and y = 5 is claimed to match Fig. 2 and Eq. 5, with no tau_y printed.

### Audit: disagreements
- `q_hill_form_unchecked` (p. 11): the first reader left the 1/[1 + (t/tau_y)^-y] form out as a qualitative remark. I think it is a stated model with a checkable claim (y = 5 against Eq. 5) that lacks one input. The scope is left as the first reader set it; the question records the disagreement.

### Revised-guide fields
- **Specimen** (p. 5, Fig. 3 label "57-36  20 degC"): `specimen: "57-36"` on `t0_fig3b`, `tau_fig3b`, `fig3a_k01_d` to `fig3a_k10_d`, `fig3b_circles_d`, `fig3b_bundle_d`.
- **Specimen** (p. 6, Fig. 4 label "57-77  5 degC"): `specimen: "57-77"` on `t0_fig4b`, `tau_fig4b`, `fig4a_k01_d` to `fig4a_k16_d`, `fig4b_circles_d`.
- **Specimen** (p. 7, Fig. 5 label "57-36  20 degC"): `specimen: "57-36"` on `tau_fig5b`, `fig5a_m52_d` to `fig5a_m212_d`, `fig5a_m212_half_d`, `fig5b_circles_d`, `fig5b_bundle_d`. No run needed a `specimen`: `run_half_rise` and `run_fig5a_half_eq5` take it from `tau_fig5b`.
- **Question `q_specimen_labels`** (pp. 5-7, reading): the labels are bare figure labels the paper does not explain; reading "57-36" in Figs. 3 and 5 as one axon is recorded as a reading, not a fact. There is no `specimens.yaml` in this corpus, and no other record's labels were checked against these, so no match is reported.
- **Condition** `temperature: "20 degC"` added to `tau_fig5b` (p. 7, Fig. 5 label), which the first audit gave to the Fig. 3b and 4b parameters but not to this one.
- **Kind of value, `stat: single`** (pp. 5, 6, 7): on `fig3a_k01_d` to `fig3a_k10_d`, `fig4a_k01_d` to `fig4a_k16_d`, `fig5a_m52_d` to `fig5a_m212_d` and `fig5a_m212_half_d`, each of which is one current record of one axon ("membrane current records", p. 7).
- **Kind of value, `n`**: `fig2_points_d` gets `n: 27` and `conditions: {temperature: "5 to 20 degC"}` (p. 4: "Twenty-seven current records ... at temperatures from 5 degC to 20 degC"; four axons, p. 3), with the sodium potentials (0 to +50 mv) in its note since the record has no potential quantity. `fig5b_bundle_d` gets `n: 7`, the seven records labelled in Fig. 5a (p. 7). No `stat` is given to either: the first is a cloud of points, the second the middle of a band, and the paper calls neither a mean.
- **Spread**: the paper prints no mean with a spread, no SD, SEM or confidence interval for any value in the record. Nothing added.
- **Referents** (model inputs): `half_rise_eq5.tau` = the time constant of the approach of n to its steady state, known `fitted` (p. 2 for the meaning, p. 7 for the fit); `transit_velocity.d` = the membrane thickness, "nominal", known `assumed` (p. 12); `transit_velocity.t` = the transit time across the membrane, which the paper takes to be the time to half maximum current, known `mapped` (p. 12). The exponent 25 is given no referent: the paper says there is "no basis" yet to read it as a number of sites (p. 11).
- **Ranges**: none. The paper gives no bounds for any model input: for the exponent it says only "25 or above" and "somewhat higher than 25" (p. 11), with no upper end, and tau and t0 are printed as single fitted values.
- **Conventions**: none added. The record holds no membrane-potential quantity; the potentials in the notes are absolute (inside minus outside, resting potential "in the neighborhood of -60 mv", p. 7), and `effective_potential` is a difference E_Na - E_K printed as such. The time axes `time_superposed` and `time_after_prepulse_start` have zeros that are not the test step, but each record is shifted by its own unprinted amount, which one `relative_to` reference cannot express; their descriptions already say so.
- **Printed constants inside `model.py`**: the validator gives no such warning for this record; the exponents 25, 4, 6 and the level 0.5 are already inputs fed by data. Nothing changed.
- **Reaction schemes**: none. The paper's only dynamics is the first-order equation dn/dt = (n_inf - n)/tau (Eq. 1, p. 2); it prints no states or transition rates.
- **Registry mapping**: not changed. The validator still warns that 20 quantities carry neither `canonical` nor `canonical_none`; whether `k_time_constant` (the tau of the power-25 form) is the registry's `potassium_activation_time_constant` is left to the mapping job, since Table I shows it differs from the HH tau by tau/tau_x.
- Validator after the re-read: SOUND, 0 errors, the same 4 warnings as before (the unmapped quantities, and the three uncompared circle readings of Figs. 3b, 4b and 5b explained in q_figures_now_read).

## Third reading, with repairs for cross-record comparison

Independent reading against the page images (pp. 1, 2, 4-12), 2026-12-22. No page was rendered and no figure was read; `figures.yaml`, `readings.json`, `relations.yaml`, `references.yaml`, `runs.yaml` and every `model.py` are untouched. Nothing was deleted or renamed, and no printed value was changed.

### Audit: checked, no change
- Every printed value of `data.yaml` checked against the page image, digit, sign, exponent, unit and page: Table I, three rows (p. 11); the exponents 4 (Eq. 2, p. 2), 6 (Eq. 4, p. 4), 25 (Eq. 5, p. 8) and 4, 6, 10, 15 (Fig. 7a legend, p. 10); `match_level` 0.5 and `repol_agreement` 5 per cent (p. 10); `n0_bounds_eq3` (p. 2); `tau_fig5b` 0.18 msec (p. 7); `t0_fig3b` 0.29 and `tau_fig3b` 0.2 msec (p. 5); `t0_fig4b` 1.3 and `tau_fig4b` 0.9 msec (p. 6); the p. 12 arithmetic (100 A, 10^-6/0.6 x 10^-3, 1.7 x 10^-3 cm/sec, 0.12/10^-6, 1.2 x 10^5 v/cm, 1.4 x 10^-8, about 2 x 10^-5, 8 x 10^-4, 10^-5); the abstract's 10^-5 (p. 1). No transcription error. The OCR errors of p. 12 (`10-8` for 10^-6, `8- 104` for 8 x 10^-4) are entered as the page shows.
- Every model checked against the printed equation: Eqs. 1-3 and t0 = tau ln[n_inf/(n_inf - n0)] (p. 2), Eq. 4 (p. 4), Eq. 5 (p. 8), Eqs. 6 and 7 (p. 9), Eqs. 8 and 9 (p. 10), the p. 12 quotients. Each is as printed; Eq. 9 keeps the printed tau, with the tau_x readings as variants beside it.
- No `added.yaml`, and none needed: every run input is a printed value.
- Printed model results not yet compared: none found beyond those the earlier readings entered or recorded as questions (`q_hh_n0_bounds`, `q_diffusion_rise`, `q_eq6_eq7_few_percent`, `q_hill_form_unchecked`).

### Audit: changes
- **`fitted_to`** (the guide's "Which data set a value"): `exponent_eq4` -> `fig2_points_d` (p. 4, "The data of Fig. 2 are rather well represented by the solid curve"; p. 5, "these data have been fitted"); `exponent_eq5` and `tau_fig5b` -> `fig5b_bundle_d` (p. 8, "given rather well by" Eq. 5 "as shown by the circles on Fig. 5b"); `t0_fig3b` and `tau_fig3b` -> `fig3b_bundle_d` (p. 9, "the agreement of the calculated circles with the data in Figs. 3b and 4b"). `t0_fig4b` and `tau_fig4b` get none: the superposed records of Fig. 4b are not a datum of the record.
- **Descriptions** on the two inputs of `mobility_ratio` (both of quantity `ion_mobility`: membrane, water; p. 12) and on `p` and `level` of `half_rise_eq5` (p. 8). No equation, port or code changed.

### Audit: disagreements
- None with a value, a model or a choice of the earlier readers. The earlier re-read left `k_time_constant` unmapped; it is mapped now, with the reason and the caveat in `q_repair_tau_mapping`.

### Repairs for cross-record comparison

**1. Quantities mapped to the registry** (`quantities.yaml`; all 21 earlier quantities now carry `canonical` or `canonical_none`):
- `power_exponent` -> `gating_exponent` (pp. 2, 4, 8, 9: the power to which n, or 1 - exp(-t/tau), is raised).
- `k_time_constant` -> `potassium_activation_time_constant` (p. 2, Eq. 1: tau is the time constant of the approach of n to n_inf). Its values were fitted in the power-25 form; Table I (p. 11) gives the factor to another power. Question `q_repair_tau_mapping`.
- `k_delay_time` -> `conductance_onset_delay`, with `convention: {sign: -1, reference: difference}` (pp. 2, 9: t0 enters as t + t0, so a larger t0 is an earlier rise against the curve from n0 = 0).
- `half_rise_time` -> `conductance_onset_delay`, `convention: {sign: 1, reference: absolute}` (p. 12: "the time to half maximum current at the sodium potential"; the registry's sense "time to reach a stated level").
- `time_after_step` -> `conductance_onset_delay`, `convention: {sign: 1, reference: absolute}` (p. 7, Fig. 5a: the data `fig5a_m52_d` to `fig5a_m212_d` are times from the test step at which a record reaches stated current levels). The same quantity is the abscissa of the reading `fig5a_foot`; splitting it would change the recorded readings, which this job may not read again. Question `q_repair_delay_mapping`.
- `time_after_prepulse_start` -> `time` (pp. 5, 6: the axes of Figs. 3a and 4a, zero at the start of the initial step).
- `temperature` was mapped already.
- `canonical_none`, each with its reason: `delay_ratio`, `initial_n_fraction`, `time_constant_ratio`, `current_fraction`, `max_current_difference`, `time_over_tau` (pure numbers of this paper's normalization, pp. 4, 10, 11); `membrane_thickness`, `ion_transit_velocity`, `effective_potential`, `membrane_field`, `ion_mobility`, `mobility_ratio` (the transit-time estimate, p. 12; `effective_potential` declared a difference, E_Na - E_K); `time_superposed` (pp. 5-7: the shifted axes, whose zero is no event).
- **Not supported by the source: mapping "g_K / current time courses".** The paper prints no conductance and no E_K (pp. 2, 12), so nothing is the registry's `potassium_conductance`. `k_current_density` is `canonical_none` (the registry's `ionic_current_density` is by its own note mapped only within the 1952 papers), with `convention: {sign: 1, reference: absolute}` for outward positive (Figs. 3-5, pp. 5-7). Question `q_repair_current_not_mapped`.

**2. Conditions on the data** (new quantities `membrane_potential`, `prepulse_potential`, `holding_potential`, `resting_potential`, each mapped to the registry entry of the same name with `convention: {sign: 1, reference: absolute}`; `prepulse_duration`, `canonical_none`). Temperatures were on the data already.
- Fig. 5a, p. 7 (`fig5a_m52_d`, `fig5a_m72_d`, `fig5a_m93_d`, `fig5a_m113_d`, `fig5a_m133_d`, `fig5a_m162_d`, `fig5a_m212_d`, `fig5a_m212_half_d`): `prepulse_potential` -52, -72, -93, -113, -133, -162, -212 mV (figure labels; "prepulse potentials up to -212 mv"), `membrane_potential: "+60 mV"` (figure label), `prepulse_duration: "3 ms"` (legend), `resting_potential: "about -60 mV"` (text, p. 7).
- `fig5a_foot_d`, `fig5b_bundle_d` (p. 7): the same without a prepulse potential, since each holds the seven records together.
- **Not printed: the holding potential of Fig. 5.** None is added. The resting potential is printed only approximately and for the series, not for axon 57-36; it is on the data as printed and is not one number. Question `q_repair_fig5_holding`.
- New datum `resting_potential_neighborhood` (p. 7, "in the neighborhood of -60 mv", entered as "about -60" mV).
- Fig. 3, p. 5 (`fig3a_k01_d` to `fig3a_k10_d`, `fig3b_bundle_d`, `t0_fig3b`): `membrane_potential: "70 mV"`, `prepulse_potential: "-21 mV"`, `holding_potential: "-52 mV"` (legend and figure label). The durations of the initial step are not printed (`q_fig3a_durations`).
- Fig. 4, p. 6 (`fig4a_k01_d` to `fig4a_k16_d`, `t0_fig4b`): `membrane_potential: "+46 mV"` (figure label), `holding_potential: "-74 mV"` (legend). No prepulse potential: the figure does not pair its records with the sixteen initial potentials (`q_fig4a_pairing`), and the time of the test step is not printed.
- `tau_fig5b`, `tau_fig3b`, `tau_fig4b` (pp. 7, 5, 6): `membrane_potential` +60, 70, +46 mV, the test potential each time constant belongs to.
- `fig2_points_d` (p. 4): `membrane_potential: "0 to +50 mV"`, the printed range of sodium potentials of the twenty-seven records, beside the temperature range already there.
- `half_rise_time_printed` (p. 12): no condition is printed with it, so none is added; the validator's warning that it lacks a temperature stands. `cmp_half_rise` gets a `conditions_ok` saying so.
- The convention of all these potentials (absolute, inside minus outside) is this record's reading of pp. 1, 7 and 12; question `q_repair_potential_convention`.

**3. Model inputs.** No `model.py` holds a condition as a fixed number: the two models whose output is a mapped quantity that requires temperature (`half_rise_eq5`, and `transit_velocity` through its input) take the time constant or the time as an input, and the temperature rides on the datum. Nothing to change.

**Roles.** Every model computes a printed expression from printed parameters; none reduces a measurement, so all stay `role: model`.

**Two inputs of one canonical quantity.** `eq6_time_at_level`, `eq8_repol` and `table1_matching` take two exponents (`p` and `x`, both now `gating_exponent`); each input's description already said which is which (25 of Eq. 6 or 8; the x of Eq. 7 or of the Table I column).

**New questions:** `q_repair_fig5_holding` (unstated_input, p. 7), `q_repair_potential_convention` (reading, p. 7), `q_repair_delay_mapping` (reading, p. 7), `q_repair_tau_mapping` (reading, p. 11), `q_repair_current_not_mapped` (bookkeeping).

**Specimens.** `corpora/action_potential/specimens.yaml` was not edited and no label of another record was checked against 57-36 or 57-77; no match is reported.

**Not checked.** `boxgraph matrix` could not be run in this job, so whether the engine now places a model at these observations was not seen; the approximate `resting_potential` condition is not a single value and a model that takes a resting potential as an input cannot be set at it.

Validator after the repairs: SOUND, 0 errors, 5 warnings (`half_rise_time_printed` names no temperature, as above, and `cmp_half_rise` therefore has it on one side only; the three uncompared circle readings of Figs. 3b, 4b and 5b, explained in `q_figures_now_read`).
