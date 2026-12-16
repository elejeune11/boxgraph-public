# Audit of teeter2018

Second reading, 2026-12-10, against the page images and text of
`corpus/action_potential/2018_Teeter_with_SI.pdf` (born-digital; the extracted text matches the images).

## Checked, no change

- Fig. 2 cell counts (`n_lines_excitatory`, `n_lines_inhibitory`, `n_groups`, `n_inhibitory`,
  `n_excitatory`, `n_all`), p. 6: every count matches.
- `ev_table2` (p. 5), `ev_table3_all`, `ev_table3_inhibitory`, `ev_table3_excitatory` (p. 10), the text
  percentages (pp. 4, 5) and `ev_discussion_all_g1`, `ev_biophys_passive`, `ev_biophys_active` (p. 9):
  all match.
- SI Table 2 (p. 38) columns R, tau, C, El, th_inf, Delta th_inf for all 18 rows, and R_ASC, Q1 for the
  inhibitory and excitatory rows: all match, row order included.
- SI Table 3 (p. 39) scalars for inhibitory and excitatory (Q2, delta t, slope, intercept, a_spike,
  1/b_spike, a_v/b_v, log10 b_v): all match, units included (a_spike in V, 1/b_spike in s).
- SI Table 4 (p. 40) R, tau, C, El, th_inf, Delta th_inf for all 16 clusters: all match.
- `asc_basis_time_constants`, `n_basis`, `n_chosen`, `n_pairs` (p. 47); `avoi_bound_si` (p. 56),
  `avoi_bound_main` (p. 7); stimulus durations (pp. 6, 13, 14); spike cut lengths (pp. 5, 39): all match.
- Models `glif1`-`glif5` against main Eqs. 1-8 (p. 12) and SI Eqs. 1-12 (pp. 44-46): symbols, signs
  (including the printed `- delta V`) and factors are as printed. `glif_params`, `tau_rc`,
  `threshold_above_rest`, `avoi_bound`, `basis_pairs`, `count_total`: correct for what they state.
- No transcription error was found; nothing was corrected.

## Added

- `n_lines_excitatory_table3`, `n_lines_inhibitory_table3`, `n_groups_table3` (p. 10, Table 3 column n),
  with comparisons `cmp_lines_excitatory_table3`, `cmp_lines_inhibitory_table3`, `cmp_groups_table3`
  against the Fig. 2 counts (p. 6). The excitatory rows are entered in Fig. 2's order (Table 3 prints
  Nr5a1 before Scnn1a-Tg3), as the note says.
- `n_per_level_table2` (p. 5, Table 2 Num. cells) and `n_per_level_si` (p. 57, SI p. 42), with
  `cmp_n_per_level`.

## Disagreements and new questions (kind `reading`)

- `q_aspike_symbol` (pp. 39, 47): the SI tables' a_spike and b_spike are not symbols of any printed
  equation; the record's mapping to delta Theta_s and b_s is a reading, now recorded as one.
- `q_reset_intercept_meaning` (p. 46, SI 31): the SI Table 3 'intercept' is used as delta V, but a
  regression of V(t+) on V(t-) has intercept E_L(1 - f_v) + delta V; which regression was done is not
  printed, and the readings differ by about 42 mV for the median cells. Not changed: the runs are the
  first reader's choice.
- `added.yaml` checked: every added input has a basis and alternatives. No change.

## Revision, batch 2

2026-12-11. Nothing was deleted; no printed value or equation was changed.

### 1. Shared spike features

- `glif1`-`glif5` (`model.py`, SI pp. 44-46): the rate output is now the shared `spikes.firing_rate` over
  [0, t_max) (times in ms, times 1000 for Hz), in place of the record's own `n / (t_max / 1000)`. The two are
  the same definition, so no second model was needed, and the shared default is used unchanged (no setting).
  Spike detection is not replaced: GLIF models are hybrid systems whose spike is the threshold-crossing
  event itself (`V > Theta`), with no voltage upstroke for `spikes.spike_times` to find. The models compute
  no threshold, width, adaptation or f-I feature of their own.
- New model `glif_rheobase` (built from `glif1`; SI p. 44): the rheobase from the model's own sweep of 1 s
  steps (p. 14, the long square of the features), by `spikes.rheobase` with its default. The first spike from
  rest is the same in GLIF1-GLIF4, so it stands for the GLIF4 clusters. Added numerical choices, in its
  settings: the sweep (coarse grid, then 1 pA steps) and a 2 ms spike cut length that cannot affect the
  first spike. A direct test reproduces the closed form (Theta_inf - E_L)/R to the 1 pA step.

### New data, runs, comparisons

- `Ithreshold_clusters` (p. 42, SI 27, SI Table 6, I_threshold long square): the 16 cluster medians,
  checked against the page image. The bracketed quartiles are left out: an IQR is printed as a pair and
  `spread` holds one value per point. Same clusters as SI Table 4 (V_rest matches E_L row by row).
- Quantity `rheobase_current`; run `run_rheobase_clusters` (glif_rheobase on `R_clusters`, `C_clusters`,
  `EL_clusters`, `thinf_clusters`, p. 40); comparison `cmp_rheobase_clusters` (purpose validation). The model
  is above the measured median in 14 of 16 clusters, typically by 1.2-1.8 times; recorded as
  `q_rheobase_clusters` (unexplained_difference).
- `source.yaml` pages: added 42 -> "SI 27" and 43 -> "SI 28".

### 2. Results printed as labels

- None printed: the paper gives no class of excitability or qualitative firing label with a criterion. No
  category datum or label comparison added; the reason is recorded as `q_no_class_labels` (choice, p. 8, Fig. 4
  caption on GLIF1/GLIF2 having no adaptation mechanism, a statement of structure, not an outcome).

### 3. Fits

- The record has no `fit_quality` comparison. The one fit it reads (SI Fig. 3, the exponential through a
  single cell's points, p. 19) has no error bars; the error bars it reads (SI Fig. 16, p. 35) are
  bootstrap percentiles of clustering scores, already recorded as `error_bars: range`. No change.

### Not entered

- SI Table 7 (p. 43): f-I slope, average ISI, latency, adaptation and burst index of the same clusters
  would need per-cluster after-spike, reset-rule and spike-cut parameters that SI Table 4 does not print;
  recorded as `q_table7_features_not_run` (unstated_input).

Validator: SOUND (0 errors, 0 warnings), with every model run.
