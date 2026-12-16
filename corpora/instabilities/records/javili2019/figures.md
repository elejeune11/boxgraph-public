# Figures of javili2019

Calibrated readings in `figures.yaml`, by the record's own code. Fig. 9 uses `figures/_f9.py` and is
read from the vector graphics at 2100 dpi. Fig. 7 uses `figures/_f7.py` and is read from a low-resolution
raster: 1400 dpi for the main panels, 4000 dpi for the insets. Each reading is a datum
(`<reading>_data`) with a run sweeping its x positions and a comparison. The analytical curves are
reproductions; the finite element (FE) dots are validations. The FE dots have origin `run`: they are the
authors' FE code output, which cannot be rerun (q_fe_not_rerun). Checked on the overlays in `figwork/`:
every cross sits on the curve or dot meant.

The paper has no measured data. Its only plotted data points are the FE results of Fig. 9, all read.

- **Fig. 1, 5, 6, 8, 10, 11** (pp. 5, 12, 15, 17): schematics, no values. Left out.
- **Fig. 2** (p. 7): drawing of the decaying wave for several k, no axis values. Left out.
- **Fig. 3** (p. 8): colour maps of u_xi, u_eta, sigma_xixi, sigma_etaeta, sigma_xieta (mu_s = 10,
  lambda_s = 100, C = 0.15). Left out: colour maps with no readable curve, and k and the domain units are
  not printed. The shear colour bar (+-6, about 0.15 x 44 at its depth maximum) agrees with the factor-1
  shear stress (q_shear_stress_factor_two).
- **Fig. 4** (p. 10): perspective surfaces of K_s^eff/(mu_s k) against mu_s and lambda_s. Left out: 3D
  perspective surfaces without a grid that can be calibrated. Their limits (Eqs. 40-41) are tested by
  relations.
- **Fig. 7, left and right columns** (p. 14): perspective surfaces of g_cr and l_cr against h and Ef/Es,
  for plane stress and plane strain. Left out: perspective surfaces that cannot be calibrated. The centre
  column draws the same functions in 2D.
- **Fig. 7, centre column, g_cr panel**: `fig7_g_stress` (blue line, plane stress) and `fig7_g_strain`
  (black line, plane strain), read at Ef/Es = 1.25-7, on the left of the small box at 10. Above about 20
  the lines overlap. y is calibrated on the gridlines 0.8 and 0.4. x (log axis) uses the left frame (1)
  and the gridlines 10 and 100. Misfit 0.5 px each way. Both lines are reproduced by
  wrinkling_table3_conditions (3D nu = 0.5 for film and substrate, as in the record's earlier Fig. 7 runs).
- **Fig. 7, g_cr inset** (zoom on Ef/Es = 8-12, g = 0.12-0.16): `fig7_g_inset_stress` and
  `fig7_g_inset_strain`, at Ef/Es = 8.25-10.5. The axes are calibrated on the inset frame, whose corners
  carry the printed limits. x is taken as logarithmic, since the inset magnifies the log axis
  (q_fig7_inset_log_axis). Misfit: the half-thickness of the frame line, 6.8 px. Both lines are
  reproduced. The inset shows a plane-stress/plane-strain gap of about 5% at Ef/Es = 10. This bears on
  q_gcr_difference_reading ("less than 2%"); see q_fig7_gcr_gap_as_drawn.
- **Fig. 7, l_cr/h panel**: `fig7_l_stress` and `fig7_l_strain`, at cube-root ratios 3.5-9.5. Points
  near the small box at 7 and the label arrows at 8-8.8 are avoided; below about 3 the two lines merge.
  y is calibrated on the gridlines 35, 25, 15, 5 and x on the gridlines 2, 4, 6. The fourth vertical
  gridline has no printed label; it sits 1.3 px from 8. Misfit x 1.3 px, y 2.2 px. Both lines are
  reproduced by the new model wrinkling_table3_cbrt.
- **Fig. 7, l_cr/h insets** (2.75-3.25 by 11-14; 6.75-7.25 by 27-32): `fig7_l_inset1_stress`,
  `fig7_l_inset1_strain`, `fig7_l_inset2_stress`, `fig7_l_inset2_strain`. They are calibrated on the inset
  frames (linear), with misfit equal to the frame half-thickness (6.8 and 3.2 px). All are reproduced.
  At 7.2 the black line fades by the frame and is not read.
- **Fig. 9** (p. 16), twelve panels: three Poisson's ratios (0.3, 0.45, 0.49) by two film thicknesses
  (1.0, 0.50), each with a g_cr panel and an l_cr panel. In every panel the code finds the frame and the
  inward ticks. For g_cr: the left frame is 1 and the long ticks are 10 and 100; the 24 short log ticks
  check the fit, all within 1.2 px. y uses the right-frame ticks every 0.2 with 0 at the axis line. For
  l_cr: x uses the left frame (1) and the ticks 2-9 (9 unlabelled, evenly spaced). y uses ticks every 5
  (thickness 1.0) or every 2 (thickness 0.50); the axis line is 0, or 2 in the 0.50 panels at 0.45 and
  0.49, as printed. Misfits 0.5-0.75 px.
  - Grey analytical lines: `fig9_{g,l}_nu{03,045,049}_h{10,05}_line`, read at Ef/Es = 1.5-400 or cube
    roots 1.25-9.5. Ef/Es = 200 is left out: the dots there cover the line completely. In one panel
    (l_cr, 0.49, thickness 1.0) cube root 1.25 is left out for the same reason. All 12 are reproduced:
    g_cr by wrinkling_table3_conditions (plane strain, film and substrate sharing nu), l_cr by the new
    model wrinkling_table3_cbrt_h (l_cr = h l_cr/h).
  - FE dots: `fig9_{g,l}_nu{03,045,049}_h{10,05}_fe`, every dot, about 92-106 per panel. Touching dots are
    split by area. A dot at Ef/Es = 1 that the left frame cuts may be lost in the opening (as in the 0.3, thickness
    1.0 panel). Validated
    against the same models, all 12 are "not reproduced" overall, with many reproduced points:
    - g_cr: the FE value lies above the line, by up to 36% (0.3, thickness 1.0) or 63% (0.3, 0.50) at small
      stiffness ratios, falling to 0-7% at Ef/Es = 100. The gap shrinks as Poisson's ratio grows.
      The FE g_cr depends on thickness; the analytical one does not. See q_fig9_fe_gcr_above_analytical.
    - l_cr: the FE values step through plateaus at 120/m (m whole). This fits a domain about 60 wide
      holding m half-waves, which partly answers q_fe_not_rerun; see q_fig9_fe_wavelength_plateaus. The
      steps account for the not-reproduced points at plateau ends.
