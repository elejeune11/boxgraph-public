# Audit of armstrong1977

Second reading against the page images (pp. 1, 3-6, 9, 11, 13, 16-18, 20-23). Date: 2026-12-10.

## Checked, no change needed

- Table V A, B, C (p. 18): every value in `data.yaml` (`tauh_*`, `tauoffon_*`, `tauhrec_*`, `tauQ_*`, `tauoff_*`, `tau1_*`, `tau2_*`) matches the page image, with its potential, experiment, temperature (8 degC; 5 degC for AU176A and JL215A) and the ditto marks.
- Table II B (p. 5): `If_*`, `tauf_*`, `Is_*`, `taus_*` for SE135C, AU216A, SE016C and SE046A match, with their pulse potentials.
- Table III (p. 13): `offon_table3`, all ten ratios and pulse potentials match; `offon_excess_printed` (19%) and `offon_sd_printed` (15%) match.
- Text values: `tauhrec_m150_text` and `tauoff_fig7a_text` (p. 9), `Q_min_fig6_text` (p. 9), `INa_min_fig6_text`, `immobilized_fraction` (p. 6), `tau_fig8_text` and `tauh_fig8_axon` (p. 11), `INa_noninact_discussion` and `free_charge_printed` (p. 16), `fast_fraction_printed` (p. 17), `g_single_channel` (p. 20: the image shows 10^-11 S), `tauh_m40_noise`, `fc_HH_printed`, `tau_gate_present_*`, `fc_present_*` (p. 23). All match.
- Models: the identity models (`immobilization_tracks_inactivation`, `charge_recovery_tracks_recovery`, `slow_off_tracks_recovery`), `corner_frequency` (1000/(2 pi tau[ms]) Hz), `fast_charge_fraction` (amplitude x time constant) and `offon_mean_sd` follow the words they cite. `free_charge_extrapolation` is marked reconstructed, as it should be. No added inputs are needed beyond what the questions already record. `added.yaml` is empty, and that is correct.

## Changes

- `state_diagram_fig12` (p. 22): the model's equation only described the microscopic-reversibility condition in words. I added the condition as printed: alpha1*gamma1*kappa1*beta0*delta2*lambda2 = kappa2*gamma2*alpha0*lambda1*delta1*beta1. The model is still not runnable.
- Added `tau1_AU176A` and `tau2_AU176A` (p. 18, Table V C), printed as the bounds "< 1.5" and "< 1" ms. The first reader mentioned them only in a note.
- Added `tauhrec_m140_text` (≈ 0.5 ms at -140 mV) and `tauh_0_text` (≈ 2.5 ms at 0 mV) (p. 11). Added the run `run_slowoff_text_m140` and the comparisons `cmp_slowoff_Se036A_m140` and `cmp_slowoff_AU216A_m140`, which set the text's value against the slow OFF time constants at -140 mV, as the paper does on p. 11.
- Added `inact_midpoint_fig6` (≈ -35 mV, pp. 6/9), the midpoint of the Fig. 6 (upper) inactivation curve, for cross-paper comparison with h_inf.
- Added Table IV (p. 17): all twelve tail time constants (`tauNa_tail_*`, `tauIg_tail_*`). The OCR reads "2o6" where the image shows 206. I also added the text's restatement on p. 16 (`tauNa_tail_text_*`, `tauIg_tail_text_*`) and six consistency comparisons (`cmp_tableIV_*`). I added the quantities `pulse_duration`, `sodium_tail_time_constant`, `gating_tail_time_constant` and `inactivation_midpoint_potential`.
- Added the question `q_table4_max_compared` (p. 16). It ties the existing `q_table4_text` (175/204 vs 171/224 us) to the new comparisons.

## Disagreements

- None that need a `reading` question. The first reader's scope choices (Table I, the Table II A ranges, the pronase rows and the K-current half-times on p. 11 are left out) are judgements and are left as they are.
