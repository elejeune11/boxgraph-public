# Audit of thievessen2013 (second reading, 2026-11-28)

Checked against the page images (pages/page-NNN.png; small labels on enlarged crops of those images,
no page re-rendered, no figure read).

## Values checked, no transcription error found

- data.yaml, text values p. 2 (0.45, 0.15 um/min; 1-3, 5-15 um), p. 3 (Kd 1.4 ± 0.2 and 12 ± 2 uM, "~10-fold":
  the tilde is on the page image), p. 6 (1.9%, 22%), p. 11 (50-70%), p. 13 (1.7 um), p. 19 (Fig. S5 B
  percentages): all match.
- Printed box-plot means checked digit by digit: Fig. 1 C, E, G (p. 3); Fig. 2 E (p. 4); Fig. 4 C-E (p. 6);
  Fig. 5 C, D, F, G, I (p. 7); Fig. 6 C, D (p. 8); Fig. 7 B-E (p. 9); Fig. 8 B, C, F (p. 10); Fig. S1 D, F
  (p. 16): all match, and the n in each note matches its caption.
- Fig. 8 E regression equations (p. 10): slopes .455, .435, .524, .448, .530 and intercepts .026, - 8E-05,
  .032, - .030 confirmed on an enlarged crop. The non-transfected intercept reads .059 or .069 at this
  resolution; kept as .059 (consistent with cmp_line_ko) and logged as q_fig8e_ko_intercept_digit (p. 10).

## Models checked

- growth_flow_line, large_fa_complement, kd_fold, rescue_* and single_site_binding match the printed
  equations / the words they are taken from. No change.

## Additions

- Fig. S4 C (p. 18) printed means were not recorded: added 15 data s4c_* (five size classes x control,
  Vcl-KO, Vcl-KO/EGFP-vcl), five quantities fa_fraction_*, and figures.md entry.
- New model size_class_remainder_s4c with runs run_s4c_gt4_* and comparisons cmp_s4c_gt4_* (p. 18): the five
  classes sum to 100% (3.0, 7.0, 4.1 reproduced by hand).
- New model nascent_sum_s4c with runs run_s4c_nascent_* and comparisons cmp_s4c_nascent_ctrl / _ko against
  Fig. 5 D (p. 7, p. 18): 56.4 vs 63.3% and 28.5 vs 44.4%, not consistent; question q_s4c_vs_fig5d.
- New model ratio_of_means with runs run_ratio_* and comparisons cmp_ratio_* (purpose approximation, p. 9,
  p. 6, p. 10): mean growth (Fig. 7 D) / mean flow (Fig. 4 D) against the mean per-FA ratio of Fig. 8 F.

## New open questions

- q_s4c_vs_fig5d (unexplained_difference, p. 18 / p. 7): see above.
- q_cosed_ligand_depletion (unstated_model, p. 13): 10 uM vinculin with 0-30 uM total actin; whether the
  single-site fit used free or total actin is not stated, and the apparent Kd depends on it.
- q_fig8e_ko_intercept_digit (reading, p. 10): .059 vs .069.

## Disagreements with the first reader

- None on values or judgements. added.yaml is absent, which is right: no model in the record takes an
  unstated input (the rescue models are marked reconstructed and use printed values only).
