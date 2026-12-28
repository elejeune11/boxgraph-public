# Audit of fitzhugh1961

Second reading of the record against the page images. Figures were not read (next job).

## Checked, no change

- `a_fig1`, `b_fig1`, `c_fig1`, `z_fig1` (p. 4, Fig. 1 caption): a = 0.7, b = 0.8, c = 3, z = 0 match the page.
- `x1_fig1`, `y1_fig1` (p. 3): x = 1.20, y = -0.625 match, minus sign included.
- `rheobase_fig3` (p. 9): -0.124 and -0.128 match the text and Fig. 3 labels.
- `a_fig2`, `b_fig2`, `c_fig2`, `z_fig2_train` (p. 7): Fig. 2 labels match; z = -0.4 has its minus sign on the image.
- `I_fig12_5` to `I_fig12_400` (p. 18): step labels -5, -10, -50, -100, -200, -400 uA/cm2 match.
- `hn_line_085`, `hn_within_01` (p. 12): "within 0.1 by the line h + n = 0.85" matches.
- Models `bvp_step_trace`, `bvp_rheobase`, `bvp_singular_point` (pp. 3, 5): Eqs. 1, 2, 4, 5 are coded as printed (also as printed in the Fig. 2 inset, p. 7).
- Model `hh_step_trace`: HH 1952 rate functions, conductances and reversal potentials (HH sign convention) are coded correctly; the code uses I = C dV/dt + I_ion.
- Eq. 6, M, its characteristic polynomial and conditions 7-10 (p. 6) were rechecked by hand; they agree. Fig. 3 caption (P' stable for z = -0.128) and Fig. 5 (P' an unstable focus for z = -0.4) agree with conditions 7-8 at the singular points (x1 about 1.12 and 0.90). These are qualitative, with no number to compare.
- The (z, x) characteristic of the complete system, z = (x - a)/b - x + x^3/3 (p. 16), follows from Eqs. 4, 5.
- `q_xclamp_y` (p. 17): the printed y(t) of the x-clamp solution was confirmed on the image to lack the y1 exp(-bt/c) term.

## Changes

- `hh_step_trace/model.yaml` (`equation`, p. 17): the description read "-I = C dV/dt + ...", but the code (correctly, for the HH 1952 convention used in Fig. 12) integrates I = C dV/dt + I_ion with cathodal I negative. Changed the string to "I = C dV/dt + ...". The paper does not print the HH equations; the code was not changed.
- Added `rheobase_hh_fig8` (p. 14, Fig. 8): the step labels -2.2, -2.3 (no impulse) and -2.35, -2.4 (impulse) uA/cm2 place the HH rheobase between -2.3 and -2.35. This printed result was not compared. Added the quantity `hh_rheobase`, the model `hh_rheobase` (built from `hh_step_trace`, `from_words`), the run `run_hh_rheobase` (at the existing added `T_hh_added`), the comparison `cmp_hh_rheobase` and the refinement `ref_hh_rheobase_step`. The HH equations at 6.3 degC give about -2.24 uA/cm2, which is not reproduced. Recorded in `q_hh_rheobase`, with the label reading in `q_fig8_labels`.
- Added `T_fig6_right` (p. 13, Fig. 6 right): the label "6.3 degC" on the reduced (V, m) HH phase plane, the only temperature printed in the paper.

## Disagreements (recorded as questions, first reader's choices left as they were)

- `q_hh_temperature_printed` (p. 13): `T_hh_added` and `q_hh_unstated` say the paper does not state the HH temperature. Fig. 6 (right) prints 6.3 degC for the reduced system. The added value is the same and stays as an added input for Figs. 6 left and 7-12. Its basis could cite the label.

## Not added

