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
