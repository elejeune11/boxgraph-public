# Figures of nam2016: what was read and what was left out

Three passes. The first read Supp. Fig. S3 and Fig. 6 (code in `figures/_kit.py` and the `s3*`, `f6*` files).
The second (2026-11-26) read Figs. 1-5 and Supp. Figs. S1, S2 and S8 (code in `figures/_mk.py` and the
`f1*`-`f5*`, `s1*`, `s2*`, `s8*` files). Readings of those two passes are at 1200 dpi. The third
(2026-11-26) read the measured cell-remodelling plots the earlier passes had left out: Fig. 8 B, D-G and
Supp. Figs. S4-S7 (code in `figures/_f8.py` and the `f8*`, `fs5*`-`fs7*`, `s4*` files).

How the second pass calibrates (`_mk.calibrate`): the y-axis line is the column with the longest run of ink
(a coloured trace drawn along the axis counts; a column with no black at all, such as a trace's jump, does
not). Its ticks are the short runs that reach the line from the left. The x axis lies at the 0 tick, and its
ticks are the dark runs at a fixed depth below it (the long major ticks only, on a log axis). Labels are matched
in order and a line is fitted. The misfit, 0-3.3 px, goes into every interval. Each check overlay
(`figwork/<id>.png`) was inspected: the marks sit on the markers, bars and lines meant.

## Read

- **Fig. 1 B-G** (p. 5), creep and recovery traces, strain (%) against time; one reading per line, 18 in all
  (`f1b_collagen_1pa` ... `f1g_pam_80pa`). Each trace is followed (`_mk.read_curve`) separately in creep
  (3-285 s) and recovery (from 310 s); the vertical jumps are not read. Unloading is drawn at about 290 s.
  Read at 25-275 s and at 320-2000 s. Intervals are the line half-width plus misfit, ±0.1-2.5 % strain
  (±5 % on the steep start of the rBM 60 Pa line). Left out: the recovery of the lines drawn under another
  colour near zero (agarose and alginate 10 Pa, fibrin 10 and 60 Pa, PAM 40 and 80 Pa).
- **Fig. 2 A-F** (p. 5), degree of plasticity against creep time (log axis); both series of every panel
  (`f2a_collagen_80pa` ... `f2f_pam_20pa`). Blue squares are drawn under red circles. A square is found from
  the blue ink around the circle: its corners give the full extent, or one visible edge plus the legend
  marker's size gives the centre (+3 px). Misfit ≤ 3.3 px, intervals ±0.004-0.008. Left out: the rBM 10 Pa
  circles at 300 and 1200 s, which are completely under the blue squares. In C, D and F the two series lie on
  top of each other at some times, so both readings give the same value there.
- **Fig. 3 A-E** (p. 6), degree of plasticity against stress, mean ± SD (n = 4); every series with its error
  bars (`f3a_collagen_300s` ... `f3e_fibrin_3600s`, `error_bars: sd`). Read with `_mk.read_at`. At each stress,
  the marker body is found after an opening that removes stems, caps and lines; the legend marker undoes the
  erosion. The stem is then followed to the caps, and each bar end is the middle of its cap. A bar hidden
  inside its marker (most of C-E, and several in A and B) is reported as at most the marker. A body flagged as
  merged with a neighbour, or taller than the legend marker (where caps touch it), gets a wider interval.
  Misfit ≤ 2.8 px. Left out: nothing that is drawn.
- **Fig. 4** (p. 6), the same data on a log stress axis: the collagen 3600 s squares (`f4_collagen_3600s`),
  the rBM 1200 s circles (`f4_rbm_1200s`) and the solid agarose diamonds (`f4_agarose_solid`, at 10-30 Pa; the
  1 Pa diamond is under an open square). Misfit 0.8 px. The squares under the green band have a shifted
  colour, so the tolerance is 60 (the purple fibrin series is 87 away). Left out: the open 300 s series and
  the alginate and fibrin series in the band below 0.2. There, five series and their shaded ranges overlap
  within a marker's height, and Fig. 3 gives the same data with error bars.
