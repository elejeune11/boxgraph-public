# Audit of pospischil_code

## 2026-12-22

Second, independent reading of `corpus/action_potential/code/pospischil_code` (five `.mod` files, five templates,
five demos, `mosinit.hoc`, `rundemo.hoc`, `README.html`) against the record. NEURON is not installed; nothing of
the code was run or copied. The port was run in Python only (validator, and `cell_port` directly for the RS and
FS demos).

### 1. Version

- `source.yaml` `version`: `.venv/bin/boxgraph digest` gives
  `sha256:3c5ffc2258c091be33ddd4e9d0c5165566dc48435201694fa9f82a30cbb18d71`, the recorded value. The code present
  is the code that was read.

### 2. Values of `data.yaml`: checked, no transcription error

- Every datum cited to a file was compared with that file and those lines: digits, sign, exponent, unit and quote.
  All agree. `HH_traub.mod` 35-43, 101; `IM_cortex.mod` 38-41, 76; `IT_huguenard.mod` 43-48, 86;
  `IL_gutnick.mod` 76-80; `cadecay_destexhe.mod` 39, 44-46; `sPY_template` 41-69; `sIN_template` 34-60;
  `sPYb_template` 37-76; `sPYr_template` 43-82; `demo_PY_RS.hoc` 144-174; `demo_IN_FS.hoc` 138-168;
  `demo_PY_IB.hoc` 133-185; `demo_PY_IBR.hoc` 134; `demo_PY_LTS.hoc` 135-200.
- The line numbers in the comments of `data.yaml` (IBR demo 135-139, 158, 163-164, 181, 186-187; IB template 49,
  59, 60, 64), in the notes, in `questions.yaml` and in `relations.yaml` were checked too: all correct.
  `sPYbr_template` differs from `sPYb_template` only in the template name, as the record says.
- Units. The `.mod` data carry the unit the code writes. The hoc data (templates, demos) carry NEURON's unit of
  the variable set, which the released files do not write. The record said this only in a header comment; now
  said in the header of `data.yaml` and in question `q_units` (reading). `cad_faraday`: note added that the
  code writes `(coul)` and that per mole is the record's reading (`cadecay_destexhe.mod` 39).

### 3. Parameters of the code that the record did not hold

- Added `lts_dt` (0.1 ms, `demo_PY_LTS.hoc` 194): the other three demos' time steps were data, this one was not.
- Added `lts_e_pas_template` (-70 mV, `sPYr_template` 54), overridden by the demo's -85 mV; the IB template's
  was a datum (`ib_e_pas_template`), the LTS template's was not. Its note names the template lines the demo
  sets again to the same values (55, 65, 66, 70).
- Added `lts_cai` (2.4e-4 mM, `sPYr_template` 79), as `ib_cai`.
- New question `q_gna_default` (unexplained_difference): the `.mod` default gnabar .003 mho/cm2 against the
  paper's default 50 mS/cm2 (`HH_traub.mod` 35); unused by every cell.
- New question `q_cutoffs` (numerics): the guards `Exp` (x < -100), `vtrap` (|x/y| < 1e-6) and `exptable`
  (±25, 10000 intervals) (`HH_traub.mod` 130-144, `IM_cortex.mod` 88-96) are hidden numerical choices; they
  are code of the port, not data. It also records that all rate constants were compared with the paper
  (pp. 3-4) and are equal, the form of tau_h of I_T apart (`q_tau_h_it`, already in the record).
- Not added, with the reason in `q_unrecorded_settings` (bookkeeping): `Ra`, `nseg`, `kt_cad`, `kt`, `kd`,
  `tstop`/`npoints`/`Dt`, `steps_per_ms`, commented-out values, and the alternative settings in the LTS demo's
  comments (`demo_PY_LTS.hoc` 143-152).

### 4. Models against the code

