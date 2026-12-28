# Audit of beattie2018 (second reading)

Auditor: boxgraph-auditor (agent), 2026-12-16. Checked against the page images; figures not read here.

## Checked, no change

- Eq. 1 constants `sine_offset`, `A1`-`A3`, `omega1`-`omega3`, `t0`, `period*_printed`, `amp_sum_printed`, `v_lower_printed`, `v_upper_printed`, `pr7_duration_printed` (p. 5): match the page.
- Pr7 segment durations `pr7_d_*` (p. 22), step-change times `pr7_step_times_printed`, `v_max_printed` 58.25, `rate_bound_printed` 1.67 x 10^-5 ms^-1 (p. 26): match.
- Cell 5 parameters `P1_cell5`-`P8_cell5` (Table F11, p. 36): digits and exponents (10^-4, 10^-5) match the image.
- Pr3/Pr4/Pr5 protocol data (pp. 21-22), Pr3 peak window (p. 24), solutions and temperatures (p. 20), `ek_fig1` (p. 3), dofetilide values (p. 6): match.
- Table D6 values already recorded (p. 32), Table F12 columns `f12_ap_*`, `f12_pr3_*` and Cell 5 entries (p. 38), Appendix H errors (p. 43): match.
- Models `herg_pr3_iv`, `herg_pr4_tau_inact`, `herg_pr5_tau_deact` against Eqs. 3-7 and Fig. 4B (p. 7): the generator matrix is Eqs. 3-5 as printed, the [IC] row is implied by Eq. 6, and k1-k4 have the signs of Fig. 4B. `nernst_eq8` against Eq. 8, `sine_max_eq1`/`sine_range`/`sine_periods` against Eq. 1: as printed.

## Changes

- `rms_current_error` (quantities.yaml; eq. F.10, p. 38): the name described eq. F.10 as a root mean square. As printed, the exponent 1/2 is inside the sum (on each squared difference), so the formula is a mean absolute difference. The name now describes the formula as printed. This is a transcription correction; see the new question `q_f10_form`.
- Added the sweep counts and V_step ranges of Pr3-Pr5 (`pr3_n_sweeps`, `pr4_v_first`/`_last`/`_increment`, `pr4_n_sweeps`, `pr5_v_first`/`_last`/`_increment`, `pr5_n_sweeps`; pp. 21-22), model `step_count`, runs `run_pr3_sweeps`/`run_pr4_sweeps`/`run_pr5_sweeps`, and comparisons `cmp_pr3_sweeps`/`cmp_pr4_sweeps`/`cmp_pr5_sweeps` (7, 16 and 9 sweeps).
- Added the rest of Table D6, Cell 5 (p. 32): `d6_new_pr3`, `d6_new_inact`, and the Pr7, Pr3, Deact and Inact columns of the five literature models (`d6_<model>_<protocol>`).
- Added `f12_spec_pr3_cell5` and `f12_spec_inact_cell5` (Table F12, p. 38), with consistency comparisons `cmp_d6_f12_pr3` and `cmp_d6_f12_inact` against D6.
- Added the claims on p. 11 that the text draws from Table D6: the new model predicts Pr4 better than any other model (`d6_best_inact_printed`), and "in each case the worst-performing literature model is a Hodgkin-Huxley-style model" (`d6_worst_structure_{pr7,ap,pr3,deact,inact}_printed`). These are label data. Also added model `d6_rank`, which uses p. 10's naming of Zeng 1995 and Ten Tusscher 2004 as the HH-style models, five runs `run_d6_rank_*`, and comparisons `cmp_d6_best_inact` and `cmp_d6_worst_hh_*`.
- New quantities: `sweep_count`, `best_predicting_model`, `worst_model_structure`.

## Disagreements and new questions

- `q_f10_form` (reading, p. 38): eq. F.10 as printed is a mean absolute difference. This disagrees with the first reader's question `q_error_metric_name`, which reads it as a root mean square. The tables call it a "mean square difference". The existing question is kept as it is.
- `q_normalisation_criterion` (reading, pp. 6, 8, 10): the conductance scaling for the literature-model traces minimises the "square difference" on p. 8 and in the Fig. 6 legend, but the "absolute difference" in the Fig. 3 legend.
- No disagreement with the added input `t_offset_added` or with the choices in `q_protocol_preamble` and `q_fit_details`. Their alternatives are real.

