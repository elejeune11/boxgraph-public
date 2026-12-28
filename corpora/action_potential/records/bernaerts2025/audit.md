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

# Second audit (re-read, with the repairs for cross-record comparison)

Independent reading of the text of pp. 3-15 and 19-33 and of the page images of pp. 5, 6, 7 and 12. Pages
are PDF pages. No figure was rendered or read.

## Checked, no change

- p. 6, Table 1: all MOp and V1 entries and their ± SD (`t1_*`, `t1_v1_*`) and the four MOp bold cells
  (`best_*`) match the page image. `q_bold_post_dist` and `q_v1_prior_row` confirmed again.
- p. 7, Table 2: the 13 `prior_*` ranges, signs and units match the page image.
- pp. 3-5: `n_mop_cells`, `n_pyramidal`, `n_interneurons`, `n_v1_cells`, `n_prior_sims`,
  `n_prior_sims_defined`, `text_npe_post_fails`, `text_npen_map_dist`, `text_npe_map_dist`,
  `n_runs_text_S11`, `n_cells_feature_sel_text` match.
- pp. 6-7: the four accuracies, `test_fraction_printed`, `r2_srrr_cv`, `r2_sbnn_cv` match.
- pp. 11-12: `T_mop`, `Iinj_printed`, `t_on`, `t_off`, `noise_*`, `q10_printed` match; the equation of
  `hh_bernaerts` is as printed on the page image (- I_inj - I_noise, + beta_x x; both already questions).
- p. 14: `ENa_ours`, `ENa_v1`, `T_v1`, `pcr_v1`, `pcr_mop` match. p. 29: `n_runs_caption_S11`, `n_top_S11`,
  `n_cells_figS11b_caption` match.
- `added.yaml`: all four inputs have a basis; three have real alternatives; `n_map_per_cell` has none by
  definition (as the first audit says).
- No transcription error found in a value or an equation.

## Changes (printed results and inputs the record did not hold)

- p. 6, Table 1, V1 rows: the page prints four more bold cells, all on "0.1 SD noise to ephys (NPE-N), V1"
  (1.31, 3.78 ± 2.16, 3.55, 4.63 ± 2.57). Added data `best_v1_map_fails`, `best_v1_map_dist`,
  `best_v1_post_fails`, `best_v1_post_dist`, runs `run_best_v1_*` (models `best_row_fails` and
  `best_row_distance` with the two non-prior V1 rows as a run setting) and comparisons `cmp_best_v1_*`.
  In every column the NPE-N row prints the lower value, so the bold marking follows the caption's rule here.
- p. 7: the Fig. 7 distances, left unrecorded by the first audit, are entered as printed:
  `dist_fig7_family` 18.02, `dist_fig7_lamp5` 50.15, `dist_fig7_sncg` 41.94, `dist_fig7_vip` 103.21,
  `dist_fig7_sst` 118.29, `dist_fig7_pvalb` 28.70, `dist_fig7_pyr` 126.02, under the new quantity
  `parameter_matrix_distance`, each `reported_only` (they need the released MAP estimates and sRRR
  predictions). New question `q_fig7_distance` (unstated_model): the normalization is not printed.
- p. 8: `acc_it_et` "≈ 80" % (IT/ET classifier), `reported_only`.
- p. 15: `n_prior_sims_v1` 20 million and `n_v1_transcriptome` 3,559 (the alternative of the added
  `n_v1_table1`, now a printed datum).
- pp. 13-14: `n_init_methods_S11` 5 and `n_init_final_methods_S11` 10 (FSLM initializations in the methods),
  with question `q_s11_methods_runs` (p. 14, unexplained_difference): the repeats are printed as five (p. 5),
  5 (p. 13), 10 (p. 14) and 10 (p. 29).
- New question `q_fig2b_axes_transformed` (pp. 5, 14, reading): the axes of Fig. 2B titled "AP count",
  "Latency (ms)", "Vm std (mV)" and the two CVs carry transformed values (1 to 4, 0 to 4, -17 to 286,
  negative CVs); Table 3 says the features are log transformed.
- New question `q_figS13_caption` (p. 31, possible_error): "Analogous to Fig. 5" under the title of Fig. 8.
- New question `q_three_times_larger` (p. 9, overstated_claim): 4,107 or 3,559 against 955 cells.

## Disagreements / notes (no change made)

- `q_v1_prior_row` cites "20 million prior samples, p. 14": that is the printed page 14, PDF page 15
  (`n_prior_sims_v1`). The question's text is left as written.
- `latency_feature` (ms) and `vm_std_feature` (mV) keep the dimension and unit the figure job gave them
  from the axis titles, although the plotted values are evidently not milliseconds or millivolts
  (`q_fig2b_axes_transformed`). A judgement of the figure reader: not changed, question added, and the
  quantities are `canonical_none` so that no other record reads them as such.
