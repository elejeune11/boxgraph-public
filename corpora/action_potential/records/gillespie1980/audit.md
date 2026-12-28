# Audit of gillespie1980

Second reading against the page images of all 19 pages. Date: 2026-12-23. No page was rendered and no figure was read.

## Checked, no transcription error found

- `data.yaml`: every printed value agrees with the page image in digits, sign, unit and page. This covers the legends of Figs. 1 to 14 (pp. 3-16), Table 1 (p. 16: thirteen tau_h with their temperature, V1 and gap) and the values in the text (pp. 2, 4, 6, 8, 9, 14, 17, 18). Values where the text layer is wrong or incomplete are entered as the page shows them: `tau_h_fig3B` (5.55), `dt_04` (0.4), `Ipk_fig4A_a` and `Ipk_fig4A_b` (387.0, 398.1), `Ipk_fig11_t1` (231.9), `tau_h_T1_d0` and `tau_h_T1_d5` (5.4 degC).
- Pulse programmes: holding, conditioning and test potentials and gaps agree with the insets of Figs. 2 to 10, 12 and 14 and with the legends of Figs. 9, 11 and 13. The gap is 2 msec in Fig. 8 and 5 msec in Fig. 7 in both inset and text (p. 8).
- Models: `exp_decay` (pp. 6, 9), `exp_decay_fig8` (p. 10, with the plus signs as printed), `recovery_exp` (p. 16), `regression_decay`, `bracketed_ratio` (pp. 13-14), `tail_half_decay` (p. 9) and `m_rise` (p. 18) are the equations or words of the page. The minus signs are only in the variant `exp_decay_fig8_minus`. `hh_tau_h`, `hh_two_pulse` and `hh_two_pulse_rs` follow p. 6 and the legends of Figs. 3, 4 and 8; the 1952 rates are not printed here, and I checked their form from knowledge of the 1952 paper, not against its page.
- `added.yaml`: the rest potentials, the Q10 of m and the undivided h rates of Fig. 8 are not stated in the paper, and each has a basis and alternatives. No other unstated input was found for the models as written.
- Trial runs of `hh_two_pulse` and `hh_two_pulse_rs` at the inputs of Figs. 4B and 8 bear out what `q_current_scale`, `q_q10_m` and `q_rounding_band` say of the currents and the times to peak.
- `references.yaml`: the twenty entries agree with p. 19.

## Changes

- Nothing was corrected and nothing deleted.
- Added the model `peak_ratio` (p. 7), seven runs `run_ratio_*` and the comparisons `cmp_ratio_4B`, `cmp_ratio_8A`, `cmp_ratio_8B` and `cmp_ratio_4A` (pp. 5, 7, 10). The increase of the peak in Fig. 4 is a result the paper claims, and as a ratio it does not depend on the unexplained scale of the currents. The paper prints no ratio, so both sides are runs and these comparisons get no verdict. They use the quantity `peak_current_ratio`, which was declared but unused.
- Added `delay_limit_fig2` ("< 100" usec, p. 3), `delay_limit_fig14` ("< 200" usec, p. 17) and `apparent_delay_fig2` ("200 to 300" usec without a gap, p. 4), with the quantity `apparent_onset_delay`. Only the general 50-100 usec limit was entered before.
- Added the question `q_fig11_50us` (pp. 12-13): the decrease at 50 usec in Fig. 11 is about as large as the drift between successive controls.
- Added the question `q_divisor_intact_axon` (pp. 6, 15, 16): the intact and perfused axons of Table 1 do not show the factor of 3 used for internal fluoride.
- Added the question `q_V_Na_low_sodium` (pp. 4, 5, 10): V_Na of the calculations has no stated basis and is not tied to a sodium concentration.
- Added the question `q_fig8_three_times_rs` (p. 8): a third calculation is reported in words only, so it is not compared.
- `source.yaml`: the notes now explain the new validator warnings and point to this file.

## Disagreements

- None with a judgement of the first reader.

## For the figure job

- Fig. 5D (p. 6) plots the calculated time to peak at zero conditioning duration, which Fig. 4B's legend prints as 1.33 msec (`tpk_fig4B_a`). A calibrated reading would show whether the two agree; `q_fig5C_scale` finds that the currents do not.