# Re-read audit (second pass, after the figure pass)

Auditor: boxgraph-auditor (agent), 2026-12-22. Checked against the page images and the text layer (the PDF is typeset, not a scan, so the text layer carries the exponents). No pages were rendered and no figures were read. Only `boxgraph validate` could be run in this session, so the verdicts of the new comparisons were not inspected; the validation ran every run and is SOUND.

## Checked, no change

- Table F11, all ten rows (`P1`-`P8` of Cells 1-9 and `*_avg`, p. 36): digits and exponents (10^-4, 10^-5) match the page image. G_Kr is still not entered: its unit is printed nowhere (`q_gkr_units`).
- Table F12 columns already recorded (`f12_ap_*`, `f12_pr3_*`, p. 38) and Table D6 (p. 32): match.
- Eq. 1 and its constants (p. 5, repeated p. 22), Eqs. 3-8 and the rates of Fig. 4B (p. 7), Pr3-Pr5 and Pr7 protocol values (pp. 21-22), the Pr3 window (p. 24), the prior bound (p. 26), solutions and temperatures (p. 20, p. 6), dofetilide values (p. 6), Appendix H errors (p. 43): match. Models `herg_*`, `nernst_eq8`, `sine_*`, `hill_block`, `rate_bound`, `pr7_timeline`, `step_count` are the equations as printed.
- Added input `t_offset_added`: basis and alternatives are real. No model needs another unstated input that is not already in `added.yaml` or a question.
- Roles: `d6_excess`, `d6_rank`, `f12_contrast` reduce printed tables and are `role: processing`. The other models compute from protocol constants or the kinetic scheme and stay `role: model`.

## Changes

- `ljp` (p. 22, Appendix B1.5): added the calculated liquid junction potential, 4.1 mV, with the new quantity `liquid_junction_potential` and the question `q_ljp_adjustment`.
- `tau_gap_voltage`, `tau_gap_m40_printed` (p. 11): added the text's claim that the predicted inactivation time constant is "approximately 4 ms too fast at -40 mV", with the processing model `tau_gap_at`, run `run_tau_gap_m40` (on the record's Fig. 5D readings) and comparison `cmp_tau_gap_m40`. The value is printed as approximate, so it gets no verdict. New quantity `inactivation_time_constant_gap`.
- `d_new_pr7`, `d_new_ap`, `d_new_pr3`, `d_new_deact`, `d_new_inact` (pp. 31-33): added the "New model for Cell #n" row of Tables D2-D10, one table per protocol column, indexed by cell.
- `f12_pr7_specific`, `f12_pr7_average`, `f12_deact_specific`, `f12_deact_average`, `f12_inact_specific`, `f12_inact_average` (p. 38): added the six columns of Table F12 not yet recorded.
- `cmp_d_f12_pr7`, `cmp_d_f12_ap`, `cmp_d_f12_pr3`, `cmp_d_f12_deact`, `cmp_d_f12_inact`: consistency of Tables D2-D10 with Table F12 for all nine cells (before, only Cell 5 was checked). By eye the 45 pairs are equal.

## Disagreements and new questions

