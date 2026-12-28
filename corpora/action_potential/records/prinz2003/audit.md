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

## Re-read with the revised guide

Second reading of pages 2-16 (text), with the page images of pages 2, 3, 5 and 9. Nothing was deleted or
renamed. No `model.py` was changed, so no result changed. `figures.yaml`, `readings.json`,
`relations.yaml` were not touched.

### Audit of values and equations

- Every scalar in `data.yaml` was checked again against the page text (p. 2-15), and Table 1 and the
  Methods equations against the page images (p. 2, 3): no digit, sign, exponent or unit differs from
  the print, with one exception that follows.
- `pulse_fraction_prc` (p. 12): the paper prints "25%"; the datum held the fraction `0.25` in
  `dimensionless`. Put back as printed: `printed: '25'`, `unit: percent`. The model port is
  dimensionless and the value converts to the same 0.25.
- `gmax_H`, `gmax_leak` (p. 3, "0.05 for IH and Ileak") added: the two grid maxima the record lacked.
- `gmin_Na`, `gmin_CaT`, `gmin_CaS`, `gmin_A`, `gmin_KCa`, `gmin_Kd`, `gmin_H`, `gmin_leak` (p. 3,
  "ranging from 0 mS/cm2 to a conductance-specific maximum") added: the lowest grid value, printed once
  for all 8 conductances.
- `q_fig2b_kca_offgrid` (possible_error, p. 5) added: the Fig. 2B caption prints "KCa 50" (checked on
  the page image), twice the grid maximum of 25 mS/cm2 for IKCa (p. 3). `g_KCa_fig2b` stays as printed.
  This may be why `cmp_type_fig2b` is not reproduced.

### Kind of value (`stat`, `n`, `spread`)

