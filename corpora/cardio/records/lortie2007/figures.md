# Figures of lortie2007

All plots are embedded raster images (MATLAB output, upsampled JPEG). Each is rendered at 1200
dpi and read by code in `figures/` (mode: code). The shared method is `figures/_lortie.py`.
The axes are calibrated from the image: the axis lines are found, then the inward MATLAB ticks,
and the ticks are matched on an even grid to the printed labels. A tick hidden under data is
skipped, and a curve touching the axis off the grid is dropped. A straight-line fit gives the
misfit (1-5 px at 1200 dpi), and every interval includes it. Every reading was checked with
`boxgraph figure check`, and its overlay (figwork/) was inspected.

- **Fig. 1 (p. 2)**: left out. Long-axis images with sampling planes; no values.
- **Fig. 2 (p. 4)**, RPP with 82Rb against RPP with 13N-ammonia: read as `fig2_rest` (blue, rest)
  and `fig2_stress` (red, stress), with data `rpp_fig2_rest` and `rpp_fig2_stress` (measured).
  - Each subject is drawn as its number. Numbers are found by colour; a two-digit number is a
    narrow "1" followed closely by a digit.
  - The point is taken at the number's left edge and vertical middle, MATLAB's `text()`
    default. This anchor was checked here: with all 14 stress numbers read, the means of the
    readings (x 11390, y 11278) match Table 1's 11379 and 11268. Glyph centres would put x at
    11589.
  - Stress: 14 of 14 readable. Rest: 10 of 14 readable. Two stacked pairs ("1" over "8", and
    "12" over "5") are left out.
  - Misfit 4 px. The y interval is half the digit height.
  - No model predicts per-subject RPP; the readings are kept as measurements.
- **Fig. 3 (p. 4)**, time-activity curves of one subject, four panels: read.
  - Blue dots, the measured myocardial curves: `fig3_{nh3,rb}_{rest,stress}_myo`. The blue mask
    is eroded by 5 px, so the thin model line drops out and only the dots remain. Each panel
    gives 17 dots at the frame mid-times of the printed schedules (0.08 to 8 min).
  - Red line, arterial blood: `fig3_*_art`, read on a pale-red mask at 0.25 to 7.9 min.
    Positions where the line lies on the x axis, or runs above the plot top (82Rb bolus
    peaks, above 40000 Bq/cc), are left out.
  - The y labels are scaled by the printed "x 10^4"; misfit 3.6-5.2 px.
  - The blue model curves are not read: the subject's fitted parameters are not printed, so
    no run reproduces them (q_tacs_unpublished).
  - The measured curves are recorded for a later model (data `myo_fig3_*`, `art_fig3_*`).
- **Fig. 4 (p. 5)**, 82Rb K1 against 13N-ammonia MBF:
  - Solid black line: `fig4_fit`, read at 9 flows from 0.25 to 3.95. Misfit 4.8 px. Eq. 4 at
    a = 0.77, b = 0.63 reproduces every point (`cmp_K1_fig4_curve`). The plotted curve is the
    printed equation.
  - Red stress numbers: `fig4_stress`. 10 of 14 readable; "13"/"14" and "12"/"8" overlap and
    are left out. Eq. 4 is run at each point's flow and compared as fit_quality
    (`cmp_K1_fig4_points`), since Eq. 4 was fitted to these points.
  - Blue rest numbers: left out. They form one cluster of overlapping numbers near MBF 0.7.
- **Fig. 5 (p. 5)**, 82Rb MBF against 13N-ammonia MBF:
  - Solid best-fit line: `fig5_fit`, read from MBF 2 to 4.8. Below 2 it touches the dashed
    identity line. In each column it is the lowest dark run at least 12 px tall (the dots of
    the dotted bounds are 8 px). Its slope and intercept are not printed, so it is data only.
  - Red stress numbers: `fig5_stress`. 10 of 14 readable ("13"/"14" and "9"/"3" overlap).
  - Blue rest numbers: left out (one overlapping cluster).
  - The per-subject 82Rb flows follow from the Fig. 4 K1 through inverse Eq. 4. The build
    cannot run that on a read y value, so the link is not compared.
- **Fig. 6 (p. 6)**, CAD segmental K1 against 13N-ammonia flow:
  - Solid black line (the healthy Eq. 4): `fig6_fit`, read from MBF 2 to 3.95. In each column
    it is searched only within 250 px of the green line, which keeps it clear of the black
    dash-dot prediction bounds. Below about 1.5 the green line is drawn over it. Eq. 4
    reproduces every point (`cmp_K1_fig6_curve`).
  - Green CAD fit: `fig6_cad_fit`, read at 0.5 and 2 to 3.95; at 1 and 1.5 it is under the
    numbers. Its parameters are not printed. Compared with the healthy Eq. 4 as validation
    (`cmp_K1_fig6_cad`): they agree at low flow, and the green falls below Eq. 4 from about
    3 ml/min/g.
  - The paper's claim that the green lies within the healthy function's confidence bounds
    needs the dotted bounds, which were not read (q_cad_fit_bounds).
  - The segmental numbers (about 65 subjects' segments × 2) overlap heavily and are left out:
    individual numbers cannot be separated.
- **Fig. 7 (p. 8)**, extraction against MBF:
  - Red solid line: `fig7_red`, this study's Eq. 4 / MBF, read at 10 flows from 0.25 to 4.
    The dotted red bounds are pale and drop out of the mask. Misfit 2.8 px. Eq. 4 / MBF at the
    printed a, b reproduces every point (`cmp_E_fig7`).
  - Green line: `fig7_green`, Yoshida et al.'s retention-model function (ref. 3). At MBF 3 it
    reads 0.270 (interval 0.265 to 0.275), consistent with the printed 0.27 behind the factor
    1/0.27 = 3.7 (E_retention_at3). The build has no comparison of a read curve with a single
    printed value, so this check is stated here (q_figures_read).
  - Blue line: `fig7_blue`, Schelbert's function (ref. 49), read from MBF 1 to 4. Below 1 the
    red line is drawn over it.
  - The text's claim that the blue falls within the red's confidence bounds would need the
    dotted bounds, which were not read.
- **Earlier pass:** the record had no figure readings and no eye-read "~" data. q_figures_not_read
  (the figures were not readable in that session) is answered by these readings
  (q_figures_read).
