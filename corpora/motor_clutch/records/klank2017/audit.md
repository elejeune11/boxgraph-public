# Audit of klank2017 (second reading, 2026-12-01)

Checked against the page images: Table S1 (p. 42), Eqs. S1-S13 (pp. 15-19), SI Methods (pp. 24-25),
the correction (p. 12), Figs. 2 and 4 legends and text (pp. 5, 7, 8), SI discussion (p. 35), Movie
captions (p. 43). Figures themselves were not re-read (next job).

## Values (data.yaml): no transcription errors found
- Table S1 rows Nm_S1, Nc_range_S1, Atot_S1, vp_max_S1, kmod_max_S1, kmod_typical_S1, kcap_S1, linit_S1, lmin_S1, kcell_S1, nc_cell_S1, nm_max_S1, Fm_S1, vm_S1, nc_frac_S1, kon_S1, koff_S1, kc_S1, Fb_S1, ksub_S1 (p. 42): digits, units and exponents (all s^-1, no powers of ten in values) match the image. Origins (estimated for kcap and n*m, reported otherwise) follow the Source column.
- n_modules_init, Atot_text, Nm_text (p. 18), t_sim_text (p. 19), t_sim_fig4a (p. 8), t_sim_movie (p. 43): match.
- Nc_opt_printed (p. 35; also p. 8): "250" matches.
- t_eval_90 (p. 25), n_cells_fig4d (49, 65, 59, 68; p. 7), n_animals_fig2a (24, 38, 29, 20; p. 5): match.

## Models: all match the equations as printed
- off_rate_s1 (Eq. S1, p. 15), motor_velocity_s3 (Eq. S3, p. 15), polymerization_s7 (Eq. S7, p. 17), module_birth_s8 (Eq. S8, p. 17), module_motors_s9 (Eq. S9, p. 17), module_clutches_s10 (Eq. S10, p. 18; cited by the quote on p. 17 that introduces it), rmc_s13_cohorts (Eq. S13, p. 19, corrected SI): symbols, signs and factors as printed.
- whole_cell_sim (p. 15-19): the equation summary matches Eqs. S2, S4-S6, S11-S12 and the text; not runnable is the first reader's judgement and is left as is.

## Additions
- dt_imaging_slices, t_imaging_slices (p. 24): added the time-lapse frame interval (15 min) and longest duration ("up to 20 hours") of the brain-slice experiments, conditions of the measured MSD and motility data; new quantities imaging_frame_interval, imaging_duration.
- q_audit_exp_mu_slope (p. 8, p. 19, p. 25): new reading question; the main text points to "slopes on Figure 4C" while the SI Methods evaluate Eq. S13 at 90 min, so the experimental μ of Fig. 4E may be slope-based, which would affect cmp_rmc_fig4c_vs_fig4e.

## Printed model results not compared
- None missing. The paper's only printed model result is the optimum clutch number 250 (cmp_clutch_optimum_250); the simulated curve of Fig. 4B cannot be reproduced without running the simulator (q_sim_not_run). k*mod "based on kmod and eq. S8" (p. 42) cannot be checked: the G-actin fraction is not printed (noted on kmod_typical_S1).

## Unstated inputs
- No run uses an unstated input, so there is no added.yaml; agreed.

## Disagreements
- None. The scope choice of leaving out the human survival regressions (Fig. 2C-D, Fig. S1) and the Kruskal-Wallis p values is the first reader's and is reasonable: no model of the paper produces them.
