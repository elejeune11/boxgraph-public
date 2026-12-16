# Audit of prinz2003

Second reading against the page images (pages 2-3, 5, 14-15 viewed; all text pages with recorded
values read). Figures were not read, as instructed.

## Checked, no change

- Table 1 (p. 2): every m_inf, h_inf, tau_m, tau_h constant and every exponent p in
  `models/stg_neuron/model.py` matches the printed table, including signs of the slope factors, the
  `2.8 +` / `120 +` forms of ICaS and the two-term denominator of tau_m(IH).
- Methods equations (p. 2-3): I_i = g m^p h (V - E) A, the gating ODEs, C dV/dt = -sum I - I_input,
  tau_Ca d[Ca]/dt = -f(I_CaT + I_CaS) - [Ca] + [Ca]_0, the integral T, integration methods and initial
  state (p. 4) are implemented as printed.
- Values on p. 2-3 (A_area, E_Na, E_K, E_H, E_leak, Ca_out, C_m, tau_Ca, f_Ca, Ca_rest, gmax_*), p. 4
  (V_init, Ca_init), p. 5 Fig. 2E caption and insets (g_*_spk, g_*_osb, spk/osb area and peak), p. 8-10
  and 12 (all counts and percentages), p. 14 Fig. 9 caption (g_*_fig9d), p. 15 Fig. 10 table
  (g_*_pm1 ... g_*_pm9, g_H_pm, g_leak_pm), and the search ranges (p. 12, 14): all as printed. No
  transcription error found.
- added.yaml: T_nernst has a basis and real alternatives.

## Added

- `pct_test_same` (p. 8, "99% of the 10,000 neurons"), run `run_share_test_same`, comparison
  `cmp_share_test_same` (10,000 minus the 107 that changed type).
- `pct_duty_other` (p. 15, "the remaining 46%"), run `run_share_duty_other`, comparison
  `cmp_share_duty_other` (80 minus 43 candidates).
- `n_prc_best` (p. 13, 35 well-fitting PRCs) and `n_prc_less_well` (p. 14, Fig. 9B caption, 45),
  run `run_prc_split`, comparison `cmp_prc_split` against the 80 candidates (`n_duty_candidates`).
- Model `pacemaker_similarity` (processing, from words, p. 15) with quantities `distinct_value_count`
  and `conductance_difference_count`; data `distinct_min_printed`, `distinct_max_printed` ("ranges of
  2 to 4 of their 6 possible values") and `nearest_diff_printed` ("differ in 2 or 3 conductances",
  entered as `2 to 3` because the paper does not say which of the first and last model differs in
  which number); run `run_similarity`; comparisons `cmp_distinct_min`, `cmp_distinct_max`,
  `cmp_first_nearest_diff`, `cmp_last_nearest_diff`.
- Question `q_input_current_sign` (reading, p. 3): the printed C dV/dt = -sum I - I_input makes a
  positive "depolarizing DC current of 3 or 6 nA" hyperpolarizing; no current-injection run exists yet.
- Question `q_type_examples` (choice, Figs. 2-8 captions): about 25 neurons with printed
  conductances and a stated activity type are not compared, since the model has no activity-type
  output.

## Not added

- "every model has 5 or more conductances in common with at least one other" (Fig. 10 caption,
  p. 15): a lower bound, which has no printed-value form. Checked by hand from the table: the
  smallest such count is 5 of 8 (model 9 against model 5), consistent with the caption.
- Database-wide percentages without a matching count (p. 6: 17% silent, 16% spiking, 19% one-spike
  bursters, 0.5% irregular; p. 9: 86/95/98/99%, 87%; p. 15: 43.3 s, 7.6 s, 3.7 s): they need the
  full database, as the first reader's `q_database_statistics` says.

## Disagreements

None with the first reader's judgements.

## Revision, batch 2

Nothing deleted, and no existing model, datum, run, comparison or question changed. All additions are
appended under a `# Revision, batch 2` marker in each file.

### Shared spike features

- stg_neuron, stg_prc and stg_fi do not detect spikes by threshold. They classify and count voltage
  maxima, the paper's own definition (p. 4, 6, 12); "spikes" are maxima > 0 mV (p. 6). The shared
  `spikes.py` does not define either, so these models are kept as they are.
- New model `stg_fi_shared` (beside `stg_fi`, p. 10-12, Fig. 7F): the same simulation, with the rate from
  `spikes.spike_times` (threshold 0 mV, hysteresis 10 mV, defaults stated in settings) and
  `spikes.firing_rate`. Runs `run_fi_curve1_shared` … `run_fi_curve5_shared` and comparisons
  `cmp_fi_curve1_shared` … `cmp_fi_curve5_shared` against the same Fig. 7F readings. The two models agree
  except on curves 3 and 5 under 3 and 6 nA, where the shared rule counts no spikes. Question
  `q_shared_spike_rate` (choice).

### Results printed as labels

- New quantities `activity_type` (first classification: silent, tonically active, bursting,
  nonperiodic; p. 4, Fig. 2A-D) and `activity_class` (after the reclassifications: silent, spiking,
  one-spike burster, bursting, irregular burster, irregular; p. 5-6).
- New model `stg_activity` (from words, built from stg_neuron): it classifies stg_neuron's simulated
  extrema by the paper's printed criteria. Question `q_activity_protocol` (choice) records the reader's
  protocol choices.
- New conductance data, checked against the page images: Fig. 2A-D (p. 5) `g_*_fig2a` … `g_*_fig2d`, and
  Fig. 3C-D (p. 6) `g_*_fig3c`, `g_*_fig3d`.
- New label data and comparisons (`cmp_<datum id>`, purpose reproduction):
  - `type_fig2a` … `type_fig2d` (p. 5);
  - `class_fig2e_spk`, `class_fig2e_osb` (p. 5);
  - `class_fig3c`, `class_fig3d` (p. 6);
  - `class_fig9d` (p. 13);
  - `class_prc1` … `class_prc4` (p. 13, "regular bursters");
  - `class_pm1` … `class_pm9` (p. 12: the pacemaker search required regular bursters).

  One run `run_activity_<set>` was added for each conductance set.
- Results:
  - Reproduced: Fig. 2A, 2C, 2D, 2E (both neurons), 3D, PRC 2 and 4, and pacemakers 1-6 and 8.
  - Not reproduced (7):
    - Fig. 2B comes out bursting.
    - Fig. 3C comes out a regular burster.
    - Fig. 9D, PRC 1, PRC 3, and pacemakers 7 and 9 come out irregular bursters.

  These are recorded in `q_activity_regular_bursters` (unexplained_difference).
- `q_type_examples` (choice) is kept. Most of the examples it lists are now compared. The rest
  (Fig. 3A-B, 5, 6, 7A, 8A) are listed in the new `q_fig6_grid_labels` (choice).
- New question `q_fig2a_damped` (possible_error, p. 9): "the extremely slowly damped neuron in Fig. 2A"
  (checked against the page image) seems to mean Fig. 3A.

### Fits

- The one fit_quality comparison, `cmp_prc_fig9d_vs_pd` (Fig. 9B, p. 14), is against individual PD-neuron
  dots. They have no printed SD, SEM or error bars, so there is no uncertainty to add. The comparison gives
  residuals and no verdict, and its purpose is unchanged.
