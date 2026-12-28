# Audit of goldwyn2011 (second reading)

Second, independent reading against the page images of PDF pages 2-7. Figures were not re-read.

## Changes

- `sigma_current` (p. 6): added `conditions: {membrane_area: "100 um^2"}`. The paper prints the
  intensity "for a membrane area of 100 μm²"; the record left this condition out. The value (1.94)
  is unchanged.
- `q_audit_unchecked_mean_claim` (p. 5): new `reading` question. The paper says, without plotting it, that
  every noise model's mean open fractions agree with Eqs. 10-11. The record does not check this.

## Checked, no change

- `N_Na_100` 6,000, `N_K_100` 1,800, `area_100` 100 μm² (p. 5): match the page; the same numbers are
  repeated in the Fig. 2 caption (p. 6) and the Fig. 4 caption (p. 7).
- `N_Na_10` 600, `N_K_10` 180, `area_10` 10 μm² (p. 4): match the page; attributing them to ref-27 fits
  the text ("as shown in [27]").
- `sigma_current` 1.94 (p. 6): matches the page ("ξ_V(t) = 1.94 η(t)"); no unit is printed (q_sigma_unit).
- `spike_time_printed` 70 ms (p. 5, Fig. 1 caption): matches the page; the text on p. 6 gives "~70 ms".
- Settings that come from the paper: dt = 0.01 ms (Euler-Maruyama, p. 5), 5,000 repeated simulations
  (Fig. 1 caption), 500 spikes per estimate and ten repeats (Fig. 2 caption): all match the page.
- Eqs. 1, 1*, 1**, 2, 2* (p. 2), Eq. 3 (p. 3), Eqs. 5-9 (p. 4) and Eqs. 10-13 (p. 5) match the models'
  `equation` strings and code. Eq. 3 uses N_Na for m and h and N_K for n, as the text says. Eq. 9 prints
  S_K(V, x̄ + x̂); the code evaluates S at the deterministic values, which is what the text on p. 4 says the
  authors do. The model's equation string records both.
- HH rate functions in `binomial_open_stats/model.py`: checked term by term against HH 1952 in the
  depolarization-positive convention (α_n, β_n, α_m, β_m, α_h, β_h). They are correct.
- `added.yaml`: HH parameters (C 1, ḡNa 120, ḡK 36, gL 0.3, ENa 115, EK -12, EL 10.6) are the
  standard HH 1952 values in the convention of Fig. 1A. Their basis is stated and q_hh_parameters
  covers them.
- Fig. 4 (p. 7): the printed statements (step from 0 to 10 μA/cm² at 50 ms, dt = 0.005 ms, early spikes
  before 52 ms and late spikes after 53 ms, 500 spike times, 0.15 ms bins) rest on rates given only in [41].
  The not-runnable `vb_clay_conductance_noise` model and q_fig4_model cover them. No result to add.

## Disagreements and notes (no change made)

- The claim on p. 4 that Fox and Lu's method "accurately replicates spiking statistics for channel
  numbers as small as 600 Na+ and 180 K+" is a result of [27] and is not shown in this paper. The record
  uses these numbers only in the area-scaling consistency check, which is reasonable.
- Validator warnings left as they are. The added HH parameters have no alternatives. That was the first
  reader's choice, and the standard HH set has no real competing value for this paper. The ISI models
  are not refined; q_isi_refinement explains why. V_fig1a is used as the driving input, not as a result.

## Re-read with the revised guide

A third reading of the text and page images of PDF pages 2-7 (no page rendered, no figure read). The
numbers and equations checked in the first audit were checked again against the page images and stand:
6,000 / 1,800 / 100 μm² (p. 5), 600 / 180 / 10 μm² (p. 4), 1.94 (p. 6), 70 ms (p. 5), Eqs. 1-13. No
transcription error was found; no value, model code, run or comparison was changed, deleted or renamed.

### Conventions

- `membrane_potential` (pp. 5, 7): added `convention: {sign: 1, reference: relative, relative_to:
  resting_potential_added}`. The paper does not state the convention in words ("V is the membrane
  voltage", p. 2). It is read from the axes of Figs. 1A and 4A (rest at 0 mV, spike to about +100 mV)
  and the reference to [20]. Recorded as doubtful in `q_convention_potentials`.
- `na_reversal`, `k_reversal`, `leak_reversal` (p. 2): added the same relative convention. The paper
  prints no value of these. The convention is that of the first reader's added values (`ENa_hh`,
  `EK_hh`, `EL_hh`), which are unchanged.
