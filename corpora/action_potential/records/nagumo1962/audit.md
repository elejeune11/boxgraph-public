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

## Re-read with the revised guide

Second audit of the whole record against the page images (pp. 1-10), then a re-read for the new fields.
No figure was rendered or read; `figures.yaml`, `readings.json`, `relations.yaml`, `validations.yaml` and
`cited.yaml` were not touched. Nothing was deleted or renamed.

### Audit: checked, no change

- Every printed datum of `data.yaml` was checked again against its page image (pp. 1, 4-9): digits, sign, unit and page all match. `VNa_printed` is -115 on the image (the OCR drops a digit); `C_fig20` carries the approximate sign as printed. No transcription error found.
- Models against the printed equations: `leak_rest_eq1` (Eq. 1, p. 1), `bvp_rest_eq2` (Eq. 2, p. 2), `bvp_line_eq23` and `boundary_input_eq24` (Eqs. 23-24, p. 4), `asymptotic_wave_eq25`, `trajectory_eq29`, `wave_branches_eq25`, `branch_merge_eq25` (Eqs. 25-29, pp. 5-6): symbols, signs and factors as printed. No change.
- Fig. 14 legend, curve 4 (p. 7): it reads "0.937" to me on the page image, which agrees with the reading `q_fig14_trial_fates` already treats as the likely one. It is still not entered as a datum, since the first audit could not tell 7 from 2. No change.
- Printed numbers not compared, checked again: "nine stages" (p. 6) and "forty stages ... and five stages of the S junction" (p. 8) are counts of circuit stages, not results of a model. Not added.

### Conventions

- `membrane_potential_displacement`, `na_equilibrium_displacement`, `k_equilibrium_displacement`, `leak_equilibrium_displacement` (pp. 1, 10): `convention: {sign: -1, reference: relative, relative_to: resting_potential_added}`. The paper says "difference from resting potential, depolarization negative" (p. 1) and V = E - E_R, V_Na = E_Na - E_R, V_K = E_K - E_R, V_L = E_L - E_R (p. 10). Printed values unchanged.
- `resting_potential` (new quantity, canonical `resting_potential`, `convention: {sign: 1, reference: absolute}`) and `resting_potential_added` in `added.yaml` (-60 mV, alternatives -55, -65, -70, -75) (p. 10): the paper never prints E_R, so the reference is an added input, the same value the hodgkin1952d record takes. No run uses it. Question `q_resting_reference` (unstated_input).
- `bvp_J`, `bvp_u`, `bvp_w` (p. 2): no convention declared. The paper gives the sign of the H-H current I ("inward current positive", p. 1) but not of J, u or w, which only "correspond to" I, (V, m) and (h, n). Question `q_bvp_J_sign` (reading). The record holds no datum of the current I.
- `bias_voltage`, `circuit_pulse_height_input`, `circuit_pulse_height_output` (pp. 7-9): circuit voltages, not membrane potentials; printed as magnitudes with no polarity stated. No convention declared.

### Registry

- `quantities.yaml`: `canonical_none` with its reason added to the 31 quantities the validator listed as unmapped (the dimensionless BVP and line quantities, the circuit components and pulses, and V_Na, V_K, V_L, which the registry says it does not map for the 1952 displacement convention). The three `canonical` mappings that existed are kept.

### Conditions

- `width_in_fig17a`, `width_in_fig17b` (p. 7): `conditions` added with the circuit constants of the Fig. 16 caption (L 4 mH, R 70 ohm, r 500 ohm, E0 100 mV, C 0.01 uF).
- `height_out_fig19`, `height_in_fig19a`, `height_in_fig19b` (p. 8): `conditions` with the constants of the Fig. 19 caption (L = l = 4 mH, R 115 ohm, r 200 ohm, E0 150 mV, C 0.05 uF).
- `width_out_fig20`, `width_in_fig20a`, `width_in_fig20b` (p. 8): the same with C "≈ 20 pF", as the Fig. 20 caption says ("other constants are the same as those in Fig. 19").

### Ranges and referents

- `bvp_rest_eq2`, input `b` (p. 2): `range` from the paper's condition 1 > b > 0 (conditions 3), with new data `b_lower_bound` ("0") and `b_upper_bound` ("1") and new quantity `bvp_constant_bound`. Kind `physical_limit` is the nearest the schema has for a condition of the model; `q_bounds_strict` (bookkeeping) says so.
- `bvp_line_eq23`, inputs `mu` and `eps` (p. 4): `referent` with Eq. 21's definitions (mu = c(a^2 - 1), epsilon = (a^2 - 1)/(4a^2)) and `known: assumed` ("We chose mu = 10, epsilon = 0.1").
- Epsilon's printed condition 3/16 > epsilon > 0 (Eqs. 22-23, p. 4) is not a `range`: the validator cannot read the fraction "3/16" as a printed value, and writing 0.1875 would not be as printed. It is named in the referent's note and in `q_bounds_strict`. No range for `mu` (only mu > 0 is printed) or for `a` (its lower end depends on b).
- The inputs of `leak_rest_eq1` (p. 1): no referent or range; the paper lists the H-H constants without saying how they are known or what values they may take.

