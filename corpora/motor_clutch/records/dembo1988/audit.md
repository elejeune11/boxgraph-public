# Audit of dembo1988 (second reading, 2026-11-26)

Checked against the page images: every datum in `data.yaml`, the equations of every model
(Eqs. 17b-19, 26, 29-30, 31-34, 35-36, A1-A2), the added inputs and the open questions.

## Checked, no change

- Table 1 (p. 13): `bz_table1`, `atotal_table1_low/high`, `kappa_table1_low/high`, `mb_table1_low/high` match the page (10^9-10^12 cm^-2, 0.01-10 dyn/cm, 10^-12-10^-13 erg, 4.1 x 10^-14 erg).
- Figure captions: `beta_fig2` 1.68 x 10^-4, `keq_fig2`, `fk_fig2`, `tension_fig2_*` (p. 14); `fk_fig3` -0.05 (p. 14, also Fig. 3 caption p. 15); `beta_fig4` 1.68 x 10^-5, `keq_fig4` 100 (p. 16); `beta_fig7` 1.68 x 10^-6, `keq_*` (p. 21); `beta_fig8` 1.68 x 10^-2 (p. 21); `beta_fig9` 1.68 x 10^-4, `fk_fig9` 0.05 (p. 22). All match the images.
- `theta_fig8` (p. 21): the image reads as 4/5 pi at the page resolution; I could not enlarge it in this job, so the existing `q_theta_fig8` stands.
- `yhat_catch`, `tau0_catch` (p. 19); `p0_fit`, `p0_ci90`, `p1_fit`, `p1_ci90`, `p2_fit`, `p2_ci90`, `p2_ci90_upper` (p. 24: "(0 to 4.6 x 10²)", positive exponent on the image); `tcrit_granulocyte`, `fk_bound_printed` (p. 25); `w_lectin` (p. 26, 10^-4 on the image); `kadsorp_dba` 0.9 x 10^-4 cm, `amplitude_low/high`, `keq_adsorption` (p. 27): all match the images.
- Models `rates_eq18_19` (p. 8), `rates_A1_A2` (p. 28), `tcrit_eq26` and `surface_energy_eq26` (p. 10), `beta_eq30b` (p. 13), `lifetime_eq19_nondim` (Eq. 19 with 29c and 30c, pp. 8, 12-13), `vpl_eq34` (Eqs. 31-34, pp. 19-20), `vgran_eq36` and `tcrit_from_p0` (p. 23), `fk_bound_from_p2` (p. 25), `keq_from_adsorption` (p. 27) are the equations as printed: symbols, signs and factors agree. I found no transcription error to correct.
- Added inputs `eta_blood_added`, `d_granulocyte_added`, `d_venule_added` (needed only by `run_tcrit_granulocyte`, p. 25): each has a basis and two alternatives. No disagreement.
- Existing questions (`q_catch_lifetime_universe`, `q_w_lectin_exponent`, `q_p2_interval_exponent`, `q_p1_interval`, `q_tcrit_from_p1`, `q_beta_much_less_than_one`, `q_q3_remainder`, `q_lectin_eq24`) are supported by the page images. I checked one by hand: with F_kappa = -0.05 and Yhat = 28.5, Eq. 19 gives tau = 1 ns x e^20.3, about 0.7 s (p. 19).

## Added

- `v_zero_at_tcrit` (data, p. 10): the paper's exact statement that V_pl is zero at the critical tension (T_fx = 1), the premise of Eq. 26.
- `cmp_eq34_zero_at_tcrit` (comparison, p. 10): Eq. 34 at Fig. 2's parameters with T_fx = 1 (existing run `run_eq34_fig2_T10`) against that zero. This is a consistency check of the empirical formula against the paper's exact result.
- `q_eq34_catch_scope` (question, kind reading, pp. 15, 20): Eq. 34 was tested only for 0 <= F_kappa <= 0.05. For catch-bonds above the critical tension it gives a positive velocity where the paper says the velocity is zero, so it should not be applied to Figs. 3 and 6.

## Not added (judgement left as it was)

- The "factor of 10^4" discrepancy (p. 27) is a bare order of magnitude that would get no verdict. The "1 % of bound lectin" remark (p. 27) and the critical tensions of Mohandas et al. and Evans & Buxbaum (p. 25) feed no model. The first reader left these out and I agree.
- The relations in `relations.yaml` are `proposed` links to bell1978 and bangasser2013. The first reader chose them, and I did not change them.