- Fig. 4 (z = +0.4 pulse, p. 10) and Fig. 9 (I = +5 uA/cm2 pulse, p. 15): anodal break excitation, pulse duration not printed, qualitative.
- Fig. 10 (I = -10 uA/cm2 limit cycle, p. 15): the same step is already compared through Fig. 12.
- Fig. 11 axis unit "ma/cm2" for the HH I-V (p. 16): a figure item, left to the figure job.

## Re-read with the revised guide

Second audit of the whole record against the page images, then a re-read for the new fields. No figure was rendered or read; `figures.yaml`, `readings.json`, `relations.yaml` and `validations.yaml` were not touched. No `model.py` was changed, so no result changes.

### Checked again, no change

- Data entered after the first audit by the figure passes, checked on the images: `z_fig3_xnull` -0.128 (p. 9), `z_fig4_xnull` 0 (p. 10), `z_fig5` -0.4 with a = 0.7, b = 0.8, c = 3 (p. 11), `I_fig8_235` -2.35 and `I_fig8_24` -2.4 (p. 14), `I_fig9` +5 and `I_fig10` -10 uA/cm2 (p. 15). Digits, signs and units match.
- All data of the first audit's list rechecked (pp. 3, 4, 7, 9, 12, 13, 14, 18): no difference found.
- Models `bvp_x_nullcline`, `bvp_y_nullcline` (Eqs. 4, 5, p. 5), `bvp_zx_reduced`, `bvp_zx_complete` (p. 16), `bvp_xclamp` (p. 17, as printed, without the y1 term), `bvp_limit_cycle` (Eqs. 1, 2, p. 3): coded as printed. `bvp_xclamp_corrected` is a declared variant and stays beside the printed model.
- No transcription error was found in this pass.

### Changes