### Printed constants in model code

- `leak_rest_eq1` (p. 1): the validator's warning (the code holds 20 and 30, which the record prints as `C_fig20`, `z0_fig9`, `height_in_fig19a`, `width_in_fig20b`) is a match by chance. In the code they are the 20 of alpha_h = 0.07 exp(V/20) and the 30 of beta_h in Eq. 1. Feeding the model from those data would be wrong, so `model.py` is unchanged and the warning stays. Question `q_code_constants_leak_rest` (bookkeeping). No `model.py` was edited in this pass.

### Fields the paper gives nothing for

- `stat`, `n`, `spread`: nothing. The measured pulse widths and heights (Figs. 17, 19, 20) are single values read from oscilloscope records, with no mean, number of trials or spread printed.
- `specimen`: nothing. The paper names no preparation; its circuits are told apart by their constants, now in `conditions`.
- `scheme`: nothing. No model of the record is a set of states joined by rates; `leak_rest_eq1` uses only the steady states of m, h and n at V = 0.
- `fitted_to`: nothing. The paper fits no value to data.

### Disagreements

- None with the first reader's or the first audit's judgements.

Validator: `nagumo1962: SOUND (0 errors, 2 warnings)`. The two warnings are `bvp_rest_eq2: never run` (a helper model for the stated relation with fitzhugh1961; the paper prints no a, b or J to run it on) and the chance match in `leak_rest_eq1` described above.

## Third reading (independent audit)

All ten page images were read again against the record. No figure was rendered or read; `figures.yaml`,
`readings.json`, `validations.yaml` and `cited.yaml` were not touched. Nothing was deleted or renamed, and
no printed value or existing `model.py` was changed.

### Checked, no change

