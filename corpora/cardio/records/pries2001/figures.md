# Figures of pries2001

The first pass read no figure: its job was refused the rendering commands. This pass reads Figs. 6
and 7 with calibrated code. All four panels are on PDF p. 8, which is a binary scan at 300 dpi; the
crops are rendered at 900 dpi, so one scan pixel is a 3 x 3 block. Shared code is in
`figures/_markers.py`, with one small wrapper per reading. Calibration: the plot frame is taken from
its longest dark rows and columns, and the tick marks are the short runs just outside the frame
(13 x ticks, 40-160 in steps of 10; 11 left and 11 right ticks for Figs. 6 and 7 top, 0-0.5 and 0-25;
9 left and 15 right for Fig. 7 bottom, 0-8 and 0-70). Each axis is matched to its printed labels in
tick order, and a straight line is fitted. The misfit is below 1 scan pixel everywhere: x 0.72-0.98 px,
y 0.42-0.92 px at 900 dpi.

How markers are read: an open circle or triangle is the white interior it encloses, classified by
shape. A filled square is what survives a morphological opening. A marker covered by another series
is found by matching its own template, built from the clean markers in the same image. Each marker is
read at its centre. Its 95% interval is ±(1.5 scan px + 2 × misfit), widened by one sixth of the
triangle height for triangles (the centroid and the mid-height may differ) and by one scan pixel for
template matches. Every series has 37 markers, at 46, 49, …, 154 %; the centres found agree with these
x values to within 0.5 %. Every overlay (`figwork/<id>.png`) was inspected, and every cross sits on the
intended marker.

- **Fig. 1 (p. 2)**: schematic drawing of hypothetical networks. No values; left out.
- **Fig. 2 (p. 3)**: flow chart of the four nested loops. No values; left out.
- **Fig. 3 (p. 6), four panels**: shear stress and PO2 against pressure (log axis) for the 546 segments,
  with diameters as measured (left) or adapted (right), in three marker types (ART, CAP, VEN). Several
  hundred markers per panel overlap into solid clusters, so individual segments cannot be told apart
  and no single value can be assigned to a marker. Left out as indistinguishable. These are values
  calculated from the not-runnable network model, not direct measurements. The audit question
  q_audit_fig3_pressure_range (lowest pressures ~17-20 mmHg) is visible on the page image but was not
  read with code.
- **Fig. 4 (p. 6)**, **Fig. 5 (p. 7)**, **Fig. 8 (p. 9)**: colour-coded network maps. A colour scale
  with three labels gives no readable value per segment; left out.
- **Fig. 6 top (p. 8), against kp**:
  - `fig6a_cap_pressure`: open triangles, relative capillary pressure, left axis. All 37 markers.
  - `fig6a_o2_deficit`: filled squares, oxygen deficit, left axis. All 37 markers.
  - `fig6a_dissipation`: open circles, energy dissipation in J/l, right axis. All 37 markers; the one at
    88 %, crossed by a triangle, is found by template.
  - Misfit x 0.88 px, left 0.55 px, right 0.42 px.
- **Fig. 6 bottom (p. 8), against kc**:
  - `fig6b_cap_pressure`: 36 markers. The triangle at 76 % lies under a filled square and is left out
    of `at`; the one at 73 % is found by template. At 79, 82 and 100 % a line runs through the
    triangle's central column, so the centre comes from the interior plus the median offset.
  - `fig6b_o2_deficit`: all 37 markers.
  - `fig6b_dissipation`: all 37 markers; 88, 91 and 112 % are found by template.
  - Misfit x 0.98 px, left 0.64 px, right 0.43 px.
- **Fig. 7 top (p. 8), against km**:
  - `fig7a_cap_pressure`: all 37 markers; 52 % is found by template, and 100 % sits on the dashed line.
  - `fig7a_o2_deficit`: all 37 markers.
  - `fig7a_dissipation`: all 37 markers; 91 % is found by template.
  - Misfit x 0.74 px, left 0.73 px, right 0.47 px.
- **Fig. 7 bottom (p. 8), against km**:
  - `fig7b_path_length`: filled squares, flow-weighted path length in mm, left axis.
  - `fig7b_shear_var`: open circles, shear stress variability in dyn/cm², right axis.
  - Both have all 37 markers. Misfit x 0.72 px, left 0.59 px, right 0.92 px.
- **The 100 % markers of Figs. 6 top, 6 bottom and 7 top**: `*_100` readings use the same code, read
  only at x = 100, for the consistency comparisons `cmp_{cap_pressure,o2_deficit,dissipation}_100_*`.
  The three panels show the same network and parameter set at 100 %. The capillary pressures agree
  (0.130, 0.137, 0.130). The oxygen deficit of Fig. 6 bottom (0.0157) does not agree with Figs. 6 top
  and 7 top (0.0092, 0.0083). The dissipation of Fig. 7 top (9.68 J/l) lies just above the other two
  (9.51, 9.46). See q_figs67_at_100.

The curves are recorded as `predicted` data (`*_data` in data.yaml). The network simulation that
produces them (network_adaptation) is not runnable: the network data are unpublished (q_network_data).
So no run or sweep compares them; the validator warns for each one. They answer q_figures_not_read
(see q_figs67_read). They are ready for a later model that reproduces the network.
