# Audit of hodgkin1952_components

Second, independent reading against the page images (pp. 1-24). Figures were not read (next job).

## Values and equations checked, no change needed

- Eq. 1 and the Fig. 4 legend (pp. 5-6): `vna_fig4` (-112), `v_pulse_51`, `divisor_61`, `divisor_112`, `factor_092`, `factor_099`. Correct as printed.
- Fig. 7 legend independence-principle equations (p. 9): `independence_ratio` matches the printed forms (0.1 exp(V - VNa)/24 - 1 over exp(V - VNa)/24 - 1, and -1 over the same); `vna_axon25` (-110), `rtf_24`. Correct. `ratio_97` (p. 5) correct.
- Eq. 2 and its evaluations (pp. 15-16): `ik_m84` (-1.83), `ik_0` (-0.22), `v_m84`, `gk_19`, `gk_18`, `vk_12`, `vk_13`; `eq2_gk` matches the printed gK = IK/(V - VK). Correct.
- p. 22: `v_hold_13`, `i_leak_13` (8 uA/cm2), `v_hold_84`, `i_leak_84` (24), `vl_m22`, `gl_023`, `gkr_039`; `leak_two_point` and `resting_gk` (Vl gl + VK (gK)r = 0) match the printed equations. Correct.
- Table 1 (p. 11): all 14 rows (temperature, average rate constant, rate at 6 degC, asterisks) checked against the image. Correct.
- Table 2 (p. 19): all 35 rows and the four group averages checked against the image. Correct.
- Table 3 (p. 20): all rows and the four averages checked against the image. Correct.
- Table 4 and its legend (p. 21): all 12 entries, the 1K solution, the listed 5, 10, 20, 50 concentrations, and +17, -17, -41 mV. Correct.
- `added.yaml`: `rtf_fig4_added` and `t_cell_added` both have a basis and real alternatives. No disagreement.

## Additions

- `dk_m96`, `dk_m12` (p. 16): the printed denominators -96 mV and -12 mV of the two Eq. 2 evaluations were not recorded. Added the data, the model `eq2_driving_force` (V - VK, Eq. 2), runs `run_dk_m84` and `run_dk_0`, and comparisons `cmp_dk_m96` and `cmp_dk_m12`. New quantity `potassium_driving_force`. The OCR drops "-12 mV"; I read it from the page image.
- `divisor_112_fig10` (p. 13, Fig. 10 legend): a second printed use of the 112 mV divisor for axon 17. Compared with the existing `divisor_after_calc` (`cmp_divisor_112_fig10`).
- `t3_text_s_warm` (≈ 19), `t3_text_c_warm` (≈ 13), `t3_text_s_cold` (13), `t3_text_c_cold` (8) (p. 18): the text's summary of Table 3. Compared with the Table 3 averages as consistency checks (`cmp_t3_text_*`).

## New open questions

- `q_t3_text_vs_table` (possible_error, p. 18 vs p. 20): the text says 13 mV in sea water at 6-11 degC, but Table 3 prints an average of 11 mV, the mean of its rows 14, 10 and 9.
- `q_t4_units_mm` (reading, p. 22): p. 494 calls the same solutions "from 5 to 20 mM.". This supports the missing-milli reading of q_t4_units, and the labels 1/2K and 2K over the listing read in order (q_t4_listing).
- `q_axon31_vna` (reading, pp. 8 and 11): for axon 31, Fig. 8 divides by "V + 100 mV" (V_Na = -100) while Fig. 6 puts the sodium-potential intersection at -106 mV. Matters when those figures are read.

## Disagreements with the first reader

- None about values, models or added inputs. Its exclusion of approximate statements and of Table 5's ranges is a judgement I leave as it is.
