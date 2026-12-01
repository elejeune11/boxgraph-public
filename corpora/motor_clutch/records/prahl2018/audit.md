# Audit of prahl2018 (second reading)

Checked against the page images: Methods S1 (p. 38), STAR Methods Eqs. 2-17 (pp. 18-21), Eq. 1
(p. 3), Figs. 2-5 legends and text (pp. 5, 7-10), Figs. S1, S2, S4, S5 legends (pp. 25-27, 31, 33),
Tables S2-S3 (pp. 36-37). Figures were not re-read (next job).

## Values (data.yaml)

- Every value in data.yaml matches its page image: digits, sign, exponent, unit and page. Checked in
  particular the exponents the OCR drops: `kcell` 10^4 pN/nm (p. 38), `n_events_printed` 10^6 (p. 20),
  `EI_mt_avg` 21.9x10^-24 N m^2, `I_mt_printed` 5.8x10^-31 m^4, `E_mt_printed` 3.8x10^7 N m^-2,
  `A_mt_printed` 3.8x10^-16 m^2 (p. 21); the Fig. 4C motor/clutch numbers (p. 8); the Fig. S2 fits and
  n (pp. 26-27); the n of Figs. 2, 3D, 3F, 4B (pp. 5, 7, 8). No transcription error found.

## Models

- `mc_ssa` (p. 20, Eq. 7): the equation string left out the printed third inequality
  `< sum_{i=1}^{j+1} k_i`; added to the string (description only, no effect on the code or runs).
- Eqs. 6, 8, 9, 10 (p. 20) and 11, 14 (p. 21) as coded match the print, including Eq. 10's kclutch in
  the denominator (q_eq10_kclutch). Eq. 1 (p. 3) matches. No change.
- `mt_moment_axis`: not marked reconstructed although the paper prints no formula for I_MT,z (p. 21);
  the polar-moment formula is a standard reading of 'second moment along the cylinder axis'. Left as
  the first reader's judgement; no disagreement serious enough for a question (q_mt_moment covers it).

## Added results (audit)

- New processing models `value_at_category`, `value_at_modulus`, `value_at_dose` and data
  `cat_vbl_4b`, `cat_ptx_4b` (p. 8), `E_pag_93` (p. 18), `dose_ptx_100` (p. 26), `dose_vbl_30` (p. 27),
  for the legends' statements that groups are replotted: comparisons `cmp_4b_3d_dmso`,
  `cmp_4b_3d_vbl`, `cmp_4b_3d_ptx` (Fig. 4B legend, p. 8), `cmp_s2a_3d_ptx` (Fig. S2A legend, p. 26),
  `cmp_s2b_3d_vbl` (Fig. S2B legend, p. 27; n = 100 in both, so the same cells), `cmp_2g_2d_dmso`
  (Fig. 2 legend, p. 5; via the new model `motility_on_gels` and run `run_2g_on_2d`, which takes the
  Fig. 2G DMSO points at the gels read in Fig. 2D). These check the readings and the figures against
  each other. The validator is SOUND with them; their verdicts appear in the build.
- Not added: Fig. S2B DMSO (n = 243) against Fig. 3D DMSO (n = 184): the legend says 'include', not
  the same group. Fig. S2A DMSO is dose 0, which the paper does not print as a concentration.

## Unstated inputs

- The record has no added.yaml. The model inputs are all printed (Methods S1, Fig. 4C legend, Fig. 5
  legend); the unstated choices are how a run is summarised and seeded (q_ssa_outputs, settings), not
  inputs. Agreed; nothing to add.

## Questions added

- `q_cross_references_figs` (reading; pp. 7, 10, 38): the text cites Fig. S3A-D for the dose series
  that is Fig. S2A-D, Fig. 5D/5E/5F for panels 5F/5F'/5G, and Methods S1 cites a non-existent Fig. S7.
- `q_s4c_optimum` (reading; p. 31): Fig. S4C's 'optimum at Nmc≈1' is approximate and not compared.

## Disagreements with the first reading

- None on values or models. Measured data not yet read (Figs. 1C, 1F-G, 2B-C, 2E-F, 5G with n = 24
  cells, two replicates, mean ± SEM, p = 0.23, p. 9) are left to the figure job, as figures.md says.
