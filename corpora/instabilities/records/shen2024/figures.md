# Figures of shen2024

Calibrated readings (figures.yaml, mode `code`; reading code in `figures/`, shared parts in
`figures/_shen.py`). Every reading was checked with `boxgraph figure check` and its overlay
(`figwork/<id>.png`): the marks sit on the curve, marker or region edge named. Misfit is the largest
pixel distance of a calibration mark from the fitted axis.

- **Figs. 1, 2** (pp. 3, 7): drawings (growth decomposition; FE geometry and boundary conditions). No values.
- **Fig. 3(a)** (p. 9, vector, 1200 dpi): nominal critical strain against mu_f/mu_s (log axis), uniform growth.
  Calibrated on the long ticks at the labels 2.5, 5, 10, 25 and the frame at 50 (x, misfit 0.44 px) and 0-0.5
  (y, 0.48 px). The x axis starts at 1.05, not 1 (unlabelled; see q_fig3_axis_start). Read: `fig3a_exact`
  (solid black, Eq. 16), `fig3a_first` (red dotted, '1st order'), `fig3a_higher` (blue dashed, 'Higher order'),
  each at 19 positions, the legend box masked; `fig3a_fe`, all 25 magenta FE triangles by outline matching (the
  interval reaches from the triangle's box centre to its centroid). Compared with exact_bifurcation_corrected
  (reproduction; FE: validation), asym_uniform_first_mu and asym_uniform_higher_mu (reproduction). The legend
  and the caption disagree on which asymptotic curve is which; the readings side with the legend
  (q_fig3_caption_legend).
- **Fig. 3(b)** (p. 9): critical wavelength L_cr/h_f against mu_f/mu_s. Same calibration (x 0.48 px, y 0.00 px).
  `fig3b_exact`, `fig3b_first`, `fig3b_higher` (19 positions; the dashed curve is near vertical below 1.25, its
  interval grows with the slope), `fig3b_fe` (25 triangles; two crossed by both curves, threshold lowered).
  Compared as Fig. 3(a), with the wavelength outputs.
- **Fig. 4** (p. 10, raster image, 1200 dpi), nine panels: film strain (column 1), substrate strain (2) and
  1/L_bar_cr = L_crw,0/L_crw (3) against g_s/g_f for mu_f/mu_s = 2.5 (a), 10 (b), 50 (c). Long and short ticks
  are not distinguishable in the raster, so each panel is calibrated on its light grey grid lines (drawn at
  the labelled values) and the labelled frame lines; misfit 0.0-2.0 px (the raster's pixel is 4 px).
  Read: `fig4XY_curve` (the blue analytical curve, 10-13 positions, including the Biot branch beyond the
  threshold and the line at 0 in column 3), `fig4XY_fe` (the black FE squares by outline matching on the
  widened ink; phantom outlines made by the sides of overlapping squares, and matches leaning on the frame,
  are dropped; a square hidden under the red cross at g_s/g_f = 1.67 in (a-3) is not found),
  `fig4X1_biot` (the red Biot triangle) and `fig4a1_cross` (the red 'post-buckling stability transition'
  cross). Compared with exact_bifurcation_corrected (columns 1, 2; Biot triangles) and
  wavelength_multiplier_eq16_corrected (column 3): curves as reproduction, FE squares as validation. The red
  cross (weakly nonlinear analysis, c1 not printed) is recorded only. The Biot triangles also read the Biot
  threshold on a g_s/g_f axis (q_fig_kink_axis).
- **Fig. 5** (p. 11, vector, 1600 dpi), four panels g_f(kh_f) at r_g = 2, 2.065, 2.2, 3: calibrated on the grid
  lines and labelled frames (in (c) the 0.55 grid line is hidden by the legend and not used). Read:
  `fig5X_curve` (the black curve, 19 positions, legend of (c) masked), `fig5X_sin` (blue 'Sinusoidal' square,
  the local minimum) and `fig5X_biot` (red 'Biot' triangle at kh_f = 0). Curves and squares compared with
  growth_curve_eq16_corrected (reproduction). The Biot triangles sit at kh_f = 0, where the sweep model has no
  root; they are recorded only (their g_f times r_g is the Biot substrate growth, 0.84-0.85, i.e. the 0.458
  strain of p. 8). The curves are polylines between computed points (q_fig5_polyline).
- **Fig. 6** (p. 12, vector under semi-transparent fills, 1200 dpi): g_s/g_f against mu_f/mu_s, log-log.
  Calibrated on the long ticks (selected by length, 29-31 px: the curves make longer strokes where they meet
  the frame) at 2, 5, 10, 20 and 10^-1, 10^0, 10^1, with the frames at 50 and 10^2. Read: `fig6_biot` (blue
  dashed Biot threshold, 11 positions) compared with biot_threshold_eq16_corrected (reproduction);
  `fig6_sinusoidal` (black curve, the weakly nonlinear supercritical/subcritical boundary, 17 positions; the
  FE squares are erased first) and `fig6_fe` (18 FE squares) recorded only: the weakly nonlinear model is not
  runnable (q_weakly_nonlinear). The two curves meet near mu_f/mu_s = 6-7, as the printed 6.31 says.
- **Fig. 7(a)** (p. 13, vector under fills, 1200 dpi): FE phase diagram, uniform growth, g_f (x) against
  mu_f/mu_s (log y). Calibrated on the long ticks (x 0.1-0.5, frames 0 and 0.6; y 2.5, 5, 10, 25 and the top
  frame 50). The region boundaries are read along rows as edges between fill colours, so the readings' x is
  mu_f/mu_s and their y is g_f: `fig7a_flat` (critical: end of the flat region), `fig7a_sin`, `fig7a_pd`,
  `fig7a_pq` (ends of sinusoidal, period-doubling and period-quadrupling regions), and `fig7a_points` (the ten
  bifurcation circles B1-B4). The flat edge is compared with critical_growth_eq16_corrected (validation: FE
  model of width 4 L_crw against the exact condition); the other boundaries and points are FE results recorded
  for later use.
- **Fig. 7(b-1)-(b-4)** (p. 13, vector, 2000 dpi): FE equilibrium paths F_top/F_top^cr against g_f, uniform
  growth, mu_f/mu_s = 1.5, 2, 10, 50 (L = 4 L_crw). No grid: calibrated on the long ticks (19 px, short ones
  9-16 px) of the one frame side no curve or marker touches (top for x, right or left for y), matched to the
  printed labels (code in `figures/_paths.py`, built on `_shen.py`); misfit x 0.00-0.33 px, y 0.00-0.40 px.
  Read: `fig7bN_path` (the solid blue stable path, 11-30 positions; positions on the kinks at the bifurcation
  points and on near-vertical stretches, where the line splits into several runs, are left out; the interval
  covers half the line width, about 10 px at this dpi) and `fig7bN_points` (the hollow circles by outline
  matching; a match must be empty inside and have a clear ring just outside, so the bowls of the serif 'B'
  labels are rejected). All bifurcation points are found except B3_2, which overlaps B2_2. The first point B1
  of each panel reads F_top/F_top^cr = 0.995-1.004, as the normalisation requires, and its g_f (0.5693, 0.4334,
  0.1192, 0.0389) is the FE critical growth factor that Fig. 7(a) also plots (fig7a_points). Recorded as FE
  results only: no model in the record gives the post-buckling force.
- **Fig. 7(d), left** (p. 13, vector, 1200 dpi): the unstable path for mu_f/mu_s = 1.5 from B2_1 to the crease
  E6_1. Calibrated on the long ticks (top x, right y; misfit 0.35, 0.40 px). Read: `fig7d_path` (red line, 13
  positions, 0.43-0.55; the near-vertical end at 0.56-0.57 is left out) and `fig7d_points` (circle B1_1, the
  downward triangles E2_1-E5_1 by outline matching, the 'x' E6_1 by a cross template). B2_1 and E1_1 overlap
  each other and E2_1 and are not found; B2_1 is read in (b-1). The short blue stub along the bottom frame is
  the (b-1) path and is not read again. Recorded only.
- **Fig. 7(d), right; Fig. 7(c)**: surface profiles and eigenmode drawings. No values.
- **Fig. 9(a)-(c)** (p. 16, vector, 1600 dpi): FE paths for mu_f/mu_s = 10, g_s/g_f = 2.5, L = 5, 6, 7 L_crw.
  Calibrated on the light grey grid lines and the labelled frames (misfit 0.00-0.19 px). Read: `fig9X_points`,
  the hollow circles (all 4, 7 and 4 labelled and unlabelled bifurcation points; in (b) the overlap threshold
  is raised so the circle touching the limit point is found) and the filled limit points (blobs that survive
  an opening by a 21 px disk; 1 in (b), LPH1 and LPH2 in (c)); and the single-valued solid stretches
  `fig9a_unstable` (red, BH2_5 to BH3_5), `fig9a_stable` (blue, up to B2_5 and BH3_5 to BH4_5) and
  `fig9b_stable` (blue, BH3_6 to BH4_6). The other stretches fold back over g_f or cross other paths (all of
  (c)) and are represented by their end points only. Recorded only (FE, not rerunnable).
- **Fig. 9(d), 9(e)**: eigenmode and pattern drawings. No values.
- **Fig. 7(c), 7(d) right, 9(d), 9(e)**: eigenmode and deformed-shape drawings. No values.
- **Fig. 8(a)** (p. 15, raster under fills) and **8(b)** (vector): FE phase diagrams under differential growth,
  mu_f/mu_s = 10 and 2.5, g_f (log x) against g_s/g_f. Calibrated on the long ticks chosen by length on one
  frame side each ((a): 0.2, 0.4 and frames 0.1, 0.6; 1-6 and frames 0, 7. (b): 0.4 and frames 0.3, 0.5;
  0.5-2 and frame 0). Read as edges along rows: `fig8a_flat`, `fig8a_sin`, `fig8a_pd`, `fig8a_pq`,
  `fig8b_flat`, `fig8b_sin` (the green sliver of (b) is too thin to read). Flat edges compared with
  critical_growth_eq16_corrected (validation; above the kink the paper plots the analytical Biot value).
