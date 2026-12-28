# Audit of goldwyn_code

## 2026-12-22

Second, independent reading of `corpus/action_potential/code/goldwyn_code` (StochasticHH_ObjectOriented.py,
README.html, NOTE_MODELDB_SOURCE.txt) against the record. No earlier audit.md existed.

### 1. Version

- `source.yaml` `version`: `boxgraph digest` gives `sha256:04b16bdbb30cdd054c95bec7deceab8cbfc980f0983eb06a2f00b5ad44df7401`,
  the value recorded. The code present is the code that was read.

### 2. Values of data.yaml against the file

No transcription error found; nothing corrected. Checked digit, sign, unit, line and quote of each:

- `C_code`, `gNa_code`, `ENa_code`, `gK_code`, `EK_code`, `gL_code`, `EL_code`: lines 22-28, as written. Units
  are the code's comments (`muF /cm**2`, `mS/cm**2`, `mV`).
- `na_density_code`, `k_density_code`: lines 118-119. The unit 1/um^2 is the first reader's (said in each
  note and in `q_area_unit`); the code writes bare 60 and 18.
- `area_default` (line 68), `noise_std_default` (line 71), `dt_default` and `t_end_default` (line 60),
  `stim_amp_default`, `stim_on_default`, `stim_off_default` (line 65; the unit uA/cm2 is the code's comment,
  ms is from the plot label of line 312, 'Time (ms)').
- `am_a`, `am_v0`, `am_s` (line 342), `bm_b`, `bm_s` (346), `ah_b`, `ah_s` (350), `bh_b`, `bh_v0`, `bh_s`
  (354), `an_a`, `an_v0`, `an_s` (358), `bn_b`, `bn_s` (362): as written. Their units (1/ms, mV) are not in
  the code; they are HH 1952's, as the comment above them in data.yaml says.
- `sigma_paper`, `area_paper`, `N_Na_paper`, `N_K_paper`: copies of goldwyn2011's data `sigma_current`,
  `area_100`, `N_Na_100`, `N_K_100`; values equal to that record's.
- Line references elsewhere (models' `stated` and equations, corrections, questions, references, validations'
  bases, FIXES in `models/code_isi/model.py`: lines 192, 203, 368 and their texts): all agree with the file.

### 3. Parameters of the code not yet in the record (added)

- `m_exponent_code` (3), `n_exponent_code` (4), new quantity `gating_exponent` (canonical `gating_exponent`):
  StochasticHH_ObjectOriented.py lines 116-117 (the same powers in lines 280-281).
- `V_initial_code` (0 mV): lines 101 and 112; the code writes no literal 0 (an array of zeros), said in the note.
- New questions on values or choices in the code that the paper does not print or that differ:
  - `q_initial_state` (choice): lines 112-115, 143-144, 175-176, 214-229.
  - `q_subunit_bounds` (choice): the comment of line 129 says the square-root arguments are bounded and the
    subunits' dynamics are not altered; the code clips m, h, n themselves (lines 250-252) and bounds no argument
    (lines 130-132).
  - `q_markov_init` (possible_error): line 219 has an extra factor (1-m); the floor remainders go to the open
    states (lines 223, 229). Not corrected; the Markov chain is not run.
  - `q_el_rounded` (choice): line 28, 10.6 against HH's 10.613.
  - `q_default_stimulus` (choice): line 65, a default not in the paper; the README's 'default 100.1' against
    the code's 100.01 (line 60).
  - `q_h_not_saved` (possible_error): lines 292, 301-302 (was only in the source notes).
  - `q_temperature_unstated` (unstated_input): no temperature anywhere in the code; see the repairs below.
- Not added: the structural integers of the schemes (7 and 4 OU processes, lines 141-142; 8 and 5 states,
  lines 175-176; 28 transitions, line 467) are counts fixed by the HH scheme, not parameters.

### 4. Models against the code

- `code_isi`, `code_isi_fixed`, `code_fixed_v`, `code_fixed_v_fixed`, `code_rates`: adapters that execute the
  released file (print statements and the indentation of line 493 rewritten in memory); no equation is ported,
  so there is nothing to differ. The three text replacements of the `*_fixed` variants match lines 192, 203
  and 368 exactly and are declared as corrections with evidence. Second check of the evidence: the columns of
  ANa (lines 181-188) sum to zero, the third column of AK (lines 191-195) sums to -2 beta_n; DK[1,1]
  (line 203) writes X[1] where rows 0-1 off-diagonal write X[0]; DNa (lines 372-456) has no such slip.
