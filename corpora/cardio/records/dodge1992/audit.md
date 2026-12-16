# Audit of dodge1992 (second reading, 2026-12-02)

Checked against the page images (pp. 5-10, 12-14) and the text layer. No transcription error was found;
nothing of the first reader was changed.

## Values checked, no change
- Table 1 (p. 5): `t1_n_*`, `t1_age_*`, `t1_agesd_*`, and `n_all`/`age_all` (text, p. 5): all match.
- Table 2 (p. 6): `t2_r1m_*`, `t2_l1m_*`, `t2_c1m_*`, `t2_lmm_smallrca` (4.6±0.7): match. The remaining
  Table 2 cells (R3m, LMm, L3m, C3m) agree with Table 6 except the LMm SD of small-RCA men, already in
  `q_lmm_smallrca_sd`.
- TCA text (p. 7) `tca_*`, `share_*`; Fig. 7 caption n's (p. 9) `fig7_n_*`; `tca_pooled` (p. 9): match.
- Table 3 RD origin (p. 7) `t3_*`, `rd_pooled` (p. 9): match. The other Table 3 rows agree with Table 7.
- Table 4 (p. 8): all 16 diameters `t4_*` and 12 ratios `t4ratio_*`: match.
- `reldiff_*` (p. 7), `cv*` (pp. 6, 7, 9), `area_lad_prox`, `flow_lad_basal`, `qa_lad`,
  `k_dynamic_loss`, `c_stenosis` (p. 10): match.
- Table 6 (p. 12): `t6_rca`, `t6_rca_sd`, `t6_smallrca`, `t6_balanced`, `t6_lca`: every cell matches,
  including the ordinal mapping (C4 rows 25-27 present only for balanced and LCA dominant; R4 absent there).
- Table 7 (p. 13): `t7_short`, `t7_medium`, `t7_long` and their `_sd` tables: every cell matches; OM rows
  are p, m, d (no origin), as the quantity description says.
- Table 8 (p. 14): `t8_men`, `t8_women`, `t8_dcm`, `t8_lvh`: every cell matches.

## Models checked, no change
- `circle_area`, `tca_group_means` (p. 7), `flow_area_ratio`, `stenosis_coefficient` (p. 10): as printed;
  unit conversions correct (68 ml/min over 10.2 mm^2 = 11.1 cm/s; 3.8 x 0.111^2 = 0.047).
- `diameter_ratio` (p. 8), `pooled_*`, `rel_diff_stats`, `cv_fractions`, `cv_fractions_3`: as described.
- `added.yaml` is empty; no model input is unstated (every run input is a printed datum).

## Added
- `run_cv_main_all_le`, `cmp_cv25_main_all_le` and question `q_cv_discussion_tie` (p. 9): over all 36
  RCA-dominant subsegments, counting a CV equal to 0.25 as below (one subsegment, L3p 2.0±0.5) gives
  exactly the Discussion's 75%. This is the same tie rule that rescues the 58% at the midpoints, while
  the branch shares (76%, 48%) need the strict rule. Disagreement with the first reader's reading in
  `q_cv_discussion_all` (that the 75% is the midpoint figure) is recorded as a `reading` question; that
  question is kept.
- Model `pick_subsegment` and runs `run_pick_lmm`, `run_pick_l1m`, `run_pick_l2d`, `run_pick_c3m`, with
  data `mid_lm_text`, `mid_c3_text` (p. 6) and `disc_lm`, `disc_l1m`, `disc_l2d` with their SDs (p. 9),
  compared as consistency with Table 6 (`cmp_mid_*`, `cmp_disc_*`). Column choice in
  `q_text_restatement_column`.
- Model `percent_share`, quantity `absence_share`, data `l4_absent_share` (p. 7), `l4_absent_n`,
  `n_men_all_segments` (p. 14), run `run_l4_absent`, comparison `cmp_l4_absent` (7/50 = 14%), and
  question `q_l4_absent_denominator`.

## Left as the first reader had it (noted, not changed)
- The branch diameter ranges by length class (2.4-2.6, 1.8-2.2, 1.4-1.6 mm, p. 7), the L4-present/absent
  LAD diameters (p. 7) and the tortuosity values (p. 9) stay out of scope, as `source.yaml` notes say.
- Figures 6 and 7 are left to the figure job (`q_figures_not_read`); the Fig. 7 caption line reads
  y = 15.7 - 0.01Age on the page image, as the first reader noted.