- `resting_potential` (new quantity, canonical `resting_potential`, absolute) and
  `resting_potential_added` (new added input, -60 mV, alternatives -55, -65, -70, -75): the reference
  the paper does not print, with the value and alternatives of hodgkin1952d. No run takes it.
- `applied_current_density` (pp. 2, 5, 6): added `convention: {sign: 1, reference: absolute}`. Eq. 1
  has +I in C dV/dt, and the step from 0 to 10 μA cm⁻² evokes the spike of Fig. 4A.
- `q_convention_potentials` (p. 2): new `reading` question on all of the above.
- `current_noise_amplitude`: no convention declared. It is a noise intensity; its sign has no direction.

### Kind of value (`stat`, `n`, `spread`, `fitted_to`)

- `fig2A_subunit`, `fig2A_syst`, `fig2A_current`, `fig2A_vclamp`, `fig2B_subunit`, `fig2B_syst`,
  `fig2B_current`, `fig2B_vclamp` (p. 6, Fig. 2 caption): added `stat: mean, n: 10`.
- `fig2A_mc`, `fig2B_mc` (p. 6, Fig. 2 caption): added `stat: mean, n: 4` ("only four repeated
  measurements" for the Markov chain).
- `q_fig2_points_kind` (p. 6): new `reading` question. The caption gives the SEM over ten (four)
  measurements; that the point is their mean is the reading taken.
- `spike_hist_markov_fig4e`, `spike_hist_syst_fig4e` (p. 7, Fig. 4 caption): added `stat: mean, n: 10`
  ("the mean of ten histograms computed from 500 spike times each").
- `mean_na_fig4b`, `mean_k_fig4b` (p. 7, Fig. 4 caption): added `stat: mean, n: 5000`.
- `var_na_subunit_fig1c_inset`, `var_na_syst_fig1c_inset`, `var_na_vclamp_fig1c_inset`,
  `var_k_subunit_fig1d`, `var_k_subunit_fig1d_inset`, `var_k_syst_fig1d_inset`,
  `var_k_vclamp_fig1d_inset`, `var_k_vclamp_fig1d` (p. 5, Fig. 1 caption) and `var_na_markov_fig4c`,
  `var_na_syst_fig4c`, `var_k_markov_fig4d`, `var_k_syst_fig4d` (p. 7, Fig. 4 caption): added
  `n: 5000` (variances "estimated from 5,000 repeated simulations"). No `stat`: a variance is none of
  single, mean or median. The exact curves (Eqs. 12-13) and the Fig. 1B means (Eqs. 10-11) are
  computed, not estimated, and get nothing.
- `sigma_current` (p. 6): added `fitted_to: [fig2A_mc]` beside the existing `tuned_to` ("chosen so
  that the mean insterspike interval of this model would match that of the Markov chain model").
- `spread`: nothing to add in `data.yaml`. The only spreads the paper gives are the plotted SEM bars
  of Figs. 2 and 4E, which belong to the figure readings (`figures.yaml`, not touched).

### Specimen

- None. Every value is from a simulation; the paper names no axon, cell or preparation.

### Printed constants inside `model.py`

- None to move: the validator gives no such warning. 1.94 and the channel numbers are already inputs
  fed by data; the HH rate constants are not printed in this paper. No `model.py` was edited.

### Reaction schemes

- `syst_size_fixed_v` (p. 6, Fig. 3A): added `scheme`, the eight-state Na⁺ chain with its rates as
  the figure labels them. The rates are symbols only in this paper, so the two `at` points are
  arbitrary positive numbers for the cycle check, not values of the paper.
- `q_fig3a_h_labels` (p. 6): new `possible_error` question. Fig. 3A puts β_h beside the downward
  arrow, (i,0) → (i,1), and α_h beside the upward one. With (3,1) open that contradicts y_o = m³h
  (p. 4). The code uses α_h for (i,0) → (i,1) and is unchanged. The scheme follows the figure.
- `syst_size_isi`: no second copy of the scheme. It is built from the same chain.
- K⁺ chain (p. 4): not declared. It is described in words and its rates are not printed.
- `vb_clay_conductance_noise` (p. 6, Fig. 3B): no scheme declared. The figure gives the graph and
  rate symbols (y, z, a, b, c, d, f, g, i, j) but no values or relations among them ("see [41]"), so
  its cycle could not be checked at any point the paper gives. The scheme with rates is in
  vandenberg1991.

### Ranges and referents

- `syst_size_isi` inputs `C`, `gNa`, `gK`, `gL`, `ENa`, `EK`, `EL` (p. 2): added `referent` with the
  paper's own words below Eq. 2 and `known: mapped` ("standard parameter values for the HH equations
  [20]", p. 5).
- `syst_size_isi` inputs `N_Na`, `N_K` (pp. 3, 5): added `referent`, `known: assumed`. The paper sets
  6,000 and 1,800 for 100 μm² and gives no source for the density.
- `current_noise_isi` input `sigma` (p. 6): added `referent`, `known: fitted`.
- Ranges: none. The paper prints no bounds for any parameter. The 600 / 180 channels at 10 μm² are
  another membrane size from [27], not a bound.

### Data added

- `I_fig1` (p. 5): "I = 0 μA cm⁻²", the applied current of the Fig. 1A trace.
- `I_step_fig4` (p. 6) and `t_step_fig4` (p. 7): the Fig. 4 current step, 0 to 10 μA cm⁻² at 50 ms.
  They are conditions of the Fig. 4 readings; no run of this record takes them (the model is not
  runnable).

### Other questions

- `q_fig4_trace_reference` (p. 6): new `possible_error` question. The text calls the input voltage
  trace "Figure 4B"; the trace is Fig. 4A.

### Disagreements (no change made)

- None beyond those of the first audit. The `tuned_to` field on `sigma_current` is kept as the first
  reader wrote it.

## Repairs for cross-record comparison

A further reading of the text of PDF pages 2-7 and of the page images of pages 2, 3, 5 and 6 (no page
rendered, no figure read). The printed numbers stand as recorded: 6,000 / 1,800 / 100 μm² and I = 0
(p. 5), 600 / 180 / 10 μm² (p. 4), 1.94 and the step 0 to 10 μA cm⁻² (p. 6), 50 ms and 70 ms (pp. 7, 5).
No value, `model.py`, run or comparison was changed, and no id was removed.

### Transcription corrections

- `syst_size_isi` (p. 2, Eq. 1**): the `equation` string had "(m^3 h + xi_Na(t))(V - ENa)". The page
  prints "(m³h + ξ_Na)(V − E_Na(t))", with the time argument on E_Na. The string now gives it as printed.
  `model.py` is untouched (ξ_Na is the process, E_Na a constant, as the sentence below the equation says).
- `q_eq1ss_time_argument` (p. 2): new `possible_error` question on that misplaced "(t)".
- `area_10` (p. 4): the citation quoted the line with the channel numbers, which does not hold the value.
  It now quotes "area of 10 mm2" (the OCR of "area of 10 μm²"). The value is unchanged.

### Quantities mapped to the registry

- `time` (pp. 5, 7): `canonical: time`. The description now says what its zero is (the start of the
  simulation of which Figs. 1 and 4 show a window; the paper does not give the starting state).
- `membrane_potential` (pp. 5, 7): `canonical: membrane_potential_displacement`, in place of the
  `canonical_none` that said "to be mapped once its sign convention is declared". The convention was
  declared in the earlier re-read (sign +1, relative to `resting_potential_added`), and hodgkin1952d maps
  its depolarization-positive displacement the same way. Recorded in `q_potential_mapping`.
- `na_reversal`, `k_reversal`, `leak_reversal`: left with `canonical_none`. They are displacements from
  rest and the registry's reversal potentials are absolute; the paper prints no value of them.
- `na_channel_count`, `k_channel_count` (p. 5): `canonical_none`, the registry has no channel number.
- `mean_open_na`, `mean_open_k` (p. 5, Eqs. 10-11): `canonical_none`. An open fraction is neither a
  steady-state gating variable nor a conductance per unit area.
- `var_open_na`, `var_open_k` (p. 5, Eqs. 12-13): `canonical_none`, the registry has no noise measure.
- `current_noise_amplitude` (p. 6): `canonical_none`. A noise intensity, printed without a unit, is not
  the registry's stimulus current.
- `mean_isi` (p. 6, Fig. 2A): `canonical_none`. A mean interval is not `firing_frequency`; the paper
  prints no rate and the reciprocal of a mean interval is not entered as one.
- `cv_isi` (p. 6, Fig. 2B), `spike_time_count` (p. 7, Fig. 4E), `spike_time` (p. 5): `canonical_none`.
- Already mapped and left as they were: `membrane_capacitance`, `max_na_conductance`,
  `max_k_conductance`, `leak_conductance`, `applied_current_density` (absolute, sign +1),
  `membrane_area`, `resting_potential` (absolute).
- Class labels: the paper prints none. Nothing to map to `excitability_class`.

### Conditions on the data

- Fig. 1 (p. 5: "6,000 Na⁺ channels and 1,800 K⁺ channels (membrane area 100 μm²) with no applied
  current (I = 0 μA cm⁻²)"): `V_fig1a`, `mean_na_fig1b`, `mean_k_fig1b`, `var_na_exact_fig1c`,
  `var_na_exact_fig1c_inset`, `var_na_subunit_fig1c_inset`, `var_na_syst_fig1c_inset`,
  `var_na_vclamp_fig1c_inset`, `var_k_exact_fig1d`, `var_k_subunit_fig1d`, `var_k_exact_fig1d_inset`,
  `var_k_subunit_fig1d_inset`, `var_k_syst_fig1d_inset`, `var_k_vclamp_fig1d_inset`,
  `var_k_vclamp_fig1d` and `spike_time_printed` now carry `membrane_area: "100 um^2"`,
  `applied_current_density: "0 uA/cm^2"`, `na_channel_count: "6000"`, `k_channel_count: "1800"`.
- Fig. 2 (p. 6, caption: "a membrane area of 100 μm² (6,000 Na⁺ and 1,800 K⁺ channels)"): the ten
  `fig2A_*` and `fig2B_*` data now carry `membrane_area: "100 um^2"` and the two channel numbers. The
  applied current is their index, not a condition.
- Fig. 4 (pp. 6-7: "from 0 to 10 μA cm⁻² at 50 ms", "6,000 Na⁺ channels and 1,800 K⁺ channels"):
  `V_fig4a`, `mean_na_fig4b`, `mean_k_fig4b`, `var_na_markov_fig4c`, `var_na_syst_fig4c`,
  `var_k_markov_fig4d`, `var_k_syst_fig4d`, `spike_hist_markov_fig4e`, `spike_hist_syst_fig4e` now carry
  `applied_current_density: "10 uA/cm^2"` and the two channel numbers, with a note that the current is a
  step and the condition is its level after 50 ms. `q_fig4_step_condition` (new, `reading`) says what
  that leaves out. No membrane area is printed for Fig. 4, so none is entered.
- `N_Na_100`, `N_K_100`, `N_Na_10`, `N_K_10` (pp. 4, 5): no `membrane_area` condition added. The area
  each pair belongs to is already the input of `channel_count_scaling` (`area_100`, `area_10`); as a
  condition it would make the two sides of `cmp_N_Na_10` and `cmp_N_K_10` disagree (100 against 10 μm²).
- Temperature: not added. The paper prints none on any page. `q_temperature_not_printed` (new,
  `unstated_input`) says so; the 6.3 °C of the rate functions is the first reader's (`q_hh_parameters`).
- Resting or holding potential, solution, specimen: none printed; every value is from a simulation.

### Model inputs

- No fixed condition moved to an input. No output of any model of this record is a registry quantity
  that requires a temperature (the outputs are open-fraction means and variances, ISI mean and CV,
  channel numbers and a spike time, all unmapped). The rate functions in `binomial_open_stats/model.py`
  hold HH's constants for 6.3 °C, but the paper prints no temperature to declare as an input's value.
- `channel_count_scaling` (pp. 4, 5): its two inputs of `membrane_area`, `A_a` and `A_b`, now each have
  a `description` saying which area it is. No other model has two inputs of one canonical quantity.

### Roles

- `spike_peak_time` is already `role: processing`. The other runnable models compute the paper's own
  results from its equations (Eqs. 1-3, 6-13) and stay `role: model`. `channel_count_scaling` is marked
  `reconstructed` by the first reader and is left so.

### Points of the note that do not concern this record

- The particular repairs listed for other records (hodgkin1952d, vandenberg1991, armstrong1977 and the
  rest) were not acted on here. This record has no validation against armstrong1977, no table rows with
  a potential in their id, and no class labels.

### Disagreements (no change made)

- Validator warnings on `C_hh`, `gNa_hh`, `gK_hh`, `gL_hh`, `ENa_hh`, `EK_hh` (no alternatives): left
  as the first reader and the first audit judged them.
