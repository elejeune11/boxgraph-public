# Audit of hodgkin1952d

Second, independent reading against the page images (2026-12-10). Figures not read (left to the next job).

## Checked and found as printed (no change)

- Table 1 (p. 10), all 12 rows of cols. 2-6 and the bracketed (-oo) and (0) rows: digits match the page image.
- Table 2 (p. 15, rotated): every column (g'_Na, m_oo, tau_m, alpha_m, beta_m, tau_h, h_oo, alpha_h, beta_h), the
  (-oo) and (0) rows, and the bracketed entries listed in the notes, including the sign of beta_m = (-0.14) at -88 mV.
- Table 3 (p. 21, rotated): col. 2 values chosen (1.0, -115, +12, -10.613, 120, 36, 0.3) and cols. 3-4 means and ranges.
- Table 4 (p. 28, rotated): all 7 rows x 8 columns, signs of the peak intervals (-0.016, +0.012, +0.16, ...).
- Table 5 (p. 34, rotated): theoretical rows 1-4 and experimental rows 5-7; caption on flux integration limits.
- Text values: kT/e = 25 mV, six charges, 4.17 mV (p. 5); e-fold 4 mV for g_Na (p. 4); Fig. 2 legend parameters (p. 7);
  alpha_n, beta_n of Fig. 2 (p. 11); Q10 = 3 and 6.3 degC (p. 20); 3.84 (p. 27); K = 10.47, a = 238 um,
  R2 = 35.4 ohm cm, C_M = 1.0, 18.8 and 21.2 m/s (p. 29); V0 = 0.1 mV (p. 25); 820, 1900 ohm, 0.39 H at 25 degC,
  0.2 H (p. 41); V = +30 mV for anode break (p. 37); V_h about -2 (p. 18).
- Equations against the page images: (6)-(10) p. 8; (12), (13) p. 11 and p. 20; (14)-(19) pp. 13-14; (20)-(24)
  pp. 16-17, 20; (25) p. 18; (26) p. 19; (29) p. 23; (31)-(33) p. 25; (34) p. 29; flux expressions p. 33; (35) p. 39.
  The rate functions in `hh_membrane/model.py` and `hh_rates/model.py` match the printed (12), (13), (20), (21),
  (23), (24) including signs; eqn. (31) and (32) in `hh_propagated_k` match p. 25; the initial conditions of the
  membrane runs match p. 23, those of the anode break p. 37, and the flux integration limits the Table 5 caption.
- `added.yaml` (gKbar_axon18 = 34 with alternatives 26, 49, 36, 24.31): has a basis and real alternatives. The two
  Fig. 2 points imply 31.7 and 33.6 m.mho/cm2; the choice is the first reader's and is left as is.

## Changes

- `gNa_mean_analysed`, `gNa_range_analysed` (p. 21, Table 3 col. 5): `from_source` was `hodgkin1952_components`
  (1952b); the page prints "Fully analysed results, Table 2" in a brace with "Fresh fibres, p. 465", both referred to
  "Hodgkin & Huxley (1952a)". Changed to `hodgkin1952_na_k`, and the note's "1952b" to 1952a. Transcription error.
- `k_inductance/model.yaml` (p. 39, eqn. 36): the equation string gave the bracket as
  "[(1 - n0) dalpha_n/dV - n0 dbeta_n/dV]", an algebraic rearrangement; the page prints
  "{d alpha_n/dV - n0 d(alpha_n + beta_n)/dV}". Restored the printed form. The two are identical, so `model.py` is
  unchanged.
- Added `efold_gk_measured` (p. 4): the e-fold figure for g_K, printed "5-6 mV" (from 1952a), a measurement left out;
  new quantity `k_efold_voltage` (kept apart from the g_Na e-fold voltage).
- Added `cc_R_peak` (25 ohm cm2, measured) and `cc_g_peak` (40 m.mho/cm2, derived) of Cole & Curtis (1939) (p. 31);
  new quantity `membrane_resistance_at_peak`. Added validation `val_gpeak_colecurtis` (membrane AP, 6.3 degC, 15 mV
  against 40 m.mho/cm2), the comparison the paper makes on pp. 529-530 with Fig. 16. The first reader had left these
  out as approximate; the 25 ohm cm2 is printed without qualification, so it is recorded as a measurement.
- Added questions `q_audit_temperature_6_vs_63` (p. 26: figure legends say 6 degC, tables and text 6.3 degC),
  `q_audit_inductance_3fold` (p. 41: the 3-fold rise of L per 10 degC fall follows exactly from Q10 = 3, not compared
  separately), `q_audit_gpeak_range` (p. 31: "31 to 53 m.mho/cm2" is the Table 4 extremes rounded).

## Disagreements

- None with the first reader's judgements. The data, models, runs and comparisons cover every numerical result the
  paper prints from its models, apart from the approximate threshold statements ("about 6 mV", "about 8 mV",
  "about 15 mV", p. 36), already recorded in `q_threshold`.

## Revision, batch 2

1. Shared spike features (`corpora/action_potential/shared/spikes.py`):
- No model of the record detects spikes or computes a rate, an interspike interval, adaptation or an f-I feature.
  `hh_membrane` (and `hh_anode_break` and `hh_cable`, which use its `features`) measure what the Table 4 column
  heads define (p. 527): height from rest, rising phase from 20 mV, falling phase to the base line, positive phase,
  and the interval between the peaks. The shared code has no counterpart for these. Its threshold (5% of the maximum
  dV/dt) and half-height width are printed nowhere in the paper, so a shared-code variant would have nothing to
  compare with. These models are unchanged, which keeps their cached runs. The reason is in the new question
  `q_rev2_table4_definitions` (p. 26).
- The paper reports no repetitive firing of its model under a constant current, no f-I relation and no class of
  excitability (checked pp. 34-42; the only constant-current calculation is the linear eqn. (35), Fig. 23A, p. 39).
  So no rate, f-I sweep or class label is entered. The threshold "about 6 mV" / "about 8 mV" (p. 36) stays
  approximate and without a verdict (`q_threshold`).

2. Results printed as labels:
- Added quantity `membrane_response_kind` (dimension category).
- Added model `hh_membrane_response` (built from `hh_membrane`). It runs eqn. (26) after a short shock and labels
  the response "action potential" or "subthreshold response". The spike count is the shared `spikes.spike_peaks`,
  with settings polarity -1 and a level of 50 mV depolarization from rest instead of the default 0. The resting
  state before the shock is prepended to the trace. These choices are in `q_rev2_response_rule`.
- Added data `resp_fig12u_90`, `resp_fig12u_15`, `resp_fig12u_7` ("action potential", predicted) and
  `resp_fig12u_6` ("subthreshold response", predicted), from p. 26: "Three calculated membrane action
  potentials" and "One solution for a stimulus just below threshold". The 6 mV curve is the subthreshold one,
  checked on the page image.
- Added data `resp_fig12l_92`, `resp_fig12l_20`, `resp_fig12l_12` ("action potential", measured; Fig. 12
  legend, p. 26) and `resp_fig12l_98` ("subthreshold response", measured; p. 36, "One such response is shown
  in Fig. 12").
- Added runs `run_resp_fig12u_{90,15,7,6}` with comparisons `cmp_resp_fig12u_{90,15,7,6}` (reproduction).
- Added runs `run_resp_fig12l_{92,20,12,98}` with comparisons `val_resp_fig12l_{92,20,12,98}` (validation). These
  use the existing added inputs `dep_shock*` (charge over C_M).
- Added question `q_rev2_shock_98` (unexplained_difference, p. 36). The model fires at 9.8 mV, but axon 17 did
  not. This is the paper's own 6 against 8 mV threshold difference, and the verdict rests on the added
  conversion `dep_shock98`.

3. Fits:
- No change needed. The data the fit_quality comparisons use (Tables 1 and 2; the points of Figs. 2, 4, 5, 7-10)
  print no uncertainty: no ±, SD, SEM or error bars. The only "±" in the paper are the current polarities in the
  Fig. 23 legend (p. 40), which are not uncertainties. Those comparisons now report residuals without a verdict.
  No purpose was changed.

- Disagreements with the first reader: none.
