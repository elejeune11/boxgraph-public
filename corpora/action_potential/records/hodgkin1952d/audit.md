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

## Re-read with the revised guide

Third reading (2026-12-21), against the page text and the page images of Tables 1-5 and Fig. 2 (pp. 7, 10, 15, 21,
28, 34). Figures were not rendered or read; `figures.yaml`, `readings.json`, `reading_requests.yaml`,
`relations.yaml`, `validations.yaml` and `cited.yaml` are untouched. Nothing was deleted or renamed.

### Audit (items 1-5)

- Data against the pages: every table entry and text value agrees with the page image; no transcription error
  found, no printed value changed. Equations (12), (13), (20), (21), (23), (24), (26), (29), (31), (34) and the
  flux expressions (p. 532) agree with the models' `equation` and code.
- Printed results not yet compared: none found beyond those the first audit lists.
- Disagreement, `dep_shock92`, `dep_shock20`, `dep_shock12`, `dep_shock98` (added, pp. 534, 536): the basis says
  the paper does not convert charge to depolarization itself. The legends of Figs. 20 and 21 do equate them for
  the calculated curves (mV = mmicrocoulomb/cm2, C_M = 1.0). The added values are unaffected and were not
  changed; question `q_reread_shock_conversion`.
- Disagreement, `hh_cable` (p. 522): a reader's stand-in for the paper's travelling-wave solution, not marked
  `reconstructed`. Left as the first reader has it; question `q_reread_cable_reconstructed`.
- `t1_gKbar` (p. 509): added `basis` with the paper's own reason for 24.31 (Table 1 legend).
- 49 quantities carry neither `canonical` nor `canonical_none` (validator warning). Not changed in this pass:
  most are this record's alone, and for V_Na, V_K, V_l the mapping is the registry owner's decision now that a
  convention is declared (`q_reread_convention_crossing`).

### Kind of value (`stat`, `n`, `spread`)

- `CM_mean`, `VNa_mean`, `VK_mean`, `Vl_mean`, `gK_mean`, `gl_mean`, `gNa_mean_analysed`, `gNa_mean_fresh`
  (p. 520, Table 3 cols. 3-4): `stat: mean` and `spread: {range: [...]}` from the "Range" column. The two
  ranges printed from the less negative end ("-95 to -119", "-4 to -22") are entered lower end first, as the
  schema requires; the `*_range` data keep the printed order. These means are now judged against their ranges
  (this bears on `nagumo1962/val_leak_rest_hh_Vl_mean`).
- `n`: the paper gives no number of axons or trials for any value. None entered.
- `stat: single` on the values of one axon: `t1_gKinf`, `t1_n_inf`, `t1_tau_n`, `t1_alpha_n`, `t1_beta_n`,
  `t1_gKbar`, `t1_gK_rest`, `t1_n_rest` (p. 509); `t2_gNa_p`, `t2_m_inf`, `t2_tau_m`, `t2_alpha_m`, `t2_beta_m`,
  `t2_gNa_p_max`, `t2_gNa_p_rest`, `t2_m_rest`, `gNa_bar_axon17` (pp. 513-514); the ten `fig2_*` values (pp. 506,
  510); `a_fibre`, `R2_fibre`, `CM_fibre`, `theta_measured` (p. 528).
- No sd, sem or confidence interval is printed anywhere in the paper; the Table 5 tracer values (p. 533) are
  printed without a kind or a spread and are left as they are.

### Specimen

- "axon 17": the Table 1 and Table 2 data listed above, `gNa_bar_axon17`, `T_6_exp_fig12`, `fig12l_92_trace`,
  `fig12l_20_trace`, `fig12l_12_trace`, `fig12l_98_trace`, `resp_fig12l_92`, `resp_fig12l_20`, `resp_fig12l_12`,
  `resp_fig12l_98` (pp. 508, 513, 525).
- "axon 18": the ten `fig2_*` values, `fig2A_gK_pts`, `fig2B_gK_pts` (p. 506).
- "axon 14": `T_91_fig13`, `fig13l_trace` (p. 526). "axon 11": `T_205_fig14`, `fig14l_trace` (p. 527).
- "fibre of record C of Fig. 15": `a_fibre`, `R2_fibre`, `CM_fibre`, `theta_measured` (p. 528). The paper gives
  this fibre no number; the label is a description (`q_reread_specimen_labels`).