- **Fig. 5** (p. 6), cross-linked collagen at 3600 s: uncrosslinked, GTA and tTG (`f5_*`). The tTG square at
  1 Pa is partly under the red circle. Misfit 2.2 px. No error bars are drawn.
- **Supp. Fig. S1A** (p. 16), strain traces of four materials at similar maximum strain (`s1a_*`). The
  alginate point at 275 s is left out: its line is hidden where it meets the others.
- **Supp. Fig. S1B** (p. 16), degree of plasticity against maximum strain (`s1b_*`). Fibrin is read at 4 and
  15 % only: its markers at 8 and 21 % are under the alginate markers.
- **Supp. Fig. S2** (p. 17), covalently and ionically crosslinked alginate, creep (to about 3500 s) and
  recovery (`s2_covalent`, `s2_ionic`). The creep seed is at 2500 s, clear of the legend lines.
- **Supp. Fig. S8A** (p. 23), creep of four mouse tissues at about 1 kPa (`s8a_*`), read at 20-300 s (brain
  from 30 s; its first rise is nearly vertical).
- **Supp. Fig. S8B** (p. 23), degree of plasticity of the tissues, two bars per tissue (`s8b_liver` ...
  `s8b_brain`). Each reading is indexed by the mouse age that the legend gives the bar colour (250 and
  17 days). Value: the top edge of each bar. No error bars are drawn.
- **Supp. Fig. S3 B-F, Fig. 6 C-F**: first pass, unchanged (see the comments in figures.yaml).
- **Fig. 8 E, F, G** (p. 9), plasticity of remodelling κ (Eq. 7), bar charts with error bars (third pass,
  1200 dpi). The readings are `f8e_cytod_fig` (x = CytoD concentration 10, 1, 0 uM from the Methods, p. 3),
  `f8f_ttg_fig` and `f8g_mmp_fig` (x = category 1 control, 2 treated). Calibration: `_mk.calibrate`, y ticks
  0.2/0.4-1.0, category ticks matched to 1..n, misfit 0.8 px. With `_f8.read_bars`, each bar's value is the top
  edge of the run of its colour that reaches the axis, so the cap above it is not counted. The error bar's
  upper end is the middle of the cap. The lower end is behind the bar, so it is taken as the mirror of the
  upper (`error_bars: unstated`; the paper does not say what they are, q_fig8_error_bars). Intervals
  ±0.0015-0.002.
- **Fig. 8 B, D** (p. 9) and **Supp. Figs. S5 C, D, S6 B, S7 B** (pp. 20-22), FOI against distance from
  the cell. Read: the red dashed mean line of each panel, 11 readings (`f8b_pre_mean_fig` ...
  `fs7b_post_mean_fig`), at 0-100 um in steps of 10 (S5 to 90 um: at 100 um its dashes are hidden), 1600 dpi.
  Calibration as above, misfit 1.5-2.2 px. With `_f8.read_dashed`, the line is the saturated red pixels
  (not the blue traces, not the yellow random-network line) within ±3 um of each x. Where part of a dash is
  under the yellow line or the blue traces (thinner than the full dash width), the interval is widened by the
  hidden part: ±0.008 for whole dashes, up to ±0.03 for hidden ones. The S5-S7 panels are low-resolution
  rasters, but every overlay was inspected and the marks sit on the dashes. Not read: the individual blue
  traces (hundreds of overlapping lines, which cannot be told apart) and the yellow line (a drawn reference
  at the printed 0.637).
- **Supp. Fig. S4** (p. 19), κ against distance from the cells, six red squares (`s4_plasticity_distance_fig`,
  `_mk.read_series`, 1200 dpi, misfit 1.4 px, ±0.002). No error bars are drawn.

## What the readings settle or raise