- The interneuron split (289 Pvalb, 240 Sst, 54 Vip, 11 Sncg; p. 3) and the counts 1,328 and 1,213 (p. 11)
  are still not data: nothing printed can be compared with them (`q_lamp5_count` stands).

## Repairs for cross-record comparison

1. **Quantities mapped to the registry** (`quantities.yaml`; every quantity now has `canonical` or
   `canonical_none`).
   - Already mapped, kept: `sodium_reversal_potential`, `temperature`, `specific_capacitance`,
     `input_resistance`, `membrane_time_constant`, `na_conductance_density`, `kd_conductance_density`,
     `m_conductance_density`, `l_conductance_density`, `leak_reversal_potential`, `injected_current`, `q10`,
     `spike_count`.
   - `convention` declared on the mapped quantities whose sign or zero matters:
     `sodium_reversal_potential` (absolute, p. 14), `leak_reversal_potential` (absolute, Table 2, p. 7),
     `injected_current` (positive = depolarizing, "the positive 300 pA current pulse", Table 2, p. 7; the
     printed ODE subtracts I_inj, `q_iinj_sign`).
   - `canonical_none`, with the reason on each, for the other 41 and the new `parameter_matrix_distance`.
     Not stretched: `nat_conductance_density` (a second Na+ current beside the mapped g_Na, Table 2, p. 7),
     `kv31_conductance_density` (not the delayed rectifier, M, A or K(Ca)), `ap_count_feature` and
     `ap_count_2nd_half_feature` (not `spike_count`: log-transformed axes, pp. 5, 14), `vm_mean_feature` (a
     mean over the stimulus window, not `membrane_potential`), `stimulus_time` (a fixed instant of the
     protocol, not the registry's running `time`), `noise_current` (not the injected step), `r_squared` (not
     `spike_time_explained_variance`), `best_training_approach` (not `excitability_class`), the two
     concentrations (the registry has potassium and TTX only).
   - The record has no class labels of excitability (class 1/2, type I/II): nothing to map to
     `excitability_class`. The paper's families (Pvalb, Sst, ...) are transcriptomic.
2. **Conditions on the datum** (`data.yaml`).
   - `ENa_ours`: `temperature: 25 degC`, `phosphocreatine_concentration: 5 mM`; `ENa_v1`: `34 degC`,
     `10 mM` (p. 14, with p. 11 for 25 degC).
   - The nine `fig2b_*_pts` and nine `fig8b_*_pts`: `injected_current: 300 pA`, `temperature: 25 degC`
     (pp. 11-12: MOp recordings and their simulations). The nine `figS13b_*_pts`: `temperature: 34 degC`
     (p. 14); the V1 current step varies by cell and is not printed, so it is not given.
   - Not invented: the record has no datum of origin measured, no specimen label is printed for any cell
     behind a number (the example cells of Figs. 3 and S5-S10 are named by cell type only), and no holding or
     prepulse potential applies.
3. **Model inputs.**
   - No model of the record computes a quantity for which the registry requires a temperature, and none
     holds a temperature as a number in `model.py` (`ena_v1` takes both temperatures as inputs).
   - `hh_bernaerts` (not runnable, no run): the temperature (25 degC, p. 12) and Q10 (2.3, p. 12), which the
     paper says scale the gate kinetics, are now declared inputs `T` and `Q10`. No result changes.
   - `ena_v1` has two inputs of `temperature` and two of `phosphocreatine_concentration`: each input's
     `description` now says which is which (`T_ours`/`c_ours` the reference MOp recordings, `T_v1`/`c_v1`
     the V1 recordings); `E_ours` likewise against the output. `cell_total`'s two `n_cells` inputs too.
   - Roles: `cell_total`, `defined_count` and `mean_r2` reduce the paper's own printed or plotted values and
     are now `role: processing` (were `model`); their code, runs and comparisons are unchanged
     (`q_roles_audit`). `ena_v1` (a reconstruction that predicts E_Na+) and `hh_bernaerts` stay `role: model`.
4. **Points for particular records**: none of the listed points names this record. The class-label point
   does not apply (see 1). pospischil2008's point (V_T, tau_max, E_K not printed) has its counterpart here
   in `q_hh_not_runnable`: E_K and E_Ca are not printed by this paper either; nothing was added for them.

Validation: `boxgraph validate` reports SOUND (0 errors). The remaining warnings are figure readings and
`reported_only` values no model of the record produces, `n_map_per_cell` without alternatives, and the
unrefined, not runnable `hh_bernaerts`.
