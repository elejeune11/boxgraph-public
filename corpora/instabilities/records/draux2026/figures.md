# Figures of draux2026

All readings are by the record's own code (`figures/`), calibrated from each plot's frame and
labelled tick marks (see the docstring of `figures/_draux.py`): each axis is a linear or log10 fit
through the labelled major ticks and labelled frame sides, matched in order to the printed labels;
its rms misfit (0.3 to 1.0 px in every panel) widens every interval. A first pass read the model
curves and the Fig. 1 points; a second pass (2026-12-16) read the Fig. 3 measurements and the Fig. 2
guide lines, and drew every reading with `boxgraph figure check` (overlays in `figwork/`): every
mark sits on the curve, line or marker meant.

Read:

- **Fig. 1(e) (p. 2)**: all three series, point by point (`fig1e_rect`, `fig1e_indented`,
  `fig1e_impacted`): 6 crosses, 8 filled discs, 3 ringed discs, found by fill colour. Axis rms
  x 0.9, y 0.4 px. No error bars are drawn.
- **Fig. 1(f) (p. 2)**: the four speed series (`fig1f_V200` ... `fig1f_V20`). The discs overlap;
  only discs whose fill is visible enough to hold a disc of a third of the marker radius are read
  (16, 10, 6 and 9 points), and the interval of a partly hidden disc is widened by the hidden part.
  Some green (V = 50 mm/s) discs are hidden under others and are not read. The coloured arrows and
  "lambda_0" labels under each series are left out (no dark outline). Axis rms x 0.3, y 0.7 px.
  No error bars.
- **Fig. 2 (p. 3)**: the four model curves (`fig2_F2` ... `fig2_F5`), traced by legend colour, at
  k-bar positions away from the green guides (axis rms 0.9 / 1.0 px). Second pass: the two green
  dashed guides for F-bar = 3, `fig2_k0` (vertical, k-bar_0 = 1.124) and `fig2_sigma0` (horizontal,
  sigma-bar_0 = 1.064), each found as the column or row with the most guide-green pixels in a region
  no curve of that colour crosses. They are compared with Eqs. 6-7 in the Fig. 2 units (new model
  `peak_growth_eq6_7`: 1.1242 and 1.0626). This answers the audit's q_fig2_k0_sigma0_marks: the
  guides are where Eqs. 6-7 put them.
- **Fig. 3(a) (p. 4)**: the solid theory curve (`fig3a_theory`, and the same curve for V/Vc >= 100,
  `fig3a_theory_large`); line 31 px thick, axis rms x 0.9, y 0.7 px. The dashed asymptote (Eq. 10)
  lies over the solid curve wherever both are visible and is not read separately.
  Second pass, the measurements, by marker shape (the fill colour, which encodes h on a continuous
  scale, is not used): `fig3a_rect_pts` (38 crosses), `fig3a_indented_pts` (14 filled discs),
  `fig3a_impacted_pts` (3 ringed discs), and `fig3a_box` (the Box et al. triangle, ref. 39, with
  both ends of its error bar, kind unstated). Shapes are matched with cross and disc templates taken
  from clean markers in the image (`figures/_fig3pts.py`), which also places partly hidden markers;
  the interval holds the spread of near-best placements. Two or three markers almost wholly hidden
  behind others (only slivers of outline visible) cannot be placed and are not read. All points
  are compared with Eq. 9 (validation); see q_fig3a_points_vs_eq9.
- **Fig. 3(b) (p. 4)**: the theory line (`fig3b_theory`; axis rms x 1.0, y 0.8 px). Second pass,
  the measurements: `fig3b_impacted_pts` (8 ringed discs), `fig3b_indented_pts` (10 filled discs,
  one only 35% visible, with a wide x interval), and `fig3b_rect_pts` (42 crosses, those at least
  half visible). The crosses form a dense overlapping cloud and many more lie hidden under the
  visible ones; the readable ones are the top layer, so this datum is a subset of the measurements,
  not all of them. All are compared with Eq. 14 at nu = 0.5 (validation); see q_fig3b_points_vs_eq14.

Left out:

- **Fig. 1(a), (b)**: schematics, no values.
- **Fig. 1(c), (d)**: photographs; only scale bars (1 cm).
- **Fig. 3(a) and (b), the h of each point**: the colour scale (3 to 75 um) is continuous and the
  points are not read for their colour; nothing in the record uses h per point.
- **Fig. 3(b), crosses less than half visible**: they cannot be placed apart from their neighbours.

What the figures settle:

- q_fig1e_rect_vs_eq9: the rectangular crosses lie above Eq. 9 in the paper's own Fig. 3(a) as well
  (median 1.5 times), so the excess is not from the record's use of the caption parameters.
- q_fig1e_circ_vs_eq9_11: the circular points lie on Eq. 9 in Fig. 3(a) (median 0.97), unlike with
  the Fig. 1(e) caption parameters (3.5 to 4 times above): the authors' normalisation for them
  differs from the stated parameters.
- q_fig1f_vs_eq14: Fig. 3(b) holds no point where the Fig. 1(f) data would fall with the caption's
  parameters.
- q_fig2_k0_sigma0_marks: read and reproduced (see Fig. 2 above).
