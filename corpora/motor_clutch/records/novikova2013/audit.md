# Audit of novikova2013 (second reading, 2026-11-29)

Every scalar in `data.yaml` and `added.yaml`, and every model, was checked against the page images
(pp. 1-9). Figures were not read or rendered in this audit.

## Values checked, no change
- `k0_one`, `phi_c_fit` (4.02), `phi_s_fit` (7.78), `fstar_fit` (5.38), `ks_printed` (4.2 x 10^-4 s^-1, exponent negative on the image), `kc_printed` (55 s^-1): p. 2, Fig. 1 caption. All match.
- `ratio_printed` (1.3 x 10^5): p. 5. Matches.
- `Nt_1024` (p. 6), `gamma_fig2_01`, `gamma_fig2_1`, `gamma_upper_2`, `crit_error_9` (p. 4): match.
- `gamma_fig4` (p. 6), `Nt_fig5`, `gamma_fig5`, `tau0_fig5` (3.2), `Ustar_fig5` (9.2) (p. 6), `Nt_fig6`, `gamma_fig6`, `tau0_fig6` (1.4), `Ustar_fig6` (59.4) (p. 7), `tau_max_1e20` (p. 6): match.
- `n_filaments` (120), `n_motors` (4 x 10^5), `stall_force_motor` (10 pN), `Wmax_13`/`Wmax_7`/`Wmax_1`, `w_motor_1fJ` (0.6), `w_motor_13fJ` (8): p. 8, Fig. 9 caption. Match.

## Models checked
- `lifetime_eq1`, `path_rates` (p. 2, Eqs. 1-2): as printed.
- `equilibria_eq7` (pp. 3-4, Eqs. 6-8): Eq. 6, Eq. 7 (-2N cosh(Phi/N - phi_max) alpha^-1 + gamma(Nt - N)) and Eq. 8 agree with each other and with the code.
- `critical_force` (p. 4, Eq. 9): as printed.
- `barrier_eq6`, `lifetime_arrhenius_eq11`, `lifetime_eq12` (p. 6, Eqs. 11-12): as printed; the sign of the barrier follows the text's dN/dt = -dU/dN.
- `gillespie_lifetime` (pp. 2-3, Eq. 3 with g_i and r_i): as stated.
- `work_per_motor` (p. 8), `asymmetric_fig7` (p. 7, not runnable): no disagreement.
- The existing question `q_eq10_misprint` (p. 4) was re-derived and is correct: the middle form of Eq. 10 times e^{(phi_s+phi_c)/2} has gamma e^{phi_s} in the numerator, not the printed gamma e^{(phi_s-phi_c)/2}.

## Changes
- `sensor_fig9` (p. 9, Eq. 17): corrected a transcription in `model.yaml` `equation`. Eq. 17 is printed as Phi(t*) = sqrt(2 Wmax Keff), not F(t*) = ...; the field now gives the printed form, adds Eq. 16, and says that the model reads the right-hand side as a force divided by f*. `model.py` is unchanged.
- Added question `q_eq17_units` (possible_error, p. 9): the dimensionless Phi is set equal to a force in Eq. 17.
- Added question `q_fig4a_sign` (possible_error, p. 6): the Fig. 4(a) panel title "dN/dt=U'(N)" has the opposite sign to the text's dN/dt = -dU/dN.
- Added question `q_kc_rounding` (unexplained_difference, p. 2): exp(4.02) = 55.7 s^-1, printed as 55 s^-1.
- Added question `q_unread_mean_field_curves` (reading, pp. 4-5): the gamma = 0.1 Ns curve and both Nu curves of Fig. 2, and the Ns/Nu levels of Fig. 3 (Phi = 450, 1450), are mean-field results of Eq. 6 with no reading yet. They are for the figure job to read; `equilibria_eq7` can be compared with them without changes.
- Added question `q_sensor_range` (reading, p. 9): "roughly 1-50 kPa" sensing range, not recorded and not compared.

## Disagreements and notes (no change made)
- `tau_max_1e20` (p. 6) stays uncompared (the validator warns about it). It is a bare order of magnitude and gets no verdict; the Fig. 6 readings carry the check. I left it as the first reader recorded it.
- Slip-bond limit Phi_c = Nt plog(gamma/e) (p. 3): no number rests on it. It is not modelled, which is consistent with the first reader's scope.
- Schiller's ~400 fJ per cell over 50-100 FAs, giving "a few to tens of fJ" per FA (p. 9), is vague and feeds no model. Leaving it out agrees with the first reader's notes.
- `Kcsk_fig9_added` was chosen after looking at Fig. 9. The first reader discloses this in its basis and in `q_fig9_inputs`, so `cmp_fig9_1fJ` is effectively a fit. I leave the purpose as the first reader set it, and record the point here only.
