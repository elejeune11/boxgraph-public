# Audit of bernaerts2025

Second, independent reading against the page images (pp. 3-7, 11, 12, 14, 32) and the text files.

## Checked, no change

- Table 1 (p. 6): all 52 MOp and V1 entries (`t1_map_fails`, `t1_map_dist`, `t1_post_fails`, `t1_post_dist`,
  `t1_v1_*`), including every ± SD, match the page. Bold cells (`best_map_fails`, `best_map_dist`,
  `best_post_fails`, `best_post_dist`) match the page; `q_bold_post_dist` and `q_v1_prior_row` confirmed.
- Table 2 (p. 7): the 13 prior ranges `prior_*` and their units match.
- p. 3: `n_mop_cells` 955, `n_pyramidal` 278, `n_interneurons` 677, `n_v1_cells` 4,107 match.
- p. 4: `n_prior_sims` 15 million, `n_prior_sims_defined` about 7 million, `text_npe_post_fails` 18% match.
- p. 5: `text_npen_map_dist` 4.35 ± 2.86 and `text_npe_map_dist` 6.24 ± 3.24 match.
- pp. 6-7: `acc_family_map` 75.4, `acc_type_map` 24.6, `acc_family_srrr` 75.0, `acc_type_srrr` 26.0,
  `r2_srrr_cv` and `r2_sbnn_cv` 0.17 ± 0.03, `test_fraction_printed` 20% match.
- p. 11: `r2_multivariate_fig6c` 0.20 (Fig. 6C label) and `T_mop` 25 degC match; the voltage equation in
  `hh_bernaerts` matches the page.
- p. 12: current forms, `Iinj_printed` 300 pA, `t_on`/`t_off` 100/700 ms, `noise_*` N(10 pA, 1 pA),
  `q10_printed` 2.3 and the gate equation with + beta_x x (as printed, `q_gate_sign`) match.
- p. 14: `ENa_ours` 69.0 mV, `ENa_v1` 53.5 mV, `T_v1` 34 degC, `pcr_v1` 10 mM, `pcr_mop` 5 mM match.
- `added.yaml`: every added input has a basis; `n_map_per_cell` has no alternatives, which is right (one MAP
  set per neuron by definition).

## Changes

- Added datum `r2_multivariate_figS14c` (p. 32, Fig. S14C label "Multivariate R2=0.12", V1 dataset), a printed
  model result the record did not hold. It is not yet compared: its 14 per-parameter points must first be read
  from the figure (`q_figS14c_unread`, for the figure job).
- Added question `q_iinj_sign` (p. 11, possible_error): with ionic currents written g(E - Vm), the printed
  "- I_inj" makes a positive 300 pA step hyperpolarizing.
- Added question `q_figS14c_unread` (p. 32, reading).

## Disagreements / notes (no change)

- Fig. 7 distances (p. 7: 18.02 vs. 50.15, 41.94, 103.21, 118.29, 28.70, 126.02) remain unrecorded; no model
  here produces them (covered by `q_sbi_not_reproducible`). Agree with leaving them to a code/data record.
- No transcription errors found.
