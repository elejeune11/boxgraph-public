# Audit of sens2020

A second, independent reading of the record against the page images, 2026-11-29. Figures were not
digitised (left to the figure job). I found no transcription errors, so nothing the first reader entered was
changed. Everything below was added.

## Checked, no change

- data.yaml, SI Table S1 (p. 11): every row was checked against the page image (digits, signs, powers of
  ten, units): kon_table, koff0_table, kb_table, fbstar_table, bond_spacing_table, a1_per_width_table,
  vp_table, a0_table, eta_table, ll_table, h_table, sigma_table, k_table, zeta_table, D_table, ksigma_table,
  L_table, tausigma_table, ron_table, vbeta_table, vpbar_table, rp_table, tension_scale_table, sigmabar_table,
  a1_table, a1bar_table, stiffness_scale_table, kbar_table, friction_scale_table, zetabar_table,
  eff_stiffness_scale_table, ksigmabar_table, tausigmabar_table and vmax_traction_gardel all match. The OCR
  "D = kζ" is D = k/ζ on the image, as the model has it.
- data.yaml, main text p. 3 (ron_main, vbeta_main, tension_scale_main, a1bar_main = "≃ 10^3",
  ksigmabar_main, vslip_main, vstick_main, vp_lower_main, vp_upper_main, fslip_density_main, v_at_fmax_main),
  p. 5 (zeta_main, D_main, period_main, decay_length_main, ron_fig4, a1bar_fig4, vpbar_fig4, kinf_fig4,
  zinf_fig4), p. 6 (vfront_main) and p. 18 (ron_figS6): all match.
- Models checked against the printed equations: force_velocity_eq3 (Eq. 3, p. 2; the derivative in `_dfdr` is
  right), stick_slip_range_eq6 (Eq. 6, p. 3), thresholds_eq10 (Eq. 10, p. 5), stationary_off_rate (p. 3),
  front_velocity_scale (p. 6), mechanical_diffusion (Eq. 8, p. 5), clutch_friction (p. 2),
  velocity_scale (p. 2), and the Table S1 definitions (Eq. S1, p. 11). substrate_force_max_s5 is the
  printed W(r_on), and the variant substrate_force_max_s5_wre is correct: log r* = 1 + W(r_on/e) gives
  f* = alpha_1 v_beta W(r_on/e) (p. 18).
- Eq. S3 (p. 12), which is not a model in the record: I checked it symbolically. Its alpha_1,0^* is the root of
  d f/d r = 0 for Eq. 3, and its r_on(r) is the root of the second-derivative condition. Both are consistent
  with Eq. 3. For r_on = 10 the stick-slip threshold is alpha_1 bar ≈ 222. This fed q_figS7_a1bar.
- Eq. 10 at the Fig. 4 parameters (r_p ≈ 29.6, alpha_1,0^* ≈ 336) gives k_inf ≈ 9.7 and zeta_inf ≈ 0.98,
  which agree with the caption (p. 5). The existing comparisons cover this.
- added.yaml: sigma_m_added and vfbar_added have a basis and real alternatives. I disagree with the first
  reader on sigma_m; that is recorded as a question (below), and the added value is unchanged.

## Added

- quantities.yaml: cell_crawling_velocity, front_rear_tension_difference and membrane_tension_dimensionless,
  for the data below.
- data.yaml, keratocyte_velocity_main and tension_difference_main (p. 5): the printed inputs ("v ≃ 0.1 µm/s",
  "20%") of the zeta ≃ 10 Pa.s/µm estimate that q_zeta_estimate refers to. Both are from ref-81.
- data.yaml, ron_fig5, a1bar_fig5, vpbar_fig5 and sigmambar_fig5 (p. 6, Fig. 5 caption).
- data.yaml, ron_figS7e, a1bar_figS7e, sigmabar_figS7e, vpbar_figS7e and a1bar_figS7d (p. 21, Fig. S7
  caption). These are recorded as printed.
- relations.yaml, rel_eq6_kzero_slip and rel_eq6_kzero_stick (p. 3). The paper states that for
  k_sigma bar -> 0, Eq. 6 means v_slip < v_p < v_stick. This is entered as stick_slip_range_eq6
  reduces_to force_velocity_eq3 with ksbar -> 0, with vp_lo ↔ v_slip and vp_hi ↔ v_stick. The validator
  does not report a relation verdict, and I could not run the relations command in this session, so the
  build will be the first to test them.
- questions.yaml, q_fig5_sigma_m (possible_error, p. 6): the caption gives sigma_m bar = 285, but the Fig. 5D
  axis, also labelled sigma_m bar, runs from 520 to 580. For r_on = 10 and alpha_1 bar = 500, Eq. 3 makes
  sticking and slipping coexist when 2 sigma_m bar is between 516 and 599. So the two labels differ by a
  factor of 2.
- questions.yaml, q_figS7_a1bar (possible_error, p. 21): the caption gives alpha_1 bar = 100 with r_on = 10.
  Eq. 3 is then monotonic, so there is no stick-slip. With the 230 that the same caption gives for (d),
  f_stick ≈ 289.4 and f_slip ≈ 289.9 bracket the printed sigma = 290. The 100 may be a misprint for 230.
- questions.yaml, q_figS7_labels (possible_error, p. 21 vs p. 6): the panel titles of Fig. S7 a and b give
  the opposite sign and wave type from the Fig. S7 caption and from the Fig. 5 caption.
- questions.yaml, q_vfront_sigma_m_reading (reading, p. 6): a disagreement with sigma_m_added. Fig. 5's
  sigma_m bar = 285, which is sigma_m = 2.85 x 10^-5 N/m, is the paper's own tension for the
  front-velocity calculation. The printed ~0.1 µm/s needs |v_front bar| ≈ 1, while Fig. 5D shows 3-6.
- questions.yaml, q_fig2c_rp (unstated_input, p. 3): the r_p = 15 and 45 values in the Fig. 2C-D caption
  cannot be checked, because k_sigma bar and v_p bar are not given.
- source.yaml notes: one closing sentence on this audit.

`boxgraph validate` (full, with runs): SOUND, 0 errors, 0 warnings.
