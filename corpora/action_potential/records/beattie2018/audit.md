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
