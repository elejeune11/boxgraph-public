# Audit of oria2017 (second reading, 2026-11-26)

The audit checked the values against the page images of pp. 3, 4, 8 and 16 and the text of pp. 1, 4, 5 and 8. No
figure was rendered or read.

## Values checked (no change)
- Extended Data Table 1 (p. 16): nm_table 190, Fm_table 2 pN, vu_table 90 nm/s, nl_50/100/200_table 180/130/5,
  dint_table 300/um^2, dintmax_table 2200/um^2, kont_table 2.31 x 10^-4 um^2/s, koff_scale_table 0.5,
  Fthr_table 87 pN, dadd_table 120/um^2, a_table 750 nm, ratio_50/100/200_table 10/5/3. All match the page image,
  including the exponent of k_ont and the units.
- Fig. 2 caption (p. 3): nl_*_caption and ratio_*_caption match the page image.
- dt_printed 2 ms, t_total_printed 100 s, n_runs_printed 20 (p. 8) and E_30_text 30 kPa (p. 1) match the page.
- The added catch-bond coefficients convert correctly from the /N values quoted in their basis
  (1e11 /N = 0.1 /pN).

## Models checked (no change)
- nanodot_clutch_sim (p. 8): the code's F = (k_sub I - k_link L) x is the printed
  Fi = ksub xi - klink(xi - xi-1) + klink(xi+1 - xi), with the printed signs.
- nanodot_clutch_sim_corrected (p. 8): this is a variant with its correction and evidence stated. The printed
  model and q_force_sign are kept.
- knet_iteration (p. 8): the three printed lines (i = 2, 3 <= i <= nl/2 - 1, knet with the factor 2) match the
  code. The index reading for nl = 5 is documented in q_knet_index.
- adhesion_scaling (p. 8): this is the first reader's linear reading of the words (q_scaling). No change.

## Comparisons
- Every model line and every measurement series the record reads is compared (Figs. 2c, 2e, 2g, 3c, 3e, 3g, 3i).
  Table and caption parameters are compared too. The audit found no other numerical result that the paper says
  its models produce. The text's other model statements (biphasic or plateau trends, the collapse shift) are
  qualitative only.

## Questions added
- q_fig3g_caption (p. 4, possible_error): the Fig. 3 caption calls panel g 'traction values', but the panel's axis
  is adhesion length. The record's reading (adhesion length) follows the panel.
- q_knet_nl_claim (p. 8, overstated_claim): 'knet ... largely independent of either nl' does not hold for nl = 5
  under the record's reading. There k_net/k_sub = 2.5, against about 3.6 for a converged chain at klink/ksub = 3.
- q_r0_vs_a (p. 8 / p. 16, reading): the Methods' 'characteristic adhesion radius, r0' is taken to be the
  table's 'a' (750 nm) without the paper saying so. The audit agrees with this reading and records it as a
  reading question only.

## Disagreements with the first reading
- None that change a value, a model or an added input.
- koff_a/b/c/d_added and koff_fend_added (p. 8, the validator warns: no alternatives): the record runs only the
  low-force term (koff_g_added) both ways. A second fit of the Kong et al. curve (ref. 41) would be the real
  alternative for a-d. They are left as the first reader set them; q_catch_bond already records the doubt.
- The ligand-spacing warnings on the scale_* and pk_*_len runs are by design. The paper scales every condition
  onto the 100-nm reference (p. 8, q_scaling).

Validator after the audit: SOUND (0 errors, 13 warnings, all listed above).
