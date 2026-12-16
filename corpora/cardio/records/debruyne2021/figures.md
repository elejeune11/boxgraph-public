# Figures of debruyne2021

Second pass (2026-12-01), with the figure tools: every panel that plots data is now read with calibrated
code readings (`figures.yaml`, code in `figures/`). The earlier pass read no figure (it had no renderer);
its eye-read values of the Fig. 1 and Central Illustration displays are printed text and stay as they were.

Shared code: `figures/_scatter.py` (Figs. 2-3: vector panels at 1200 dpi; axes from the black frame lines
and their ticks matched to the printed labels; open circles found by ring-template matching on the
outline colour, including rings seen through the translucent fill of a marker on top; a second pass for
markers drawn almost on top of another) and `figures/_suppl.py` (Suppl. Figs. S2-S3: raster panels at
1200 dpi (S2) and 600 dpi (S3); y ticks matched to the printed labels, the three category ticks to
1 Baseline, 2 Rest, 3 Hyperemia; mean markers with their error bars; individual dots by greedy disk
placement). Calibration misfits are reported in every reading's notes and added to every interval.

- **Fig. 1 (p. 4)** and the **Central Illustration A-B (p. 7)**: screenshots of the measurement software for
  one artery each. Their numbers are printed text, recorded as printed values (q_display_reading). The pressure,
  temperature and velocity tracings are single recordings of one patient: left out (single trajectories).
- **Central Illustration C**: photograph of the infusion catheter, no values: left out.
- **Fig. 2A (p. 5)**: read, `fig2a_points` -> datum `fig2a_pairs` (MRRDoppl indexed by MRRThermo). Axes:
  ticks 2-8 on both, misfit x 0.0 px, y 0.2 px (1 px = 0.003). 29 of the 30 markers: the circle at about
  (4.35, 3.15) has a second ring entirely under it (a lighter crescent inside the top ring shows it) and is
  counted once; the cross-panel check below shows it is two arteries (q_fig_doubled_marker). Statistics of the read points
  (`run_fig2a_stats`, `run_fig2a_pb`): r 0.867, least-squares line 0.356 + 0.828 x, means 3.55 and 3.30,
  Passing-Bablok 0.236 + 0.829 x. With the doubled marker counted twice (scratch check, not recorded):
  r 0.858, least squares 0.379 + 0.814 x, means 3.58 and 3.29, Passing-Bablok 0.31 + 0.792 x, i.e. the
  figure's legend (r 0.86, Intercept 0.38, Slope 0.81) is the ordinary least-squares line and the text's
  coefficients A 0.32 and B 0.79 are the Passing-Bablok fit of the same points. This settles
  q_passing_bablok (two regressions, both consistent with the points) and q_mrr_r_text_vs_fig (the points
  give 0.86, not the text's 0.88): see q_fig2_points_settle.
- **Fig. 2B (p. 5)**: read, `fig2b_points` -> datum `fig2b_ba_points` (difference indexed by the pair mean).
  Ticks x 2-6, y -2 to 2, misfit y 0.3 px. All 30 markers (the two coincident arteries, at about
  (3.75, 1.2), are found by the second pass). `run_fig2b_ba`: mean difference, ULA and LLA against the
  printed 0.29, 1.56, -0.99. The dashed limit lines are not read (their values are printed beside them).
- **Fig. 3A (p. 6)**: read, `fig3a_points` -> datum `fig3a_pairs` (CFRDoppl indexed by MRRThermo). Ticks
  2-6 on both, misfit 0.2 px. 29 of 30: the same two arteries (MRRThermo about 4.35) coincide at about
  (4.35, 2.23), the second ring hidden. Read: r 0.699, line 0.865 + 0.498 x; with the doubled marker
  counted twice: r 0.682, line 0.887 + 0.485 x, against the legend's r 0.68, Intercept 0.88, Slope 0.48.
  The new data f3a_r, f3a_intercept, f3a_slope record the legend.
- **Fig. 3B (p. 6)**: read, `fig3b_points` -> datum `fig3b_points_data` (MRRThermo - CFRDoppl indexed by
  FFR). Ticks x 0.6-1.0, y -1 to 3, misfit 0.2 px. All 30 markers (the pair at FFR about 0.77 is resolved).
  `run_fig3b_stats` reproduces the legend: r -0.604 (printed -0.60), slope -4.871 (-4.87), intercept
  4.943 (4.95, close). This panel, read completely, is the check on the method.
- **Supplemental Fig. S1 (p. 24)**: schematic of the infusion catheter, no values: left out.
- **Supplemental Fig. S2A (p. 25)**, Pa: read. `s2a_pa_mean` (dark-red mean markers and capped SD bars,
  error_bars sd from the Statistics paragraph; the caption does not say) -> `s2a_pa_means`; misfit 1.8 px
  (0.1 mmHg). Read 88.6 ± 14.5, 87.4 ± 12.4, 86.6 ± 14.0 mmHg, as printed. Individual dots
  `s2a_pa_base/rest/hype` -> `s2a_pa_*_ind`: 21, 23, 21 of 30 found (arteries with the same integer Pa
  are drawn on one spot; the patient lines joining them are not read).
- **Supplemental Fig. S2B (p. 25)**, heart rate: read the same way, `s2b_hr_mean` -> `s2b_hr_means` and
  `s2b_hr_base/rest/hype` (19, 18, 16 dots found). Read means and SD 67.0 ± 11.5, 67.1 ± 12.2,
  68.3 ± 10.5 beats/min; the text's rest and hyperemia values (68 ± 11, 67 ± 12) are swapped
  (q_hr_rest_hyper_swapped).
- **Supplemental Fig. S3A (p. 26)**, APV: read. `s3a_apv_mean` (black means with uncapped SD stems) ->
  `s3a_apv_means`: 21.3 ± 8.1, 22.4 ± 8.0, 56.4 ± 24.0 cm/s, as printed. Individual jittered circles
  `s3a_apv_base/rest/hype` (22, 27, 26 found; circles under the black mean marker or stacked on others
  are missed).
- **Supplemental Fig. S3B (p. 26)**, Pd/Pa: read. `s3b_pdpa_mean` -> `s3b_pdpa_means`: 0.951 ± 0.053,
  0.942 ± 0.059, 0.818 ± 0.112, as printed. Individual circles `s3b_pdpa_base/rest/hype` (24, 26, 28 found).

Comparisons added: the statistics of the read points against the legends and the text (consistency), and
the text's group means against the S2-S3 mean markers (`run_s*_text`, consistency; the read SD bar is the
datum's interval, so these are loose checks; the SDs were compared by hand above). The individual-dot
readings of S2-S3 are recorded as measurements and not compared: dots with identical values coincide, so
their means are biased by what is hidden.
