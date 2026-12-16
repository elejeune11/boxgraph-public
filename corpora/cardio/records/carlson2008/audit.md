# Audit of carlson2008

Second, independent reading of all 8 pages against the page images (2026-12-02).

## Checked, no change

- Table 1 (p. 2): all 22 parameter values (`LA_*`, `SA_*`: Cmyo, Cshear, Cmeta, C'tone, C''tone, Cpass, C'pass, Cact, C'act, C''act, D0) match the image: digits, signs (C'tone -2.22 and -0.53) and units. Thousands separators were dropped as the source notes say.
- `P_D0` (p. 2), the control state `P_control`, `dP_artery`, `dP_LA`, `dP_SA`, `dP_capillary`, `tau_control_arterial`, `tau_control_venous`, `A_control` (p. 3): all match.
- Fig. 1 flows `Q_noflow`, `Q_20`, `Q_40`, `Q_60` and the Fig. 2B activations `A_fig2b_*` (p. 4): match the labels and caption.
- Table 3 (p. 5): all 14 factors and both pressure ratios match, and so do the text, abstract and discussion repeats (`txt_*` pp. 3-4, `abs_*` p. 1, `disc_meta_130_80` p. 7).
- Where the paper says each parameter comes from (`from_source` ref-33, ref-6, ref-3, ref-1, ref-27; p. 3) agrees with the text.
- Models: `passive_diameter_eq2` (Eq. 2 with Laplace), `vessel_myo_shear_eq6` (Eqs. 1-4 and 6, with `+ C'tone` as printed in Eq. 6), `control_state` and both network models (Eq. 7 `Stone = Cmyo T - Cshear tau - Cmeta S_CR + C''tone`, as printed) match the printed equations in symbols, signs and factors. The deactivation rules (hold tension, shear stress or S_CR at control, p. 3) are as stated.
- `q_fig1_not_reproduced` (p. 4): confirmed independently. With the printed LA parameters, Eqs. 1-4 and 6 at Q = 0 have a single non-trivial equilibrium near 54-57 um at every pressure from 40 to 120 mmHg (the other root is near zero). The miss therefore does not come from the model landing on the wrong branch. With Eq. 5's sign (+2.22 inside Stone) the diameter is smaller still (27-55 um).
- `q_control_flow_unit`, `q_cmeta_unit`, `q_ctone_sign`: the printed text is as the questions quote it (pp. 2-3).

## Changes

- Added datum `abs_const_130_80` (p. 1, abstract): "a fivefold increase in blood flow" with A held at 0.5. It was printed but not recorded, and is entered as `"~5"` (approximate, so no verdict). Added comparison `cmp_abs_const` (consistency with `t3_const_130_80`).
- Added question `q_audit_fig2a_unread` (kind `reading`, p. 4). The passive, Myo and Myo + shear curves of Fig. 2A and Fig. 4 are model predictions that the record's network models can already produce, but they are unread and uncompared beyond the Table 3 ratios. This is left to the figure job; I did not change the first reader's scope.
- Added question `q_audit_sa_cpass_source` (kind `reading`, p. 3). The statement that Cpass and C'pass come from Ref. 3 is not limited to the large arteriole, but only `LA_Cpass`/`LA_Cpass1` carry `from_source: ref-3`. The source of `SA_Cpass`/`SA_Cpass1` is ambiguous. I did not change the data.

## Disagreements and notes, not changed

- No transcription errors were found in `data.yaml` or in the models.
- Not recorded by the first reader, and left so (a scope choice): the oxygen demand 8.28 and the 6.3-8.3 range of Ref. 28 (p. 3), which feed only the metabolic model of Ref. 1; and the shear-stress figures 4 and 10-50 dyn/cm2 in the Discussion (p. 5), which are about other data and are not model results.
- `relations.yaml` stays empty. The paper contrasts its model with Cornelissen et al. 2002 (Ref. 4, in this corpus as `cornelissen2002`) and Liao and Kuo (Ref. 20) on p. 5: those models use pressure rather than wall tension, and shear responses saturated at 4 dyn/cm2. It states no `same_as`, `reduces_to` or `derived_from` relation to them. `ursino1998` in this corpus is a different Ursino paper from Ref. 34 (Ursino and Lodi 1998).
- The remaining validator warnings (`LA_Ctone2`, `SA_Ctone2` and the four metabolic 150:50 factors) are covered by `q_metabolic_unstated`. C''tone depends on the control S_CR of Ref. 1 and is checked only indirectly through the Fig. 3 terms in `control_state`.
