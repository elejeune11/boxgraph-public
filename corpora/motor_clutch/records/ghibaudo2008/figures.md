# Figures of Ghibaudo et al. 2008

All readings are made by the record's own code at 1200 dpi: one file per reading in `figures/`,
sharing `figures/_kit.py` (calibration from the tick marks found in the image, markers by
morphological opening, error bars by walking the stem to its cap, histogram bars by their top
outline; its docstring gives the method and the intervals).

| reading | what | read |
|---|---|---|
| fig1c_forces | Fig. 1C, force histogram under one fibroblast (k = 8 nN/um) | 37 bars, 0.2 nN bins |
| fig2a_mean_mdck | Fig. 2A, mean force, MDCK islands | squares and error bars |
| fig2b_max_mdck | Fig. 2B, maximal force, MDCK islands | squares and error bars |
| fig2c_mean_fib | Fig. 2C, mean force, fibroblasts | squares and error bars |
| fig2d_max_fib_cyl | Fig. 2D, maximal force, fibroblasts, cylindrical pillars | open circles and error bars |
| fig3_pillars | Fig. 3, mean force against Eeff, micropillars | black squares and error bars |
| fig3_gels | Fig. 3, mean force on gels (from refs 13, 38) | grey circles and error bars |
| fig4_area | Fig. 4, projected cell area against k | squares and error bars |
| fig6b_orient | Fig. 6B, cell orientation histogram | 18 bars, 10-degree bins |
| fig8a_steps_aniso | Fig. 8A, step angle histogram, anisotropic pillars | 18 bars |
| fig8b_steps_cyl | Fig. 8B, step angle histogram, cylindrical pillars | 18 bars |
| fig2d_max_fib_aniso | Fig. 2D, maximal force, fibroblasts, anisotropic pillars (second pass) | the one isolated filled triangle, with its error bar |

The paper never says what its error bars are (`error_bars: unstated`).

Markers that overlap one another are left out of the readings: one clump each, at the soft end
of Fig. 2A (k ~ 6 nN/um), 2B (~3), 2C (~13), 2D (~11) and Fig. 3 (Eeff ~ 8 kPa). Two markers
in one column get no error bar (their stems cannot be assigned).

Fig. 2D triangles (second pass, `fig2d_max_fib_aniso`, datum `fig2d_Fmax_fib_aniso`): read by
their own code, not `_kit.read_points` (a triangle is not square and loses its tip in the 28 px
opening). Calibration by `_kit.calibrate` on the same crop as the circles (ticks 0-200 and 0-80,
the same misfit as fig2d_max_fib_cyl). The ink is opened with a 16 px square, which removes the
stems, caps, fitted line and the outlines of the open circles; a remaining component 20-70 px on
a side whose top quarter is under 0.6 of its bottom quarter is an apex-up triangle. Only one
qualifies: at k = 42.4 +- 0.5 nN/um, Fmax = 19.6 nN (interval 19.0-20.2, which covers both the
box centre and the centroid of the triangle), bar 16.5 to 22.6 nN (outer 15.7 to 23.9). The
bitmap behind the figure is about 300 dpi, so the stems are faint and break for a few rows next
to the marker; the walk bridges gaps under 12 px. The midpoint of the two caps (19.6 nN) agrees
with the marker centre, a check that the two ends belong to this triangle. The overlay
(`figwork/fig2d_max_fib_aniso.png`) shows the cross on the triangle and the bar ends on both
caps. The other triangles merge with the circles into the black clump at k < 15 nN/um and are
not read. No model in the record predicts maximal forces (the paper prints no deflection or
plateau for Fmax, and the dashed plateau in Fig. 2B and D is drawn, not printed), so this is a
measurement only. Its x position bears on which spring constant the paper assigns to an
anisotropic pillar: new question `q_fig2d_triangle_k`. It does not settle `q_axes_semi` or
`q_aniso_force_direction`, because the length of that substrate is not given.

Left out:
- Fig. 2D triangles at the soft end (k < 15 nN/um): merged with the open circles into one clump.
- The fitted straight lines and dashed plateaus of Fig. 2 and 3: the text prints the values they
  stand for (deflections of ~100 and ~160 nm, plateaus of ~11 and ~18 nN), which are used directly.
- Fig. 1A-B (transmission image and force map), Fig. 5 (vinculin images), Fig. 6A and 6C, Fig. 7:
  micrographs and drawings, nothing to read.