- Not labelled: `t2_tau_h`, `t2_h_inf`, `t2_alpha_h`, `t2_beta_h`, `t2_h_rest` (p. 514: bracketed entries are
  "not independent measurements obtained in this experiment"); the pooled points of Figs. 4, 5, 7-10; Fig. 22 B
  (an unnumbered axon).
- Runs: none needed `specimen`; each run made on one specimen's data takes it from its inputs.
- Same specimen in other records (for `specimens.yaml`, which does not exist yet): axons 17 and 18 here are
  presumably axons 17 and 18 of `hodgkin1952_hhk`, `hodgkin1952_na_k` and `hodgkin1952_components` (one series
  of axon numbers; Fig. 2 is replotted from 1952b Fig. 13).
- Conditions added with the specimens: `temperature: "6 to 7 degC"` on the Table 1 data and on `t2_gNa_p`,
  `t2_m_inf`, `t2_tau_m`, `t2_alpha_m`, `t2_beta_m` (Fig. 3 and Fig. 6 legends, pp. 508, 513), which the registry
  requires for rate and time constants. Not added to the drawn curves of Figs. 4, 7, 9 or to `t2_tau_h`,
  `t2_alpha_h`, `t2_beta_h` (`q_reread_curve_temperature`). The validator now notes the temperature as named on
  one side only in the comparisons of these columns with `hh_rates`, which has no temperature input.

### Conventions

- `membrane_potential_displacement`, `na_equilibrium_displacement`, `k_equilibrium_displacement`,
  `leak_equilibrium_displacement`, `h_half_potential`, `holding_displacement` (pp. 505-506): `convention: {sign: -1,
  reference: relative, relative_to: resting_potential_added}`. V = E - E_r with depolarization negative, E being
  outside minus inside (p. 503).
- `initial_depolarization`, `membrane_depolarization` (p. 525): `convention: {sign: 1, reference: relative,
  relative_to: resting_potential_added}` (-V, depolarization positive).
- New quantity `resting_potential` (canonical `resting_potential`) and added input `resting_potential_added`
  (-60 mV; alternatives -55, -65, -70, -75): the paper never prints E_r (p. 506). Question
  `q_reread_resting_potential`.
- **Consequence outside this record** (`q_reread_convention_crossing`): values of these quantities that other
  records' validations take from here are now converted to absolute potentials. The validations in
  `hh1952_cellml` (51 references), `fitzhugh1961` (Fig. 8 points) and `nagumo1962` (`Vl_mean`, `Vl_range`) were
  written to take the paper's displacements and need rewiring. They were not rerun.
- Not declared: the current densities ("inward current positive", p. 505; `q_reread_current_sign`); spike
  height and positive-phase amplitude (amplitudes, not levels).

### Printed constants in `model.py`

- `k_inductance` (p. 519): 6.3 is now the input `T_ref`, fed by `T_ref_63` in `run_inductance`. Same arithmetic;
  the full validation ran it again.
