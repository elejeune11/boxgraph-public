# Audit of bezanilla1977

Second reading of PDF pages 1-18 against the record. Every number in `data.yaml` (Tables II, III and IV, and the values
in the text and legends) was compared with the page images. No figure was read and no page was rendered.

## Checked, nothing to change

- Values, signs, units and pages in `data.yaml`: no transcription error found (pp. 9-16).
- Equations: the six-state scheme, I_m = x1 Ibar and Ibar = Gbar_Na (V - V_Na) (p. 14), the general scheme with x5
  (p. 13), and the steady-state condition x4 + x3 + x2 + x1 + x1z = 1 (p. 15) are entered as printed. The variant with h2
  conducting is kept beside the printed model.
- `hh17_*`: agree with hodgkin1952d, Table 2, row -109 mV, as entered in that record (its page was not reopened).

## Corrected

- `ref-1` (p. 17): "gK inactivation" changed to "gk inactivation", as printed.
- `ref-10` (p. 17): "Myxicola" changed to "Myxiola", as printed (the paper's misprint).
- `ref-18` (p. 18): "Stampfli" changed to "Stämpfli", as printed.
- `q_potentials` (p. 7): it said no holding potential is printed for Fig. 3; the pulse diagram in the figure prints -100
  as the level before the conditioning pulse. Text corrected.

## Added

- `best_ratio_fig10` (p. 15), the claim that kappa/lambda = 1,000 is the best fit to h_inf, which was not compared: model
  `coupled_best_ratio` (marked reconstructed), quantities `best_ratio` and `rate_limit`, runs `run_f10_best` and
  `run_f10_best_wide`, comparisons `cmp_f10_best` and `cmp_f10_best_wide`. The model gives the printed label over -60 to
  -20 mV and another over -100 to -20 mV. The range is the auditor's choice, made after seeing that the label depends on
  it; `q_f10_range` says so.
- `hh_ah_coef`, `hh_ah_scale`, `hh_bh_max`, `hh_bh_offset`, `hh_bh_scale`: constants of Hodgkin and Huxley's Eqs. 23 and
  24, which the h_inf curve of that model needs. No alternatives, as they are published constants.
- `q_f10_range` (p. 15): no criterion or range is printed for the best fit.
- `q_recovery_current` (pp. 16-17): the predicted current during recovery cannot be run; no rates negative to -40 mV.
- `q_kappa_temperature` (pp. 10, 14, 15): kappa is smaller at 10 degC (Table III) than at 2 degC (Table IV).
- `q_table1_charge` (p. 5): 20% NaSW and 200 TMAFG do not balance in charge as printed.
- `q_fig5_symbols` (p. 9): the legend and the key disagree on the filled circles, which are one-pulse by the key.
- `q_pronase_time` (pp. 5, 6): "a few minutes" in the text, 15 min in the legend of Fig. 2.
- `q_leak_pulses` (pp. 3, 4): the P/4 subtraction and its usual level, -170 mV, were not in the record.
- `source.yaml`, notes: the Fig. 10 comparison is mentioned.

## Disagreements, left as they are

- `hh17_alpha_m`, `hh17_beta_m`, `hh17_alpha_h`, `hh17_beta_h`: their alternatives come from different rows of Hodgkin and
  Huxley's Table 2, one of them a 26 mV pulse. Recorded as `q_hh17_alternatives`; the values are not changed.

## Remaining warnings

- `t4_Ibar_m40`, `t4_Ibar_m20` are never compared: the line of `ibar_linear` is drawn through them.
- `run_ibar_m30`, `run_ibar_p80` have inputs at two potentials: these are the two points of that line.
- `hh_*` constants have no alternatives: published constants of Hodgkin and Huxley's Eqs. 20, 21, 23 and 24.