- `q_f12_pr3_cells_6_9` (overstated_claim, p. 38): Appendix F says the averaged model is slightly better for Pr3 in "cells #6-9", but in Table F12 the cell-specific model is better for cell 8 (0.0551 against 0.0603).
- `q_ljp_adjustment` (reading, p. 22): the direction of the 4.1 mV junction-potential adjustment is not stated.
- `q_d_tables_literature_rows` (bookkeeping, p. 30): Appendix D's statements about the literature models in the other cells' tables hold by eye but are not entered.
- `q_preamble_settings_warning` (bookkeeping): why the validator's warning about 250 and 200 ms held as settings is left as it is.
- Disagreement, not changed: `pr7_t_sine_start` and `pr7_t_sine_end` (p. 26) are under `recording_time` although they are step-change times on the protocol's clock (the same sentence feeds `pr7_step_times_printed` under `step_change_time`); the Pr3 window, on the recorded sweep's clock, is under the same quantity. No result depends on it (`sine_max_eq1` uses them only with `t0`, on the protocol's clock).

# Repairs for cross-record comparison

2026-12-22. Nothing printed was changed and no id was removed.

## 1. Quantities mapped to the registry

- Already mapped, convention now declared (`sign: 1, reference: absolute`): `membrane_potential`, `k_reversal_potential` (pp. 5, 21-22; p. 20). `temperature`, `k_concentration_out`, `k_concentration_in` were mapped already and need no convention.
- New mapped quantities: `holding_potential` -> registry `holding_potential` (p. 4, "-80 mV"); `prepulse_potential` -> registry `prepulse_potential` (pp. 21-22, the 50 mV conditioning step of Pr4 and Pr5). Both absolute.
- `v_hold` (p. 4) moved from `membrane_potential` to `holding_potential`; `pr4_v_pre` (p. 21) and `pr5_v_pre` (p. 22) moved to `prepulse_potential`. Values unchanged. The ports `V_hold` and `V_pre` of the four hERG models follow.
- `pr3_v_increment`, `pr4_v_increment` (p. 21), `pr5_v_increment` (p. 22) moved from `membrane_potential` to the new `potential_increment` (`canonical_none`, convention `difference`): an increment between sweeps is not an absolute potential and must not reach the registry's `membrane_potential`. The ports `V_increment` (`herg_pr3_iv`, `herg_pr4_iv`) and `dV` (`step_count`) follow.
- Every other quantity now says `canonical_none` with its reason: the protocol constants of Eq. 1, durations and clocks, the hERG rate parameters, the hERG time constants and normalised currents, the drug-block quantities, the error measures, counts and labels. In particular `recovery_time_constant` is hERG's recovery from inactivation read from one test step, not the registry's two-pulse sodium quantity; `recording_time` is not mapped to the registry's `time` because its values are window bounds on a clock with an unprinted offset; `sweep_count` is not `spike_count`.
- The record has no class-of-excitability labels; its two label quantities (`best_predicting_model`, `worst_model_structure`) are `canonical_none`.

## 2. Conditions on the datum

- All 44 measured curves (Figs. 5D, 7B, E9, E10, F12-F14, H17 D experiment; pp. 9, 12, 35, 39-41, 46) now carry `specimen: "Cell n"` (Fig. 5D is Cell 5, p. 11: "corresponds to Cell 5 of nine") and the conditions `temperature: "21 to 22 degC"`, `k_concentration_out: "4 mM"`, `k_concentration_in: "130 mM"` (p. 20) and `holding_potential: "-80 mV"` (pp. 4, 21-22). The Pr4 and Pr5 curves (time constants, E9/E10) also carry `prepulse_potential: "50 mV"` (pp. 21-22). The test potential is each curve's own index.
- Not added because not printed: each cell's own temperature (`q_cell_temperature_condition`). Not expressible as a condition: Pr4's second conditioning step (-90 mV, 60 ms) and Pr3's -40 mV tail step (`q_pr4_two_conditioning_steps`).
- The fitted parameters `P1`-`P8` of Cells 1-9 (Table F11, p. 36) and the single Cell 5 error values (Tables D6, F12, Appendix H) now carry `specimen: "Cell n"`, so the runs made on one cell's parameters are of that cell.
- Specimen match to report (not written to `specimens.yaml`): the Cell 5 files of record `beattie_code` (its Fig. 5D and Fig. 7B I-V files, `sexp_cell5`) are this record's "Cell 5"; that record's data carry no `specimen` label.

## 3. Model inputs

- No model of this record holds a registry-required condition as a fixed number. Temperature is already an input of `nernst_eq8` (`T`, datum `temp_mean`), and the hERG models take E_K as an input; their rates carry no temperature factor. Nothing to change.
- The 250 and 200 ms of the hERG models' preamble stay settings (`q_preamble_settings_warning`): turning them into inputs would mean adding inputs for Pr3-Pr5 that the paper does not print, which is the first reader's choice.

## Models with several inputs of one canonical quantity

- `herg_pr3_iv`, `herg_pr4_iv`, `herg_pr4_tau_inact`, `herg_pr5_tau_deact`, `step_count`: every `membrane_potential` port now has a `description` saying which potential it is (leak step, first and last step of the swept axis, tail step, gap step, test step); the window ports of `herg_pr3_iv` say which bound each is. No `model.py` was edited, so cached runs stand.

## Points of the notes that do not apply here

- The record-specific items name other records; none names `beattie2018`. No `role` needed changing.
