# Figures of Cornelissen et al. 2002: what was read

All readings are by the record's own code (`figures/*.py`), rendered at 1200 dpi from the PDF. The
figures are embedded raster images of about 300 dpi (JPEG-like grey noise in Figs. 3B, 6-11), so ink
comes in blocks of about 4 px. Shared code: `figures/_common.py` (axis lines, tick finding, curve
tracing, template matching of markers), and one module per figure (`_fig1.py`, `_fig3b.py`, `_fig4.py`,
`_fig5.py`, `_dist.py` for Figs. 6, 8, 9, `_fig10.py` for Figs. 10 and 11A, `_fig12.py`). Each module's
docstring says how its axes are calibrated and its curves or markers found. Calibration is always on
the printed tick labels, matched to tick marks found in the image (outward ticks in every panel), fitted
by a straight line (log10 for the diameter axes of Figs. 6-9). The misfit is carried into every interval:
it is 0.5-1.6 px in most panels, 4 px on the y axis of Fig. 3B (one tick 4 px off in the scan).
Markers are found by template matching: the full symbol must lie in ink, and its interval spans every row
where it does. Markers fused with other markers or lines therefore get wide intervals, flagged "merged"
in the reading notes.
`figures/_probe.py` is a scratch helper left from calibration and is not used by any reading.

## What the readings settle

- **T*max is drawn at twice its printed size** (`q_fig1_tmax`, `q_fig5_tmax`). With Eqs. 4 and A1 as
  printed, Fig. 1's T*pas + T*max curve is not reproduced at any of the 12 positions read; with T*max
  doubled it is reproduced at all 12. T*pas and the Laplace line are reproduced either way. The doubled
  variant also reproduces the Myo and Myo + Flow pressure-flow lines of Fig. 5A and the A-dependence of
  Fig. 5B, where the corrected-only variant fails, and it reproduces most of Figs. 6, 8 and 9.
- **The sign of Eq. A3 is misprinted** (`q_fig12_a3`, settling `q_a3_sign`). The A3 line of Fig. 12 has
  its minimum near 105 um and is reproduced only with the log-normal term subtracted. The 100-um data of
  Fig. 3B agree.
- **x0_y0 = 86 um in Table 2 does not give the plotted y0** (`q_fig12_y0`, supporting `q_a4_x0y0`). The A4
  line peaks at 0.063 near 140 um, which needs x0_y0 = 860 um. The printed value is kept.
- Eqs. A1, A2, A5, A6 and A7 (Table 2) reproduce their lines in Fig. 12. Eq. 6 reproduces the Fig. 4A fit.
  Eqs. 6, 7 and A5-A7 reproduce the Liao and Kuo points of Figs. 4B and 4C (fit_quality), except the
  zero-shear point.
- The measurements of Jones et al. (Fig. 10) and Stepp et al. (Fig. 11A) are not reproduced point by
  point by either network variant (`q_fig10_11_validation`). They scatter far more than the model.

## Read

- **Fig. 1** (p. 3, tension relations of the 255-um unit): `fig1_sum` (T*pas + T*max, 12 positions),
  `fig1_pas` (T*pas, 6), `fig1_lap` (T*laplace at 60 mmHg, 8). Traced from seeds, with the positions
  chosen away from the crossings and from the brace at d* = 0.83-0.85. Compared with `vessel_tension`
  (Eqs. 3, 4, A1 as printed) and `vessel_tension_fig3a` (T*max doubled). The T*pas and Laplace lines
  check Eq. 3 and the normalization. The sum curve is about twice what Eq. 4/A1 give (for example 0.79 at
  d* = 0.6, where the printed equations give 0.38). This is the calibrated version of the eye reading that
  `q_tmax_scale` and `coronary_network_fig3a` rest on (see question `q_fig1_tmax`).
- **Fig. 3A** (p. 4): left out. The Liao and Kuo points of the four groups lie in one cluster at
  d* = 0.55-0.77, crossed by seven broken-line fits and three grey curves. The same data are shown, and
  read, as pressure-Tone_myo points in Fig. 3B. The model curves (dashed, dotted, dash-dotted) cannot be
  told apart reliably where they overlap.
- **Fig. 3B** (p. 4, Liao and Kuo pressure-Tone_myo data): `fig3b_circle`, `fig3b_square`, `fig3b_up`,
  `fig3b_down`, seven pressure steps each. The templates are the four legend symbols cut from the crop. At
  low pressures the four groups overlap: the reading takes the best-matching place, and its interval spans
  every row of that pressure step where the symbol fits wholly in ink. These intervals are honest but wide.
  Compared (fit_quality) with `tone_myo_eq5` (Eq. 5, A2-A4 as printed) and `tone_myo_eq5_corrected`
  (A3 sign). The four fit lines are not read: dashed and dotted lines that overlap.
- **Fig. 4A** (p. 5): `fig4a_line`, the Eq. 6 fit through the pooled data (11 positions; it is traced
  piecewise between the markers that sit on it). Compared with `trf_eq6`. The symbols are left out: the open
  symbols (transformed nitroprusside data of Kuo et al., four groups) stack four to a dose and cannot be
  told apart. The filled symbols are the data of Fig. 4B transformed, and are read there.
- **Fig. 4B** (p. 5, shear stress-TRF_flow, Liao and Kuo): `fig4b_circle`, `_down`, `_square`,
  `_diamond`. Templates are the legend symbols under panel C (the crop runs on to them), scaled to the size
  of the plotted symbols. A circle with ink at the diamond's tips is taken as a diamond. The shared point at
  zero shear (TRF = 1) is found once (as a square) only. Compared (fit_quality) with `flow_dilation`
  (Eqs. 6, 7, A5-A7; A = 1).