- `hh_membrane` (6.3) and all other reported numbers: left, each for the reason in `q_reread_printed_constants`
  (validations.yaml runs `hh_membrane` and `hh_cable` and may not be edited; the rest are the numerals of eqns.
  (12)-(24) or the reader's numerical choices, not the data the validator names).

### Reaction scheme

- `hh_membrane` (pp. 507, 512): `scheme` with three two-state pairs (n and m particles outside/inside, h
  inside/outside) and the rates of eqns. (12), (13), (20), (21), (23), (24), checked at V = 0, -50, -100 mV. No
  closed cycle. The paper gives the other kinetic models (`hh_rates`, `n4_step`, `m3_from_rest`) no further
  states; the scheme is declared once.

### Ranges and referents

- `hh_membrane` inputs CM, gNa, gK, gl, VNa, VK, Vl (p. 520, Table 3): `range` from the "Range" column
  (`CM_range`, `gNa_range_analysed` to `gNa_range_fresh`, `gK_range`, `gl_range`, `VNa_range`, `VK_range`,
  `Vl_range`, all `independent_measurement`) and `referent` from the paper's definitions (pp. 505-507, 512).
  Vl is `fitted` (footnote: chosen to make the ionic current zero at rest). Q10 has a referent and no range (the
  paper prints one value). Question `q_reread_ranges`.
- The rate-equation constants, T, the shocks and the cable constants: the paper gives no bounds. None entered.

## Fourth reading and repairs for cross-record comparison

Fourth reading (2026-12-22), against the page images of Tables 1-5 (pp. 10, 15, 21, 28, 34) and of the collected
equations (pp. 19, 20), and the page text of the figure legends. Figures were not rendered or read. Nothing was
deleted or renamed; no printed value, model code, run, comparison or number of a validation was changed.
Pages in this section are PDF pages (the NNN of `text/page-NNN.txt`); the journal page is the PDF page plus 499.

### Audit (items 1-5)

- Data against the pages: Table 1 (p. 10), Table 2 (p. 15), Table 3 (p. 21, cols. 2-5), Table 4 (p. 28) and
  Table 5 (p. 34) agree with `data.yaml` digit for digit, signs and brackets included. No transcription error
  found, no printed value changed.
- Equations against the pages: eqns. (26), (7), (15), (16) (p. 19) and (12), (13), (20), (21), (23), (24) with
  "appropriate to a temperature of 6.3 C ... scaled with a Q10 of 3" (p. 20) agree with `hh_rates/model.py` and
  the `equation` of `hh_membrane_trace`. No model changed.
- Printed results not yet compared: none found. Pages 29-42 were searched for calculated numbers; what they print
  beyond the tables is in the record (K, the velocities, the inductance, the peak conductances) or is plotted only
  (Figs. 20, 21, 23, 24: the next job's) or approximate (`q_threshold`).
- Unstated inputs: one added, `Er_armstrong_perfused_added` (below). The others have a basis and alternatives.
- Disagreement, `gk_eqn11` (p. 9): it keeps `role: model` although, with g_K0, g_Koo and tau_n taken from a fit,
  it describes one record and predicts no other. Not changed (the first reader's judgement); question
  `q_repair_fig3_fitted_to`.

### Repairs for cross-record comparison

For every record:

1. Registry mapping (`quantities.yaml`): all 72 quantities now have `canonical` or `canonical_none`
   (49 had neither).
   - `k_conductance` -> `potassium_conductance`, `na_conductance` -> `sodium_conductance` (pp. 7, 9, 14, 33:
     g_K and g_Na against time, Figs. 2, 3, 6, 19). Every datum of them names the temperature the entries
     require (`fig19_gK_curve` gained it, below).
   - `time_after_clamp_step`, `time_after_stimulus` -> `time` (pp. 7, 26); each description says its zero.
   - `membrane_depolarization` -> `membrane_potential_displacement` (p. 26: -V, "depolarizations ... are plotted
     upwards"); its convention (sign +1, relative to `resting_potential_added`) was already declared, which is
     what the registry's note asks before a depolarization-positive displacement is mapped.
   - `holding_displacement` -> `holding_potential` (p. 8), convention already declared. A judgement: see
     `q_repair_registry_mapping`.
   - Conventions added to mapped quantities: `resting_potential` `{sign: 1, reference: absolute}`;
     `ionic_current_density` `{sign: -1, reference: absolute}` (p. 6: "inward current positive"), as
     hodgkin1952_na_k and hodgkin1952_components declare it. This settles the declaration `q_reread_current_sign`
     left open; the record holds no datum of a current, so no value is affected.
   - `canonical_none`, the reason on each (43): the three equilibrium displacements V_Na, V_K, V_l (p. 6: the
     registry says the 1952 V_Na, a displacement, is not its absolute entry); `initial_depolarization` (a
     stimulus, not the potential a value was measured at); `final_k_conductance`, `initial_k_conductance`,
     `na_conductance_no_inactivation` (parameters of fitted curves, neither the conductance itself nor its
     maximum); `k_activation`, `k_activation_steady`, `na_activation_m3`, `inactivation_h`,
     `k_conductance_fraction`; `total_membrane_conductance`; `k_current_density`, `total_current_density`,
     `rate_of_depolarization`; the seven features of the spike of Table 4; the six fluxes of Table 5;
     `charge_number`, `efold_voltage`, `k_efold_voltage`, `h_half_potential`, `rate_temperature_factor`,
     `propagation_constant`, `fibre_radius`, `axoplasm_resistivity`, `conduction_velocity`, the three circuit
     elements of p. 41, `membrane_resistance_at_peak`, and `membrane_response_kind` (action potential or
     subthreshold response to one shock is not Hodgkin's class of response to a sustained current; the paper
     gives no class, so nothing is mapped to `excitability_class`).
   - New quantity `shock_strength` (p. 26, charge per unit area), `canonical_none`, for the conditions below.
   - No quantity of the record is the registry's `prepulse_potential`,
     `sodium_inactivation_recovery_time_constant`, `conductance_onset_delay`, `gating_exponent`,
     `firing_frequency`, `spike_count` or `frequency_current_slope`.
2. Conditions on the datum (`data.yaml`), 83 data, each from what the page prints:
   - p. 7 (Fig. 2 legend, "Curve A (V = -25 mV)", "Curve B (V = 0)"): `membrane_potential_displacement: "-25 mV"`
     on `fig2_alpha_n_25`, `fig2_beta_n_25`, `fig2_tau_n_25`, `fig2_gKinf_25`, `fig2_gK0_25`, `fig2A_gK_pts`,
     `fig2A_gK_curve`; `"0 mV"` on `fig2_alpha_n_rest`, `fig2_beta_n_rest`, `fig2_gKinf_rest`, `fig2_gK0_rest`,
     `fig2_tau_n_rest`, `fig2B_gK_pts`, `fig2B_gK_curve`. These had the potential only in the id and the note.
   - pp. 10, 15 (row "(0)" of Tables 1 and 2): `membrane_potential_displacement: "0 mV"` on `t1_gK_rest`,
     `t1_n_rest`, `t2_gNa_p_rest`, `t2_m_rest`, `t2_h_rest`.
   - p. 26 (Fig. 12 legend): `temperature: "6 degC"` and `initial_depolarization` (90, 15, 7, 6 mV) on
     `fig12u_{90,15,7,6}_curve` and `resp_fig12u_{90,15,7,6}`; `temperature: "6 degC"` and `shock_strength`
     (92, 20, 12, 9.8 nC/cm^2, printed in mmicrocoulomb/cm2) on `fig12l_{92,20,12,98}_trace` and
     `resp_fig12l_{92,20,12,98}`.
   - p. 27 (Fig. 13 legend): `fig13u_curve` 6 degC, 15 mV; `fig13l_trace` 9.1 degC. p. 28 (Fig. 14 legend):
     `fig14u_curve` 18.5 degC, 15 mV; `fig14l_trace` 20.5 degC. p. 33 (Fig. 19 legend): `fig19_gK_curve`,
     `fig19_h_curve` 6 degC, 15 mV. p. 38 (Fig. 22 legend): `fig22a_curve` 6 degC; `fig22b_trace` 18.5 degC.
   - p. 28 (Table 4, column "Stimulus") and p. 34 (Table 5, column "Stimulus (mV)"): `initial_depolarization`
     on the 39 rows `t4_m185_15_*`, `t4_m63_100_*`, `t4_m63_90_*`, `t4_m63_15_*`, `t4_m63_7_*`, `t5_m185_15_*`,
     `t5_m63_15_*` (15, 100, 90, 15, 7, 15, 15 mV), beside the temperature they had.
   - Not added, each for a reason in `q_repair_conditions_left`: the drawn curves of Figs. 4 and 7 (pp. 12, 16;
     the legends print "at 6 C", but the earlier reader's reason in `q_reread_curve_temperature` holds: the
     validations of hh1952_cellml take these curves with no label for a temperature difference); the
     anode-break rows of Tables 4 and 5 (p. 37); `Rs_printed`, `Rp_printed` (p. 41); the Fig. 9 curves and the
     h columns of Table 2, as before.
   - `fitted_to` (p. 10: "eqn. (11) with a value of tau_n chosen to give the best fit"): `t1_tau_n_A` to
     `t1_tau_n_L` name `fig3_gK_pts_A` to `fig3_gK_pts_L`. g_Koo is not said to be fitted and names nothing.
3. Model inputs:
   - `hh_rates` (p. 20): no temperature input was declared. Its code holds no temperature: it is the expressions
     for 6.3 degC, unscaled, so an input would be one the code ignores. The temperature is stated on the run
     instead (next section). `q_repair_rates_temperature`.
   - `hh_membrane` and the models built from it: 6.3 stays in the code, for the reason the third reading gives
     (`q_reread_printed_constants`); they take the temperature of the calculation as the input T already.
   - Two inputs of one canonical quantity (pp. 20, 41): `q10_factor` and `k_inductance` each take T and T_ref,
     both `temperature`; each port's `description` now says which is the temperature of the experiment and which
     the 6.3 degC reference. No other model has two inputs of one mapped quantity.
   - Roles: checked every model. `table1_analysis`, `table2_analysis`, `n_from_gk`, `m_from_gna`,
     `rates_from_gk`, `h_rest_from_gbar` reduce the paper's own data and are already `role: processing`. The
     others are equations of the paper's model; none was changed (`gk_eqn11`: see the disagreement above).

For this record:

- (a) Validations against armstrong1977 (`validations.yaml`, `val_tauh_armstrong1977_*`, seven): checked. Neither
  paper states the resting potential of armstrong1977's internally perfused axons; this paper prints only
  displacements from a resting potential it never gives (p. 7). Each validation now carries a `note` saying so,
  and the assumption is an added input of its own, `Er_armstrong_perfused_added` (-60 mV; alternatives -65, -70,
  -37.7). Their inputs (`V_armstrong_*`), alternatives and numbers are unchanged. `q_repair_armstrong_frame`.
- (b) Validations of the tau_h formula against Table 1 of hodgkin1952_inact, the -29 mV entry
  (`val_tauh_fit_inact_tau38`, `val_tauh_fit_inact_tau39`; the same holds for `_tau37`, `_tau39t` and
  `val_tauh_inact_two_pulse`): checked, and **the source does not support the report**. That table's tau_h is
  the time constant with which h approaches its steady state at the conditioning displacement (its p. 503,
  footnotes), and this paper uses the same entries as tau_h for Fig. 9 at V > -30 mV (p. 18, method B). The two
  sides are one quantity. Only a `note` was added to each of the five, saying what corresponds and what does
  differ (6 against 6.3 degC, one or two printed digits, the displaced origins). Ids, inputs and purposes are
  unchanged. `q_repair_tauh_m29`.
- `run_rates_rest` (p. 20): the run stated no temperature. Its one input, `V_rest`, now carries
  `temperature: "6.3 degC"` with a note that this is the temperature the rate expressions hold for (the resting
  state itself is defined at any temperature, p. 8). The outputs of the run, from which the matrix takes the
  conditions of `hh_rates`, now state 6.3 degC. `V_rest` also feeds `run_vh` and is the baseline of
  `val_hinf_f13*`, which already carry `conditions_ok` for their temperatures; no number changes.

Checked by validating with runs: SOUND (0 errors). No input value of any run was changed, so the computed values
are those of before; the verdicts were not compared one by one with the earlier build. Two things change in what is
reported: the time constants behind the eqn. (11) curves of Fig. 3 now name the points they were fitted to (the
comparisons with those points, `fit_fig3_pts_*`, were already entered as fit_quality, so only the lineage gains);
and one comparison gained a note that the temperature is named on one side only (`cmp_fig19_gK`: the Fig. 19
curve now names 6 degC and the run's temperature datum names none). That the outputs of `run_rates_rest` now
carry 6.3 degC rests on the engine's rule that a run's outputs take the conditions of its inputs; it was not
checked in a built matrix here.

Questions added: `q_repair_armstrong_frame` (unstated_input), `q_repair_tauh_m29`, `q_repair_registry_mapping`,
`q_repair_conditions_left`, `q_repair_fig3_fitted_to` (reading), `q_repair_rates_temperature` (choice).

For other records (not edited here): the validations of hh1952_cellml that take `fig4_*_curve` and `fig7_*_curve`
are why those curves still name no temperature; once they carry a label for 6 against 6.3 degC the legends'
"at 6 C" can go on the data. With armstrong1977's pulse potential declared absolute, `val_tauh_armstrong1977_*`
could take its data directly and leave the conversion to the engine.