- `pd_prc_fig9b` (p. 14, Fig. 9B caption "(n = 3)"; p. 12 "3 synaptically isolated pyloric
  pacemakers"): `n: 3`. No `stat`: the dots are pooled points, not a mean.
- `rest_diff_timestep` (p. 9) added with the new quantity `resting_potential_difference`: "The mean and
  SD of this difference were -0.08 and 47.67 uV" for the 1,710 silent test neurons: `stat: mean`,
  `n: 1710`, `spread: {sd: '47.67'}`, `reported_only` (it needs the database and the 10,000 drawn
  neurons). `q_rest_diff_sign` (reading): the paper does not say which resting potential is subtracted
  from which.
- The paper prints no other mean with a spread. Its PD-neuron ranges (`range_sw_low`, `range_sw_high`,
  `range_sw_amp`, p. 14) are printed as ranges with no central value and stay as `a to b`; no number of
  neurons is given for them.

### Specimens

- The paper gives nothing: the one recording (Fig. 9C, p. 14, "a PD neuron") and the 3 pacemakers of
  Fig. 9B carry no label. Model neurons ("PRC 1", "curve 1", the Fig. 10 rows) are parameter sets, not
  specimens, and are identified by their conductance data.

### Conventions

- `na_reversal`, `k_reversal`, `h_reversal`, `leak_reversal` (p. 2), `synaptic_reversal` (p. 3),
  `initial_potential` (p. 4), `peak_potential` (p. 5-6), `resting_potential` (p. 6), `slow_wave_lowest`,
  `slow_wave_highest` (p. 14): `convention: {sign: 1, reference: absolute}`, each with the quote it rests
  on in its note. `q_convention_potentials` (reading) records that the paper never writes "inside minus
  outside" and what the declaration rests on.
- `injected_current` (p. 3, 10): `convention: {sign: 1, reference: absolute}`, depolarizing positive,
  as the values are printed ("a depolarizing DC current of 3 or 6 nA"). The note points to
  `q_input_current_sign` and `q_fig7f_current_sign`: the printed equation gives I_input the other sign.
- `resting_potential_difference` (p. 9): no convention declared, the paper does not give the direction
  of the difference (`q_rest_diff_sign`).
- `slow_wave_amplitude`, `area_under_peak` are differences and declare nothing. The paper prints nothing
  relative to a resting or holding level.

### Printed constants inside `model.py`

- No change. `q_constants_in_code` (bookkeeping) lists each number the validator names in `stg_neuron`,
  `stg_prc`, `stg_fi`, `stg_fi_shared`: defaults of the settings `dt` (0.05 ms) and
  `max_transient_maxima` (500), constants of Table 1 (1.5, 27, 46, 65, 75, 300) and of the printed
  integral T (40), and in `stg_prc` the default (-80) of an argument that `run()` always fills from the
  input `Esyn`. None is the datum the warning names; the Table 1 constants are the equation as printed.

### Reaction schemes

- None. The gates are given as steady-state values and time constants (Table 1, p. 2), not as states
  joined by rates.

### Ranges and referents

- `stg_neuron`, inputs `gNa`, `gCaT`, `gCaS`, `gA`, `gKCa`, `gKd`, `gH`, `gleak` (p. 2-3): `range` from
  `gmin_*` (physical_limit) to `gmax_*`, and `referent` ("g_i is the maximal conductance", varied on
  the grid; `known: assumed`). `q_range_kind` (reading): the upper bounds are the authors' chosen grid
  maxima; the schema has no kind for that, and `author_fit` is the nearest, not literally true.
  Declared on `stg_neuron` only; the four models built from it have the same ports.
- `stg_neuron`, input `f` (p. 3): `referent`, `known: mapped` (from Liu et al. 1998, as cited).
- Nothing for the other inputs (reversal potentials, A, C, tau_Ca, [Ca]_0, [Ca]_out): the paper says
  what they are but not how their values are known, and gives no bounds.

### Disagreements

- None with the first reader's judgements. Not done, and left to a person: 44 quantities have neither
  `canonical` nor `canonical_none` (the validator's first warning); none was mapped in this pass.

## Repairs for cross-record comparison

Independent reading of the text of pages 2-16 and of the page images of pages 2 (Table 1), 11 (Fig. 7
caption, Fig. 7C table) and 15 (Fig. 10 table). No figure was rendered or read. Nothing was deleted or
renamed, and no existing `model.py` was changed, so no earlier result changed. The validator says SOUND
with every run made.

### Audit of values and equations

- `data.yaml`, every printed scalar (p. 2-15): digits, signs, exponents, units and pages agree with the
  print. Checked on the page image: `A_area` 0.628 x 10^-3 cm2 (p. 2), the 16 cells `t7c_*` (p. 11), the
  54 conductances `g_*_pm1` ... `g_*_pm9` (p. 15). No transcription error found; no value changed.
- `stg_neuron` (p. 2-3): Table 1 on the page image against `model.py`, term by term (the 7 m_inf, 4
  h_inf, 7 tau_m, 4 tau_h, the exponents 3, 3, 3, 3, 4, 4, 1, the [Ca]/([Ca] + 3) factor of IKCa, the
  bracket of tau_h(INa), the `V - 26.7` of tau_m(IH)), and the Methods equations: as printed.
- `added.yaml`: `T_nernst` (p. 2) is the only unstated input a model needs; it has a basis and three
  alternatives. Nothing to add.

### Registry mapping (point 1)

- All 55 quantities of the record already carried `canonical` or `canonical_none` when this reading
  began (the last line of the section above is out of date; the mapping is not logged in this file).
  Each was checked against `corpora/action_potential/quantities.yaml`: no entry is stretched. Mapped:
  the 5 maximal conductances the registry has (INa, IA, IKCa, IKd, leak), the Na+, K+ and leak reversal
  potentials, area, capacitance, `initial_potential` (membrane_potential), `resting_potential`,
  `temperature`, `injected_current`, and `spike_frequency` and `steady_state_frequency`
  (firing_frequency). Every mapped potential and the current declare a convention (p. 2-4, 6, 10).
- Class labels (p. 4-6): `activity_type` and `activity_class` stay `canonical_none`. They are the
  paper's types of spontaneous activity, not Hodgkin's classes; the paper says its 3-point fI curves do
  not allow one "to decide whether a neuron shows class 1 or class 2 excitability" (p. 12) and prints
  no class for any neuron. Not mapped to `excitability_class`: the source does not support it.
- New quantities `simulated_time_limit`, `maxima_limit`, `pass_count` (p. 4): `canonical_none`, with
  the reason (limits of the paper's protocol; the registry's `time` is the index of a time course).

### Conditions on the datum (point 2)

- `prc1_fig8b` ... `prc4_fig8b` (p. 12; Fig. 8 caption, p. 13) and `bestfit_prc_fig9b` (Fig. 9 caption,
  p. 14): `conditions` added as printed: `synaptic_conductance: 1000 nS`, `synaptic_reversal: -80 mV`
  (p. 3), `pulse_duration_fraction: 25 percent`.
- `pd_prc_fig9b` (p. 12; Fig. 9 caption, p. 14), the paper's one measurement:
  `pulse_duration_fraction: 20 to 30 percent`. The paper prints no temperature, no amplitude of the
  experimental conductance pulse and no saline for it; none was invented (`q_pd_prc_conditions`).
- These three condition quantities have no registry entry (`canonical_none`), so the conditions are
  recorded but cannot be matched across records.
- The fI curves (`fi_curve*_fig7f`, p. 11) carry the injected current as their index, under a mapped
  quantity with its convention; nothing to add. The paper prints no temperature for any simulation
  ("All time constants were doubled to compensate for a temperature difference", p. 3, without values).

### Model inputs (point 3) and roles

- No model holds a condition as a fixed number: the temperature of the Nernst equation is the input
  `T` of `stg_neuron`, `stg_prc`, `stg_fi`, `stg_fi_shared`, `stg_activity`, and the injected current
  is the input `I` of `stg_fi`. No model has two inputs of one canonical quantity.
- `share`, `share_of_difference`, `count_sum`, `table_margins` (p. 6, 10, 11): `role: model` changed
  to `role: processing`. Each reduces counts the paper prints (a percentage of two counts, a sum, the
  margins of the Fig. 7C table) and predicts nothing. `grid_count` and `family_count` stay
  `role: model`: the paper prints their equations (6^8, 8 x 6^7; p. 3, 10). The simulation models
  stay `role: model`.

### Which data set a value

- `g_Na_fig9d` ... `g_leak_fig9d` (Fig. 9 caption, p. 14; text p. 13): `fitted_to: [pd_prc_fig9b]`,
  "Maximal conductances for best fit". `q_fig9d_fitted_to` (reading) says what kind of fit it is (a
  selection among 80 grid neurons) and why the Fig. 10 models are not marked.

### Printed results not compared before

- Protocol totals (p. 4, 15; Fig. 1 caption). Data `t_approach_limit` (10 s), `n_approach_limit` (500),
  `t_pass_limit` (20 s), `n_pass_limit` (1,000), `n_passes_nonperiodic` (4), `n_passes_silent` (one),
  `t_total_nonperiodic_printed` (90 s), `n_total_nonperiodic_printed` (4,500, printed as an upper
  bound), `t_total_silent_printed` (30 s, p. 15). Model `protocol_total` (from words), runs
  `run_protocol_nonperiodic`, `run_protocol_silent`, comparisons `cmp_protocol_time_nonperiodic`,
  `cmp_protocol_maxima_nonperiodic`, `cmp_protocol_time_silent`. By hand: 10 + 4 x 20 = 90,
  500 + 4 x 1,000 = 4,500, 10 + 20 = 30, the printed totals.
- Class shares against the Fig. 7C table (p. 6, 11, 12). Data `pct_silent_db` (17), `pct_spiking_db`
  (16), `pct_osb_db` (19), `pct_irregular_db` (0.5), all p. 6. Model `activity_shares` (processing,
  from words), run `run_activity_shares`, comparisons `cmp_t7c_total`, `cmp_share_silent_db`,
  `cmp_share_irregular_db`, `cmp_share_osb_db`, `cmp_share_spiking_db`. The model run directly gives
  a table total of 1,679,616 (the whole database) and shares of 17.05, 0.52, 19.21 and 15.73%, against
  the printed 17, 0.5, 19 and 16%. `q_fig7c_classes` (reading) records the reading of the table's
  classes that the last two rest on. The earlier "Not added" entry for these percentages is superseded
  for these four; the others there (86/95/98/99%, 87%, 43.3 s, 7.6 s, 3.7 s) still need the database.

### Disagreements

- `range_sw_low`, `range_sw_high`, `range_sw_amp` (p. 14), `range_period`, `range_duration`,
  `range_duty` (p. 12, 15): entered with origin `predicted`; the paper prints them as ranges seen in PD
  neurons and pyloric pacemakers. Left as entered; `q_range_origin` (reading).

### Not done

- The settings `t_transient` (10 s) and `max_transient_maxima` (500) of the simulation models hold the
  values now also entered as `t_approach_limit` and `n_approach_limit` (p. 4). They stay settings, as
  the first reader entered them; making them inputs would change `model.py` and rerun every simulation.
- The verdicts of the new comparisons were not read from a build in this session (only `validate` and a
  direct call of the model could be run); the numbers above are from that call and from hand arithmetic.
