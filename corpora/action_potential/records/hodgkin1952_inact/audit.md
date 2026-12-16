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
