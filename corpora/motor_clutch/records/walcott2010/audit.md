# Audit of walcott2010

A second reading of all 17 PDF pages against the record, from the page images (2026-11-30).

## Checked, no change

- Every value in `data.yaml` against the page images (digits, sign, exponent, unit, page). No transcription
  errors found. Pages checked: kappa_protein, w_binding_site, L_separation, kT_printed, beta_printed,
  beta_over_alpha_printed, coef_rate_printed, coef_ka_printed, a_printed, k0d_low/high, V_criterion,
  v_protein_low/high, E_1kPa_si, R_1nm, kc_1nm_printed, kappa_total_printed, v_surface_low/high (p. 9);
  nu_incompressible, alpha_dir_1/05/086, kc_coef_low/high/mid_printed (p. 10); E_1kPa_main, R_100nm,
  kc_100nm_printed (p. 5); aspect_ratio_RL, n_free_150, period_25, ktotau_*, eps_theta, eps_x (p. 4); n_fixed_3,
  n_free_100, n_fixed_2, period_2_printed (p. 12); zeta0_fit, sf_beta_fit, sf_prefactor_fit, sf_offset_fit,
  sf_power_fit (p. 14).
- Every model against the equation as printed: friction_eq1 (Eq. 1, p. 2 / Eq. S2, p. 9), friction_beta (p. 9),
  nondim_params (p. 7 glossary, p. 9), slow_sliding_bound (p. 9), surface_spring_kc and the displacement field in
  surface_disp_average (p. 10, all three components term by term), series_stiffness_s5 (Eq. S5, p. 10),
  ac_drag_eq2 (Eq. 2, p. 2; same as Eq. S9, p. 13), hill_eq3 (Eq. 3, p. 2; Eq. S10, p. 13), myosin_ac_force (p. 3),
  tau_s12 (Eq. S12, p. 14), sf_steady_fit (p. 14), periodic_period (p. 12), cytoskeleton_sim (Eqs. 4-6, p. 3-4;
  S6-S8 and bLin, bAng, p. 11-12). All match.
- The printed derivations that give no numbers were checked by hand: the finite-β dimensional force (p. 9) follows
  from the nondimensional one on p. 8 with ka from p. 9; the average displacements dz and dx and κc on p. 10 follow
  from the printed field; Eq. S5 follows from S3, S4 and κc = 2πRE/3; Eq. S12 and the force expression above it
  follow from S9-S11; and κ_eq = κ̄ b_cyt/(b_cyt + lim b_ac) (p. 14) does turn b into the form of Eq. 2.
- Unstated inputs (`added.yaml`): kbar_added, ka_added and v_added have a basis and alternatives. ka and v cannot
  change a compared coefficient. kbar_added only feeds the approximate kappa_total_printed.

## Changes

- Added data `h_filament` (~10 nm) and `L_filament` (~1 um), p. 4: the filament width and length the paper uses to
  estimate R_L. The source notes said they were recorded, but they were not in `data.yaml`.
- Added model `aspect_ratio_rl` (R_L = h/L, p. 4), run `run_aspect_ratio` and comparison `cmp_aspect_ratio` against
  aspect_ratio_RL (printed "around 0.01"). All values are orders of magnitude, so there is no verdict.
- Added model `act_drag_eq5` (Eq. 5, p. 3: b_act = N_act κ̂sκ̂f/(κ̂s + κ̂f) · k̂a/k̂0d · 1/(k̂a + k̂0d)). This printed
  equation was missing from the record. It has no run because the paper gives none of its values. Added quantities
  `filament_width`, `actin_binding_protein_number`, `crosslinker_stiffness` and `crosslinker_site_stiffness` for
  these.

## New open questions

- `q_bang_torque_integral` (possible_error, p. 11): the printed torque T = −2b0Lin h²(1 + sin²(α/2))/(3 sin³α)(θ̇1 − θ̇2)
  does not follow from the printed integral −(b0Lin/h²)∫A r² dA over the rhombus contact area, which gives
  −b0Lin h²/(6 sin³α)(θ̇1 − θ̇2). The printed value is 6 times larger at α = π/2 (checked numerically), and its angle
  dependence differs. bAng and Fig. S3 inherit the printed form.
- `q_period_root` (possible_error, p. 12 and p. 16): the period is printed as √(2·2.5²L/3), with L inside the root.
- `q_k0d_source_split` (reading, p. 9): this is a disagreement with the first reader. The range 1-10 s⁻¹ cites
  refs. 7 and 8 together, but the record attributes one end to each.

## Not added

- "aggregations, sometimes of 50 filaments (one third of the total filaments)" (p. 4) and "εθ = 0.1 (about 6°)"
  (p. 4): these are arithmetic printed in words or as approximations, so a comparison would give no verdict.
- "sliding rates up to almost V = 40 (see Fig. S2A)" (p. 9): this is a reading of a plotted simulation, which is
  left to the figure job.
