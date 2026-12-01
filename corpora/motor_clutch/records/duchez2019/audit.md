# Audit of duchez2019 (second reading, 2026-12-01)

Figures were not re-read (that is the next job). Text values, equations and questions were checked
against the page images.

## Checked, no change

- `slope_printed` (p. 16): "22 Pa/µm" as printed in the Fig. S1 caption. Correct.
- `region_width` (p. 5): 250 µm (the OCR's "250-mm" is µm on the page; Fig. 2 also shows a 250 µm bar). Correct.
- `soft_lo`/`soft_hi`/`medium_lo`/`medium_hi`/`stiff_lo`/`stiff_hi` (p. 5): 2-7, 7-13, 13-18 kPa. Correct.
- `uniform_soft_stiffness`, `uniform_stiff_stiffness` (p. 4): 3.5 and 17.0 kPa; n = 4 gels. Correct.
- `fmi_gradient_text` (p. 4): 0.07. Correct.
- `forward_fraction_text` (p. 5): 72, 61, 55 %. Correct.
- `corr_*_all_text`, `corr_*_soft_text` (p. 7): 0.77, 0.14, −0.01, −0.03; soft 0.82, 0.29, 0.03 (speed),
  −0.03 (displacement). The page image shows the minus signs that the text layer drops. Correct, and correctly assigned.
- `corr_*_fig7` (p. 9, Fig. 7A-B heat maps, checked on the enlarged crops): 0.77, 0.14, −0.01, −0.03; 0.82, 0.29,
  0.03, −0.03. Correct. Fig. 7B orders rows FMI, y-displacement, persistence, speed, displacement, as the record notes.
- Sample sizes in data notes (pp. 6, 7, 8, 9, 10, 17): n = 572/197/167 (N ≥ 4), 793 (N = 3), 255/800/495/136, 320/391,
  1205 and 292 cells, N = 4 gels and n > 170 (Fig. S2). Correct.
- `fmi_eq1`, `angular_eq2`, `speed_eq3`, `persistence_eq4` (p. 3, Fig. 1D): FMI = Δy/L, cos⁻¹(Δx/D), L/time, D/L.
  These match the equations as printed. The Methods (p. 2) define speed as the sum of the individual displacements over total
  time, which matches Eq. 3.
- `gradient_slope_fit`, `region_upper_bound` (p. 16): these are the reader's from-words forms of the Fig. S1 "line of best fit" and
  "the equation for this line is used to infer the stiffness". No transcription issue.
- `ensemble_displacement` (p. 6): a reconstructed model, marked as reconstructed. It is a judgement of the first reader and was left as it is.
- `speed_soft_added`: has a basis and real alternatives (quartiles 0.29 and 0.43, plus a mean above the median, 0.47). Adequate.

## Added

- `q_lower_quartile_excluded` (p. 2, with the Fig. 4 caption on p. 7): new open question. The Methods drop the
  lower quartile of cells by Euclidean displacement before analysis. The Fig. 4 caption says nonmigrating outliers
  are excluded from the graph only. So which cells enter the plotted means, medians and correlations, and so the
  `ensemble_displacement` inputs, is unclear.

## Not added (considered)

- Printed results with no model in the paper: the 3-23 kPa span (p. 5), the "original 2-20 kPa gradients" (p. 5) and the high-stiffness gel's
  9-25/25-50/50-80 kPa regions (p. 5). Each would need a gel width or a slope for the high-stiffness gel, which
  the paper does not print. The low-stiffness spans are already in `q_gradient_span`.
- Approximate values (">9-fold", "roughly 40%", "more than 20%", "<25%", ">80%", p. 9) are left out, as the
  first reader did; they get no verdict.

## Disagreements

- None with the first reader's judgements.

## Validation

`.venv/bin/boxgraph validate corpora/motor_clutch/records/duchez2019`: SOUND (0 errors). The 4 warnings are the
processing models Eqs. 1-4, which are never run because no trajectories are published (`q_no_trajectories`).
