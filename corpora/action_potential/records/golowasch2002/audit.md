# Audit of golowasch2002 (second reading, 2026-12-16)

Checked against the page images (PDF pp. 1-3) and the text layer.

## Values checked, no transcription error found

- Uniform ranges `gNa_range_hi` 800, `gKd_range_hi` 200, `gCa_range_hi` 5, `gA_range_hi` 75, `gKCa_range_hi` 300, `gleak_printed` 0.01 (mS/cm2), `ca_ratio_printed` 1.25, `tau_Ca_printed` 200 ms (p. 1): match.
- `n_models_printed` 2000, `n_one_spike_printed` 164, `pct_ellipse_printed` 28% (p. 2): match.
- Averaged model `avg_gNa` 283, `avg_gKd` 38.0, `avg_gCa` 3.45, `avg_gA` 26.2, `avg_gKCa` 146 (Fig. 2B caption, p. 2): match.
- SDs `sd_gNa` 241, `sd_gKd` 50.6, `sd_gCa` 1.18, `sd_gA` 20.1, `sd_gKCa` 88.6 (Fig. 3 caption, p. 2): match.
- Examples 1-3 (`ex1_*`, `ex2_*`, `ex3_*`, `ex123_*`: 400/20.0, 50.0/20.0, 50.0/100, Ca 4.0, A 5.0, KCa 250; Fig. 2A caption, p. 2): match, and agree with the Fig. 2A bar charts (Na and 4 x Kd).
- Examples 4 and 5 (`ex4_*` 229, 60.2, 2.72, 36.0, 158; `ex5_*` 296, 26.4, 2.89, 15.5, 90.6; Fig. 3B caption, p. 2): match.
- Activity labels `ex1_label` to `ex5_label`, `avg_label` (p. 2): match.

## Models

- `stg_liu_burster` (p. 1): the paper prints no equations; the model is marked `reconstructed`. Its gating functions were checked line by line against the prinz2003 record's `stg_neuron` (Table 1): identical apart from the `tau_factor` scaling and the absent H current (this paper names five voltage-dependent conductances and a leak, as the model has). gCaS = gCaT / 1.25 follows the record's reading (q_ca_ratio_direction). No change.
- `stg_population`, `stg_ellipse` (p. 2): sampling ranges and the ellipse definition match the text. The examples 4 and 5, said to lie "within 1 SD of the mean", have summed squared z-scores of 0.88 and 0.95 over the five conductances, so they lie inside the record's 5-D ellipsoid, which supports its reading. No change.

## Added by the audit

- Data from Fig. 1 caption, p. 2 (measured, previously left out): `n_prep_fig1` (22), `gKd_meas_fig1` (0.77 ± 0.27 nS), `gKCa_meas_fig1` (6.05 ± 2.15 nS), `gA_meas_fig1` (1.58 ± 0.50 nS), `fold_gKd_fig1` (3.1), `fold_gKCa_fig1` (4.0), `fold_gA_fig1` (2.9). Also `clamp_V_printed` (+20 mV, p. 1), used as their condition. The quantities for these are new in quantities.yaml. No model predicts them; they are there for validation by other records and for the Fig. 1 figure reading.
- Question `q_fold_range_wording` (reading, p. 2): the text says "three- to fourfold", but the caption gives 2.9 for gA.
- Question `q_ca_buffer_audit` (reading, p. 1): only the buffering time constant is stated to differ from Liu et al.; whether the other Ca2+ constants from prinz2003 are Liu et al.'s is unchecked.

## Disagreements

- `f_added`, `Ca_out_added`, `EK_added` (added, no page; the paper prints none of them): they have no alternatives, but they set the Ca2+ drive that the paper links to one- versus multi-spike bursting (p. 3), so they could change the label verdicts. Recorded as question `q_added_alternatives_audit` (reading). The values themselves are left unchanged.
- The other added inputs all have a basis. The ones without alternatives (area, C, Ca0, V0, Ca_init) should not change the activity, as their bases explain.

## Re-read with the revised guide (2026-12-21)

