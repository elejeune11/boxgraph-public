# Figures of kellman2017

Every plotted panel is read by calibrated code (`figures/<reading id>.py`, sharing `figures/_k17.py`), which
every build runs on the page rendered at the dpi and crop in `figures.yaml`. All panels are MATLAB plots
reproduced as raster images. Calibration is the same for all of them: the black frame and the dotted grid are
found in the image, the grid lines are matched in order to the printed tick labels (and the frame sides where
noted), and a straight line is fitted from pixel to value. Its largest misfit is added to every interval. Each
reading was checked with `boxgraph figure check`; the magenta marks sit on the intended markers and curves.

The first pass digitized no figures (q_figures_not_read). This pass reads them; q_figures_read follows up.

## Read

- **Fig. 3 left (p. 6)**: SR/PD against TS for many [Gd]. Left out: about twenty unlabelled curves crowd
  together, and only 0, 0.1, 0.2 and 1.0 are labelled, with no way to tell which curve is which in between.
- **Fig. 3 right (p. 6)**: relative CNR against [Gd]. `fig3_cnr_ts95` (solid, TS = 95 ms) and `fig3_cnr_ts160`
  (dashed, TS = 160 ms). Calibration: x frame 0 and 1 and grid 0.2-0.8 (misfit 0.002); y grid 1.6-0.2 and frame
  bottom 0 (misfit 0.004). The 2 and 1.8 grid lines run into the legend and are not used. Masks: grey < 170,
  with grid rows, grid columns and the band above 1.77 (legend) taken out. In each column the lower thin line is
  TS = 95 and the upper is TS = 160. The dashed line is not read where it runs under the legend (above 0.75
  mmol/L). Bloch simulation results; no model in the record makes them (warnings). The ratio is about 1.44-1.56,
  against the caption's "approx. 40% higher CNR" (q_fig3_cnr_gain).
- **Fig. 5 (p. 8)**: residual magnetization maps. Left out: false-colour maps against B1 and off-resonance.
  The caption's bounds (< 0.5%, < 1%, < 2.5% inside the white box) sit inside a single colour step of the jet
  scale, near its "1%" grey band, so the map cannot be read finer than the bounds the caption already prints.
- **Fig. 6 (p. 8)**: LUTs, SR/PD against [Gd]. Seven readings:
  - `fig6_aif_b1_100`: AIF, the thick black B1+ 100% line, 0.5-9.5 mmol/L. The green shading covers most of
    the left frame, so frame and grid are found on dark ink of any hue (misfit x 0.019, y 0.002). Below 7 mmol/L
    the 80% and 120% lines lie inside the thick line and are not read apart.
  - `fig6_flash_b1_100`, `fig6_ssfp_b1_100`: the thick black line, 0.1-1.95 mmol/L. Under the shading it is dark
    green, so it is found as dark ink of any hue, 18-80 px thick.
  - `fig6_flash_b1_080`, `fig6_flash_b1_120`, `fig6_ssfp_b1_080`, `fig6_ssfp_b1_120`: the thin blue (80%) and
    red (120%) lines, 1.1-1.95 mmol/L only. The shading changes their colour to the left of 1 mmol/L.
  - Calibration: x frame 0 and 2, grid 0.2-1.8 (misfit 0.004); y grid 0.9-0.1 with frame 1 and 0 for FLASH
    (misfit 0.003), and grid 2.5-0.5 with frame 3 and 0 for SSFP (misfit 0.006).
  - These are Bloch simulation results with no model in the record (warnings). The B1 spread they show at
    1 mmol/L is behind the "<10%" sensitivity statement, which is a bound and is not recorded.
- **Fig. 7 (p. 9)**: measured against true [Gd], AIF protocol. Four readings: `fig7_dotarem_t2c`,
  `fig7_dotarem_raw`, `fig7_gadovist_t2c`, `fig7_gadovist_raw`.
  - Calibration: x frame 0 and 11, grid 2-10 (misfit 0.02); y frame 11 and 0, grid 10-1 (misfit 0.016). Legend
    text rows that pass the dotted-line test are rejected because they break the grid's even spacing.
  - Each open circle is found by a ring-shaped matched filter on the blue or red mask, with its radius fitted
    from the image. The centre is searched in the column of the marker's true [Gd] and over all rows. The
    interval is the rows whose ring score is within 0.10 of the peak, plus the misfit.
  - Red circles are read at 0.5, 1, 2, 4, 6, 8 and 10 mmol/L. Blue circles are read at 2-10 only: at 0.5 and 1
    they are hidden under the red ones. The cluster below 0.5 cannot be separated (q_fig7_phantom_set).
  - Compared with the printed fits point by point (`cmp_fitline_aif_*`, fit_quality: reproduced or close at
    every point). Not refitted, because the readable set is incomplete.
