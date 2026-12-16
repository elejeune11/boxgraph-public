# Audit of connor1977

Second, independent reading against the page images (pp. 81-102). Figures were not re-read.

## Values checked (no transcription errors found)

- Appendix parameters, p. 101 (PDF 21): `mshft_appendix` (-5.3), `hshft_appendix` (-12), `phi_38` (3.8), `gNa_120` (120), `ENa_55` (+55), `x_appendix_027` (0.27): all as printed.
- Appendix parameters, p. 102 (PDF 22): `nshft_appendix` (-4.3), `tn_factor_2` (2), `gK_20` (20), `EK_72` / `EK_as_EA` (-72), `gA_477` (47.7), `EA_75` (-75), `CM_1` (1), `gL_03` (0.3), `EL_17` (-17): all as printed.
- p. 85 (PDF 5): `x_original_02` (0.2), `x_fig1a_03` (≈ 0.3), `mshft_fig1a` (9 mV to the left): as printed; the sign convention (left = positive MSHFT) checked against the alpha_m expression.
- p. 91 (PDF 11): `I_74` (7.4), `I_75` (7.5), `n_spikes_74` (one spike), `freq_min_4b_77` (≈ 77), `gA_zero`: as printed.
- p. 92 (PDF 12): `EL_494` (-49.4), `rest_normalEL_72` (≈ -72), `rest_std_68`, `rest_4b_68`, `V_start_68` (-68): as printed.
- p. 93 (PDF 13): `I_816` (8.16), `I_818` (8.18): as printed.
- p. 96 (PDF 16): `I_700` (7.00), `I_711` (7.11), `I_72` (7.2), `tB_factor_3` (3), `tauB3_max_10` (10 ms): as printed.

## Models checked (all match the printed equations)

- `hh_gates_shifted`, p. 101-102: alpha/beta for m, h, n with MSHFT, HSHFT, NSHFT; tau_m, tau_h = (1/3.8)/(alpha+beta), tau_n = (2/3.8)/(alpha+beta): code matches symbol for symbol, signs and constants.
- `ia_gates`, p. 102 and p. 88: A_oo (cube root of the bracket), tau_A, B_oo (fourth power of the denominator), tau_B: constants 0.0761, 94.22, 31.84, 1.17, 28.93, 0.3632, 1.158, 55.96, 20.12, 53.3, 14.54, 1.24, 2.678, 50, 16.027 all as printed. t_p = tau_A ln(1 + 3 tau_B/tau_A) re-derived from the g_A(v,t) expression of p. 88: correct.
- `five_branch`, p. 101 and p. 83: governing equation, Heun integration at 25 us as described; the gA(V-EK) vs E_A = -75 mV discrepancy is already recorded (`q_EA_battery`).
- `mh_intersection`, `ia_leak_ramp`: built on the above; consistent with pp. 85 and 96.

## Changes

- Added datum `freq_max_350` (p. 94, PDF 14): the model's maximum firing rate, printed "approximately 350 spikes/s", not recorded before. Not compared: approximate and its current is not printed.
- Added question `q_max_rate_not_compared` (p. 94; also the "over 100:1" frequency range of p. 96).

## Disagreements

- None with the first reader's judgements (added inputs `mshft_zero`, `hshft_zero`, `tB_factor_one`; rate definition; window choices). The validator warns that these three added inputs have no alternatives; they are definitional (the unshifted axon, the unscaled tau_B), so none was added.

## Validation

- `boxgraph validate`: SOUND (0 errors, 4 warnings: the three added inputs above, and `freq_max_350` not compared, by design).

## Revision, batch 2

Shared spike features (`corpora/action_potential/shared/spikes.py`):

- `five_branch` (model.py, model.yaml; Appendix p. 101 / PDF 21, integration p. 83 / PDF 3): its own 0 mV crossing detector is replaced by `spikes.spike_times` (threshold 0 mV, hysteresis 10 mV, the defaults), and the rate is computed with `spikes.steady_rate`, skipping all but the last interval of the first four spikes, so the record's rate rule (1/last interval, `q_rate_definition`) is unchanged. The departure from the default skip is stated in `settings` (`rate_skip`), with `spike_threshold` and `spike_hysteresis` also stated. Checked against the old code at 7.4, 7.5, 8.16, 8.18, 20, 60 and 100 uA/cm2: rates differ by under 0.2%, spike counts are identical, so the model was changed in place rather than doubled. Question `q_shared_spike_rate` (choice).
- `five_branch_trace`, `ia_leak_ramp`, `vclamp_ka` and the gate models detect no spikes and compute no rates: unchanged.

Results printed as labels:

- New quantities `excitability_class` and `firing_outcome` (dimension category).
- New data `class_fig9` ("class I", p. 96 / PDF 16) and `class_fig11` ("class II", p. 96 / PDF 16, sentence continuing on p. 97).
- New model `fI_class`: the five-branch membrane (tau_B scaled as in `five_branch_trace`) run over an f-I sweep, class by `spikes.excitability_class`, rates by `spikes.steady_rate` (defaults), returned as "class I/II/III". Runs `run_class_std`, `run_class_fig11a` (gbar_K = 10), `run_class_fig11b` (tau_B x 3); comparisons `cmp_class_std`, `cmp_class_fig11a`, `cmp_class_fig11b`. Sweep range a choice, `q_class_sweep`. The standard model gives class I as printed; both Fig. 11 variants give class I against the printed class II: `q_class_fig11` (unexplained_difference).
- New data `outcome_74` ("one spike", Fig. 7 caption, p. 91 / PDF 11), `outcome_75` (printed "fired an infinite train", entered as "repetitive firing", p. 91 / PDF 11), `outcome_816` ("subthreshold response", p. 93 / PDF 13), `outcome_818` ("repetitive firing", p. 93 / PDF 13).
- New model `firing_pattern` (label from the five-branch membrane's spikes over a window, reader's rule); runs `run_outcome_74`, `run_outcome_75` (40 ms, four-branch), `run_outcome_816`, `run_outcome_818` (1500 ms, standard); comparisons `cmp_outcome_74/75/816/818`. Rule a choice, `q_outcome_rule`. The 7.4 and 8.16 uA/cm2 outcomes come out "repetitive firing", in line with the existing count findings (`q_four_branch_one_spike`, `q_threshold_five_branch`).
- The existing text question `q_excitability_class` is kept unchanged.
- The four-branch circuit (the A-current-free contrast) is not classified: the paper prints no class for it (`q_class_sweep`).

Fits:

- The fit_quality comparisons (`fit_fig3a_tauB`, `fit_fig3a_tp`, `fit_fig3b_B`, `fit_fig3b_A3`, `fit_fig5_taun`, `fit_fig1a_h`, `fit_fig1a_m`, `fit_fig1b_h`, `fit_fig1b_m`) rest on points with no error bars and no printed uncertainty (page images PDF 4, 7, 9 checked): no uncertainty to add, purposes unchanged; they now report residuals without a verdict. Question `q_fit_uncertainty` (reading).

Nothing deleted; no datum, model, comparison or question removed.

- `five_branch.simulate` keeps its `record_at` argument and `(spikes, rec)` return, which `ia_leak_ramp` (Fig. 12) uses; `ia_leak_ramp` is unchanged.
- `boxgraph validate` with every model run: SOUND (0 errors, 11 warnings, all present before this revision: six added inputs without alternatives, `freq_max_350` and the four Fig. 10 currents not compared).
