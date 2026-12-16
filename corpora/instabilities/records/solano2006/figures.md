# Figures of solano2006

- **Fig. 1, Fig. 2** (p. 2): schematic drawings, no values.
- **Fig. 3** (p. 4): read, both curves (`fig3_delta`, `fig3_load`), by code that calibrates the left,
  right and bottom (log) axes from their major ticks and removes the horizontal pi^2 line. k_s = 500
  is left out: the displacement curve meets the pi^2 line there and the load curve starts in its circle marker.
- **Fig. 4** (p. 4): read, all four curves (`fig4_lam50` ... `fig4_lam200`). Points where a curve
  passes through its "lambda = ..." label (k_s = 15 for lambda = 50, 100 for lambda = 100, 500 for all)
  are left out. The curves are drawn as straight segments between coarse sample points; the points read
  agree with Eq. 9 within the reading interval.

Figs. 5a-6d and 7 were read in a second pass (this answers q_fig5_fig6). Shared code: `figures/fig56_common.py`
for Figs. 5 and 6 (vector line art, rendered at 900 dpi, plot box about 2100 px), `figures/fig7_common.py`
for Fig. 7. Each reading file states, for every abscissa read, how many curves cross that column and the
rank of its curve from the top, as seen in the image; a column where the count differs is not read. The
axes are calibrated from the major ticks matched to the printed labels (fitted by a straight line). The
gaps of dashed lines are bridged by extending each dash along its own direction. The interval is the
half run height (line thickness, longer where the curve is steep), 1.5 px, the y misfit and the x misfit
times the rise per column. Every point was checked on the overlays (`figwork/<id>.png`).

- **Fig. 5a** (p. 6, compressive load; clamped on the left axis 38-40, pinned on the right axis 9-10):
  read, all eight curves, `fig5a_c50` ... `fig5a_c200` (solid, bi-clamped, left axis) and `fig5a_p50` ...
  `fig5a_p200` (dashed, bi-pinned, right axis). Misfit: x 0.6 px, left y 0.5 px. Columns near the origin,
  where the dashed and solid curves cross, and those through the "lambda = ..." labels are not used.
- **Fig. 5b** (p. 6, y_max): read, all eight curves, `fig5b_p50` ... `fig5b_c200`. Misfit x 0.7 px, y < 0.1 px.
- **Fig. 5c** (p. 6, theta_max): read, all eight curves, `fig5c_*`. Misfit x < 0.1 px, y 0.5 px.
  `fig5c_p50` at Delta t = 60 is left out (the curve ends there inside its label). The plotted angle is
  beta = 2 arcsin c (question q_fig5c_theta_is_beta, which bears on q_c_sin_beta).
- **Fig. 5d** (p. 6, kappa_max): read, all eight curves, `fig5d_*`. Misfit x < 0.1 px, y 0.5 px.
- **Fig. 6a-6d** (p. 7, p, y_max, theta_max, kappa_max of the spring-restrained rod): read, all eight
  curves of each panel, `fig6<a-d>_l<50|200>_<inf|ks1250|ks750|ks500>` (thick lines lambda = 50,
  thin lines lambda = 200; k_s = infinity is the bi-pinned rod). The thick lines are kept (no erosion of
  thick strokes in these panels); positions are chosen clear of the k_s labels. Misfit below 1 px.
  The lambda = 50 curves rise almost vertically between Delta t = 10 and 60, so their intervals are wide
  (the k_s = 500, lambda = 50 curve spans only Delta t = 57-60 and is read once, at 58, with an interval
  covering most of its range).
- **Fig. 7** (p. 7, deflected shapes at 2 percent total deformation): read, all five shapes, `fig7_inf`,
  `fig7_ks1250`, `fig7_ks750`, `fig7_ks500`, `fig7_clamped`, on the low-resolution raster rendered at
  600 dpi (dark threshold 180, blurred runs closer than 5 px joined, legend blanked). The y axis is
  calibrated from eleven ticks (0.00-0.10, misfit 1.0 px); below the x axis only the ticks under
  0.0, 0.2, 0.4, 0.6, 0.8, 1.0 survive the raster (misfit 0.9 px). Mid-span columns, where the bi-pinned
  and bi-clamped shapes merge, and the columns of the temperature labels are not used; the dashed
  k_s = 500 curve is read only where a dash crosses the column. The spring shapes end at 1 + delta
  (question q_fig7_spring_end). The temperature labels remain recorded as printed data.

Every point read in Figs. 5a-d, 6a-d and 7 was compared with the record's models (`*_dt` models swept
over Delta t, `*_shape` models over x) in the comparisons `cmp_fig5*`, `cmp_fig6*`, `cmp_fig7_*` and
`cmp_shape_fig7_clamped_*`. None of these figures holds measured data.