- p. 1: `gNa_printed` 120, `gK_printed` 36, `gL_printed` 0.3 (mmho/cm^2), `VNa_printed` -115, `VK_printed` 12, `VL_printed` -10.5989 (mV) match the image (the text file drops a digit of -115; the record has the image's value). `leak_rest_eq1` has the six rate functions of Eq. 1 with the printed numbers and signs.
- p. 2: `bvp_rest_eq2` is Eq. 2 at du/dt = dw/dt = 0, signs as printed; `b_lower_bound` 0 and `b_upper_bound` 1 are conditions (3).
- p. 4: `mu_pde` 10, `eps_pde` 0.1; `bvp_line_eq23` and `boundary_input_eq24` are Eqs. 23-24 as printed. I also checked that Eq. 22 follows from Eq. 19 under the substitutions of Eq. 21, so the model's equation is consistent with the paper's derivation.
- p. 5: `t0_fig8`/`z0_fig8` 3.0/5.0, `t0_fig9`/`z0_fig9` 1.0/20.0, `t0_fig10`/`z0_fig10` 3.0/3.0; the curve labels `x_fig8_*` (0.2, 0.8, 2.8), `x_fig9_*` (0.2, 0.8), `x_fig10_*` (0.2, 0.4, 1.0) match the figures' labels.
- p. 6: `mu_case` 3.0, `eps_case` 0.1, `beta_stable_text` "≈ 0.44488", `beta_unstable_text` "≈ 0.938", `eps_fig15` 0.1, `mu_merge_printed` 2, `C_fig18_text` 0.05 uF; `asymptotic_wave_eq25`, `trajectory_eq29`, `wave_branches_eq25`, `branch_merge_eq25` use Eqs. 25, 26, 28, 29 as printed.
- p. 7: Fig. 13 legend 0.437, 0.4457, 0.44487, 0.44490, 0.44488; Fig. 14 legend 1.01, 0.944, 0.938 (`beta_trial_*`, `beta_stable_fig13`, `beta_unstable_fig14`); Fig. 16 caption 4 mH, 70 ohm, 500 ohm, 100 mV, 0.01 uF; Fig. 17 caption 6 and 32 us. All match.
- p. 8: Fig. 19 caption (4 mH, 115 ohm, 200 ohm, 150 mV, 0.05 uF; 150, 30, 380 mV) and Fig. 20 caption ("≈ 20" pF; 10, 5, 30 us) match.
- p. 9: Fig. 21 caption (`L_fig21` 358 mH, `M_fig21` 355 mH, `R_fig21` 70 ohm, `l_fig21` 4 mH, `r_fig21` 70 ohm, `E0_fig21` 70 mV, `C_fig21` 0.01 uF) matches.
- p. 10: the Appendix prints no number; V = E - E_R and its companions are as the conventions say.
- No transcription error was found in any datum or model.

### Added

- Models `beta0_printed`, `beta0_powers` (variant) and `other_roots_real_eq28` (p. 6, text and unnumbered equation after Eq. 28), quantity `real_root_boundary_beta`, runs `run_beta0_eq28_mu3`, `run_beta0_printed_mu3`, `run_beta0_powers_mu3`, `run_beta0_eq28_mu10`, `run_beta0_printed_mu10`, `run_beta0_powers_mu10`, relations `rel_beta0_printed_eq28` (stated) and `rel_beta0_powers_eq28` (proposed), refinement `ref_beta0_imag_tol`, question `q_beta0_formula` (possible_error). The earlier audits left the beta0(mu) formula out because no number is printed from it. It is a printed equation that the paper says follows from Eq. 28, and it does not: the printed (1/27)(2 mu^2 - 9 mu + 2 sqrt(mu^4 - 9 mu^3 + 27 mu^2 - 27)) is not where the other two roots of Eq. 28 turn complex; the form with 2 mu^3 and mu^6 - 9 mu^4 is (it is the root of the discriminant of Eq. 28). Run directly, the corrected form and the boundary found from Eq. 28 agree to 12 digits at mu = 2.1, 2.5, 3, 5 and 10, and the printed form is 5 to 17 times smaller. The image and the text file agree on the printed powers. The printed formula is kept as its own model; the correction is a variant. No comparison could be entered (the paper prints no value of beta0), so the test is the pair of relations; `boxgraph relations` could not be run in this session, so their status is for the build to report.
- Question `q_temperature_eq1` (unstated_input, pp. 1, 10): no temperature is printed for Eq. 1.
- Question `q_eq4_constants` (bookkeeping, p. 2): the 36 and 1/2 of Eq. 4 are not data, and why.

### Disagreements

- None with the first reader's judgements. One remark on `mu_merge_printed` (p. 6), not a disagreement: both printed forms of beta0 vanish at mu = 2, the same mu at which the paper expects the two waveforms to coincide; the paper does not say the expectation comes from there, so nothing is recorded beyond `q_mu_merge`.

## Repairs for cross-record comparison

Each point of the repair notes was checked against the source.

### For every record

1. Registry mapping.
   - Every quantity already had `canonical` or `canonical_none`. Checked against the registry's ten new entries: none is a quantity of this record. The paper measures no gating time constant, conductance time course, delay, firing frequency, spike count or class.
   - `time_dimensionless`, `travelling_time_tau` (pp. 4-5): `canonical_none` reworded. It said the registry has no time axis; the registry now has `time`, of dimension [time]. These two are the dimensionless t of Eq. 22 and tau of Eq. 25, and the constants that would convert them (rho, K, e0) are not printed (`q_circuit_constants`), so they stay unmapped.
   - `na_equilibrium_displacement`, `k_equilibrium_displacement`, `leak_equilibrium_displacement` (pp. 1, 10): left `canonical_none`. They are displacements from rest, which the registry says it does not map to its absolute reversal potentials. Their `convention` (sign -1, relative to `resting_potential_added`) is declared.
   - `circuit_pulse_width_input`, `circuit_pulse_width_output`, `bias_voltage`, the pulse heights (pp. 7-8): left `canonical_none`: voltages and times of the tunnel-diode line, not of a membrane.
   - Conventions: the two mapped quantities whose sign or zero matters (`membrane_potential_displacement`, `resting_potential`) already declare theirs. No change.
   - No class labels: the paper prints none (it speaks of a threshold, not of classes of excitability).
2. Conditions on the datum.
   - `height_out_fig19`, `width_out_fig20` (p. 8): condition `line_stage: "9"` added (new quantity `line_stage`, `canonical_none`). The stage was only in the notes. The captions print it in words ("ninth"); `q_stage_condition` (bookkeeping) says so and says why the two input pulses of each output stay in the note.
   - The other measured data (`width_in_fig17a/b`, `height_in_fig19a/b`, `width_in_fig20a/b`, pp. 7-8) already carry their circuit constants as conditions. The paper prints no temperature, solution or specimen for anything, so none is added.
   - The predicted data (betas, trial betas, figure curves, pp. 5-7) already carry mu, epsilon, t0, z0 and x as conditions.
3. Model inputs.
   - No model holds a condition the registry requires as a fixed number. `leak_rest_eq1` fixes V = 0, which is the definition of rest in the paper's V, not a condition of a measurement, and outputs V_L, for which the registry requires nothing. The paper prints no temperature for Eq. 1 (`q_temperature_eq1`), so there is no printed value to declare as an input; none was invented. No `model.py` of the earlier readings was edited.

### Found when the matrix was repaired

- Roles: no model of the record reduces a measurement (none takes the circuit pulses as input), so none is changed to `processing` or `fit`. `bvp_rest_eq2`, `boundary_input_eq24` and the wave models compute from the paper's equations; the new beta0 models likewise.
- Two inputs of one canonical quantity: no model has them. The only mapped inputs are gNa, gK and gL of `leak_rest_eq1`, three different canonical quantities.
- The points for particular records name other records; none names nagumo1962.

Validator: `nagumo1962: SOUND (0 errors, 2 warnings)`, the same two warnings as before (`bvp_rest_eq2: never run`; the chance match of 20 and 30 in `leak_rest_eq1`).
