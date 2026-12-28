# Audit of connor1971c (second reading)

Checked against the page images: every printed value in `data.yaml`, the model `cs_membrane`
against eqns. (9) and Table 1, the unstated inputs and the open questions. Figure readings were
not re-checked (the next job reads figures).

## Values (no transcription errors found)

- C_text (p. 4): 14 nF, uncertainty +-2 nF — matches. gL_text 0.049 umho, VL_text -40 mV (p. 4) — match.
- VI_text +45 mV (p. 5) — matches.
- gI_text 21 umho, VA_text -63 mV (p. 7) — match.
- tauAA_text 12 msec, tauBA_text 235 msec (p. 9) — match.
- VK_text -60 mV (p. 10) — matches.
- Table 1 (p. 15): C_table 14 pF (as printed; the unit conflict is q_C_unit), gL_table 0.049 umho,
  VL_table -40 mV, VK_table -60 mV, gI_table 21 umho, VI_table +45 mV, tauAA_table 12 msec,
  tauBA_table 235 msec, VA_table -63 mV — all match.
- rest_pred_printed -40 mV, peak_pred_printed +25 mV (p. 15), peak_drop_printed "approximately 5 mV"
  (p. 20), I_fig9 1.6 nA (Fig. 9 legend, p. 17) — match.

## Model

- cs_membrane (p. 14, Eq. 9): I = C dV/dt + sum_j gbar_j A_j^j B_j (V - V_j), first-order A and B
  relaxations; j = L, K, I, A with exponents 1, 2, 3, 4 as in Table 1 — the code matches the
  printed form (positive applied current depolarizes, as in the p. 3 equation). Eqns. (1)-(2), (4)-(5),
  (6)-(7) (pp. 5, 8, 11) agree with the per-channel forms used. No change.
- Eq. (8) (p. 11, post-spike g_K decay) has no printed numbers beyond Figs. 6-7; not modelled, agreed.

## Added inputs and questions

- added.yaml is absent: the reader's choices (C = 14 nF from the text, dt, feet, holding lines
  outside their ranges) are recorded as run notes and questions (q_C_unit, q_dt, q_feet, q_outside)
  rather than as added data, since none is a numeric model input absent from the paper except dt,
  which is a setting refined in refinements.yaml. No disagreement.
- Added q_constant_interval (p. 21, kind reading): the paper's claim that the model fires with a
  constant interspike interval is not compared, and the approximate take-off (-25 mV) and duration
  (25 msec) of p. 45 are not recorded; left to the first reader's scope, noted as a disagreement only.
- Noted, not changed: p. 3 calls -63 mV "the potassium equilibrium potential", which is V_A in
  Table 1 (V_K = -60 mV); consistent with the paper's statement that I_A is carried by K+, so no
  question added.

## Revision, batch 2

- cs_membrane (model.py, model.yaml): spike detection and the first rate now come from the shared
  `spikes.py` (spike_times, first_rate, spike_peaks), with its defaults (0 mV upward crossing, 10 mV
  hysteresis), on a trace recorded during the stimulus. The record's own code used the same rule
  (0 mV crossing, spike ended below -10 mV, linear interpolation, f = 1/first interval, p. 45
  "reciprocal of the first interspike interval"), so no default is overridden in settings and the old
  version is not kept as a second model. The internal 0 mV / -10 mV test is kept only to stop a run
  after three spikes. Every run of cs_membrane was re-run.
- cs_firing (new model, built_from cs_membrane): output `firing` (quantity firing_outcome, categories
  "no spike", "one or two spikes", "repetitive"): "repetitive" when spikes.steady_rate gives a rate
  (three spikes within t_max). A separate model because cs_membrane is swept in run_fI_model and
  run_fI_cell, and a label output cannot be swept.
- firing_pred_printed (p. 15): new datum, category "repetitive", from "Solutions for a wide range of
  depolarizing currents yield infinite trains of spikes". New run run_fig9_firing (1.6 nA of Fig. 9)
  and comparison cmp_firing_fig9 (reproduction).
- cs_fI_class (new model, built_from cs_membrane) and run_fI_class: Hodgkin's class by
  spikes.excitability_class, with rheobase and fi_slope, from the model's own sweep of 0.2-8 nA (the
  abscissa of Fig. 8, p. 16). The paper names no class (q_excitability kept), so this label has no
  printed counterpart and is not compared; new question q_class_unprinted (choice) says so.