Second independent reading of pp. 1-3 against the page images, and the fields the revised guide adds.

### Values and models checked again

- Every printed value of `data.yaml` (pp. 1-2) was compared with the page image again: digits, sign, exponent, unit and page all match; no transcription error, nothing corrected.
- `stg_liu_burster`, `stg_population`, `stg_ellipse` (pp. 1-2): the paper prints no equation, so there is none to check symbol by symbol; the declared inputs match what the Methods name. No model code was changed, so no result changes.
- Validator warning on `stg_liu_burster` (model.py holds 0.05 and 300): left as it is. The 0.05 is the default integration step in ms (a setting), not the added 0.05 uM of `Ca0_added` / `Ca_init_added`, which are already inputs; the 300 is a constant of the reconstructed CaS inactivation time constant (prinz2003 Table 1), not the 300 mS/cm2 of `gKCa_range_hi` (p. 1). Neither is a number this paper prints for the model, so making them inputs fed by those data would be wrong.

### Added

- `n_ellipse_printed` (500, p. 2): the number of neurons drawn inside the 1 SD ellipse, printed but so far only in a note. Not wired into `run_ellipse`, which draws fewer by the first reader's choice (`q_population_size`).
- `EK_clamp_printed` (-80 mV, origin assumed, p. 1): the potassium reversal potential the authors assume in computing the Fig. 1 conductances; it was only quoted in the basis of `EK_added`.
- `ptx_bath_printed` (10^-5 M) and `ttx_bath_printed` (10^-7 M), p. 1: the bath concentrations, exponents read from the page image (the text layer has "10⫺5", "10⫺7"). New quantities `ptx_concentration` (canonical_none) and `ttx_concentration` (canonical: ttx_concentration).
- Kind of value, p. 2: `stat: mean, n: 164` on `avg_gNa`, `avg_gKd`, `avg_gCa`, `avg_gA`, `avg_gKCa` ("the average conductances of all the one-spike bursters", 164 of them); `stat: mean, n: 22` on `gKd_meas_fig1`, `gKCa_meas_fig1`, `gA_meas_fig1` ("Means and SDs", 22 preparations; the SD stays in `printed` as "± SD", so no separate `spread`); `n: 22` on `fold_gKd_fig1`, `fold_gKCa_fig1`, `fold_gA_fig1`; `n: 500` on `pct_ellipse_printed`.
- Conventions (`quantities.yaml`): `{sign: 1, reference: absolute}` on `k_reversal` and `clamp_potential` (printed plainly, -80 mV and +20 mV, p. 1) and on `na_reversal`, `leak_reversal`, `initial_potential` (added values only, on the model's absolute scale). The paper never writes "inside minus outside"; what the declaration rests on is in question `q_convention_potentials` (reading, p. 1). The paper prints no current or flux value, so none has a convention.
- `clamp_potential`: `canonical_none` (the registry has a holding potential, not a test potential).
- Referents (`models/stg_liu_burster/model.yaml`, p. 1): `referent` on the inputs `gNa`, `gKd`, `gCaT`, `gA`, `gKCa`, `gleak`, saying what each stands for in the paper's words (gCaT: "Values reported are for the fast component only"), `known: assumed` (chosen by the authors, not measured or fitted).
- Questions: `q_convention_potentials`, `q_sd_mean_ratio` (p. 1: the printed SD to mean ratio 1/sqrt(3) is a result of the sampling rule but cannot be entered as printed, so it is not compared), `q_ranges_not_declared` (p. 1), `q_avg_spread_not_attached` (p. 2), `q_model_neuron_labels` (p. 2).

### Nothing in the paper for

- Specimen: none. The 22 preparations of Fig. 1 (p. 2) are not labelled; the labels 1-5 are model neurons, not preparations (`q_model_neuron_labels`). No match for `specimens.yaml`.
- Spread printed apart from a value: the SDs of the one-spike bursters (Fig. 3 caption, p. 2) are data of their own and were not attached to the means as `spread` (`q_avg_spread_not_attached`).
- Ranges on model inputs: not declared; the printed sampling ranges (p. 1) fit no bound kind and their lower ends are not data (`q_ranges_not_declared`).
- Reaction scheme: none. The model is Hodgkin-Huxley gates whose kinetics the paper does not print; no set of states with transition rates is stated.
- Relative or reversed-sign quantities: none; nothing is printed relative to a resting or holding level.

### Disagreements (not changed)

- The lower ends of the sampling ranges (the printed "0" of "0 - 800" and the others, p. 1) are in the code of `stg_population` rather than data. Left as the first reader's choice; see `q_ranges_not_declared`.
- The earlier disagreement on added inputs without alternatives (`f_added`, `Ca_out_added`, `EK_added`; `q_added_alternatives_audit`) stands; the validator still warns about them.

## Re-read of 2026-12-22

Third independent reading of pp. 1-3 against the page images.

- Every printed value of `data.yaml` checked again against the page images (pp. 1-2): digits, sign, exponent, unit and page match, including the exponents of `ptx_bath_printed` (10^-5 M) and `ttx_bath_printed` (10^-7 M) and the signs of `clamp_V_printed` (+20 mV) and `EK_clamp_printed` (-80 mV), p. 1. No transcription error; no value changed.
- Models (pp. 1-2): the paper prints no equation, so there is none to check symbol by symbol. No `model.py` was changed, so no result changes.
- No printed model result is left uncompared, apart from those the questions already name (`q_sd_mean_ratio`, p. 1; `q_n_spike_averaging`, p. 3). Nothing removed; every id stays.

## Repairs for cross-record comparison

### 1. Quantities mapped to the registry (`quantities.yaml`)

All 50 quantities now have `canonical` or `canonical_none` (36 had neither).

- `initial_potential` (added value only, no page): `canonical: membrane_potential`; it is the model's membrane potential V at t = 0, as the prinz2003 record maps its own. Its convention (absolute) was already declared.
- `clamp_potential` (p. 1): changed from `canonical_none` to `canonical: membrane_potential`, convention unchanged (`{sign: 1, reference: absolute}`, "+20 mV" printed signed). It is the condition of the Fig. 1 measurements, and a condition is lost to the matrix unless its quantity is mapped; the armstrong1977 and connor1977 records map the same kind of potential the same way. This reverses the previous re-read's choice; the other reading is kept in question `q_clamp_potential_mapping`.
- `canonical_none`, each with its reason:
  - `g_ca_max` (pp. 1-2): the paper's "fast" Ca2+ current is given no threshold class, so it is neither the registry's T-type nor its L-type entry (as the prinz2003 record says of its `g_cat_max`).
  - `g_na_range_max`, `g_kd_range_max`, `g_ca_range_max`, `g_a_range_max`, `g_kca_range_max` (p. 1): limits of a sampling range, not a neuron's maximal conductance.
  - `g_na_sd`, `g_kd_sd`, `g_ca_sd`, `g_a_sd`, `g_kca_sd` (Fig. 3 caption, p. 2): spreads, not conductances.
  - `g_kd_max_times4` (Fig. 2, p. 2): four times a conductance, a plotting scale.
  - `peak_g_kd_ic`, `peak_g_kca_ic`, `peak_g_a_ic`, `peak_g_kca_ic_third` (Fig. 1 caption, p. 2): whole-cell conductances in nS at +20 mV, no area printed; the registry's entries are maximal conductances per unit area. Not stretched.
  - `fold_range_g_kd_ic`, `fold_range_g_kca_ic`, `fold_range_g_a_ic`, `preparation_count`, `preparation_rank`, `bar_position`, `neuron_count`, `neuron_percentage` (p. 2): ratios, counts and indices with no registry entry.
  - `activity_pattern` (p. 2): the spontaneous activity of a model neuron (silent, tonic, n-spike burster), not a Hodgkin class of response to a sustained current. The paper prints no class 1/2/3 label anywhere, so nothing is mapped to `excitability_class`.
  - `spikes_per_burst`, `cycle_period`: per burst of a spontaneous rhythm; the registry's `spike_count` is of a response to a stimulus and it has no bursting quantity (as the prinz2003 record says).
  - `ca_fast_slow_ratio`, `ca_buffer_time_constant` (p. 1), `ca_current_to_concentration`, `resting_ca`, `extracellular_ca`, `initial_ca`, `time_constant_factor`, `one_spike_area_limit` (added, no page): no calcium, buffering or classification-rule entry in the registry.
- Conventions: every mapped quantity whose sign or zero matters already declares one (`na_reversal`, `k_reversal`, `leak_reversal`, `initial_potential`, `clamp_potential`: absolute). The conductances, area, capacitance, temperature and TTX concentration need none.

### 2. Conditions on the datum (`data.yaml`)

- `gKd_meas_fig1`, `gKCa_meas_fig1`, `gA_meas_fig1`, `fig1_kd_data`, `fig1_kca3_data`, `fig1_a_data` (values Fig. 1, p. 2; conditions p. 1): beside `clamp_potential: "20 mV"` they now carry `k_reversal: "-80 mV"` ("assuming a potassium reversal potential of -80 mV"), `ttx_concentration: "10^-7 M"` and `ptx_concentration: "10^-5 M"` ("adding 10^-5 M picrotoxin (PTX) and 10^-7 M tetrodotoxin (TTX) to the bath"). Three of the four are under quantities mapped to the registry; picrotoxin has no entry.
- Not printed, so not added (question `q_fig1_conditions_unprinted`, p. 1): the temperature, the holding potential, the saline and the cell size of the Fig. 1 measurements. The paper refers to Golowasch et al. (1999), which is not in the corpus.
- `fold_gKd_fig1`, `fold_gKCa_fig1`, `fold_gA_fig1` (p. 2): left without conditions. They are ratios of two of those conductances, and the comparisons `cmp_fig1_*_fold` set them against run outputs.
- The model data (ranges, examples, means, SDs, labels; pp. 1-2) are parameters and results of simulations; the paper prints no condition for them (no temperature, no reversal potential, no applied current), so none was added. No specimen is named (as before, `q_model_neuron_labels`).

### 3. Model inputs

- No model computes a registry quantity that requires a condition (no time constant, rate or time-varying conductance is an output), and no `model.py` holds a temperature or another condition as a fixed number: the temperature of the Nernst potential is already the input `T` (`T_added`) of `stg_liu_burster`, `stg_population` and `stg_ellipse`. Nothing to change.
- The constants inside `stg_liu_burster/model.py` are the reconstructed kinetics (prinz2003 Table 1), which this paper does not print (p. 1); they stay in the code, as the previous re-read said of the validator's warning.

### Roles and inputs of one canonical quantity

- Roles checked for all twelve models. `stg_liu_burster`, `stg_population`, `stg_ellipse` (pp. 1-2) simulate the paper's model: `role: model` is right. The nine models that reduce or restate printed and read values (`bar_na`, `bar_kd4`, `ellipse_na`, `ellipse_kd`, `fold_range_kd`, `fold_range_kca`, `fold_range_a`, `hist_total_na`, `hist_total_kd`; Figs. 1-3, p. 2) already say `role: processing`. No change.
- `bar_na`, `ellipse_na`, `ellipse_kd` (p. 2) each take two inputs of one canonical quantity (the printed value, and the figure reading used only for its position): a `description` on each of the two inputs now says which is which. Only `model.yaml` was edited, not the code; the validator reports the same results. `bar_kd4` takes two different quantities and needed nothing.

### Notes of the brief that do not apply to this record

- Class labels: none printed (see `activity_pattern` above).
- The points for named records (hodgkin1952d, vandenberg1991, armstrong1977 and the others): none names golowasch2002.

### Validator

- SOUND, 0 errors, 12 warnings (13 before: the unmapped-quantities warning is gone). The rest are as before and are the first reader's choices or the figure job's: added inputs without alternatives (`q_added_alternatives_audit`), the constants in `stg_liu_burster/model.py`, `stg_population` not refined, and `fig3c_na_data`, `fig3c_kd_data` reported as never compared with a run although `cmp_fig3c_*_total` compare their totals.
