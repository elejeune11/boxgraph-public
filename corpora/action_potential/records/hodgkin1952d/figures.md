# Figures of hodgkin1952d: what was read and what was left out

All readings are `mode: code`, calibrated from the tick marks found in the image and matched to the printed
labels (misfit in pixels at the reading's dpi, which widens every interval). Shared code: `figures/_hh.py`
(axes, markers), `figures/_r.py` and `figures/_g.py` (curve following, used for Figs. 4, 5, 7-10) and
`figures/_ap.py` (traces with near-vertical stretches, above and below the axis: Figs. 2, 12-14, 19, 22). In
`_ap.py` a curve is read as the centre of its ink run in the column of x, the run being chosen by its rank from
the top (or the bottom) of the column in stretches of t where the curves keep their order (seen on the crop), so
crossings are not read. Every reading was checked with `boxgraph figure check` and its overlay looked at.

- **Fig. 1** (p. 2): circuit diagram, no values. Left out.
- **Fig. 2 A** (p. 7): read. `fig2A_pts` (open circles, the measured rise of g_K of axon 18 at 21 degC,
  replotted from Hodgkin & Huxley 1952b; 11 blobs at t >= 0, three of them overlapping circles read as one
  with their whole height as interval) and `fig2A_curve` (the curve of eqn. 11). y ticks 0-8, time bar of panel
  A (x misfit 0.5 px, y 1.6 px at 1200 dpi). Compared with the new model `gk_eqn11` and the legend's
  parameters: `cmp_fig2A_curve` (reproduction), `fit_fig2A_pts` (fit_quality).
- **Fig. 2 B** (p. 7): read. `fig2B_pts`, `fig2B_curve`, calibrated on panel B's own time bar. Only circles that
  read as open markers are kept (4): the circles of the steep fall and those on the dashed g = 0 line fuse with
  the dashes or the curve and read as solid, like the dash fragments, which are dropped. `cmp_fig2B_curve`,
  `fit_fig2B_pts`.
- **Fig. 3** (p. 9): left out. Twelve curves (A-L) of g_K rise for axon 17, each with its circles, each on its
  own shifted zero marked only by a short stub; the scale is labelled for curve A only (and a fourfold scale for
  K, L). The curve parameters are the printed Table 1, whose analysis is compared. Reading it needs one
  calibration per stub; not done in this pass.
- **Fig. 3, the smooth curves** (p. 9): read, for the reading request `fig3_curves` (this replaces "left out"
  above for the curves; the circles are the separate request `fig3_pts`). A reading holds one curve, so the
  twelve records are twelve readings: `fig3_curves` is record A and `fig3_curves_B` ... `fig3_curves_L` the
  others, all on one crop at 1200 dpi with one code (`figures/_fig3.py`); data `fig3_gK_curve_A` ... `_L`.
  Calibrated from the image. Time: the 11 tick marks of the time bar matched to 1 ... 11 msec (misfit 4.3 px =
  0.013 msec; the marks are unevenly drawn); the vertical line the ordinate stands on, not used in the fit, is
  2.8 px from the fitted t = 0. Ordinate: the vertical line is drawn in 13 pieces, one per record and one for
  the time bar, and each record's piece ends below in a stub, taken as that record's zero (A's carries the
  printed 0). The scale of A to J is the 22 marks of piece A matched to 0 ... 21 m.mho/cm2 (86.95 px per unit,
  misfit 3.8 px = 0.044), used for B to J on their own stubs as the legend says; the scale of K and L is the
  stub and the mark labelled 1 of piece K (345 px per unit, 3.97 times A's; the legend says fourfold), used for
  L on its own stub. Curve: stubs, tick marks and circles are erased, the twelve line runs in the column of
  t = 10 msec are the curves A to L from the top, and each is followed column by column and read through a
  local parabola, only inside an unbroken stretch of at least 30 clean columns. Read at 0.9, 1, 1.3, 1.75, 2.4,
  3.5, 5, 6, 7.5 and 10 msec in every record, and earlier where the foot of the curve stands clear of its
  circles: A from 0.1, B from 0.35, C from 0.1, D at 0.35 and 0.45 msec. Not read: the first 0.85 msec of
  records E to L, where four circles sit on the line 0.2 msec apart and on the stub, and what is left between
  them cannot be told from pieces of circle (a trial there gave values that went up and down); a few times
  under a circle in A, B and D. Intervals: the half-height of the line as a column cuts it, the local fit's
  scatter, both misfits and half the stub's thickness: 0.24 to 0.59 m.mho/cm2 in A to J (widest on the steep
  rise), 0.054 to 0.062 in K and L. Compared with `gk_eqn11` run with g_K0 = 0.24 (`fig3_gK0`, legend) and the
  Table 1 constants of each curve, entered as the scalar data `t1_gKinf_A` ... `t1_tau_n_L` because a sweep
  takes scalar inputs: `cmp_fig3_curve_A` ... `cmp_fig3_curve_L` (reproduction). Misfit: all 139 readings have
  the eqn. (11) value inside their interval; the largest difference is 0.19 m.mho/cm2 in A to J (record C) and
  0.025 in K and L. That holds at the foot of A to D too (t <= 0.45 msec, where the curve is within 2 units of
  zero), so each record's stub is its zero.
- **Figs. 4 and 5** (p. 12): read in the earlier pass (`fig4_alpha_pts`, `fig4_beta_pts`, `fig4_alpha_curve`,
  `fig4_beta_curve`, `fig5_curve`, `fig5_pts`; code `_fig4.py`, `_fig5.py`); kept unchanged.
- **Fig. 4, second reading of the beta_n curve** (p. 12): read. `fig4_beta_curve_second` (`second_of:
  fig4_beta_curve`, no datum), made independently of the first: its own crop of the panel at 900 dpi and its own
  code. Calibrated from the image: the 17 tick marks of the abscissa (-110 to 50 mV, V = 0 being the mark under
  the long vertical stroke; misfit 2.1 px) and the abscissa line with the 10 marks of the left ordinate (0 to 1.0
  msec^-1; misfit 1.6 px). The line is picked up at V = 25 mV, where beta_n is the upper of the two curves, and
  followed both ways; behind a filled marker it is taken up again where a thin, nearly level run goes on. Read at
  -100, -80, -60, -40, 10, 20, 30, 40, 50 mV: all directly on clean line except -100 mV, where a marker covers
  the line and the value is interpolated between the clean columns on both sides (about 6 mV apart). Interval:
  half the line thickness (15 px), both misfits and 1 px, about +/- 0.004 msec^-1.
- **Fig. 5, second reading of the open markers** (p. 12): read. `fig5_pts_second` (`second_of: fig5_pts`, no
  datum), made independently of the first: its own crop of the panel at 1200 dpi and its own code
  (`figures/fig5_pts_second.py`). Calibrated from the image: the scan is turned by about half a degree, so both
  axis lines are fitted and positions are taken in the oblique frame they make; the 18 tick marks of the
  abscissa (-110 to +60 mV, V = 0 being the tall mark) give a misfit of at most 0.14 mV (3.7 px), the 10 marks
  of the ordinate (0.1 to 1.0) at most 0.0009 (2.5 px), and the abscissa line itself, not used in the fit, reads
  n = 0.002. A marker is found by the paper it encloses and placed at the centroid of that region's convex hull
  (the centre of a circle, square or diamond; the centroid of a triangle). 54 markers read, from V = -113 to
  +1.3 mV. Intervals: 4 px for a marker standing alone, 8 px where it shares a stroke with a neighbour, 14 px
  where it is partly covered (6 markers), plus the ordinate misfit; that is 0.0024 to 0.0061 in n. Not read:
  the square behind the circle near V = -20 mV, n = 0.67, and the diamond behind the triangle near V = -2 mV,
  n = 0.34 (almost wholly covered); the circle and the triangle near V = -40 mV, n = 0.84, whose insides run
  together into one region. The smallest marker read encloses 599 px and the largest gap between strokes that
  is not a marker 560 px, so the size limit that tells them apart (580 px) holds for this crop and resolution
  only. The build pairs the two readings by V alone, and several markers here lie within 1 mV of each other at
  different n (near -108, -84, -70, -56, -28, -15 and +1 mV): a pair made across two such markers would show
  as a disagreement that is not a reading error.
- **Fig. 6** (p. 14): left out for the same reason as Fig. 3 (g_Na of axons 14, 17, 18 on shifted zeros; Table 2
  carries the parameters and is compared).
- **Fig. 7** (p. 16): read. `fig7_alpha_pts` (open markers, alpha_m of axons 17, 20, 21; 33 blobs, two merged
  pairs read with their whole height), `fig7_beta_pts` (filled markers and the half-filled marker of axon 41 on
  the line at V = 0; 10), `fig7_alpha_curve`, `fig7_beta_curve` (eqns. 20, 21). The y ticks include unlabelled
  half-unit minor ticks of the same length, matched as halves. A 20-row cut in the vertical line at V = 0 keeps the
  triangle it closes with the two curves from filling into one blob. Misfit x 5.6 px, y 3.6 px at 800 dpi. Not
  read: the crossing of the curves near -25 mV, V = 0 (the vertical line), the blob at -26 mV mixing open and
  filled markers. Compared: `cmp_fig7_*` (reproduction), `fit_fig7_*` (fit_quality).
- **Fig. 8** (p. 17): read. `fig8_pts` (30 blobs, m_oo of axons 17, 20, 21), `fig8_curve` (eqn. 22). The
  x axis line lies ~9 px below where the regular y tick spacing puts 0, so y is calibrated on the ticks 0.05-1.05
  only. Misfit x 3.0 px, y 3.6 px. `cmp_fig8_curve`, `fit_fig8_pts`.
- **Fig. 9** (p. 18): read. `fig9_beta_pts` (every marker left of V = -30.5 mV, method A, and the solid markers
  right of it, method B; 34), `fig9_alpha_pts` (outline markers right of -30.5 mV, method B; 6),
  `fig9_alpha_curve`, `fig9_beta_curve`. The split follows the text (p. 17: V < -30 mV from this paper, V > -30
  mV from Hodgkin & Huxley 1952c). Left out: an open circle and an open square overlapping on the curve at -29 mV
  (they read as one solid blob; seen at 1600 dpi), the merged cluster near -8 mV mixing open and solid markers,
  and the solid circle on the axis at +30 mV. One half-filled square at +15 mV (0.12, an axon-17 symbol where the
  text puts method B only) falls on the alpha_h side; the three half-filled squares at the top edge (1.5) may be
  values clamped to the top of the scale - they are read as drawn. Misfit x 4.3 px, y 6.3 px.
- **Fig. 10** (p. 19): read. `fig10_pts` (20 blobs, h_oo of axons 38, 39, 39*), `fig10_curve` (eqn. 25), y on
  the left scale (the right scale is cut by the plot box). The foot of the curve is read between the x ticks,
  which touch it. Misfit x 3.1 px, y 1.9 px. The drawn plateau reads 0.992 (interval 0.986-0.999) at +50 mV where
  eqn. (25) gives 0.9996: the curve is drawn just below 1.0 (a drawing detail, left to the comparison).
- **Fig. 11** (p. 22): left out. Computed and recorded voltage-clamp currents at 4 degC, eight pairs of traces
  with a different current scale in each, the scale values only partly legible in the scan; reading them needs a
  separate calibration per trace from partly illegible labels.
- **Fig. 12, upper family** (p. 26): read. `fig12u_90`, `fig12u_15`, `fig12u_7`, `fig12u_6`: computed membrane
  action potentials for 90, 15, 7 and 6 mV at 6 degC (y ticks 10-110, the 0 tick being the axis corner; time
  ticks 1-6 msec). Not read: crossings, the 7 and 6 mV curves before 1.5 msec (drawn together), the 6 mV curve
  after 4 msec (on the axis), whole msec where the time marks touch the low curves. Compared with
  `hh_membrane_trace` at 6 degC (`cmp_fig12u_*`); the 15 mV curve also at 6.3 degC (`cmp_fig12u_15_at63`).
- **Fig. 12, lower family** (p. 26): read. `fig12l_92`, `fig12l_20`, `fig12l_12`, `fig12l_98`: tracings of axon
  17 at 6 degC for shocks of 92, 20, 12 and 9.8 mucoulomb/cm2 (origin measured). The 110 mV calibration line is
  found in the image (topmost run per column, quadratic fit) and removed; the peak of the 92 trace touches it and
  is not read; the resting baseline counts as a run in the rank rules. Validated (`val_fig12l_*`) with the
  initial depolarization taken as shock/C_M (added inputs `dep_shock*`, with alternatives for C_M 0.8-1.5).
- **Fig. 13** (p. 27): read. `fig13_upper` (computed, 15 mV, 6 degC; scan tilted 0.31 deg, straightened; misfit
  x 4.8 px, y 3.7 px at 1200 dpi) against `cmp_fig13u` and `cmp_fig13u_at63`; `fig13_lower` (tracing of axon
  14 at 9.1 degC, measured; the 2 msec mark is hidden by the falling phase and the 10 mV tick too short, both
  left out of the matching; misfit x 2.1, y 2.0 px) against `val_fig13l` (shock not stated: added
  `dep_fig13_exp`). The y scale's 0 lies ~1.3 mV above the drawn baseline in the upper curve; values are read
  against the scale as drawn.
- **Fig. 14** (p. 28, printed sideways): read, the crops turned 90 deg clockwise before reading. `fig14_upper`
  (computed, 15 mV, 18.5 degC; peak read 96.9 mV, Table 4 prints 96.8) against `cmp_fig14u`; `fig14_lower`
  (tracing of axon 11 at 20.5 degC, measured; the 90 mV calibration line removed; the baseline is tilted in the
  drawing, ~1.4 mV per msec, and the crop is straightened on it so values are relative to rest) against
  `val_fig14l` (shock not stated: added `dep_fig14_exp`). The text layer of p. 28 is unreadable, so citations
  quote p. 27.
- **Fig. 15** (p. 29): left out. Computed propagated action potential (eqn. 31, K = 10.47) at two time scales
  and two experimental tracings; the record's propagated impulse is a cable solution (`hh_cable`) that reports
  only the Table 4/5 measures, not a time course, so no run can produce the curve; the tracings are measurements
  that a later pass should read.
- **Fig. 16 A** (p. 30): left out. Computed V (broken line) and total conductance against time on an uneven time
  scale (marks 0-10 msec compressed to the right, reproducing Cole & Curtis's sweep), drawn in thin grey lines;
  reading it needs a non-linear time calibration. **Fig. 16 B**: a reproduction of Cole & Curtis's (1939)
  photographic record (white on black), same uneven scale; left out.
- **Figs. 17, 18** (pp. 31-32): left out. Conductance and current components of the computed propagated
  impulse; as for Fig. 15, no model in the record gives the propagated time course.
- **Fig. 19, upper curve** (p. 33): the membrane potential "as in Fig. 13" (same solution, small scale); left out
  as a duplicate of `fig13_upper`.
- **Fig. 19, lower curves** (p. 33): read. `fig19_gK` (left scale, ticks 1-14 m.mho/cm2 with 12 not found;
  misfit x 5.8, y 5.9 px at 1600 dpi; read 1.75-6.5 msec: earlier it lies on the axis, later its tail is cut by
  the removed time marks into pieces below the area threshold) and `fig19_h` (right scale 0.1-0.6; y misfit 3.5
  px). The dashes of the resting h line are dropped by the area threshold. `cmp_fig19_gK`, `cmp_fig19_h`.
- **Fig. 20** (p. 35): left out. Computed and recorded responses to a second shock at several intervals (refractory
  period), many overlapping traces per panel; no model in the record applies a second shock.
- **Fig. 21** (p. 37): left out. Computed (A) and recorded (B) subthreshold and threshold responses, many
  overlapping traces near the axis on a large scale; not attempted in this pass.
- **Fig. 22 A** (p. 38): read. `fig22_A`, the computed anode-break response at 6 degC (y ticks above the axis
  only: 0-90 and the unlabelled 110 mark; time marks 0-34 msec, those at 26-28 hidden; misfit x 4.8 px, y 10.4 px
  at 1200 dpi). The spike of panel B, which rises into panel A, is boxed out. `cmp_fig22a` with
  `hh_anode_trace` (V held at +30 mV).
- **Fig. 22 B** (p. 38): read. `fig22_B`, tracing of the anode-break response of a giant axon at 18.5 degC
  after an anodal displacement of 26.5 mV (measured); the crop starts above the spike, panel A's lines on both
  sides are boxed out, the axis is straightened (0.5 deg). Misfit x 14.4 px (the time marks are unevenly drawn),
  y 4.3 px. `val_fig22b` with `hh_anode_trace` from V = +26.5 mV at 18.5 degC.
- **Fig. 23** (p. 40): left out. Small-signal responses (linear theory, eqn. 35) and two experimental tracings,
  oscillatory traces of a few mV; the record has the linearized circuit (`k_inductance`) but no time-course model.
- **Fig. 24** (p. 41): left out. Step-by-step and linear solutions overlapping almost everywhere (curves hard to
  tell apart), for which no time-course model is in the record.

Open questions the figures bear on: `q_fig_temperature_test` (whether the drawn curves were computed at 6 or 6.3
degC: the 15 mV solution is run at both against the same readings, see `q_audit_temperature_6_vs_63`) and
`q_fig12_threshold` (the 7/6 mV computed pair and the 12/9.8 recorded pair behind the approximate thresholds of
`q_threshold`).
- **Fig. 8, second reading** (p. 17): read. `fig8_pts_second` (`second_of: fig8_pts`, no datum), made
  without looking at the first: own crop at 1200 dpi, own code. 37 open markers (12 squares, 6 circles,
  10 triangles up, 9 triangles down), each found by its enclosed white interior and placed at the centroid
  of that interior; the four legend markers are left out. Ten markers that overlap a neighbour (near -109,
  -90, -55, -42 and -19 mV) have the interior of an undisturbed marker of the same shape slid over what is
  left of theirs, and the freedom of that fit goes into their interval; for the cut triangle at -41.7 mV the
  shape could not be told from the hole (it is fitted as a circle, with the widest interval, +-14 px).
  Calibration from the tick marks: ordinate 22 ticks every 0.05 (0 to 1.05, labels 0.1 to 1.0), abscissa
  25 ticks every 5 mV from -115 (the +10 tick is merged with the curve and not used; labels -110 to +10).
  Misfit of the straight-line fit: x 5.2 px (0.19 mV), y 6.0 px (0.0022), the ticks being hand-drawn; both
  are in every interval.
- **Fig. 3, the circles** (p. 9): read, for the reading request `fig3_pts` (with the curves above, this
  replaces "left out" for Fig. 3). A reading holds the points of one record, so the twelve records are twelve
  readings: `fig3_pts` is record A and `fig3_pts_B` ... `fig3_pts_L` the others, on the crop of the curves at
  1200 dpi with one code (`figures/_fig3pts.py`, which uses the axes of `figures/_fig3.py`); data
  `fig3_gK_pts_A` ... `_L` (origin measured, axon 17, each with its depolarization and temperature as
  conditions). Calibration as for the curves, from the image: time from the 11 marks of the time bar (misfit
  4.3 px = 0.013 msec); each record on its own stub as zero; A to J on the 22 marks of piece A (86.95 px per
  m.mho/cm2, misfit 3.8 px = 0.044); K and L on the stub and the mark labelled 1 of piece K (345 px per unit).
  A circle is found by the paper it encloses (a round enclosed region of hole size, 32 px across), which
  separates the four circles of the first 0.8 msec of each record although their rings touch one another, the
  curve and the stub; its centre is the centroid of that region. A circle belongs to the record whose followed
  curve is nearest in its column (the nearest was 0 to 117 px away, the second nearest 142 px or more; none was
  doubtful). 142 circles read: 12 in each of C to L (at about 0.2, 0.4, 0.6, 0.75, 1.1, 1.5, 2.0, 2.8, 4.2,
  6.5, 8.8 and 11.3 msec), 11 in A and in B, which have no circle at 11.3 msec. One circle (B, 0.76 msec) is
  cut in two by the curve and is read at the centre of the box of its two pieces, with a wider interval
  (8 px instead of 3). Intervals: 3 px for the centre + the ordinate misfit + half the stub's thickness, that
  is 0.16 to 0.19 m.mho/cm2 in A to J (0.25 for the cut circle) and 0.036 to 0.039 in K and L; no error bars
  are drawn. Not read: the circles on the short separate strokes right of the end of the time bar, beside the
  letters F to L (they have no time); the band from 10.2 to 11.12 msec, where the depolarizations are printed,
  is skipped because the loops of 6, 8 and 9 are of circle size (no circle stands there; these two limits are
  the only numbers in the code that are not found in the image). Compared with `gk_eqn11` run with
  g_K0 = 0.24 and the Table 1 constants of each record, at the times of the circles: `fit_fig3_pts_A` ...
  `fit_fig3_pts_L` (fit_quality: Table 1 was fitted to these circles). Misfit: 50 of the 142 circles have the
  eqn. (11) value inside their reading interval; the rms difference is 0.72 (A), 0.60 (B), 0.19 to 0.41 (C to
  J) m.mho/cm2 and 0.08 and 0.05 in K and L. In the first 0.8 msec the circles of the large depolarizations
  lie below the curve, by up to 1.39 (A, at 0.58 msec), 1.24 (B), 0.69 (C and D), 0.31 (E), 0.38 (F) and 0.42
  (G) m.mho/cm2, and from H down by 0.25 or less: this is the part of the rise the request asked for.
- **Fig. 6, the circles** (p. 14): read, for the reading request `fig6_pts` (this replaces "left out" above for
  the circles of Fig. 6; the smooth curves are not read). A reading holds the points of one record, so the
  twelve records are twelve readings: `fig6_pts` is record A and `fig6_pts_B` ... `fig6_pts_L` the others, on
  one crop at 1200 dpi with one code (`figures/_fig6pts.py`); data `fig6_gNa_pts_A` ... `_L` (origin measured,
  axon 17 as the legend says, each with its depolarization and temperature as conditions). The request names
  axons 14, 17 and 18; the legend of Fig. 6 names axon 17 only, and that is what is recorded. Calibrated from
  the image. Time: the 12 marks of the time bar matched to 0 ... 11 msec (342.7 px per msec, misfit 3.2 px =
  0.009 msec). The figure has no ordinate line, and the circles stand in twelve columns (one per sampling
  time) that all lean the same way: 0.0108 columns per row (s.e. 0.0002; scatter of the circles about their
  leaning columns 3.2 px rms), so a circle of record A stands 0.15 msec further left than the circle of record
  L of the same column. Time is read along this lean, through the marks of the time bar; the note of every
  point gives the time vertically above the bar as well (0.15 msec earlier in A, 0.01 msec in L). The lean is
  taken as one of the drawing because, read vertically, the steep rise of records A to D starts left of the
  mark 0 and the first circle of A (12.8 m.mho/cm2) stands at 0.007 msec; that the twelve records were sampled
  at the same times is the assumption behind it. The brackets on the right do not lean, and the level lines
  tilt by 0.0047 rows per column. Zero of a record: the level line drawn beside its printed depolarization (the
  twelve labels are found in the strip left of the time bar), followed for as long as it is a separate line
  under the record's curve: to 2.6 - 4.5 msec in A to H, where the curve comes down onto it, and over the whole
  width in I to L. Further right it is continued with the tilt of the four whole-width lines (spread +-0.0014,
  which goes into the interval); the single line drawn there lies up to 10 px above that continuation in A and
  is not taken as the zero. Scale: three brackets stand right of the records, labelled 10.0, 1.0 and 0.1
  m.mho/cm2, and three level strokes close off three groups of records; a record takes the bracket of its
  group (A to H: 10.0, 346 px = 34.6 px per unit; I and J: 1.0, 172 px; K and L: 0.1, 222 px). Which records a
  bracket serves is not printed: it is read from those strokes, and Table 2 agrees in size (g'_Na 0.13 and
  0.046 for K and L against circles up to 0.12 and 0.047). A bracket is measured between the centres of its
  arms; half an arm's thickness over its length (2.9, 6.4 and 4.5 %) is carried as a relative uncertainty of
  the scale. A circle is found by the paper it encloses (34 px across) and placed at that region's centroid;
  17 circles whose hole is smaller (a thick ring, a dot or a line inside) have a wider interval. In a column of
  twelve circles the records are A to L from the top (the curves do not cross); the last column (11.2 msec)
  has ten, given to C to L by their rows in the column before; none was doubtful. 142 circles read: 12 in each
  of C to L (at about 0.17, 0.35, 0.55, 0.73, 1.1, 1.5, 2.0, 2.8, 4.2, 6.4, 8.8 and 11.3 msec), 11 in A and
  in B, which have none at 11.3 msec. Intervals: 5 px (centre and zero line) + what a small hole lacks + the
  tilt term + the scale term, that is 0.16 to 0.68 m.mho/cm2 in A to H (widest at the peaks, from the scale
  term), 0.03 to 0.19 in I and J, 0.003 to 0.008 in K and L; no error bars are drawn. Not read: the band of
  the time bar from 10.2 to 10.8 msec, where the letters A to L are printed (the loop of B is of circle size;
  no circle stands there). These two limits, the 2.6 msec up to which every zero line stands apart, and the
  printed labels are the only numbers in the code not found in the image. Read: peaks of 18.6 (A), 17.6 (B),
  17.5 (C, D), 13.7 (E), 11.3 (F), 7.0 (G), 4.8 (H), 2.5 (I), 0.98 (J), 0.12 (K) and 0.047 (L) m.mho/cm2; the
  last circles of D to H stand 0.4 to 0.7 m.mho/cm2 above the continued zero line (they are drawn resting on
  the line), and those of I, J, K and L stay at 0.50, 0.22, 0.072 and 0.037. No run and no comparison: the
  record has no model of g_Na against time (eqn. 19 is not a model of the record; `table2_analysis` only
  reduces the Table 2 constants), and none was added, the request being for the reading only.
- **Fig. 10, second reading of the open markers** (p. 19): read. `fig10_pts_second` (`second_of: fig10_pts`, no
  datum), made without looking at the first: own crop at 1200 dpi, own code (`figures/fig10_pts_second.py`).
  All 27 markers, from V = -41 to +46 mV: 9 circles (axon 38), 9 squares (axon 39) and 9 triangles (axon 39*);
  the three of the legend are left out. Calibrated from the image: the drawing is slightly turned and its two
  ordinates lean a little differently, so the 10 tick marks of the left ordinate (0.1 to 1.0) and the 9 of the
  right one (0.1 to 0.9) are fitted together (largest misfit 0.0013 in h), and a position is carried to the
  abscissa along the local lean; 14 marks of the abscissa (-100 to 50 mV, without -40 and -30, which markers
  touch or hide) give a misfit of at most 0.17 mV. The abscissa line itself, not used in the fit, reads h = 0.0005
  to 0.0009. A marker is found by the paper it encloses, and the legend's marker of its shape, at the best of
  several sizes, is matched to it; its position is the centroid of that outline. The circles lie on top, so the
  part of a square under a circle is not counted in the match. Intervals: 4 px (6 px for the 7 markers whose
  interior is cut: the squares at -30.5, -23.4, 7.7, 14.6, 29.5 and 44.4 mV and the triangle at -25.9 mV), the
  freedom of the match (1 to 3 px) and the ordinate misfit, together 0.003 to 0.0045 in h; the misfit in V is
  not in them.
- **Fig. 11, right-hand column** (p. 22): read, for the reading request `fig11_records` (this replaces "left out"
  above for the observed currents; the computed left-hand column is not read). A reading holds one curve, so the
  ten records are ten readings: `fig11_records` is record A and `fig11_records_B` ... `fig11_records_J` the
  others, on one crop at 1200 dpi with one code (`figures/_fig11.py`); data `fig11_I_A` ... `fig11_I_J` (origin
  measured, axon 31, 4 degC, each with its printed V as a condition: -5, -9, -18, -27, -41, -57, -72, -86, -100
  and -115 mV). Calibrated from the image. Time: A to D on the upper bar, 12 marks matched to 0, 2 ... 22 msec
  (89.7 px per msec, misfit 8.2 px = 0.09 msec); E to J on the lower bar, 16 marks matched to 0, 0.5 ... 7.5
  msec (298 px per msec, misfit 14.0 px = 0.05 msec: the marks are unevenly drawn). Current: the five scale
  brackets, measured between the centres of their arms: 20 microA/cm2 = 223 px (A, B), 100 = 195 px (C), 500 =
  303 px (D), 500 = 223.5 px (E, F), 1000 = 247.5 px (G to J); which records a bracket serves is what the legend
  prints. Half an arm's thickness over the length (2.5 to 4.2 %) is carried as an uncertainty of the scale. Zero:
  the level stroke drawn before the step in each record, continued level under the trace. Sign: the figure
  prints none; upward is entered as positive because the paper takes inward current as positive (p. 505) and the
  early inward current of the depolarizations is drawn upward. The upper time bar is tilted against the page
  (0.0098 rows per column, 19 px over 22 msec) and the lower one is not (0.0006); whether the traces A to D share
  that tilt cannot be told from their short zero strokes, so nothing is corrected and the tilt times the
  distance from the zero stroke goes into the interval. Read at 0.5 to 22 msec in A and D, 0.75 to 22 in B and C
  (they start at 0.4 msec), 0.2 to 7.5 in E and F, 0.2 to 7 in G to J. Not read: the first 0.1 msec of E to J
  and 0.25 msec of A to D, where the line begins or is cut obliquely; the stretch of G near 6.3 msec that touches
  the foot of the bracket labelled 1000; E and F beyond the last time mark (7.5 msec). Intervals (half the line
  as a column cuts it, scatter, slope times the time misfit, zero stroke, tilt, scale): 3 to 5 microA/cm2 in A
  and B, 16 to 32 in C, 48 to 96 in D, 63 to 280 in E and F and 90 to 290 in G to J, widest on the steep rise. In
  record A (-5 mV) the interval includes zero at every time: it bounds the current and does not give its sign.
  Read: greatest inward current among the times read 0.6 (A), 6.2 (B), 79 (C), 355 (D), 925 (E), 1123 (F), 802
  (G) and 366 (H) microA/cm2; I (-100 mV) stays at or just below zero for 0.5 msec and J (-115 mV) is outward
  throughout. No run and no comparison: no model of the record gives a current during a clamp step
  (`hh_membrane` and those built from it solve eqn. (26) with I = 0), and none was added, the request being for
  the reading only.
- **Fig. 12, upper family, second reading of the curve labelled 15** (p. 26): read. `fig12u_15_second` (`second_of:
  fig12u_15`, no datum), made without looking at the first: own crop at 1200 dpi, own code
  (`figures/fig12u_15_second.py`), all 28 times from 0.05 to 6 msec. Calibrated from the image: the 12 ticks of the
  ordinate (0 to 110 mV) give 13.64 px per mV, misfit at most 4.0 px (0.29 mV); the upright stroke at t = 0 and the
  6 ticks of the time axis (1 to 6 msec) give 679.3 px per msec, misfit at most 4.4 px (0.007 msec). The drawn zero
  line rises to the right (0.34 deg against the page), so V is taken as the height above that line, fitted where it
  stands clear (0 to 3 msec, misfit at most 2.8 px, 0.21 mV) and continued under the later part; carried to the
  ordinate it meets the fitted zero of the ticks within 0.3 px. The upright at t = 0 leans by 0.46 deg, and times
  are taken along that lean. The curve is followed column by column, carried along its own direction where it
  crosses curve 7 and the zero line; its middle is read. The numeral 5 touches the line and the numeral 6
  interrupts it: those two values are read from the line on both sides. Intervals (stroke centre, zero line, both
  misfits, the time misfit times the slope): 0.44 to 0.75 mV, and 1.2 to 1.3 mV on the upstroke (0.8 and 1.1 msec).
- **Fig. 20, lower half** (p. 35): read, for the reading request `fig20_refractory` (this replaces "left out" above
  for the recorded curves; the computed upper curves are not read). A reading holds one curve, so the five responses
  to a second shock are five readings, `fig20_refractory` (the earliest) and `fig20_refractory_2` ... `_5`, with
  `fig20_refractory_first` (the response to the first shock) and `fig20_refractory_control` (the separate response on
  the right-hand axes) beside them, all on one crop at 1200 dpi with one code (`figures/_fig20.py`); data
  `fig20_second_1` ... `_5`, `fig20_first_trace`, `fig20_control_trace` (origin measured, 9 degC, nerve not
  numbered). Calibrated from the image. Left: the 12 marks of the ordinate (0 to 110 mV; 13.52 px per mV, misfit 3.9
  px = 0.29 mV) and 12 marks of the time axis (0 to 12 msec without 4, which the first second-shock response
  touches; 217.4 px per msec, misfit 6.0 px = 0.028 msec). Right: 12 marks (13.54 px per mV, misfit 4.4 px = 0.33 mV)
  and the marks 0, 1 and 2 msec (216.0 px per msec, misfit 1.0 px). The drawing is turned on the page (the time axes
  fall by 0.8 and 1.0 deg to the right, the ordinates lean by 0.8 and 0.9 deg), so time is taken along the lean of
  the ordinate and -V as the height above the drawn time axis; carried to the ordinate, that axis meets the fitted
  zero of the marks within 2.8 px (left) and 3.9 px (right). Trace: the strokes are nearly upright, so a trace is
  followed as the least-cost way through the ink and the line is cut at right angles to its direction; its middle is
  read. The way points that name each trace were chosen by eye. Read: peaks among the times read of 97.2 mV (first
  shock), 66.5 (third response), 87.5 (fourth), 93.6 (fifth) and 101.0 (right-hand response); the first and second
  responses have no peak of their own. Neither the times nor the strengths of the second shocks are printed; their
  strokes begin on the drawing at about 3.4, 4.2, 4.6, 5.6 and 8.7 msec after the first shock (the stroke of the
  right-hand response, whose time is the 0 of its axis, begins at -0.02 msec), and this is said in the notes of the
  data, not entered as a condition. Not read: the pointed troughs of the fourth, fifth and right-hand responses, where
  the two strokes merge (their lowest ink is near 56, 71 and 75 to 80 mV); the crossings of the time axis; upright
  stretches (first response 0.75 to 0.8 msec, third 4.75 to 4.85 msec); the tails where they run together (the first
  response beyond 4.8 msec, the second-shock responses beyond 4.85, 6.25 and 7.05 msec, the fourth from 8 to 8.7
  msec). The lowest line that leaves the bundle at 8.7 msec is taken as the tail of the fourth response; which response
  each line above it belongs to cannot be told, and they are not read. Intervals (a quarter of the line's thickness +
  1 px, both misfits, and the time part times the slope; at the tight turns of the third and right-hand responses the
  half-height of an upright cut): 0.8 to 1.5 mV on the peaks and in the positive phases, 3 to 6 mV on most of the
  falling phases, up to 12.5 mV on the steepest strokes. The two responses to a single shock are compared with
  `hh_membrane_trace` at 9 degC (`val_fig20_first`, `val_fig20_control`; shocks not stated: added `dep_fig20_first`,
  `dep_fig20_control`). The responses to a second shock have no run and no comparison: no model of the record applies
  a second shock, and none was added.
- **Fig. 21 B** (p. 37): read, for the reading request `fig21b_threshold` (this replaces "left out" above for the
  recorded responses; the computed curves of Fig. 21 A are not read). A reading holds one curve, so the five curves
  are five readings: `fig21b_threshold` is the upper of the two curves labelled 12.0 (it rises off the scale),
  `fig21b_threshold_2` the lower one labelled 12.0 (it rises to a hump and falls back), `_3` the curve labelled 11.8,
  `_4` 9.8 and `_5` -9.8, all on one crop at 1200 dpi with one code (`figures/_fig21.py`, which follows and cuts the
  lines with the code of `figures/_fig20.py`); data `fig21b_120_spike`, `fig21b_120_sub`, `fig21b_118_trace`,
  `fig21b_98_trace`, `fig21b_m98_trace` (origin measured, 6 degC, each with its charge as `shock_strength`; the axon
  is not numbered). Calibrated from the image: the 27 marks of the ordinate, one per mV from 16 to -10, the longer
  ones being the multiples of 5 (79.1 px per mV, misfit 6.7 px = 0.09 mV: the marks are unevenly drawn), and the 11
  marks of the time axis, 0 to 10 msec (390.6 px per msec, misfit 3.0 px = 0.008 msec). The drawing is turned on the
  page (the zero line falls by 0.39 deg to the right, the ordinate leans by 0.32 deg), so time is taken along the lean
  of the ordinate and -V as the height above the drawn zero line; carried to the ordinate, that line meets the fitted
  zero of the marks within 3.1 px (0.04 mV), and the upright stroke of the shock stands within 5 px (0.012 msec) of the
  fitted t = 0. The way points that name each curve were chosen by eye. Read: the upper 12.0 curve from 0.25 to 2.55
  msec (lowest value read 8.72 mV at 0.4 msec), the lower one from 1.85 to 6.05 (highest 14.2 mV at 4.6 msec), 11.8
  from 0.25 to 6.05 (lowest value of the trough 7.98 mV at 0.6 msec, hump 9.7 mV at 2.6 msec), 9.8 from 0.15 to 5.2 (a
  shoulder near 6 mV, no trough) and -9.8 from 0.1 to 3.2 msec. The paper gives the lowest point of the just threshold
  curve as about 8 mV (p. 535). Not read: the first 0.1 to 0.25 msec, where the curves run together with one another and
  with the stroke of the shock (drawn to about 18 mV above and 13 mV below the zero line); 1.6 to 1.8 msec, where the
  lower 12.0 curve starts on the 11.8 curve (it is not drawn before 1.65 msec); the ends of the lines. Intervals (a
  quarter of the line's thickness + 1 px, both misfits, and the time part times the slope): 0.2 to 0.3 mV on most of the
  curves, up to 0.64 mV on the steep parts; no error bars are drawn. Compared with `hh_membrane_trace` at 6 degC, the
  initial depolarization being the charge over C_M = 1.0 uF/cm2 (added `dep_fig21b_*`, alternatives for 0.8 and 1.5
  uF/cm2): `val_fig21b_120_spike`, `val_fig21b_120_sub` (the same run: one printed charge, two responses),
  `val_fig21b_118_trace`, `val_fig21b_98_trace`, `val_fig21b_m98_trace` (validation). Misfit: at 12.0, 11.8 and 9.8 mV
  the equations give a full spike (peak 105 mV), so no reading of these four curves lies within its interval of the
  model and the largest differences are 84 to 97 mV; the axon fired at one of the two 12.0 shocks only. The
  equations stay below threshold for 9.8 mucoulomb/cm2 at none of the capacities tried (at 6.53 mV they still fire, later). The
  paper says as much of the two thresholds and of the larger initial fall in the experiment (p. 535). For -9.8 the
  model returns more slowly at first: rms difference 1.0 mV, largest 1.45 mV (at 0.5 msec), 3 of 24 readings with the
  model inside their interval.
