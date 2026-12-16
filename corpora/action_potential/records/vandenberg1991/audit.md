# Audit of vandenberg1991 (second reading)

Checked against the page images: Table 1 (p. 6), Table 2 (p. 7), Fig. 2 legend (p. 8), the
single-channel text (pp. 8-9), Table 3 (p. 14), the charges in the text (pp. 12, 18), the Fig. 11
legend (p. 16), the peak F-V values (p. 19), Methods (p. 2) and the slow-state test (p. 5).

## Values and equations: no transcription errors found

- All 27 Table 3 rate parameters (A, q, x for y, z, a, b, c, d, f, i, g), RT/F = 24 and the 5 degC match p. 14, signs included.
- The `ext_recovery` and `ext_peak_popen` generators match the eight printed state equations of Table 3 (p. 14) transition by transition, with j = g i/f.
- The model 3 topology (C2 <-g,i-> I, O -f-> I) in `m3_burst` and `m3_record` matches Table 1 and the diagram on p. 7. The Fig. 2 rates (p. 8) match.
- The Table 1 log-likelihoods, parameter counts and AIC ranks (p. 6), and the Table 2 chi2, df and P values (p. 7), match.
- The p. 5 slow-state test (P = 0.06, chi2 = 10.5, df = 5), the burst and record numbers (pp. 8-9), the charges 1.5/0.4/1.9/0.9 (p. 12), 6.8 (p. 18), 0.9 and 0.8 (p. 12), 98% and +10 mV and 10 ms (p. 16), and 81%/91% (p. 19) all match.

## Corrections

- `q_param_brackets` (question text, p. 5): it said the dotted transitions sit at a lower bound of "10 s-1". The page image prints 10^-5 s-1 (the OCR dropped the exponent). Corrected to 10^-5 s-1.

## Additions: printed results not compared before

- `qeq_inact_overall_text` (p. 18): "0.9-1.2 e-" for the overall inactivation transition. Compared with the existing run output `qeq_fi_pred` (`cmp_qeq_inact_overall`).
- `qx_return_text` (p. 18): the return rates' voltage dependence of 0.9 e-. New model `rate_dependence` (q x of one Table 3 rate), run `run_qx_i`, `cmp_qx_return`.
- `qx_inact_ext_text` (p. 19): "0.0-0.3 e-" for the extended model's inactivation rates. Runs `run_qx_f` and `run_qx_g`, comparisons `cmp_qx_inact_f` and `cmp_qx_inact_g`.
- `V_cross_yz_text` (p. 13): z exceeds y at potentials "<-45 mV". Recorded as the bound -45 mV (see its note). New model `rate_crossover`, run `run_cross_yz`, `cmp_cross_yz`. By hand, Table 3 gives about -45.4 mV.
- `q_inact_m3_text` (p. 7): "0.5-0.6 charges" for model 3's inactivation rates. Consistency comparisons with the Fig. 2 legend values: `cmp_m3_qf_text` (0.49) and `cmp_m3_qg_text` (0.66).
- New quantities `rate_voltage_dependence` and `rate_crossover_potential`.

## New questions and disagreements

- `q_m3_inact_valence` (possible_error, pp. 7, 8, 19): the Fig. 2 legend prints g = 0.66 e-, outside the text's 0.5-0.6 (and 0.1-0.6 on p. 19).
- `q_peak_holding` (reading, p. 19): the peak F-V values sit beside Fig. 14, whose simulations hold at -98 mV. The first reader chose -108 mV (Figs. 7, 13). That choice is kept, and -98 is already among its alternatives.

## Left out, with reasons

- The approximate values on p. 9 (about 75% of first-burst openings by 22 ms at -58 mV; about 25% from a second burst at -28 mV) and on p. 13 (under 10% of the time closed after the peak at +10 mV). They would get no verdict, and they need new model outputs.
- Model 4's return rates of 18-26 s-1 (p. 5) and the best-fit u = 1.1 (p. 11): no recorded model produces them.
- The warning on `chi2_slow` (p. 5) remains. Its log-likelihoods are not printed, so it can only be used as an input (to `run_P_slow`).