- `cell_port` (`model.py`) against `HH_traub.mod` 67-144, `IM_cortex.mod` 58-96, `IL_gutnick.mod` 59, 76-80,
  100-132, `IT_huguenard.mod` 26, 65-106, `cadecay_destexhe.mod` 39, 56, 68-75: the same equations, constants
  and order of operations as written, including what a corrected version would change: gates starting at 0
  (ical's too, its INITIAL assignments being commented out), `m_inf` of I_T zero until the first state update,
  no singularity guard in I_L's alpha_m, tau_h with 30.8 outside the fraction, cad's own FARADAY, the influx
  clipped at 0, `exptable` zero at and beyond ±25. The line numbers in its header are correct. No change.
- The fixed-step scheme (currents at old states, backward Euler on v, IClamp at mid-step, states at the new v)
  is the first reader's reconstruction of NEURON (`q_neuron_scheme`); read again and found consistent with
  the solver methods the files name (cnexp, derivimplicit, a SOLVEd PROCEDURE). Not tested against NEURON.
- `geometry_port` against `sPY_template` 45-57 and `sIN_template` 41-47: as written. `class_port`: the
  record's own rule on `cell_port` (`q_class_rule`), no code to compare.
- Disagreement, as a question only: `q_il_cai_binding` (reading). The port takes `cai`, `cao` of
  `IL_gutnick.mod` (59, 78-79) as the mechanism's own constants. That depends on NEURON's translator and
  could not be settled without NEURON; nothing changed.

### 5. Links to the paper's record

- Every existing `from_datum` names the datum pospischil2008 prints for that parameter and cell (checked
  against `pospischil2008/data.yaml`), including the ones that differ and have a question (E_K, tau_max, gbar_L,
  E_leak of the IB demo, gbar_T of the LTS template, the `.mod` default gbar_M).
- Added `from_source: pospischil2008`, `from_datum: T_kinetics` (36 degC, paper p. 3) to `hh_celsius_mod`,
  `im_celsius_mod`, `it_celsius_mod`, `il_celsius_mod` (`.mod` lines 40, 38, 43, 76) and `rs_celsius`,
  `fs_celsius`, `ib_celsius`, `lts_celsius` (demo lines 173, 167, 184, 199). `il_celsius_mod` also notes the
  header comment 'rates correspond to 36 degC' (`IL_gutnick.mod` 47).
- Added `from_datum: gNa_default` to `hh_gnabar_mod` (`HH_traub.mod` 35), as `hh_gkbar_mod` and `im_gkbar_mod`
  are linked to the paper's defaults.
- No paper datum exists for V_T of Figs. 1, 3, 5, 8, the calcium shell, the Q10 factors, the demo protocols or
  the 0.15 nA label of Fig. 5b: those data stay unlinked.

### 6. Printed results not compared before

- Added `Vbase_fig1c_paper`, `Vbase_fig3c_paper` (-65 mV, the labels at the baseline of the model traces of
  Figs. 1c and 3c, paper pp. 6 and 8, copied from `pospischil2008/Vbase_fig1c_model`, `Vbase_fig3c_model`) and
  the reproduction comparisons `cmp_fig1c_base`, `cmp_fig3c_base` against `v_hold` of the existing runs
  `run_rs_demo`, `run_fs_demo` (the level before the pulse does not depend on the pulse). No new run was
  needed. Result: the released cells sit near -70 mV, not -65 mV; question `q_baseline_labels`
  (unexplained_difference), named in the comparisons' `explained_by`. No `dc_current` condition is put on the
  two labels, because the paper prints none.
- Nothing else is printed for the five released cells: Figs. 5b (IBR) and 8 are traces without printed values;
  the F/I curves are compared by reference in `validations.yaml`.

### 7. What the guide now asks

- Conventions, mappings and input descriptions: see the next section.
- Kinds of value, specimens, spreads, ranges: the code states none (parameters of hand-built models); nothing
  added. The comments' bounds on gbar_L (`demo_PY_IB.hoc` 126-130) describe behaviours, not a plausible range.

### Left as the first reader's judgement

- `gL_none`, `gT_none`, `gM_none`, `Idc_none` have no alternatives (validator warnings): they say what the
  code does, not a choice. Unchanged.
- Validator warning 'model.py holds 50': the 50 is the divisor in I_L's alpha_h (`IL_gutnick.mod` 130), not
  E_Na, which is an input. No change.
- `lts_gcabar_it_template` linked to `gT_text` (0.8 mS/cm2) and `il_gcabar_mod` to `gL_fig5`: defensible; kept.

### Validator

- `.venv/bin/boxgraph validate corpora/action_potential/records/pospischil_code`: SOUND, 0 errors, 5 warnings
  (the four added zeros without alternatives and the '50' above). `model.py` files were not edited.

## Repairs for cross-record comparison

(2026-12-22. A code record has no pages; each entry rests on the file and lines named.)

### For every record

1. Quantities mapped to the registry (`quantities.yaml`). Before: 22 of 39 unmapped. Now every quantity has
   `canonical` or `canonical_none`.
   - `canonical` added: `q10_factor` -> `q10` (`HH_traub.mod` 101, `IM_cortex.mod` 76, `IT_huguenard.mod` 45);
     `dc_current` -> `injected_current` and `held_potential` -> `membrane_potential`, `first_isi_rate` and
     `second_isi_rate` -> `firing_frequency`, each as pospischil2008's record maps the same id (the statistic is
     in the description).
   - `canonical_none` with the reason: `initial_membrane_potential`, `cell_length`, `cell_diameter`,
     `conductance_per_area_factor`, `threshold_shift`, `t_voltage_shift`, `adaptation_tau_max`,
     `q10_reference_temperature`, `ca_concentration_outside`, `ca_concentration_inside_rest`, `ca_shell_depth`,
     `ca_removal_time_constant`, `faraday_constant`, `pulse_delay`, `pulse_duration`, `time_step`, `cell_class`.
     `q10_reference_temperature` is deliberately not mapped to `temperature`: it is the 36 or 24 inside a rate
     function, and mapping it would let a model be put at a measurement's temperature through the wrong input.
     `cell_class` (FS, RS, IB, LTS) is not Hodgkin's class of excitability; neither the code nor the paper
     states one, so it is not mapped to `excitability_class`.
   - `convention: {sign: 1, reference: absolute}` declared on `membrane_potential`,
     `initial_membrane_potential`, `leak_reversal_potential`, `na_reversal_potential`, `k_reversal_potential`,
     `ca_reversal_potential`, `threshold_shift`, `held_potential`, `injected_current`, `dc_current` (the code
     writes them signed on NEURON's scale: `HH_traub.mod` 38-39, 43; `sPY_template` 41, 52; `sPYb_template` 75;
     `demo_PY_RS.hoc` 174; `demo_PY_LTS.hoc` 149 for a negative current). `t_voltage_shift` declared
     `reference: difference` (`IT_huguenard.mod` 91, `Vm = v + shift`).