- `quantities.yaml`, conventions (pp. 3, 8, 15, 16, 17, 18): declared `convention` on `membrane_potential_hh` and `shock_displacement` (sign -1, relative to `resting_potential_added`), on `applied_current_density` and `hh_rheobase` (sign -1, absolute), on `hh_membrane_current_density` (sign -1, absolute) and on the new `resting_potential` (sign 1, absolute). Each note quotes where the paper shows it. Printed values are unchanged.
- `resting_potential` (new quantity) and `resting_potential_added` (new added input, -60 mV, alternatives -55, -65, -70, -75): the paper gives V relative to rest (Fig. 11 caption, p. 16) and never prints the resting potential. The value is the one `hodgkin1952d` adds for the same equations. No run takes it.
- `quantities.yaml`, registry: `membrane_potential_hh` mapped to `membrane_potential_displacement` (the registry's entry for records that keep HH's convention); every other unmapped quantity given a `canonical_none` with its reason. The two existing `canonical` entries are unchanged. `hh_membrane_current_density` is left unmapped on purpose (the registry restricts `ionic_current_density` to the 1952 papers); this is for the owner to decide.
- `V1_fig11` (new datum, p. 16): "V1 (= 0)" in the Fig. 11 caption, the resting value before the V-clamp step; it is the printed reference of V.
- `z_fig4_pulse` (new datum, p. 10): z = +0.4, the anodal pulse of Fig. 4, printed in the caption and not recorded before. No model is run on it (pulse duration not printed).
- `b_lower_eq3`, `b_upper_eq3`, `a_upper_eq3` (new data, p. 3): the printed ends of condition (3), 0 < b < 1 and a < 1.
- `bvp_step_trace/model.yaml` (pp. 3, 8, 17): `referent` added on the inputs `z` (stimulus intensity, corresponding to membrane current I in the HH equations) and `c` (van der Pol's constant; 1/c the "capacitance"), both `known: assumed`.
- New questions: `q_convention_potential` (p. 16; the sign of V is read from Figs. 11 and 12, not from a sentence), `q_convention_current` (p. 8; how the current signs were read, and why none is declared on the BVP variables or on u), `q_eq3_bounds` (p. 3; why no `range` is declared), `q_printed_constants_in_code` (bookkeeping).

### Fields for which the paper gives nothing

- `stat`, `n`, `spread`: nothing. The paper has no measurements; every value is a model constant, a stimulus or a computed result. The two printed brackets (`rheobase_fig3`, `rheobase_hh_fig8`) were already entered as ranges.
- `specimen`: nothing. No value is tied to a named preparation (Hagiwara and Oomura's "one axon", p. 18, is cited without a label or a value).
- `scheme`: nothing. No model is a set of states with transition rates.
- `range`: none declared. Condition (3) (p. 3) bounds a and b, but strictly, with ends that are expressions (1 - 2b/3, c^2) or at which Eq. 5 is undefined (b = 0); see `q_eq3_bounds`.
- Printed constants in `model.py`: the validator's warnings on `hh_step_trace` and `hh_vclamp` (6.3 and 20) were not acted on. Both numbers are constants of Hodgkin and Huxley's rate equations, which this paper does not print; they only coincide with `T_fig6_right`/`T_hh_added` (the temperature of the computation, already the input `T`) and `tp_fig9_added` (a pulse duration). Adding `resting_potential_added` (-60 mV) brought two more warnings of the same kind, on `hh_hn_line` and `hh_nh_path`: their -60 is an impulse criterion on the displacement scale, not the resting potential. See `q_printed_constants_in_code`.

### Disagreements (first reader's choices left as they were)

- None new. `q_hh_temperature_printed` from the first audit still stands.

## Third reading (independent audit, with the repairs for cross-record comparison)

Read again from the page images, without rendering pages or reading figures. `figures.yaml`, `readings.json`, `runs.yaml`, `comparisons.yaml`, `validations.yaml`, `data.yaml`, `added.yaml` and every `model.py` and `model.yaml` are unchanged, so no result changes.

### Checked, no change

- Data against the images: `x1_fig1`, `y1_fig1`, `b_lower_eq3`, `b_upper_eq3`, `a_upper_eq3` (p. 3); `a_fig2`, `b_fig2`, `c_fig2`, `z_fig2_train` (p. 7, the minus sign of z = -0.4 is on the image); `rheobase_fig3`, `z_fig3_xnull` (p. 9); `hn_line_085`, `hn_within_01` (p. 12); `T_fig6_right` (p. 13); `rheobase_hh_fig8`, `I_fig8_235`, `I_fig8_24` (p. 14); `V1_fig11` (p. 16); `I_fig12_5` to `I_fig12_400` (p. 18). Digits, signs, units and pages match. The Fig. 11 current axis is labelled "ma/cm2" (p. 16), as the Fig. 11 data have it.
- Models against the equations as printed: Eqs. 1, 2 (p. 3; also the Fig. 2 inset, p. 7) in `bvp_step_trace`; Eqs. 4, 5 (p. 5) in `bvp_singular_point` (its cubic is Eq. 4 = Eq. 5 with y eliminated); z = -y1 - x + x^3/3 and z = (x - a)/b - x + x^3/3 (p. 16) as `bvp_zx_reduced` and `bvp_zx_complete` describe them; the x-clamp solution (p. 17) in `bvp_xclamp`, coded as printed without the y1 term. u = V - 36m and w = 0.5(n - h) are printed on p. 12 and in the captions of Figs. 6 and 7 (pp. 13, 14).
- No transcription error found.

### Disagreements

- `q_eq6_signs` (new question, `possible_error`, p. 6): Eq. 6 prints "+ x1 xi^2 + xi^3/3" where expanding Eq. 1 gives minus signs on both terms. The first audit's line "Eq. 6 ... rechecked by hand; they agree" holds only for the first-degree terms, which are all that M and conditions 7-10 use. No model codes Eq. 6, so no variant is written and nothing printed is changed.

### Printed results not yet compared

- None found. The remaining statements with symbols only (the interval of instability |x1| < (1 - b/c^2)^(1/2), p. 6; the x-clamp time constant c/b and the "capacitance" 1/c, p. 17) print no number for the paper's constants.

## Repairs for cross-record comparison

### For every record

- Registry, `time` (pp. 16, 18): the registry now has `time`. The record's `time` (msec, abscissa of Fig. 12 and of the Fig. 11 V-clamp panel) is that quantity; `canonical_none` replaced by `canonical: time`, with a description that gives its zero ("current (I) steps beginning at t = 0", Fig. 12 caption, p. 18).
- Registry, `bvp_time` (p. 3): its `canonical_none` said the registry has no time axis, which no longer holds. It stays unmapped, with the reason corrected: the BVP time is dimensionless and the paper prints no scale to msec (see also `q_fig2_time`).
- Registry, the other new entries (prepulse_potential, sodium_inactivation_recovery_time_constant, conductance_onset_delay, gating_exponent, potassium_conductance, sodium_conductance, frequency_current_slope, spike_time_explained_variance, excitability_class): none is a quantity of this record. The paper prints no conductance, no gating exponent, no frequency and no class of excitability (the word "class" on pp. 1, 2, 13, 17, 19, 20 is "a class of excitable-oscillatory systems", not Hodgkin's classes). Every quantity of the record already has `canonical` or `canonical_none`; the others were checked and left: `hh_m` covers both nullclines of Fig. 6 right, of which only the m nullcline is m_inf, so it is not mapped to `sodium_activation_steady_state`; `hh_rheobase` and `hh_membrane_current_density` as the earlier re-read left them.
- Conventions: every mapped quantity whose sign or zero matters already declares one (`membrane_potential_hh`, `applied_current_density`, `resting_potential`). `time` and `temperature` need none.
- Conditions on the datum: checked every datum. Those the paper prints are already there (`applied_current_density` on the Fig. 8, 9, 10 and 12 curves, pp. 14, 15, 18; `temperature` 6.3 degC and I = 0 on the Fig. 6 right nullclines, p. 13; `bvp_z` on the BVP curves). Not added, because the paper does not print them: the temperature of Figs. 6 left and 7-12 (only Fig. 6 right carries a temperature; `T_hh_added`, `q_hh_temperature_printed`), the clamp potential V2 and the clamped x2 of Fig. 11 (p. 16; `V2_added`, `x2_added`), the shock of Figs. 6 left and 7 (`V0_shock_added`), the pulse duration of Fig. 9 (`tp_fig9_added`). No condition is held only in an id, a `where` or a note. There is no specimen and no solution: the record holds no measurement.
- Model inputs (point 3): no change needed. Every model that integrates the HH equations in time already takes the temperature as its input `T` (`hh_step_trace`, `hh_vclamp`, `hh_rheobase`, `hh_hn_line`, `hh_nh_path`, `hh_uw_path`, `hh_uw_shock_path`, `hh_uw_pulse_path`). `hh_iv` and `hh_vm_nullcline` are steady states that do not depend on temperature, so they hold none and take none. The 6.3 in `hh_step_trace` and `hh_vclamp` is the reference temperature of HH's rate constants, not the condition (`q_printed_constants_in_code`). No output of the record is a registry quantity that requires a condition.

### Found when the matrix was repaired

- Roles: all 19 models keep `role: model`. None reduces a measurement (the record has none); `hh_hn_line`, `hh_rheobase` and `bvp_rheobase` give results the paper states of its own equations (pp. 9, 12, 14).
- Two inputs of one canonical quantity: no model has them. Each HH model takes one temperature, at most one applied current and one potential; the `grid` curve inputs already say they are used only for their time positions.
- Class labels: none in this paper, so nothing is mapped to `excitability_class`.

### Validation

- `.venv/bin/boxgraph validate`: SOUND, 0 errors, 4 warnings (printed constants in `hh_step_trace`, `hh_vclamp`, `hh_hn_line`, `hh_nh_path`; unchanged, see `q_printed_constants_in_code`).
