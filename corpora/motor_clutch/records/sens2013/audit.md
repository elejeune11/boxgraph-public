# Audit of sens2013 (second reading, 2026-11-29)

All values and equations were checked against the page images (pp. 2-6). The audit found no
transcription errors, so no value or model was changed.

## Values checked, no change
- `fstar_p6`, `kon_p6`, `koff0_p6`, `kb_p6`, `vbeta_p6`, `vstar_p6`, `L_p6`, `spacing_p6`, `N_p6`, `Fmax_p6`,
  `K_trap_p6`, `stiffness_ratio_p6` (2 × 10^-3: the exponent is -3 on the image), `a_p6`, `E_sense_p6` (p. 6):
  digits, units and page agree with the image.
- `overestimate_p3` (p. 3), `ron_fig2` (p. 3), `ron_fig3`, `ron_fig3b_1`, `ron_fig3b_01` (p. 4): agree.

## Models checked, no change
- `friction_eq2` (Eq. 2, p. 2), `ron_eq3`, `vbeta_eq3` (Eq. 3, p. 2), `fmax_vstar_eq4` (Eq. 4, p. 2): match the
  printed forms. The audit also confirmed by hand that Eq. 4 is the exact maximum of Eq. 2
  ((L-1)e^(L-1) = r_on/e with L = log r).
- `friction_eq6` (Eq. 6, p. 2): matches as printed. The audit checked that p_u, p_b(f) and <F> solve Eq. 5
  and the normalization. The f-versus-f/f* notation is now recorded as `q_eq6_force_units`.
- `stability_eq8` (Eq. 8, p. 3) and `stability_eq7_hopf` (Eq. 7, p. 3): match the printed forms (signs,
  the factor r_on/(r_on + r0), F = N f* n (v/v_beta)/r).
- `linker_number`, `stiffness_ratio`, `sensing_modulus` (p. 6), `overestimate_factor`, `eq2_numeric_max`,
  `eq6_numeric_max` (p. 3): match the text.

## Printed claims checked, nothing added
- p. 3: "the limit of a very soft puller (K → 0) is unstable ... when v0 > v*". The numerator of Eq. 8 changes
  sign at r0(log r0 - 1) = r_on, which is the same condition as v0 = v* in Eq. 4. The two statements agree.
- p. 6: "one expects to observe stick-slip for pulling velocities ≳ v*" at K/(N k_b) = 2 × 10^-3. With r_on = 10,
  Eq. 8 gives an onset at v0/v_beta ≈ 18.5-19 (v*/v_beta = 18.6 from Eq. 4). The claim agrees. It prints no
  number, so there is no comparison.
- Eq. 13 (p. 5): E* = (k_b/a) v*/(v0 - v*) follows from v~0' = v~* and v~0' = v~0 Ea/(k_b + Ea). The approximate
  form uses v* ≃ v_beta r_on; this is already raised in `q_vstar_order_ron`. It prints no number.
- Unstated inputs: `added.yaml` is empty. Every run uses printed values or values computed from them
  (r_on = k_on/k_off^0 = 10). The audit agrees that no input is missing.

## Questions added
- `q_fig1_crossref` (possible_error, p. 3): the text says "As shown in fig. 1" for the Eq. 6 / simulation
  agreement; this is Fig. 2.
- `q_p6_logN` (possible_error, p. 6): the printed reduction EL/(k_b' N log N) = (1/(ρa))(1 + Ea/k_b) is missing a
  factor 1/log N, given N = Lρ and Eq. 11.
- `q_eq6_force_units` (reading, p. 2): the <F> integral in Eq. 6 writes f where f/f* is meant.

## Disagreements with the first reading
- None that change a value or a model. A minor point, left as it is: `q_vstar_order_ron` is of kind
  `overstated_claim`. The paper itself says only "of order r_on" on p. 5, and it is the use of v~* ≃ r_on in
  Eq. 13 that is loose. This is a judgement call, so no question was added.
