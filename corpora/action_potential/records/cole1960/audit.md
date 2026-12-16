# Audit of cole1960

Second reading against the page images (pp. 1-12), 2026-12-10. Figures were not read.

## Checked, no change
- All 17 original data in `data.yaml` checked against the page images: digits, signs, exponents, units and pages agree. That includes Table I (p. 11, every row, the tau/tau_x label), Eq. 5 exponent 25 (p. 8), I = 0.5 I_inf (p. 10), tau = 0.18 msec (p. 7), and the p. 12 arithmetic: 10^-6/0.6 x 10^-3, 1.7 x 10^-3, 0.12/10^-6, 1.2 x 10^5, 1.4 x 10^-8, 2 x 10^-5, 8 x 10^-4, 10^-5, plus the abstract's 10^-5 (p. 1). The OCR misreadings `10-8` and `8- 104` were already corrected to the page image and logged (q_field_exponent).
- Models checked against the printed equations: `half_rise_eq5` (Eq. 5, p. 8), `table1_matching` (Eqs. 6, 7, p. 9, and t0 = tau ln[n_inf/(n_inf - n0)], Eq. 3, p. 2; I re-derived the equal-t and equal-dI/dt algebra and it is right), `eq3_initial_fraction` (p. 2), `repol_eq8_eq9` (Eq. 8 as printed, I_inf[n0/n_inf + (1 - n0/n_inf) exp(-t/tau)]^25, and Eq. 9 as printed, I_inf exp(-x t/tau), p. 10), `transit_velocity`, `membrane_field`, `ion_mobility`, `mobility_ratio` (p. 12). Each matches the printed form. The variant `repol_eq8_eq9_taux` stands beside the printed model as required, with its evidence stated.
- No added inputs: every input in the runs is printed. The repolarization runs' time grid (dt, t_max) is an analysis choice, stated in the run notes and refined.

## Changes
- **Added data `t0_fig3b`, `tau_fig3b`** (p. 5, Fig. 3b legend: t0 = 0.29 msec, tau = 0.2 msec, 20 degC) and **`t0_fig4b`, `tau_fig4b`** (p. 6, Fig. 4b legend: t0 = 1.3 msec, tau = 0.9 msec, 5 degC). These are printed Eq. 6 parameters, origin `fitted`, with their temperatures as conditions. The figure job needs them to check the Eq. 6 circles against the traces. Added quantities `k_delay_time` and `temperature` for them.
- **Added question `q_diffusion_rise`** (p. 12, unstated_model): "the rate of rise observed is about a tenth that expected by diffusion" is a printed result with no stated model.

## Disagreements
- None with the first reader's choices. The first reader decided to leave out the Fig. 3b/4b parameters because they feed no printed number. I added them only as data, with no runs, so the figure job can use them; this does not reverse that decision.