- Figs. 2, 3, 4 and 5 replot the same tests, and they agree where they overlap: Fig. 5 uncrosslinked against
  Fig. 3A 3600 s, Fig. 4 against Fig. 3A and 3B, and Fig. 2 against Fig. 3 at matching stress and creep time,
  within 0.001-0.01. Two exceptions: Fig. 4's solid agarose line carries Fig. 3C's 1200 s values, not its
  3600 s values (q_fig4_agarose_creep_time), and Fig. 2C's 40 Pa agarose tests at 1200 and 3600 s are missing
  from Fig. 3C (q_fig2c_fig3c_stresses).
- Supp. Fig. S1B matches Supp. Table S1 in every degree of plasticity read. Two markers stand at strains 1 %
  higher than the table prints (q_s1b_strain_positions). For q_tableS1_rows: S1A's collagen and rBM traces
  end creep at about 22 and 21 % strain and S1B places them at 24 and 23 %. The figure does not show the
  stresses, so the repeated 8 Pa row cannot be checked from it.
- The stress dependence that the paper attributes to each plastic element is tested against Fig. 3 and its
  SD bars. One constant per material and creep time stands for SLS + Bingham with zero yield stress
  (`constant_plasticity_fit`). The reduced SLS + Norton-Hoff form stands for collagen (`norton_hoff_dp_fit`).
- q_fig6_normalization: calibrated Fig. 3A ratios do not reproduce Fig. 6C's normalization either
  (q_fig6c_normalization_fig3a).
- Fig. 8 (third pass): the control κ bars of E, F and G read 0.815, 0.815 and 0.816, with upper bar ends
  0.04 above. This matches the printed 0.82 ± 0.04 (p. 9), and Supp. Fig. S4 gives 0.85, 0.82 and 0.83 at
  10, 20 and 30 um. The figure does not say whether the ± is SD or SEM, so q_remodeling_plasticity_error
  stays open (q_fig8_error_bars). Read values: high and medium CytoD 0.447 and 0.671 (E), tTG 0.504 (F),
  MMP inhibition 0.824 (G).
- Eq. 7 can now be run on the plotted mean-FOI curves. The paper's local values are not printed, so the
  model `eq7_mean_curves` is a stand-in marked `reconstructed`. On Fig. 8B (0-30 um) it gives about 0.85
  against the printed 0.82 ± 0.04 (`cmp_eq7_fig8b_p9`, approximation). It is also run on S5-S7 but not
  compared with the Fig. 8 E-G bars: where the mean prelysis FOI lies below the random value (S5 C, D), the
  stand-in counts points that the paper's FOI > 0.647 rule excludes (q_eq7_on_mean_curves).
- The text's "FOI_prelysis ~0.68 on average immediately adjacent to cells" (p. 9, printed as
  approximate) agrees with the Fig. 8B pre-lysis mean at 0 um, read as 0.689 [0.680, 0.698].
- Fig. 6 E, F (time dependence) could be set against Fig. 2A, B, but the stress of the Fig. 6 data is not
  stated, so no comparison is entered.

## Left out

- Fig. 1A, Fig. 6 A-B, Supp. Fig. S3A: schematics. The stress-step inset of Supp. Fig. S8A is a schematic too
  (it gives the 1 kPa only as a label).
- Fig. 6D rBM and fibrin markers, Fig. 6 E, F model markers: hidden under other markers (first pass).
- Fig. 7 A-C, E, Fig. 8 A, C, the image panels of Fig. 8D and Supp. Figs. S5 A, B, S6 A, S7 A, S9 A:
  micrographs, schematics and FOI colour maps drawn on images. They have no axes to calibrate.
- Fig. 7 D, F and Supp. Fig. S9B: polar histograms of fibre angle. No radial scale or tick is printed, only
  the angle labels, so bar lengths can be read only relative to each other, not as values.
- The blue single-point FOI traces of Fig. 8 B, D and Supp. Figs. S5-S7: hundreds of overlapping lines that
  cannot be told apart. Their mean, the red dashed line, is read.