- Quantities added: firing_outcome, excitability_class (dimension category), fI_slope.
- Fits: the fit_quality comparisons (fitq_fig6_*, fitq_fig7*) are against measured traces of Figs. 6
  and 7 (pp. 13-14), which print no error bars or SD; they stay as they are and now give residuals
  without a verdict. The only printed uncertainty, C = 14 ± 2 nF (p. 4), is already in C_text.

## Re-read with the revised guide

Second audit first: every printed value of `data.yaml` was checked again against the page images
(pp. 3, 4, 5, 7, 9, 10, 11, 14, 15, 17, 19) and eqns. (9) with Table 1 against `cs_membrane`
(pp. 14-15). No transcription error was found; no value or equation was changed. Figures were not
re-read.

Kind of value (`stat`, `n`, `spread`)

- C_other_cells (p. 4, new datum): "values for other cells characteristically ranged between 12 and
  35 nF", entered as the printed range "12 to 35" nF, origin measured.
- VA_other_55, VA_other_68 (p. 7, new data): V_A in "other experiments ... between -55 and -68 mV",
  entered as its two printed ends (two data, so that neither end is reordered).
- No `stat`, `n` or `spread` was added to any existing datum: the paper prints no mean, no SD or SEM
  and no number of cells or trials for any value. Its only count is "seven preparations" for which
  the equations were formulated (p. 3), which belongs to no printed value; its only uncertainty,
  C = 14 ± 2 nF (p. 4), is already in C_text as printed.

Specimen

