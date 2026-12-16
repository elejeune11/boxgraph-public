# Figures of nagumo1962

Every reading is `mode: code` (figures/*.py), checked with `boxgraph figure check`; the overlays in
`figwork/<reading id>.png` show each cross on the curve meant. Two passes: the first read Figs. 13-15,
the second (this file) Figs. 8-10 and gave them models, runs and comparisons.

- **Fig. 1(a), 1(b)** (p. 2): left out. Phase-plane trajectories reproduced from FitzHugh 1961 (BVP
  and H-H models); this paper prints neither the parameters nor the starting points of the
  trajectories, and they belong to the fitzhugh1961 record.
- **Figs. 2-6** (pp. 2-4): left out. Circuit diagrams and the schematic tunnel-diode characteristics
  of Figs. 3 and 4 (no numbered axes).
- **Fig. 7** (p. 5): left out. Schematic of the boundary-value problem, no axes.
- **Fig. 8** (p. 5; Eq. 23 with mu = 10, eps = 0.1, t0 = 3.0, z0 = 5.0): read, 4 readings:
  `fig8_x0` (the input F(t), outline of the hatched area), `fig8_x02`, `fig8_x08`, `fig8_x28`
  (curves labelled x = 0.2, 0.8, 2.8). Calibration (figures/_bvp.py): affine, because the scan is
  slightly skewed (t axis tilt 0.0066, z axis tilt -0.009): both axis strokes fitted as lines, 8 t
  ticks (0 to 3.5) found after a vertical opening that removes the 45-degree hatching, misfit 1.7 px
  (0.002 in t); 8 z ticks (0 to 14), misfit 3.8 px (0.04 in z). The hatching is removed from the
  curve mask by a disk opening (radius 7 px). Each curve is traced from seeds past the points where
  it meets another curve; points at a crossing or tangency were not requested. The x = 0 reading
  agrees with the printed Eq. 24 at all 7 points (`cmp_F_fig8`, reproduced), which checks the
  calibration. Against Eq. 23 (`bvp_line_eq23`): x = 0.2 and 0.8 close; x = 2.8 not reproduced at
  t = 2.3, on the rising front (q_fig8_front_timing), the plateau close.
- **Fig. 9** (p. 5; t0 = 1.0, z0 = 20.0): read, 3 readings: `fig9_x0`, `fig9_x02`, `fig9_x08`.
  Same method; 7 t ticks (0 to 1.2), misfit 7.3 px (0.004 in t); 10 z marks (0, 4 to 20; the 2 tick
  is not found), misfit 6.4 px (0.06 in z): the ticks are hand-placed. The curves are steep, so the
  intervals are wide (up to +-0.8 in z) where a curve is near vertical. x = 0 matches Eq. 24
  (reproduced); x = 0.2 and 0.8 close to Eq. 23. The x = 0.2 curve is not read past t = 0.6 (it runs
  into the x = 0.8 curve near t = 0.75).
- **Fig. 10** (p. 5; t0 = 3.0, z0 = 3.0): read, 4 readings: `fig10_x0`, `fig10_x02`, `fig10_x04`,
  `fig10_x10`. The t ticks are about 10 px tall, shorter than the hatching around them, and cannot
  be told from it; the t axis is calibrated from the centres of the tick labels 1.0 and 2.0 under the
  axis (with the origin), and 10 px is added to the t misfit (11.4 px in all, 0.014 in t); z: 5 marks
  (0 to 4), misfit 1.4 px. x = 0 matches Eq. 24 (reproduced); x = 0.2 and 1.0 close; x = 0.4 not
  reproduced at its peak (1.02 read, 1.27 computed; q_fig10_x04_height). The parts of the curves that
  dip below the t axis after t = 2.7 are not read (they merge with the axis).
- **Fig. 11** (p. 5): left out. Schematic of pulse height against distance, no numbered axes.
- **Fig. 12** (p. 7): left out. Schematic of a shooting solution, no numbered axes.
- **Fig. 13** (p. 7; mu = 3, eps = 0.1): read in the first pass, 6 readings: `fig13_hump` (the
  common line of curves 3-5), `fig13_c1` ... `fig13_c5` (each trial beta where it parts from the
  others). Calibration (figures/_traj.py): tau marks 0, 2, 3, 5 (misfit 10 px), xi marks -4 to 10
  (misfit 6 px). The dashed asymptotic waveform is not read. Compared with trajectory_eq29 with a
  bounded shift along tau for the unprinted Delta. The readings confirm the fates the audit read by
  eye (q_fig13_trial_fates): curve 3 (0.44487) turns back up and curve 4 (0.44490) falls away in the
  figure, while the record's integration sends both down (cmp_xi_c3_fig13 not reproduced).
- **Fig. 14** (p. 7): read in the first pass, 4 readings: `fig14_hump`, `fig14_c1`, `fig14_c3`,
  `fig14_c5`; same calibration method (tau 1 to 6, xi -4 to 10). Curves 2 and 4 are not read: a digit
  of their beta is illegible (q_bracket_unstable), so no run can be made for them. After the Delta shift the hump and
  curves 1 and 5 are reproduced, curve 3 close.
- **Fig. 15(a), (b)** (p. 7; eps = 0.1): read in the first pass, 4 readings: `fig15a_stable`,
  `fig15a_unstable`, `fig15b_stable`, `fig15b_unstable`, at the plotted dots mu = 3, 4, 5, 10. Axis
  ticks 2-10 (misfit 3.2 px) and 0-3 (misfit 2.0 px) in (a). All reproduced by wave_branches_eq25.
  The branches are drawn down to about mu = 2 with no dots there; they cannot settle q_mu_merge
  (2 printed, 2.63 computed), since the drawn ends are not computed points.
- **Figs. 16-24** (pp. 7-10): circuit diagrams, photographs of the line, and oscilloscope records
  (Figs. 17, 19, 20). The oscilloscope photographs carry no graticule and no printed scales (the
  caption of Fig. 19 says the vertical scales differ between (a) and (b)), so they cannot be
  calibrated; the pulse heights and widths their captions print are recorded in data.yaml. Left out.
