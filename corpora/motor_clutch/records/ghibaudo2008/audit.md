# Audit of ghibaudo2008

Second, independent reading of the same paper against the record, page images
pp. 1-8. Figures were not read in this audit.

## Checked, no change

- Every printed datum in `data.yaml` checked against the page image (digits, sign, unit, page):
  E_pdms (p. 2), d_small, d_large, L_* (p. 3), k_small_soft/stiff, k_large_soft/stiff (p. 3),
  dx_resolution, F_resolution_low/high (p. 3), F_fib_softest, F_fib_130, dx_fib, dx_mdck, Fsat_fib,
  Fsat_mdck, k_saturation_onset, Eeff_softest, Eeff_stiffest (p. 4), F_fib_90kPa, Eeff_130,
  Eeff_softest_p5, E_gel_soft/stiff ("~15 and 30 kPa": the ~ is on the page, the OCR drops it),
  FA_area ("~3 um^2"), a_ellipse, b_ellipse, ratio_aniso, sector_width_30, frac_cells_sector,
  frac_isotropic (p. 5), L_aniso, frac_steps_sector (p. 6), dx_both_discussion (p. 7). No
  transcription error found.
- Models checked against the printed equations: pillar_spring_eq1 (Eq. 1, p. 1, (3/4) pi E r^4/L^3),
  pillar_spring_eq2 (Eq. 2, p. 2, (3/4) pi E (ab/L^3)(a^2 cos^2 + b^2 sin^2)), stiffness_ratio_eq3
  (Eq. 3, p. 2), eq4_disc_displacement (Eq. 4 and the integral, p. 4; the x component of
  P + (n.P)n is P(1 + cos^2 phi), giving 9Pa/4E), eq5_center_displacement (Eq. 5, p. 4),
  eq6_equivalent_modulus (Eq. 6, p. 4, 9k/(4 pi a)). All are as printed; unit factors checked.
- Added inputs: orientation_range_added (p. 5) has a basis and a real alternative (360).
  theta_y_added has no alternatives, which is right: the paper prints theta = pi/2 (p. 2), so
  it is a stated value written as a number, not a judgement (the validator warning is expected).

## Added

- k_range_abstract_low, k_range_abstract_high (p. 1, abstract "from 1 to 200 nN/um") with
  comparisons cmp_k_abstract_low, cmp_k_abstract_high against the Eq. 1 runs, and question
  q_abstract_range (214.7 against a printed 200).
- dx_accuracy_methods (p. 2, "~20-30 nm" position accuracy; the record had only p. 3's "around 30 nm").
- k_saturation_max_forces (p. 4, "~120 nN/um", onset of the saturation of the maximal forces).
- k_linear_range_discussion_low/high, F_disc_fib, F_disc_mdck (p. 7, discussion: "1 to 130 nN/um",
  "up to 11 nN ... 18 nN"), with runs run_dx_disc_fib, run_dx_disc_mdck, comparisons
  cmp_dx_disc_fib, cmp_dx_disc_mdck, cmp_dx_disc_mdck_results (no verdict: printed deflections are
  approximate) and question q_dx_discussion (85 and 138 nm against "around 150 nm" for both).
- L_aniso_min, L_aniso_max (p. 5, anisotropic pillar lengths "from 3 to 6 um").
- Fmax_inst_aniso_low, Fmax_inst_aniso_high (p. 6, "around 7 nN and 13 nN" on 4.7 um anisotropic
  pillars) and question q_aniso_force_direction. The first reader left these out as feeding no
  model; they are added as measured values for later validations, without runs.
- Sample sizes: n_cells_per_point_fig2 (p. 4, "at least 6"), n_cells_per_point_fig4 (p. 5,
  "around 50"), n_cells_per_island (p. 3, "10 to 20"); new quantities sample_count, cells_per_island.

## Disagreements and remarks (no change made)

- None with the first reader's judgements. The choice a = 1 um for the 130 nN/um point
  (q_k130_radius, p. 4-5) and the reading of "eqn 2" as Eq. 4 (q_eqn2_for_eqn4, p. 4) agree with
  this reading.
- No clutch model is stated (p. 7 cites Nicolas and Safran, ref. 30, in words only), so no
  relation to bell1978 / bangasser2013 etc. is recorded; the two-regime description (constant
  deflection, then plateau) is the result a clutch model would be validated against, and it is
  not fitted to any clutch model in this paper.