- **Fig. 8 (p. 9)**: measured against true [Gd], myocardial protocols at TS = 95 ms. Four readings:
  `fig8_dotarem_flash`, `fig8_gadovist_flash`, `fig8_dotarem_ssfp`, `fig8_gadovist_ssfp`.
  - Read the same way as Fig. 7, at 0.1, 0.2, 0.3, 0.5 and 1 mmol/L. Calibration: x frame 0, grid 0.5 and 1
    (misfit 0.002-0.003); y grid 1-0.2, frame 0 (misfit 0.001-0.002).
  - Printed fits against the points: all reproduced, except one close point (`cmp_fitline_myo_*`).
  - Least-squares refits (`phantom_lsq_fit`, `cmp_lsq_myo_*`): slopes 0.959, 0.959, 1.037 and 1.008 against
    the printed 0.96, 0.96, 1.04 and 1.004. The last is judged at the printed third decimal, finer than the
    reading allows (q_fig8_slope_precision).
- **Fig. 9 (p. 10)**: AIF images. Left out: images with no values to read.
- **Fig. 10 (p. 11)**: AIF curves of one example subject (measured). Six readings:
  - `fig10_stress_t2c`, `fig10_rest_t2c`: the thick black T2* corrected SR/PD line. Calibration: x grid 10-50
    (misfit 0.03 s); y grid 0.5-0.1 and frame 0, plus frame 0.6 at rest (misfit 0.002).
  - `fig10_rest_echo1`: the thin solid echo 1 line at the rest peak, the upper of the two thin lines.
  - `fig10_gd_stress`, `fig10_gd_rest`: the thick blue and red [Gd] lines (y grid 4-1 and frame 0, misfit 0.02).
  - `fig10_gd_stress_raw`, `fig10_gd_rest_raw`: the thin "without T2*" lines, where they are drawn apart from
    the thick lines (around the peaks).
  - Thick and thin lines are told apart by run thickness (13 px or more against 2-11 px). On the steep up- and
    downslopes the column runs are long and the intervals are wide.
  - Positions where the line is masked by a grid row, or hidden by the arrow at 17-18 s, are not read.
  - The stress echo 1 line is not read: at the stress peak only one thin line is drawn apart, and it cannot be
    told whether it is echo 1 or echo 2. So the "8% higher" stress example (example_t2s_gain) cannot be checked.
    The file `figures/fig10_stress_echo1.py` is that dropped attempt and is unused. At rest, the corrected
    peak (about 0.439) is about 7% above echo 1 (about 0.409).
  - No model in the record produces these curves.
- **Fig. 11 (p. 11)**: perfusion images. Left out: images.
- **Fig. 12 (p. 12)**: flow maps. Left out: colour maps of one subject. The caption's approximate means and its
  unit misprint are in the record already (q_fig12_unit).
- **Fig. 13 (p. 12)**: flow without against with T2* correction, one marker per subject (measured).
  - `fig13_stress`: red plus markers, found by a thin plus-shaped matched filter sized from the legend sample.
    Markers within 9 px of a stronger one are merged, so 28 of 29 are found.
  - `fig13_rest`: blue squares, found by a square-outline filter, merged within 7 px. Only 22 of 29 are found:
    the squares overlap heavily near 1 ml/min/g.
  - Calibration: x frame 0 and 6, grid 1-5; y frame 6 and 0, grid 5-1 (misfit 0.01). The legend box is found
    and masked. The interval is +-3 px plus the misfit on each axis.
  - `flow_scatter_stats` computes the mean and SD of the x positions and the ratio of mean flows. Stress mean
    3.93 reproduces the printed BTEX 3.93 (q_fig13_model). The stress SD of 0.40 and rest mean of 1.05 are not
    reproduced, from incomplete sets (q_fig13_incomplete).
  - The overestimate without T2* correction is about 8% at stress and 13% at rest, against the printed 10%
    (q_fig13_overestimate).

## Open questions a figure settles or sharpens

- q_figures_not_read: done in this pass (q_figures_read).
- q_abstract_phantom_5pct: Fig. 8 points agree with the printed slopes (0.96-1.04), within 5% of unity for both
  readouts. In Fig. 7, the points without T2* correction lie on the printed 0.90 and 0.94 lines, so the
  abstract's "within 5%" holds only for the corrected AIF, as that question says.
