# Audit of adebowale2021 (second reading, 2026-12-01)

Figures were not re-read (that is the next job). All values were checked against the page images.

## Checked, no change needed
- Supplementary Table 4 (p. 28): nm_1d, nc_1d, Fm_1d, Fb_1d, ron_1d, roff_1d, kc_1d, vu_1d, Vp_1d, dt_1d, ka_1d, kl_1d, taus_range_1d, D0_1d all match the page.
- Supplementary Table 3 (p. 27): every CMS value matches (nm 1,000/10,000; nc 750/7,500; Fm, Fb 2 pN; ron 1; roff 0.1; kc 0.08 pN/nm; vu 120; Vp 200; knuc 1; kcap 0.00001; k2 0.9; k1 0.1; eta 1/100 pN.s/nm; tau_s 1-100 s). The from_source and fitted origins agree with the References column.
- Supplementary Table 1 (p. 25): E_* and tand_* match, including "36.0 ± 0.05" and "0.10 ± 0.00".
- p. 2 t1/2 (~100, ~240, ~2,200 s), p. 4 traction (~100 Pa), p. 3 Fig. 1 alpha values and n, p. 7 Fig. 5 caption values (nc 150, nm 750), p. 9 Fig. 6 r values and n: all match.
- SI p. 31 (k = 1 pN/nm), p. 30 (k = 1E, kopt 0.1 pN/nm), p. 32 (tau_s = 1, 10, 100): match.
- Models: sls_initial_stiffness against Eq. 5 (p. 30); sls_tau_s against tau_s = eta/ka (p. 32); spring_from_modulus against "k = 1E" (p. 30); mc1d_migration against Eqs. 6-13 (pp. 32-34) and Steps 1-7 (p. 35). Eq. 8 as printed equals the record's kl in parallel with a Maxwell arm (ka, eta) (checked by derivation); Eqs. 10a,b, 11 and 12 give the record's (Vr+ + Vr-)/(2 vu) form of Step 4. No transcription errors found.
- The rheology relation E = 2(1 + nu)G* with nu = 0.5 (p. 11) agrees with the SI's E = 3G (p. 29).

## Changes (additions only)
- n_fil_sim_slow (p. 9): added the printed count 68 of simulated slow-substrate filopodia (only the fast count, 57, was recorded).
- thalf_fast_fig1d, thalf_med_fig1d, thalf_slow_fig1d (p. 3): added the Fig. 1d labels t1/2 ≈ 100, ≈ 200, ≈ 2,000 s, with consistency comparisons cmp_thalf_*_text_fig against the text values of p. 2. All are approximate, so they get no verdict.
- New model mc1d_filopodia_r (built from mc1d_migration, which is unchanged) and run run_mc_filopodia_r: the Pearson r of simulated filopodia length with lifetime (Fig. 6d, p. 9), with fast and slow pooled. Compared as cmp_fil_r_sim (reproduction, against r_sim_fig6d = 0.9997, which was printed but never compared) and cmp_fil_r_exp (validation, against r_exp_fig6g = 0.3599).
- Question q_step4_superscripts (possible_error, p. 35): the first equation of Step 4 has (+) superscripts on both sides, which would force Vr+ = Vr- and no migration; the model reads the right side as the (-) end, in line with Eq. 11.
- Question q_fil_r_pooling (choice): the pooling and run settings of the new r model.
- Question q_thalf_labels (unexplained_difference, pp. 2-3): Fig. 1d's ≈ 200 and ≈ 2,000 s against the text's ~240 and ~2,200 s.
- Question q_fil_counts (unstated_input, p. 9): the 57 and 68 simulated filopodia cannot be compared, because the run length is not stated.
- Question q_cms_latA (unstated_input, p. 7): Fig. 5e's "halving the actin polymerization rate" does not say which CMS rate.

## Disagreements and remarks (no change made)
- mc1d_migration Step 6 moves bound clutches with Vr, while Eq. 7 prints Vf. This is already recorded as reader choice (v) in q_mc1d_details; I agree with it, because Eq. 7's Vf cannot be the filopodium velocity Vp - Vr - Vm for the clutch stretch.
- added.yaml is empty, and the unstated simulation choices (t_max, n_cells, min_lifetime, MSD averaging) are recorded as settings and choice questions instead. I left that as the first reader's judgement.
- Fig. 5n (probability of cell detachment, measured, 95% CI, n = 193 and 186, p. 7) is listed in source.yaml as left out. The batch notes ask for measured data with n and error type, so the figure job may want to read it.
- The stochastic models mc1d_by_condition, mc1d_msd and mc1d_filopodia_r have no refinement of their own. The dt and n_cells refinements of mc1d_migration (ref_mc_dt, ref_mc_cells) cover the shared simulator, so the warnings stay.
