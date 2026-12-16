# Figures in polacheck2019

Figure pass of 2026-12-03. The earlier reading pass could not render figures, so no reading
existed. Every panel that plots data is now read with code (`mode: code`). Crops and dpi are in
`figures.yaml`, and the method is in the code files: `figures/_bars.py` for the bar charts,
`figures/fig8iii_raw.py` for the trace. Every reading was checked on its overlay with
`boxgraph figure check`.

## Read

- **Fig. 8 (iii)** (p. 23, 2600 dpi): `fig8iii_raw`, the 23 black "Raw" points (integrated gel
  intensity × 10^7 a.u. against time). The red linear fit and the legend's dot are not read.
  - Calibration: x from the box's left and right edges plus four inner ticks, matched to 0-250 s
    (misfit 0.00 px). y from six left-edge ticks: the first point covers the 0 tick. The two long
    major ticks are matched to the labels 6 and 3, and the minor ticks are checked to fall on
    whole numbers (misfit 0.45 px).
  - Points: an opening with a 27 px square, then centroids, ±3 px plus the misfit.
  - Datum `gel_intensity_fig8`. Run `run_fig8_timing` (model `frame_timing_fig8`) takes the
    interval and length of the acquisition from it, compared with Step 81 and Fig. 8 (i)
    (`cmp_fig8_*`; question `q_fig8_duration`).
  - This is one example vessel; it cannot feed Eq. S7, because no I0 or r is printed for it.
- **Fig. 9e** (p. 27, 1200 dpi): Pd × 10^6 for static, syringe pump and rocker. Error bars are
  s.e.m.; the legend says n = 3.
  - Calibration: three y ticks (0, 4, 8; misfit 0.00 px); the bar outline is 8 px.
  - `fig9e_pd`: the bar tops, with both caps of each error bar. Grey fill is followed up from the
    axis to the outline, and the outline's centre is the value.
  - `fig9e_dots`: the 12 dots (6 static, 3 + 3 flow). Ink opened with a 29 px square, centroids.
  - `fig9e_sem`: upper cap minus bar top, the drawn s.e.m.
  - Data `Pd_fig9e_bars`, `Pd_fig9e_dots`, `Pd_sem_fig9e`. Run `run_fig9e_stats` (model
    `bar_stats_pd`) recomputes mean and s.e.m. from the dots, compared in `cmp_fig9e_*`.
  - The static s.e.m. fits the six dots drawn, not the stated n = 3 (`q_fig9e_n_static`).
- **Fig. 11b** (p. 28, 1300 dpi): Pd × 10^6 for 70- and 10-kDa dextran, ECs (grey) and ECs with
  hBMSCs (black). Mean ± s.e.m.
  - Calibration: seven y ticks (0-18; misfit 0.21 px); the outline is 9 px.
  - `fig11b_70kda` reads bars 1-2 and `fig11b_10kda` bars 3-4. On the grey bars both caps are
    read. On the black bars the lower half of the error bar is hidden, so it is taken as the
    mirror of the upper half.
  - Data `Pd_fig11b_70kDa`, `Pd_fig11b_10kDa`. No dots are drawn and no model predicts these
    values; they are kept as measurements.
- **Fig. 11d** (p. 28, 1400 dpi): platelet aggregation count per field at 0 and 5 dyne/cm2.
  Mean ± s.e.m.; the legend says n = 5.
  - Calibration: five y ticks, of which 0, 50 and 100 are labelled (misfit 0.33 px). The crop
    starts right of the rotated axis title, which otherwise passed for the y axis.
  - `fig11d_counts`: the bars. The 5 dyne/cm2 bar has zero height: a thick outline on the axis,
    read from its solid ink top.
  - `fig11d_dots`: three dots per bar. The opening separates the 5 dyne/cm2 dots from the bar
    beneath them.
  - `fig11d_sem`: the drawn s.e.m. The zero-height bar shows no error bar outside its outline,
    so it is read as 0, at most the outline.
  - Run `run_fig11d_stats` (model `bar_stats_count`), compared in `cmp_fig11d_*`.
  - The s.e.m. of the 0 dyne/cm2 bar fits three devices, not the stated five (`q_fig11d_n`).
  - In both Fig. 9e and Fig. 11d the dot means read about 1% of the axis above the bar tops
    (`q_bar_vs_dot_means`).

## Left out

- Fig. 1, 2, 3, 4, 5, 6, 7 and 10: drawings, photographs, device schematics and micrographs.
  There are no values to read. The dimensions printed on Fig. 5 are already in data.yaml.
- Fig. 8 (i), (ii): micrographs and the segmentation schematic.
- Fig. 9a, c, d: photographs, schematics and micrographs.
- Fig. 9b: schematic flow-rate and volume curves with no values on either axis.
- Fig. 10c: a colour-mapped intensity image (0-1 colour bar). The image is a micrograph, not a
  plot; no profile is drawn.
- Fig. 11a, c, e: micrographs.

## Open questions the figures bear on

- `q_figures_not_read` is answered by this pass (`q_figures_read`).
- Fig. 9e does not settle whether its syringe-pump condition is 5 dyne/cm2, so it cannot check
  the p. 4 "0.5-1 × 10^-6 cm/s" statement. The figures do not bear on the rocker-shear questions
  (`q_rocker_shear_bound`, `q_rocker_reservoir_height`): no rocker angle or shear is plotted.
