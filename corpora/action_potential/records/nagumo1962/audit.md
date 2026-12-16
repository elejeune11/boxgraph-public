# Audit of nagumo1962

Second, independent reading against the page images (pp. 1-10). Figures were not rendered or
digitized; the legends of Figs. 13-14 were looked at in the existing page image only.

## Checked, no change

- `gNa_printed`, `gK_printed`, `gL_printed`, `VNa_printed`, `VK_printed`, `VL_printed` (p. 1): match the image (120, 36, 0.3 mmho/cm^2; -115, 12, -10.5989 mV). The OCR "VNa = - 15" is a dropped digit; -115 is recorded correctly.
- `leak_rest_eq1` (p. 1, Eq. 1): rate constants and signs match the printed Eq. 1 exactly; the steady-state condition I = 0, dV/dt = 0 at V = 0 is coded correctly.
- `mu_case`, `eps_case`, `beta_stable_text` ("≐ 0.44488"), `beta_unstable_text` ("≐ 0.938") (p. 6): match the image, approximate sign included.
- `beta_stable_fig13` (p. 7): the legend of curve 5 prints "β = 0.44488" plainly; correct. The caption itself has "β ≐ 0.44488".
- `beta_unstable_fig14` (p. 7): the legend of curve 5 is smudged but reads "β = 0.938"; kept as plain. The caption has "β ≐ 0.938".
- `mu_merge_printed`, `eps_fig15` (p. 6; Fig. 15 caption p. 7): match.
- `asymptotic_wave_eq25` (pp. 5-6, Eqs. 25-29): the ODE β ξ''' − ξ'' − μ(1 − ξ + εξ²)ξ' − ξ = 0, β = θ^-2, H(λ) = βλ³ − λ² − μλ − 1, and the start ξ = Δ, λ0Δ, λ0²Δ all match the printed equations; I also checked that Eq. 25 follows from Eq. 22 under τ = t − x/θ.
- `branch_merge_eq25` (p. 6): its scope is a first-reader choice; no change.
- `added.yaml` is empty; the unstated numerical inputs (Δ, brackets, escape thresholds, tolerances) are run settings, covered by `q_delta`, `q_bracket_unstable` and refinements. No disagreement.
- No transcription error was found in any datum or model.

## Added

- Data `beta_trial_fig13_c1`..`c4`, `beta_trial_fig14_c1`, `beta_trial_fig14_c3` (p. 7, legends of Figs. 13, 14): the paper's trial betas, two of which the runs use as bracket ends; each note gives the curve's fate (read by eye). Fig. 14 curves 2 ("0.?14") and 4 ("0.93?", 7 or 2) are left out because a digit is illegible.
- Data `mu_pde`, `eps_pde` (p. 4), `t0_fig8`, `z0_fig8`, `t0_fig9`, `z0_fig9`, `t0_fig10`, `z0_fig10` (p. 5): inputs of the boundary-value simulations (Eqs. 23-24), with quantities `stimulus_duration_dimensionless` and `stimulus_height_dimensionless`.
- Data for the circuit constants: `L_fig16`, `R_fig16`, `r_fig16`, `E0_fig16`, `C_fig16` (p. 7); `C_fig18_text` (p. 6); `L_fig19`, `l_fig19`, `R_fig19`, `r_fig19`, `E0_fig19`, `C_fig19` (p. 8); `C_fig20` ("≈ 20" pF; the caption prints ≐) (p. 8); `L_fig21`, `M_fig21`, `R_fig21`, `l_fig21`, `r_fig21`, `E0_fig21`, `C_fig21` (p. 9). Quantities `series_inductance`, `coupling_inductance`, `mutual_inductance`, `series_resistance`, `coupling_resistance`, `bias_voltage` and `stage_capacitance` were added.
- Measured pulses of the experiments: `width_in_fig17a` (6 us), `width_in_fig17b` (32 us) (p. 7); `height_in_fig19a` (30 mV), `height_in_fig19b` (380 mV), `height_out_fig19` (150 mV), `width_in_fig20a` (5 us), `width_in_fig20b` (30 us), `width_out_fig20` (10 us) (p. 8). No model in the record predicts them (tunnel-diode constants unprinted, `q_circuit_constants`). They are recorded so that other models can be checked against them.
- Question `q_fig13_trial_fates` (unexplained_difference, p. 7): Fig. 13 draws 0.44487 escaping upward and 0.44490 downward, so the paper's root is in (0.44488, 0.44490). The record's root, 0.44260, is below a trial value the paper draws escaping upward. The two integrations therefore differ in the fate of individual trajectories, not only in the rounding.
- Question `q_fig14_trial_fates` (reading, p. 7): Fig. 14 brackets the unstable root between curve 4 (0.93?, downward) and 0.938 (upward). If curve 4 is 0.937, the computed 0.93707 lies inside the paper's own bracket, and the miss against 0.938 is down to the printed rounding. This adds to `q_bracket_unstable` without contradicting it.

## Not added

- The β0(μ) formula and the claim about the other roots of Eq. 28 (p. 6): no number is printed from them.
- Eq. 30 (velocity of the circuit, p. 6): it needs ρ, K, e0, which are not printed (already in `q_circuit_constants`).

Validator: `nagumo1962: SOUND (0 errors, 0 warnings)`.
