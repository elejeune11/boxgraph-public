# Audit of lortie2007

Second reading against the page images of PDF pp. 1-8. Pp. 9-10 hold the end of the Discussion,
the Conclusion (no numbers) and the references. Figures were not rendered or read in this job.

## Checked, no change needed

- Every datum in `data.yaml` checked against the page images: dose values (p. 2); Table 1 (p. 3);
  a_fit, b_fit and Table 2 K1 for 82Rb (p. 5); Tables 3, 4, 5 (p. 6); the Discussion repeats
  (p. 7); 0.38, 2.6, 0.27, 3.7 at 3 ml/min/g (p. 8). Digits, signs, units and pages all match.
  No transcription errors found.
- Eq. 4 (`renkin_crone_eq4`, p. 3) matches the printed K1 = (1 - a x e^(-b/MBF)) x MBF, and the
  Fig. 4 caption (p. 5) prints the same form with 0.77 and 0.63. `extraction_eq4` and
  `flow_from_K1` follow from it as stated (Fig. 7, p. 8; p. 3).
- Eqs. 1-3 (`nh3_two_compartment`, `rb_one_compartment`, p. 3) match the printed equations,
  including the coefficients K1 k2/(k2+k3) and K1 k3/(k2+k3) of Eq. 1 and Ca(t) = CLV(t) for 82Rb.
- `added.yaml` is empty; the one unstated item (unit of b) is covered by q_b_unit. No other input
  is assumed by a run.

## Added

- `K1_nh3_rest_hv`, `K1_nh3_stress_hv` (p. 5, Table 2): the 13N-ammonia K1 values, not recorded
  before.
- Model `nh3_flow_from_K1` (p. 3, from words: "the rate constant K1 approximates flow"), runs
  `run_nh3_flow_rest_hv`, `run_nh3_flow_stress_hv`, comparisons `cmp_nh3_flow_rest_hv`,
  `cmp_nh3_flow_stress_hv` against Table 3's 13N-ammonia MBF (p. 6).
- `frames_nh3`, `frames_rb`, `scan_total_nh3`, `scan_total_rb` (p. 2): the dynamic frame
  schedules and their printed totals (20 min, 10 min); model `frame_schedule_total`, runs
  `run_scan_total_nh3`, `run_scan_total_rb`, comparisons `cmp_scan_total_nh3`,
  `cmp_scan_total_rb`. The first reader left acquisition numbers out. The printed totals are
  arithmetic the paper did, so they are recorded here as checkable results.
- Quantities `frame_count`, `frame_duration`, `scan_duration`.

## Disagreements and new questions

- `q_retention_extraction_quantity` (p. 8, reading): `E_retention_at3` is Yoshida et al.'s
  retention-model extraction, but it is recorded under `rb_extraction` (this paper's K1/MBF).
  It is a different physical ratio. Left as recorded.
- `q_K1_rb_unit` (p. 5, reading): Table 2 prints no K1 unit; ml/min/g comes from the figure axes.

## Not changed

- The CAD 82Rb flows (`mbf_rb_rest_cad`, `mbf_rb_stress_cad`, p. 6) stay uncompared, as the
  first reader explained (no mean segmental K1 is printed). The validator warns about them.