- **Fig. 4C** (p. 5, shear stress-log10[NO]): `fig4c_*` as for 4B. Found 4-6 points per group. The circle
  at about 2.3 dyn/cm2 is fused with a square and is not found, and the zero-shear point is found only as a
  square (-7.5). At zero shear Eq. 7 gives no finite log10[NO], so that point cannot be reproduced.
  Compared (fit_quality) with `flow_dilation`.
- **Fig. 5A** (p. 6): `fig5a_notone`, `fig5a_flow`, `fig5a_myo`, traced from two seeds each, at 9-11
  pressures that avoid the 90-mmHg reference line. Compared with the three network models (sweep over the
  perfusion pressure: cases dilated, myo_flow, myo).
- **Fig. 5B** (p. 6): `fig5b_points`, the 8 filled circles (A = 0.001 to 1). Compared with the network
  models (sweep over A).
- **Fig. 6** (p. 6, distributions at 90 mmHg): `fig6a_{circle,square,up}`, `fig6b_{circle,square,up}`,
  `fig6c_{square,up}`, `fig6d_{square,up}`. The four panels share one log diameter axis, calibrated on the
  14 ticks under panel D. Markers are matched as regular shapes sized from the plotted markers, on a mask
  of every non-white pixel with the white marker interiors filled. 7-10 of the 9 markers per series are
  found. Known misassignments: in 6B one dilated circle on the axis (at 120 um) is taken as a square, and in
  6D one square at 22 um is taken as a triangle; both are flagged "merged" with wide intervals. Compared
  with `network_profiles_corrected` and `network_profiles_fig3a` (sweep over the plotted diameter; the
  model interpolates its compartments in log diameter). The printed network gives no solution (negative
  viscosity, `q_eq2_bracket`), so its profile model is not run against every panel.
- **Fig. 7** (p. 7, tone for 1-4 metabolic compartments): left out. Five overlapping series of small
  markers, and the axes of panels A and D are broken (0.6 to 0.9), so the y ticks above and below the break
  do not form one scale. A calibration attempt found too few regular ticks in panel D. Tone_meta for one
  compartment (0.99) is recorded from the text already.
- **Fig. 8** (p. 7, Pp = 60, 90, 120 mmHg): `fig8{a,b,c,d}_{down,up,diamond}`. 3-8 markers per series. In
  8B one diamond at 100 um is also taken as a triangle, and in 8C the three series fuse at the large
  diameters. Compared with the profile models (case meta_control, 4 metabolic compartments).
- **Fig. 9** (p. 8, distal dilation): `fig9a_{circle,square}`, `fig9b_{circle,square}`,
  `fig9c_{circle,square}`, `fig9d_circle`. The inverted-triangle series (NO blocked) are left out: the code
  confuses the open inverted triangles with the open squares beside them (and with the compartment numbers
  printed next to the markers). Compared with the profile models (circles: meta_control; squares:
  meta_dilate).
- **Fig. 10A** (p. 10, adenosine): `fig10a_open` (Jones et al. data, 31 of about 37 circles found; the
  rest are fused in the cluster at 60-80 um) and `fig10a_filled` (the 9 model points). The open data are
  compared with the profile models as validation, the filled points as reproduction (dd: meta_dilate
  against meta_control, at the control diameter).
- **Fig. 10B** (p. 10, NO inhibition): `fig10b_open` (Jones et al., 36 triangles found). Compared as
  validation (meta_dilate_no_block against meta_control). The filled model triangles are left out: the
  open/filled test fails where the model line crosses open triangles.
- **Fig. 11A** (p. 11, velocity): `fig11a_basal_open`, `fig11a_basal_filled`, `fig11a_aden_open`,
  `fig11a_aden_filled` (Stepp et al. data and model). Some of the overlapping open circles are missed (14
  of about 22 in the basal panel). Compared with the profile models (velocity, meta_control and
  meta_dilate). The adenosine panel's y axis is unlabelled: its ticks are matched to the labels of the
  basal panel beside it.
- **Fig. 11B** (p. 11, shear stress): left out. The y axis is broken (150, 300 above the break), so one
  linear calibration does not hold, and the model's small-vessel points lie above the break. Not done in
  this pass.
- **Fig. 11C** (p. 11, percent changes with horizontal bars): left out in this pass. The panel holds 3 + 3
  Stepp averages, with horizontal bars giving diameter ranges, and 9 + 9 model points. These are measured
  values that later models could use; they still need a reading.
- **Fig. 12** (p. 13, Eqs. A1-A7): for each panel the line (`fig12_a1_line` ... `fig12_a7_line`) and the
  filled circles (`fig12_a1_filled` ... `fig12_a7_filled`, the parameters fitted to each vessel group).
  Lines are traced from 2-4 seeds. In A4 and A7 the flat part of the line runs on the x axis and is not
  read. Lines are compared with `param_relations` (as printed) and `param_relations_corrected` (A3 sign);
  filled circles are compared as fit_quality. The calibrated A3 line has its minimum, 83.0 mmHg, at about
  105 um. The A4 line peaks at 0.063 at 140 um, which is what Table 2 gives only with x0_y0 = 860 um
  (questions `q_fig12_a3`, `q_fig12_y0`).
- **Fig. 2** (p. 3): a block diagram, with no values.
- **Insets** of Figs. 6-9 (flow against pressure, three to four points and two lines in a 2-cm box):
  left out. The flows at 90 mmHg are printed in the text and compared already. The insets are too small
  for the marker code at this resolution.
