# Audit of novikova2017

Second reading against the page images (PDF pp. 1-7, Letter and Erratum). Figures were not read (left to the
next job).

## Checked, no change

- data.yaml: every value checked against the page images, including digits, signs, units and pages: the Fig. 1
  ramp (0.2, 2 h; -0.1, 0.1 mm; 9 h/mm; 90, 18, 4.5, 1.8 h/mm; 50 um/h; 12 h; p. 2), the Fig. 2 gradient (p. 3),
  the Fig. 3 speeds (50; 20-80; 80-20 um/h; 12 h; p. 3), drift_typical "2 to 10" um/h (p. 3), the Missirlis,
  House and Raab values (p. 2), Fig. 4 (lambda 0.4 to 0.02, [-5, 5], t = 100; p. 4) and Erratum Fig. 1 (lambda
  0.5 to 0.02, [-5, 5], v_c = 1, t = 100; p. 6). No OCR exponent errors: the record holds no powers of ten.
  vc_fig3_rise_* quote the OCR "2080" for the printed "20-80", which is correct.
- prw_msd_eq1 matches Eq. 1 (p. 1) as printed.
- telegraph_eq5 matches Eq. 5 (p. 4) as printed; the centred scheme at Courant number 1 and the first step from
  d_t P(x,0) = 0 are derived correctly.
- telegraph_e2 matches Eqs. E2 (p. 6) with rho+ = rho- = delta(x)/2; the relaxation factor exp(-2 lambda dt) is
  right. I also checked that E2 gives E1 with the printed sign of -2 v_c [d_x lambda](rho- - rho+): it does.
  Kept as a corrected variant of telegraph_eq5, with the printed Eq. 5 and q_eq5_erratum kept.
- walker_eqs34 matches Eqs. 3-4 (p. 4), including lambda evaluated at the departure site x -/+ Delta x.
- prw_gradient_2d follows the words of the Simulation setup (p. 2): theta_0 random, first step v_c(0) Delta t,
  variance 2 Delta t/tau_p(x), Delta t = 0.1 h, region [-W, W] centred on the origin.
- added.yaml: vc_fig4_added and walker_dt_added each have a basis and real alternatives.
- persistence_gradient, persistence_ratio, speed_change: the arithmetic the text describes.

## Changes

- **tau_ratio_house** (p. 2): printed changed from "≈ 3" to "3". The page reads "their persistence time increases
  by a factor of 3 when the gel stiffness is varied from 10 kPa to 150 kPa", without "about" (unlike the Missirlis
  and Raab factors next to it). The datum is not compared, so no verdict changes.
- **msd_ballistic**, **msd_diffusive** (new models, pp. 1-2): the short- and long-time limits of Eq. 1 that the
  paper states in the text, (v_c t)^2 for t << tau_p and 2 v_c^2 tau_p t for t >> tau_p.
- **rel_eq1_short_time_ballistic**, **rel_eq1_long_time_diffusive** (relations.yaml, stated, p. 1): Eq. 1 is
  approximated by these limits; regimes t/tau_p <= 0.01 and >= 100, with tolerances of 0.005 and 0.011 set
  from the size of the next term in each regime.
- **q_audit_raab_time_approx** (p. 2, reading): the "2 h" condition on di_raab is printed as "about 2 h".
- **q_audit_di_shape_claims** (p. 3, reading): the stated shape of DI_x(t) (rise, peak at a few tau_p, t^-1/2
  decay) is not tested by any run yet.

## Disagreements (not changed)

- None with the first reader's judgements. Missirlis' directionality index, Delta(t) = sqrt(<r^2>)/(v_c t)
  proportional to (tau_p/t)^1/2 (p. 2), was left out by the first reader as a proportionality with no number.
  It follows from the long-time limit of Eq. 1 (it equals sqrt(2 tau_p/t)), so the new rel_eq1_long_time_diffusive
  covers its content. No model was added for it.