- `channel_counts`: a port of lines 118-119, the same order of operations (`round(area*60)`).
- `code_rates` `symbolic()`: the six expressions equal lines 342-362.
- Roles: no model reduces data; all stay `role: model`.
- Disagreement, not changed: `q_audit_code_rates_constants` (reading): the rate constants are on no port
  (the validator's warning for `code_rates`).

### 5. Links to the papers' records

- `C_code` -> hodgkin1952d/`CM_chosen`, `gNa_code` -> `gNa_chosen`, `gK_code` -> `gK_chosen`, `gL_code` ->
  `gl_chosen`; `ENa_code`, `EK_code`, `EL_code` -> `VNa_chosen`, `VK_chosen`, `Vl_chosen` negated in cited.yaml:
  each datum exists in hodgkin1952d and is the one that paper prints for the parameter.
- hodgkin1952d has no datum for the rate constants or the gating exponents: `from_source` without `from_datum`
  stays (and is used for the two new exponent data).
- `area_default`, `noise_std_default`, `sigma_paper`, `area_paper`, `N_Na_paper`, `N_K_paper` -> goldwyn2011
  data that exist. New links: `area_10_paper` -> `area_10`, `N_Na_10_paper` -> `N_Na_10`, `N_K_10_paper` ->
  `N_K_10`.
- goldwyn2011 prints the 0.01 ms time step (p. 5) but its record has no datum for it, so `dt_default` has no
  `from_datum` (as its note says).
- Disagreement, not changed: `q_audit_linked_values_differ` (reading): three links join values that differ
  (10 / 1.94, 120 / 115, 10.6 / 10.613).

### 6. Printed results not yet compared (added)

- `area_10_paper`, `N_Na_10_paper`, `N_K_10_paper` (goldwyn2011 p. 4), run `run_counts_10`, comparisons
  `cmp_N_Na_10`, `cmp_N_K_10` (purpose reproduction): the code's lines 118-119 at 10 um2.
- Disagreement, not changed: `q_audit_purpose` (reading): `cmp_N_Na_100`, `cmp_N_K_100` are `consistency`;
  the second reader would enter them as `reproduction`.
- validations.yaml: `val_fig1c_main_exact_fixed_unbounded`, `val_fig1c_main_exact_fixed`,
  `val_fig1d_main_exact_fixed`, `val_fig1d_main_exact_released` (the last with `explained_by:
  code_fixed_v_fixed`), against goldwyn2011/`var_na_exact_fig1c` and `var_k_exact_fig1d` (Fig. 1C-D main
  panels, p. 5), which were compared only in the insets. NOT run by this audit: validations are run by the
  corpus build (`q_audit_new_validations`).
- `run_rates_initial`: `code_rates` at `V_initial_code`; nothing printed to compare with, so no comparison.
- Still not compared, as before: the Markov chain's points of Fig. 2 and the 'exact' curves from the chain
  (`q_markov_not_run`); Fig. 4 is another model (Vandenberg-Bezanilla Na+, Clay K+), which the code does not
  hold; the spike at 70 ms of Fig. 1A is one random trajectory.

### 7. What the guide now asks

- Conditions: `N_Na_paper`, `N_K_paper` given `conditions: {membrane_area: "100 um^2"}` (goldwyn2011 p. 5,
  'membrane area 100 um2'); the new 10 um2 counts carry `membrane_area: "10 um^2"` (p. 4).
- Specimens, `stat`/`n`/spread, ranges: the code states none (it holds parameters, no measurement); nothing added.

## Repairs for cross-record comparison

All line numbers are of StochasticHH_ObjectOriented.py; pages are goldwyn2011's.

1. **Quantities mapped to the registry** (quantities.yaml; before, 21 of 38 had neither `canonical` nor
   `canonical_none`):
   - `time` -> `canonical: time`, with its zero said in the description (lines 111-115).
   - `membrane_potential`: `canonical_none` ("to be mapped once its sign convention is declared") replaced by
     `canonical: membrane_potential_displacement`; its convention (sign 1, relative to
     `resting_potential_added`) was already declared, and goldwyn2011's record maps the same quantity so.
   - `stimulus_amplitude` -> `canonical: applied_current_density` (line 65, 'uA/cm2'), convention sign 1 absolute.
   - `canonical_none`, each with its reason: `na_channel_count`, `k_channel_count`, `na_channel_density`,
     `k_channel_density`, `current_noise_amplitude`, `time_step`, `simulated_duration`, `stimulus_onset`,
     `stimulus_offset`, `rate_coefficient_per_mv`, `rate_coefficient`, `rate_voltage_offset`,
     `rate_voltage_scale`, `mean_open_na`, `mean_open_k`, `var_open_na`, `var_open_k`, `mean_isi`, `cv_isi`
     (the reasons follow goldwyn2011's record where the quantity is shared).
   - Conventions declared: `na_reversal`, `k_reversal`, `leak_reversal` (sign 1, relative to
     `resting_potential_added`; lines 24, 26, 28 and 284; they keep `canonical_none`, the registry's reversal
     potentials being absolute); `applied_current_density` (sign 1, absolute; `+ I` in line 284).
   - New: `gating_exponent` (canonical), `temperature` (canonical).
2. **Conditions on the datum**: the membrane area on the copied channel counts (above). No datum of this record
   is a measurement. Temperature is NOT put on any datum as a condition: the code prints none (searched: no
   temperature, Q10 or phi in the file or the README) and goldwyn2011 prints none; adding one to data.yaml
   would be inventing it.
3. **Model inputs** (a condition held as a fixed number inside model.py): none. `code_rates` gives the
   registry's `alpha_m` ... `beta_n`, which require a temperature, but neither the released code nor the
   adapter holds a temperature as a number, so there is nothing to declare as an input without adding a port
   that the code does not have. Instead: `temperature_added` (6.3 degC, added.yaml; basis hodgkin1952d p. 519
   through line 337 'Hodgkin and Huxley parameters') and `q_temperature_unstated`. The validator warns that
   `temperature_added` has no alternatives: none is given because no run takes it and the code's constants,
   having no temperature factor, are HH's for that one temperature.
4. **Roles**: no model of this record reduces a measurement; none changed.
5. **Two inputs of one canonical quantity**: no model has two.
6. **Class labels**: the record has none.
7. The points listed for particular records (hodgkin1952d, vandenberg1991, armstrong1977, ...) do not
   concern this record; nothing done.

## Validation

`.venv/bin/boxgraph validate corpora/action_potential/records/goldwyn_code`: SOUND (0 errors). Warnings left:
`temperature_added` without alternatives (point 3 above); the four stochastic adapters are run only in
validations.yaml, so they are 'never run' and unrefined here (as before the audit); `code_rates` constants
not on ports (`q_audit_code_rates_constants`).
