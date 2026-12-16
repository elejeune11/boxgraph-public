# Audit of cornelissen2002

Second reading against the page images (pp. 1-2, 4-9, 11-13). No figures were rendered or read.

## Checked, no change needed
- `danat_table1`, `L_table1`, `N_table1` (p. 2, Table 1): all 27 entries match the page image.
- `P_in_design`, `P_out9_design`, `R10_printed` (p. 2): 90 mmHg, 30 mmHg, 15.4 x 10^3 mmHg.ml^-1.s. These match.
- `eta_prefactor_eq2` (p. 2, Eq. 2): 1.6 x 10^-3 is printed inside the square bracket, as the record says.
- `v_coef_stepp`, `v_exp_stepp`, `Q_coef_printed`, `Q_exp_printed` (p. 2): 0.185, 0.138, 0.145, 2.138. These match.
- Table 2 (p. 5): all 29 parameters match the image, including signs (S_P50 -0.065, S_tau50 -6.4e-3, O_[NO]max -7.8) and exponents (1.4e-3, 9.3e-5).
- `Q_dilated_90_printed` 1.94 x 10^-3 ml/s, `Qn_A1_text` 74%, `Qn_saturated_caption` 0.74, `A_0046` (p. 6); `tone_meta_1comp_printed` 0.99 (p. 7); `Qn_myo_printed` 37%, `Qn_distal_dilation_printed` 80%, `Qn_no_block_printed` 47% (p. 8); `A_001`, `tone_meta_A001_printed` 0.47 (p. 9); `v_ratio_stepp` 2.1, `tau_ratio_stepp` 1.3, `d_increase_60_printed` 60% (p. 11); `d_reduction_10`, `R_increase_40_printed` (p. 12). All match.
- Models: Eq. 1 and Eq. 2 (p. 2), the passive pressure-diameter relation (p. 2), Eqs. 3-6 (p. 4), Eq. 7 (p. 5), the shear-stress formula (Fig. 2 legend, p. 3), tau50 divided by A (p. 6), and Eqs. A1-A7 (p. 12, including the 1000 - d_anat of Eq. A4 and the + a_P50 of Eq. A3). All of these are coded as printed in `coronary_network/model.py` and `table1_geometry/model.py`. The corrected variants declare their corrections, and the printed models are kept beside them.
- Fig. 12 (p. 13) confirms the existing questions `q_a3_sign` (a P50 minimum near 83 mmHg at about 100 um) and `q_a4_x0y0` (y0 peaks at 0.063 near 140 um). It also confirms the mmHg/um reading of S_P50 (the A3 line falls from 109 to about 80 mmHg at 450 um).

## Changes
- `P_in_design` (p. 2): added `from_source: ref-5`. The sentence that gives 90 and 30 mmHg ends with "(5)", and the record had the attribution only on `P_out9_design`.

## Disagreements and new doubts (recorded as questions, nothing changed)
- `q_audit_tmax_alternative` (reading, p. 9): the paper's own alternative doubles Tmaxtop, sets d_m to 90%, and refits the pressure-Tone_myo relations. It reports an almost unchanged autoregulation curve. The variant `coronary_network_fig3a` doubles T*max without refitting, so it is not the paper's alternative. The variant is kept.
- `q_audit_eq5_p50` (possible_error, p. 4): Eq. 5 with an offset y0 contradicts the definition of P50 as the pressure where Tone_myo = 0.5. This has no effect on the runs, because y0 is about 0 with x0_y0 as printed.
- `S_p50`, `S_tau50` (p. 5): the first reader recorded the units in the form their equations need (mmHg/um, dyn/cm^2/um), not the printed um/mmHg and dyn^2 cm^-2 um. Both are covered by `q_unit_SP50` and `q_unit_Stau50`. The printed digits and signs are kept. I left this choice as it is, because the printed units would make Eqs. A3 and A6 dimensionally inconsistent.

## Not added
- No other numeric result printed from the models was found uncompared. The flow reserve "a little over a factor of 2" (p. 11), the 14% (p. 8) and "> 7 dyn/cm2" (p. 9) were left out by the first reader as having no definite model output or no verdict. I agree with that.
- Relations: the paper states no relation to a model in another record. Chilian 1986 (ref-1) is linked through `references.yaml` (`source: chilian1986`). Kassab 1993 and Spaan 1981 are not cited by this paper. The Ursino reference (ref-41, 1998 Microvasc Res) is a different paper from the corpus record `ursino1998`.
