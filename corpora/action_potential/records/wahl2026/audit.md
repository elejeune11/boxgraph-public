# Audit of wahl2026 (second reading)

Checked against the page images: every printed value in `data.yaml` (pp. 6, 7, 8, 24-31, 36,
40, 42, 55), the IM column of Fig. F-2 (p. 28), and the equations behind each model
(App. F.6 budget p. 29, App. G.1 expected share p. 29, M-current tau code p. 40 / feedback
p. 42, Ih r_inf code p. 48 / feedback p. 55).

## Transcription check

- No transcription errors found. Tables 1 (p. 6), 2 (p. 8) and G-1 (p. 30) medians and CIs,
  the family counts and percentages (p. 28), the Fig. F-2 ranks (p. 28), the SIR, kidney and HH
  settings (pp. 25-29) and the LLM-response numbers (pp. 42, 55) all match the page images.
- Models `mcurrent_tau_compression` (p. 40, lines 142-145: dv = (x - V_half_p)/20.0,
  denom = 3.3*(Exp(dv)+Exp(-dv)) + 1e-7), `ih_open_fraction` (p. 48, line 168) and
  `new_particle_budget` (p. 29) match the printed forms; the 1e-7 guard is left out, as the model
  says, which does not affect any verdict.

## Additions

- `n1_population`, `n1_alpha` (p. 6), `hh_n1_iterations` (p. 28), run `run_budget_hh_n1` and
  comparison `cmp_budget_hh_n1` (consistency, against `hh_budget_printed`): p. 30 says ModelSMC
  and ModelSMC N=1 generate the same expected number of particles; this was not checked.
- `ih_open_rest_p54_printed` (p. 54) and comparison `cmp_ih_rest_p54`: the second LLM response
  restates "~19% of Ih channels are open at -70 mV rest" in its main diagnosis.
- Question `q_hh_parameter_count` (p. 7 vs pp. 27, 42): "eight biophysical parameters" against a
  10-dimensional parameter vector with six base entries.

## Not added (noted only)

- The code comment on p. 40 (line 140) "At V_half_p: tau_p = tau_max_p / (3.3*2) ~= tau_max_p / 6.6"
  could be compared with `mcurrent_tau_compression` at dv = 0, but needs an added V equal to
  V_half_p and is printed with "~=", so it would get no verdict.
- The kidney ModelSMC budget (15 iterations, alpha = 0.8, N = 50, p. 27) and its N=1 baseline
  (150 iterations, p. 27) have no printed budget of their own to compare with.

## Disagreements with the first reading

- None on judgement. `added.yaml` is absent, which is consistent: every model input in the
  record is printed.