- `specimen: "exemplar cell"` (the paper's label, pp. 4-15) on C_text, gL_text, VL_text (p. 4),
  gI_text, VA_text (p. 7), tauAA_text, tauBA_text (p. 9), VK_text (p. 10); on all of Table 1 (p. 15:
  C_table, gL_table, VL_table, VK_table, gI_table, VI_table, tauAA_table, tauBA_table, VA_table); on
  the straight lines that Table 1 cites for the exemplar cell (tauBI_fig1a, tauAI_fig1b p. 6; BI_fig2,
  AI3_fig2 p. 8; BA_fig3a, gAA4_fig3b p. 9; tauAK_fig4, tauBK_fig4, gKA2_fig5, BK_fig5 p. 12); on the
  points of Fig. 3 (BA_meas_fig3a, gAA4_meas_fig3b; pp. 9-10 "for the exemplar cell"); on f_cell_fig8
  (p. 16), I_fig9 (p. 17) and hold_gA_activation (p. 9).
- `specimen: "second neurone"` (p. 18: "recorded from a second neurone on which analysis was
  performed") on V_prehyp_cell2_fig10, V_prehyp_model_fig10, I_prehyp_stimulus_fig10 and on the new
  VL_cell2, VA_cell2 (p. 19).
- Not labelled, because the paper does not name the cell where they are printed: VI_text (p. 5), the
  measured points of Figs. 1, 2, 4, 5 (pp. 6, 8, 12) and the traces and fits of Figs. 6 and 7
  (pp. 13-14). New question q_specimen_scope (reading). Runs carry no `specimen`: their inputs say it.
- No `corpora/action_potential/specimens.yaml` exists; nothing to match. The exemplar cell is the
  cell the paper says was "most completely analysed" in this series (p. 3); whether it is a cell of
  Connor & Stevens 1971a or 1971b is not stated here.

Conventions

- membrane_potential, resting_potential, spike_peak_potential, leak_equilibrium_potential,
  k_equilibrium_potential, inward_equilibrium_potential, a_equilibrium_potential (quantities.yaml):
  `convention: {sign: 1, reference: absolute}`. The paper prints them as plain membrane potentials
  (rest -40 mV, peak +25 mV, p. 15; V_I +45 mV, p. 5) but has no sentence defining the convention:
  new question q_convention_potential (reading, p. 15).
- stimulus_current: `{sign: 1, reference: absolute}`, depolarizing positive, from the basic equation
  and "I is the applied current" (p. 3). transient_current_postspike: `{sign: 1, reference:
  absolute}`, outward positive (Fig. 7, p. 14, plots magnitudes on a log axis). Neither is stated in
  words: new question q_convention_current (reading, p. 3).
- potential_change_from_rest: `{sign: 1, reference: relative, relative_to: rest_cell2_added}`. The
  resting level of the second neurone is not printed (Fig. 10, p. 19), so it is added:
  rest_cell2_added (added.yaml, new file) = -42 mV, the cell's V_L, alternative -40 mV. New question
  q_rest_cell2 (unstated_input, p. 19).
- holding_potential (new quantity, canonical holding_potential, absolute) for hold_gA_activation
  (p. 9, -88 mV, new datum).
- Left without a convention: the conductances, gating variables, time constants, firing frequency and
  spike_peak_drop (a difference of two potentials) have no sign or zero that depends on a direction.

Printed constants inside `model.py`

- None: the validator gives no such warning for cs_membrane, cs_firing or cs_fI_class. No `model.py`
  was edited, so no run was repeated and no result changed.

Reaction schemes

- None: eqns. (1)-(9) (pp. 5-14) describe each conductance by first-order relaxations of A and B
  toward steady-state values with time constants; the paper gives no states joined by transition
  rates (it says it uses time constants "rather than rate constants", p. 3).

Ranges and referents

- cs_membrane (model.yaml), input C: range 12 to 35 nF from C_other_cells (p. 4), kind
  other_preparation; referent "the soma capacitance", measured (p. 4).
- cs_membrane, input VA: range -68 to -55 mV from VA_other_68 and VA_other_55 (p. 7), kind
  other_preparation; referent "the equilibrium potential for I_A", measured (p. 7).
- cs_membrane, referents only (the paper prints no bounds): gL and VL (p. 4), VI (p. 5), gI (p. 7),
  tauAA and tauBA (p. 9), VK (p. 10), each as the paper says it was determined, `known: measured`.
- cs_firing and cs_fI_class take the same inputs (built_from cs_membrane) and were left as they are.
  The curve inputs (the lines of Figs. 1-5) have no printed bounds.

Which data set a value (`fitted_to`)

- tauBI_fig1a, tauAI_fig1b (p. 6), BI_fig2, AI3_fig2 (p. 8), BA_fig3a, gAA4_fig3b (p. 9), tauAK_fig4,
  tauBK_fig4, gKA2_fig5, BK_fig5 (p. 12): `fitted_to` the measured points of the same figure, which
  the paper says the lines interpolate ("The straight line interpolation between data points shown
  in the figure was used in computing solutions ... and is employed in all of the Figures of this
  section", Fig. 1 legend, p. 6; "piecewise linear approximations to the experimental data", p. 3).

Other new data and questions

- VL_cell2 (-42 mV), VA_cell2 (-63 mV) (p. 19, Fig. 10 legend): the second neurone's printed
  parameters, which the first reader named only in a note.
- q_fig9_overshoot_ref (possible_error, p. 22): the Discussion cites Fig. 9 for the overshoot after
  prehyperpolarization, which is Fig. 10A.
- q_K_equilibrium_methods (reading, p. 3): the Methods call -63 mV "the potassium equilibrium
  potential"; that is V_A, and V_K is printed as -60 mV. The first audit noted this without a question.
- Disagreement, not changed: 26 quantities still have neither `canonical` nor `canonical_none` (the
  validator's warning); the mapping was left to the first reader and the registry's owner.
- Validator: SOUND (0 errors, 3 warnings, the same three as before this pass).

## Third reading (independent audit, 2026-12-22)

Read the text of all 23 pages and opened the page images of pp. 1, 4, 5, 6, 7, 9, 10, 11, 13, 14,
15, 16, 17, 18, 19 and 20. Figures were not rendered or re-read.

Values and equations

- No transcription error found; no printed value and no equation was changed. Checked on the page
  images: C_text 14 ± 2 nF, C_other_cells 12 to 35 nF, gL_text 0.049 umho, VL_text -40 mV (p. 4);
  VI_text +45 mV (p. 5); temperature 5 degC of Fig. 1 (p. 6; the text file has "50 C"); gI_text
  21 umho, VA_text -63 mV, VA_other_55/68 (p. 7); tauAA_text 12 msec, tauBA_text 235 msec,
  hold_gA_activation -88 mV (p. 9); VK_text -60 mV (p. 10); the steps of Fig. 6, -40 to -10 and
  -18 mV (p. 13); the clamping voltages of Fig. 7, -29, -34.5, -38 mV (p. 14); all of Table 1,
  including "C = 14 pF" as printed (p. 15); rest_pred_printed -40 mV, peak_pred_printed +25 mV
  (p. 15); I_fig9 1.6 nA (p. 17); VL_cell2 -42 mV, VA_cell2 -63 mV (p. 19); peak_drop_printed
  "approximately 5 mV" (p. 20).
- cs_membrane against eqns. (9) (p. 14) and Table 1 (p. 15): I = C dV/dt + sum_j gbar_j A_j^j B_j
  (V - V_j), exponents 1, 2, 3, 4 for L, K, I, A; row L has tau = 0, B = 1; row I is "21 umho times
  values in Fig. 2" (Fig. 2 plots A_I^3, p. 7). Eqn. (6) (p. 11) prints gbar_K A_K^2 B_K. The code
  is the printed form. (The second line of (9) prints "A_j (v, t)" with a small v: a slip of no
  consequence, not recorded as a question.)
- cs_firing, cs_fI_class: `role: model` is right for both (predictions of eqns. (9), not reductions
  of the paper's data). No model of this record reduces a measurement.

Printed results not yet compared (added)

- interval_pattern_pred_printed (p. 21, label "constant"): the paper's statement that the model gives
  "a constant interspike interval; that is, the first and each succeeding interval are all of the
  same length". New model cs_intervals (built_from cs_membrane, cs_membrane's code untouched), new
  run run_fig9_intervals (1.6 nA, five spikes, 2%), comparison cmp_intervals_fig9 (reproduction) and
  refinement ref_dt_intervals. Result: not reproduced. The run's later intervals are longer than the
  first (interval_ratio about 1.10), label "lengthening". New questions q_interval_rule (choice) and
  q_intervals_not_constant (unexplained_difference). This takes up the first auditor's
  q_constant_interval, which is kept.
- interval_pattern_cell (p. 21, measured label "lengthening", stated for the preparation in general)
  and val_intervals_cell (validation); q_no_adaptation (reading) says what the agreement is worth.
- rest_exemplar_measured (p. 18, -40 mV, measured, exemplar cell): the observed resting potential
  was in the record only as the value the model is said to predict. New validations val_rest_cell
  and val_rest_stable_cell (no spread printed, so no verdict); q_rest_measured (reading).
- prehyp_duration_fig10 (p. 18, 500 msec, second neurone) and tau_slow_inact_I (p. 20, "on the order
  of 400 msec", entered "~400"): printed values that were not in the record.

Unstated inputs and questions

- added.yaml: rest_cell2_added (-42 mV, alternative -40 mV) has a basis and a real alternative.
  dt, t_settle, t_max and `feet` are settings with questions (q_dt, q_feet, q_outside); agreed.
- Disagreement, not changed: C = 14 nF (C_text) is used where Table 1 prints 14 pF. I agree with
  the first reader's choice (q_C_unit); no run with the table's 14 pF was added by anyone. Left as
  it is: the question says so.
- Still not compared (warnings of the validator, both known): I_fit4_lower_fig7 (two fits not told
  apart, q_fig7b_symbols) and V_prehyp_model_fig10 (the second neurone's parameters are not
  printed, q_fig10_cell).
- Not recorded, as before: the diameter of the exemplar cell (about 250 um, p. 4), the take-off at
  about -25 mV and the duration of about 25 msec (p. 15), the "sevenfold range" of linear f-I
  (p. 15, see q_excitability), and "seven preparations" (p. 3).

## Repairs for cross-record comparison

1. Quantities mapped to the registry (quantities.yaml); the validator's warning of 26 unmapped
   quantities is gone.
   - `canonical`: excitability_class -> excitability_class (the label of cs_fI_class; the paper names
     no class, p. 15, q_excitability); fI_slope -> frequency_current_slope; time_after_clamp and
     time_after_stimulus_onset -> time (zero stated in each description; Figs. 6, 7, pp. 13-14, and
     Fig. 10, p. 19); potential_change_from_rest -> membrane_potential_displacement, with the
     convention it already had (sign +1, relative to rest_cell2_added; Fig. 10A, p. 19).
   - `canonical_none`, each with its reason: spike_peak_potential, spike_peak_drop (now also
     `convention: {sign: 1, reference: difference}`, p. 20), firing_outcome; the whole-cell
     conductances leak_conductance, max_conductance_I, conductance_steady_K, conductance_steady_A,
     conductance_K and the whole-cell current transient_current_postspike (the registry's are per
     unit area and the paper prints no area; p. 4 gives only an approximate diameter);
     a_equilibrium_potential (V_A is printed apart from V_K, -63 against -60 mV, Table 1, p. 15, and
     V_K already holds the registry's potassium reversal potential); the gating quantities of g_K
     and g_A (tau_AK, tau_BK, activation2_steady_K, tau_AA, tau_BA, inactivation_steady_A: the
     two-process g_K of eqns. (6)-(7), p. 11, is not n^4, and the registry has no A-current gates);
     and the quantities of the inward conductance (inward_equilibrium_potential,
     activation_cubed_steady_I, inactivation_steady_I, tau_AI, tau_BI).
   - The inward conductance is not mapped to the sodium entries: the body of the paper calls the
     current "inward" and says only that g_I "corresponds to" g_Na (p. 2) and that A_I, B_I are
     "analogous to" m and h (p. 5); the Summary alone writes g_Na (p. 1). Left to the owner:
     q_inward_not_sodium (reading).
   - New quantities, all `canonical_none`: prepulse_current_duration, slow_inactivation_time_constant_I,
     interval_pattern, interval_ratio.
   - Not changed: the first reader's mappings (membrane_potential, resting_potential,
     leak_equilibrium_potential, k_equilibrium_potential, membrane_capacitance, stimulus_current,
     firing_frequency, temperature, holding_potential) and their conventions.
2. Conditions on the datum (data.yaml).
   - holding_potential "-40 mV" added to the ten data of Fig. 6 (gK_step_m10_fig6, gK_step_m18_fig6,
     gK_fit2tc_m10_fig6, gK_fit2tc_m18_fig6, gK_fit4_m10_fig6, gK_fit4_m18_fig6 and the four
     gK_step_*_at_fit*_fig6): "voltage steps from -40 to -10 mV ... and from -40 to -18 mV" (legend,
     p. 13). It was only in a note.
   - prepulse_current_duration "500 ms" added to V_prehyp_cell2_fig10 and V_prehyp_model_fig10
     ("a 500 msec hyperpolarizing current", p. 18).
   - Already there and checked: temperature 5 degC on the four data of Fig. 1 (p. 6); the clamping
     potential on the data of Figs. 6 and 7 (pp. 13-14); specimen labels.
   - Not added because not printed: the temperature of every figure but Fig. 1 (q_temperature); one
     holding potential for the curve of Fig. 3B (its points above -30 mV come from another procedure,
     pp. 9-10); the clamping potential of the Fig. 3A series; the prespike holding potential of
     Fig. 7; the duration of the current steps of Fig. 8. Listed in q_conditions_unprinted.
   - No `stat` or `n` added to the firing frequencies of Fig. 8: the paper says they are reciprocals
     of the first interspike interval (p. 15, in the datum's note) and not whether each point is one
     trial.
3. Model inputs: no `model.py` of this record holds a temperature or any other condition as a fixed
   number; eqns. (9) have no temperature term, and the time constants enter as the curves of
   Figs. 1 and 4, which carry their own conditions. Nothing to declare; no existing model code was
   edited, so no earlier run was repeated and no earlier result changed.
4. Roles: cs_membrane, cs_firing, cs_fI_class and the new cs_intervals are `role: model`; none
   reduces the paper's own data, so none is `processing` or `fit`.
5. Two inputs of one canonical quantity: none. V_K (-> potassium_reversal_potential) and V_A
   (`canonical_none`) are kept apart, which also avoids that ambiguity. cs_membrane has two outputs
   of resting_potential (V_rest, V_rest_stable); their descriptions already say which is which.
6. Class labels: excitability_class mapped (see 1). The paper prints no class label of its own.
7. Specimens: `corpora/action_potential/specimens.yaml` was not edited. No match with another record
   was found: the paper says the exemplar cell is the one "most completely analysed" (p. 3) and does
   not tie it to a cell of Connor & Stevens 1971a or 1971b, neither of which is in the corpus.
- Validator: SOUND (0 errors, 2 warnings: I_fit4_lower_fig7 and V_prehyp_model_fig10 never compared,
  both explained above).
