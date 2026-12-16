# Figures of nickander2020

Every plot of data is read with code (`figures/`), at 1200 dpi, and checked with `boxgraph figure check`
(overlays in `figwork/`, not committed): every magenta mark sits on the bar top, the error-bar cap, the marker
or the dotted line it was meant for. The earlier pass read nothing (the figure tools could not be run then);
`q_figures_not_read` is now answered by the readings below.

- **Fig. 1** (p. 2): the timeline of the scan. A drawing with no values; left out.
- **Fig. 2** (p. 4): example perfusion, MBV and ECV maps of one female and one male. Colour-coded images
  of single subjects, no values to read; left out.
- **Fig. 3, left panel** (p. 4), perfusion (ml/min/g): read. `fig3_perf_rest`, `fig3_perf_stress` (bars with
  their upper one-SD error bars, x 1 = females, 2 = males, error bars as the caption says: one SD),
  `fig3_perf_*_mean` (the same bar tops without the error bars, for the comparison with the text) and
  `fig3_perf_*_sd` (error-bar length = the SD shown). Code `_bars.py`: y axis calibrated on its 6 marks 0-5
  (the 0 mark is the x axis line), misfit 1.9 px (0.004 ml/min/g); a bar top is the centre of a white bar's
  top outline or the top of a black bar plus half the outline width; the cap centre is the SD end; the lower
  half of each error bar is not drawn and is taken as the mirror of the upper. Rest bars and all four SDs agree
  with the Results; the stress bars (3.87, 3.05) are about 0.15 below the text (4.0, 3.22):
  `q_fig3_perf_stress`.
- **Fig. 3, middle panel** (p. 4), ECV (%): read the same way, `fig3_ecv_rest`, `fig3_ecv_stress`,
  `fig3_ecv_*_mean`, `fig3_ecv_*_sd`; 4 marks 0-30, misfit 4.8 px (0.07 percentage points; the 30 mark
  sits about 10 px off the line of the others). Means and SDs agree with the text's whole-number values
  (close or reproduced).
- **Fig. 3, right panel** (p. 4), MBV (%): read the same way, `fig3_mbv_rest`, `fig3_mbv_stress`,
  `fig3_mbv_*_mean`, `fig3_mbv_*_sd`; 4 marks 0-15, misfit 0.75 px. The SDs agree with the text; the rest
  bars (9.32, 8.61) stand above the text (8.8, 8.4), confirming `q_fig3_rest_mbv` with a calibrated reading;
  the stress bars (12.50, 11.40) are within about 0.1 of the text and do not settle `q_mbv_stress_all`
  (`q_fig3_mbv_read`).
- **Fig. 4** (p. 5), MBV against ECV, one marker per volunteer and state: read. `fig4_points`: the 73
  distinguishable markers (centroids of the cores left after eroding the ink by a 9 px disc, which removes the
  axes, the dotted line and the text; two pairs of touching markers split), axes calibrated on 10 x marks
  (20-38, misfit 2.0 px) and 11 y marks (5-15, misfit 1.5 px). `fig4_line`: the dotted regression line, a
  straight line through its 144 dots (rms 0.05 px), at ECV 22-36. Run through `linear_regression_ecv_mbv`:
  R2 = 0.349 and intercept 17.0 reproduce the printed 0.35 and 17, slope 1.15 is close to the printed 1.1;
  the MBV-on-ECV line of the points matches the drawn dotted line at all five positions (`q_fig4_points`).
  Rest and stress points cannot be told apart, so they are read as one set, as the paper fits them.
- **Fig. 5** (p. 5), rest-to-stress increase of ECV and MBV, n = 37: read. `fig5_ecv`, `fig5_mbv` (bars
  with one-SD error bars), `fig5_*_mean`, `fig5_*_sd`; 7 marks 0-6, misfit 3.5 px (0.01 percentage points).
  ECV bar 3.64 +- 2.58, MBV bar 3.12 +- 1.19: the text's 3.7 +- 2.6 and 3.1 +- 1.2 with the two quantities
  swapped. This settles `q_fig5_order` (new question `q_fig5_read`).
