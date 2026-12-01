# Audit of chen2012 (second reading, 2026-11-28)

Checked every `data.yaml` value against the page images (pp. 2, 4, 5, 6, 7, 9, 10, 14, 20, 22), and every
model against the printed equations (pp. 7, 11, 14, 15). The first reading is accurate. Table S1 (p. 22), the
Fig. S4 force bins (p. 20), the event frequencies and stiffnesses (pp. 2, 4), the switching times and the times to
switch (pp. 6-7), the protocol constants (pp. 2, 14) and p = 0.003 (Fig. 6 H, p. 10) all match the page. The Bell
law `ki = ki0 exp(ai f/kBT)` (p. 15), the multi-exponential survival model (p. 14) and the equilibrium-constant
definition (p. 7) are entered as printed.

## Corrections (transcription)

- `kim127_ratio` (p. 7): the page prints "(~5)", but the OCR text and the record had "5". Changed `printed` to
  `"~5"` (approximate, so no verdict). The quote stays as the OCR text. The text of `q_kim127_comparable` now
  says "~5".

## Additions

- `binomial_sem_n` (new model, from words, Fig. 2 caption, p. 4): the binomial SEM sqrt(p(1-p)/n), solved for n.
  New data: `up_freq_camg_sem`, `down_freq_camg_sem`, `up_freq_mn_sem`, `down_freq_mn_sem` (the ± of the p. 2
  frequencies) and `n_fig2f` ("70 to 300", p. 4). New runs: `run_n_*`. New comparisons: `cmp_n_*`, which are
  consistency checks. The implied n are 1,396, 4,975, 629 and 594, all outside 70-300. Recorded as
  `q_binomial_sem_n`.
- Sample sizes, now data: `n_fig3a` (418), `n_fig3b` (333), `n_fig3c_*` (133, 122, 43) and `n_fig3e_*`
  (154, 65) from the Fig. 3 panels (p. 5); `n_fig3d` (>50, p. 5); `n_fig5ab` (>40) and `n_fig5cf` (>50) from
  p. 9; `n_fig4b_*` (41, 9, 253, 253) from Fig. 4 B (p. 6).
- p-values, now data: `p_fig3c_camg_mn` (<0.0001) and `p_fig3c_mn_xva` (0.02) from p. 5; `p_fig4i_*` (0.009,
  0.049) and `p_fig4j_*` (0.017, 0.086) from p. 6. None can be recomputed (`q_fig3c_pvalues`,
  `q_fig4_linear_fits_unrecorded`).
- The force-bin labels of Fig. 4 E-H (p. 6), now data: `f4e_bins_unbend_tsw`, `f4f_bins_bend_tsw`,
  `f4g_bins_unbend_t0` and `f4h_bins_bend_t0`.
- Also added as data: `freq_kim_antibodies` ("<2.5" %, p. 2), `disp_expected` ("10 to 25" nm, cited to Takagi
  et al. 2002, p. 2) and `single_bond_frac` (">95" %, p. 14).
- New quantities: `event_frequency_sem`, `number_of_measurements`, `conformational_displacement` and
  `single_bond_fraction`.

## New open questions

- `q_fig4_caption_colors` (possible_error, p. 6): the Fig. 4 caption's colour key (bending cyan, unbending red)
  contradicts the plotted values and the text. Red is bending in panels I and J.
- `q_binomial_sem_n` (unexplained_difference, p. 4): see above.
- `q_fig4_linear_fits_unrecorded` (reading, p. 15): the linear fit t0 = a + b f0 of the Methods, and the force-
  dependent ratio curve of Fig. 4 J, are not modelled or compared yet. They need the Fig. 4 I and J points,
  which are for the figure job.
- `q_fig3f_ratio_unchecked` (reading, p. 5): the Fig. 3 F stretched bar should equal 0.56/1.1 = 0.51. This is a
  consistency target for the figure job.
- `q_fig3c_pvalues` (unstated_input, p. 5).

## Disagreements with the first reading

None that change a value or a model. The first reader's choices hold up: the mean-lifetime formula from words,
taking Table S1's "All data" row as the Fig. 6 C lines with the global fit as a consistency check, the
`match_pN` setting, and leaving out Fig. S4. No input is unstated and needed: Table S1 prints a/kBT, so the Bell
runs need no T, and the record correctly has no `added.yaml`.

## Remaining warnings

The validator is SOUND with these warnings left: `survival_multistate` is never run, because Fig. S4 was not read
(`q_survival_fits_not_read`); and the printed p-values (`chi2_p`, `p_fig3c_*`, `p_fig4*`) are not compared,
because their inputs are not printed.
