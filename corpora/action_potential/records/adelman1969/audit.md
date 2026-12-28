# Audit of adelman1969

Second reading against the page images (pp. 2, 4-17) and the text layer. Figures were not digitized or rendered.

## Checked, no change

- Every printed number in `data.yaml` agrees with the page images: digits, signs, units and pages (Table I, p. 4; holding
  potentials in the sideways caption of Fig. 2, p. 5; half potentials and footnote 1, p. 8; p. 10; Eqs. 3-8, p. 12;
  Eq. 9, p. 13; Eq. 10, p. 14; p. 17). No transcription error was found.
- Every model agrees with its equation as printed. Eq. 5 (p. 12) is indeed printed with (E - 40) twice; the
  (E + 80) form is kept apart as a corrected variant with its number in `added.yaml`.
- `added.yaml`: both inputs have a basis and alternatives.
- Conventions: potentials inside minus outside, absolute; no junction correction mentioned; 3.5 +/- 0.5 degC;
  no interval between prepulse and test pulse (p. 9, "upon stepping from the prepulse potential").

## Added

- `external_calcium`, `external_magnesium` (quantities), `Ca_o`, `Mg_o` (data), p. 4: footnote of Table I, the same in all solutions.
- `t_pp_28`, `t_pp_30`, p. 8: the two prepulse durations the text prints. The quantity `prepulse_duration` was declared
  but had no datum.
- `q_prepulse_duration`, p. 8: 28 against 30 msec, and no duration or test potential in the caption of Fig. 3.
- `q_rates_without_tau`, pp. 7, 11, 14, 15: rates plotted at potentials where Fig. 4 has no measured tau_h.
- `q_steady_state_30ms`, pp. 1, 6, 7: "steady state within 30 msec in all solutions" against a tau_h of about 12 msec in 50 mM K.
- `q_tau_limit`, p. 16: the explanation of why tau_h does not tend to zero does not follow from Eqs. 1, 2, 5, 7 and 9.

## Disagreements (left as the first reader entered them)

- `h_fig3a_5`, p. 6: at -70 mV the 5 mM K point is probably the circle near 0.64, not 0.56, and at -60 mV the one near 0.26;
  Figs. 2 A, 3 B, 4, 7 and 10 of the same axon point to it. Recorded as `q_h5_symbols`; no verdict depends on it. For
  the figure job to settle.

## Printed results still not compared

- `Ks_from_tau`, p. 10 (1.25 mM): the run exists (`run_Ks`); a comparison waits for a calibrated reading of Fig. 6 (`q_fig6_line`). Agreed.
- `Ks_from_h`, p. 17 (2 to 4 mM): the calculation is not specified (`q_Ks_from_h`). Agreed.
- `attenuation_100`, p. 8 (about 87%): needs the plateaus of Fig. 3 A for 0 and 100 mM K, left to the figure job.
- No other numerical model result is printed outside the figures.