2. Conditions on the datum. The record holds no measurement. Its copied predictions already carry what the
   paper prints (`Vheld_fig5_*_paper`: `dc_current`; `class_fig1c_paper`: `injected_current`), now under mapped
   quantities. `class_fig3c_paper` and the two new baseline labels have no condition because the paper prints
   none. Nothing invented.
3. Model inputs. `cell_port` and `class_port` already take the temperature as the input `celsius`
   (`demo_*.hoc` 'celsius = 36'), and every run gives it; no temperature is a number inside `model.py`.
   Nothing to change.

### Found when the matrix was repaired

- Roles: no model of this record reduces a measurement; `cell_port`, `class_port`, `geometry_port` keep
  `role: model`.
- Two inputs of one canonical quantity: `cell_port` and `class_port` (`model.yaml`) now describe `q10_hh`,
  `q10_im`, `q10_it` (registry `q10`), `I_amp` and `I_dc` (registry `injected_current`), `celsius`, and the
  unmapped look-alikes `tref_hh`, `tref_im`, `tref_it`, `cai_il`, `cainf`, `cao_il`, `cao`, each with the file
  and line it stands for. Only descriptions were added; ports, units and code are unchanged, and the
  record validates SOUND as before. Recorded in `q_matrix_inputs` (bookkeeping).

### Points of the notes that name other records

- pospischil2008 ('V_T, tau_max, E_K not printed for the class models'): this record already holds what the
  code supplies for them (V_T = -55 mV, tau_max = 1000 ms, E_K = -100 mV: `q_vtraub`, `q_taumax`, `q_ek`);
  nothing to change here. The other named records are not this one.
