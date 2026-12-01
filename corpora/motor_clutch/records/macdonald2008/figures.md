# Figures of macdonald2008

Figure job, 2026-11-29. Every plotted result in the paper is a model prediction (Eq. 6); the paper
plots no measurements. Each reading has its own code in `figures/<id>.py` (`mode: code`), run on a
900 dpi crop of the PDF page. The code is the same for all readings except its `CFG` block:

- **Calibration.** The plot frame is found as the long dark lines; the tick marks are the short marks
  drawn inward from the frame, which MATLAB mirrors on the opposite side. The first and last printed
  labels sit at the frame; each inner label is matched to the long tick nearest where the frame
  places it, and on log axes the short ticks are placed at 2-9 times their decade. All are fitted with
  one straight line (in log10 for a log axis). The misfit is given per panel below (RMS / max, px at
  900 dpi). It is never more than 1.9 px.
- **Curves** (Fig. 2): the pixels of the curve's colour connected to a seed point are followed column by
  column, and read at the requested x. The interval is the line's half-thickness plus the calibration
  misfit.
- **Markers at fixed x** (Figs. 3, 5C, 5D, 6, 7, 8): the curves are markers joined by lines, and
  several curves of one colour cross. `CFG.near` names the curve by a rough value at each x. It only
  picks which marker in the column is the curve's. The value is the centroid of that marker's core
  (the colour's pixels opened with a disk wider than the line). Where markers of other curves overlap
  it, the interval is widened to cover them and the note says "ambiguous". The x of a point is the
  marker's measured x: markers sit at 0.03, 0.1, 0.3, ... as printed. Markers on the frame
  (the first and last x) are half hidden and are not read.
- **Markers along a curve** (Fig. 4C): the markers on the connected curve are found the same way.
  Their measured x (the steady-state force) becomes the datum's x.

Each reading was checked with `boxgraph figure check` (overlays in `figwork/<id>.png`). All 67
readings run, and every cross sits on the marker or curve named.

Unlabelled curves (Figs. 3, 6, 7A, 8) were assigned to the table set whose run has the same shape
and level (`q_fig_curve_assignment`).

## Panels

- **Fig. 1** (p. 3): left out. It is a schematic drawing with no values.
- **Fig. 2A** (p. 4), read: `fig2a_A`, `fig2a_B`, `fig2a_C`, `fig2a_AC`, `fig2a_CB` at tau = 0.5-4.
  Curves are traced by colour. Calibration: x 6 ticks, misfit 0.62 / 0.93 px; y 5 ticks, 0.50 /
  0.63 px. B and AC pass behind the legend at tau = 4, which is left out. ACB and AC*B lie within 0.02
  of the axis and run into it and each other; they are not read. Runs use `clutch_transient_eq6` with
  the 2nd 3T3 row (= the caption set, audit.md). All points are reproduced within about 0.003
  (`q_fig2_gamma`).
- **Fig. 2B** (p. 4), read: `fig2b_A`, `_B`, `_C`, `_AC`, `_CB`, `_ACB`. Calibration: x 6, 0.50 /
  0.45 px; y 6, 0.50 / 0.50 px. ACB is read with a near-black colour so the thick dark-blue AC line is
  not taken. A at tau = 4 is behind the legend, and AC at tau <= 1 is too close to ACB, so both are
  left out. AC*B (dotted) is left out. Runs use the 2nd row of the Fig. 6/7a table (= the caption
  set), and all points agree.
- **Fig. 3** (p. 4), read: 6 black and 4 blue curves (`fig3_*`) at B' = 0.03-3 (blue) or 0.03-0.3
  (black). Beyond 0.3 the black curves cross in a bundle and cannot be told apart. Calibration: x 27,
  0.50 / 0.64 px; y 5, 0.50 / 0.41 px. Comparisons (`clutch_kinetics_eq6`, swept over B0):
  - black090 is compared with black4, black072l with black3, black014 with black5, and black038 with
    black6 (and black1).
  - blue009 is compared with blue2, blue026 with blue1, blue034 with blue3, and blue010 with blue4.
  - black096 and black072u fit no printed set, so they have no comparison. The flat black curve at 0
    lies on the axis and is not read.
  - The figure shows 7 black curves for 6 black sets, and none is shaped like black2: see
    `q_fig3_curves`, which bears on `q_fig3_set_both_colours`.
- **Fig. 4A, 4B** (p. 5): left out. Each has ten curves (5 red, 5 blue) whose markers sit at a
  different steady-state force on every curve. The CHO curves cross and overlap below 0.05 (4A) and
  between 0.13 and 0.28 (4B), and nothing says which curve is which set. The marker-at-fixed-x method
  does not apply. In addition, `clutch_steady_at_force` for the 4th CHO set of the table did not
  finish within minutes (a stiff solve), so a sweep for these sets would not fit a build. The
  plateaus seen by eye (4A blue: 0.19, 0.105, 0.045, 0.03, 0.03) are not recorded as data.
- **Fig. 4C** (p. 5), read: `fig4c_sigma1e-4` (13 markers, 1.1e-12 to 1.4e-10 N), `fig4c_sigma0.01`
  (9 markers) and `fig4c_sigma1` (15 markers). The markers were found along the connected curve.
  Calibration: x 25 ticks, misfit 0.59 / 1.44 px; y 10, 0.50 / 0.59 px. Runs use
  `clutch_steady_at_force` (the caption set = the 3rd CHO row, sigma from the legend, swept over the
  read steady-state forces). The sigma = 0.1 curve (red) lies under the sigma = 1 curve (cyan) along
  its whole length and is left out. The peak of the sigma = 0.0001 curve (0.081 at 2.6e-11 N) is the
  biphasic maximum the text describes. The runs reproduce the sigma = 0.01 and 1 curves within the
  reading. For sigma = 0.0001 they run up to 8% high around the peak (0.087 against 0.081), as does
  Fig. 5D (the same set and f1). This difference is small and may come from the added gamma or the
  tau = 90 state (`q_steady_state_tau90`).
- The root search in `clutch_steady_at_force` (an added numerical choice) scans F0 upward from F and
  takes the first F0 whose steady-state force equals the read F.
- **Fig. 5A, 5B** (p. 6): left out. Ten curves on a 20-decade log axis (about 18 px per decade at 300
  dpi) overlap into one band above 1e-10 N and differ by under half a decade below. They have the
  same marker-position problem as 4A/4B.
- **Fig. 5C** (p. 6), read: `fig5c_f1_10`, the red (f1 = 10) points at 3e-11, 5e-11 and 1e-10 N, where
  they are not covered by the f1 = 100/1000 points. Calibration: x 37, 0.50 / 0.74 px; y 7, 0.50 /
  0.54 px. The y axis spans 12 decades, so intervals are wide (+-25%). Compared with
  `clutch_steady_at_force` and its turnover-corrected variant.
- **Fig. 5D** (p. 6), read: `fig5d_f1_10`, red points from 1e-11 to 6e-11 N. Calibration: x 36, 0.83 /
  1.91 px; y 10, 0.83 / 1.39 px. The f1 = 1 and 0.01 points lie on the same band and cover it in
  places, so most points are flagged ambiguous. Compared with `clutch_steady_at_force` (L).
- **Fig. 6** (p. 7), read: 8 of the 10 curves (`fig6_*`) at B' = 0.03-3. Calibration: x 28, 0.50 /
  0.64 px; y 27 ticks, 0.50 / 0.82 px (one minor tick crossed by a curve was dropped as off the fit).
  The two curves starting at 5.8 (sets 2 and 3 of the Fig. 6/7a table, 5.83 and 5.74 in the runs)
  overlap at every x and are left out. All read curves are compared with both turnover forms. The
  corrected form reproduces seven curves, and the printed form none (`q_fig_turnover_formula_settled`).
  The top curve is matched by elimination to set 1, which it does not fit (`q_fig6_top_curve`).
- **Fig. 7A** (p. 8), read: 7 of the 10 curves (`fig7a_*`) at f1 = 0.3-300. Calibration: x 37, 0.50 /
  0.81 px; y 28, 0.50 / 0.91 px. The three curves near 0.5 at low f1 (sets 4, 5 and 9, which differ by
  under 10%) cross between f1 = 3 and 100 and are left out. Comparisons are made with both turnover
  forms. Only the corrected form agrees with the curves.
- **Fig. 7B** (p. 8), read: `fig7b_n1` to `_n4` at f1 = 0.03-30. Points behind the legend and the
  common crossing at f1 = 1 for n = 2 are left out. The y axis has one label. It is calibrated from its
  6 ticks (2, 1, 0.9-0.6), misfit 0.50 / 0.10 px (`q_fig7b_axis`). Runs use the caption set (`fig7b_*`),
  n from the legend, and both turnover forms. The corrected form comes within about 10% at every
  point but below the interval. The printed form is a factor 4 low.
- **Fig. 7C** (p. 8), read: `fig7c_n1` to `_n4`. The four curves cross at f1 = 0.1-0.3 and hide each
  other there, so those points are read only for n = 4. Calibration: x 37, 0.50 / 1.00 px; y 10,
  0.50 / 0.64 px. The copyright watermark over the green curve is light grey and is not in the colour
  masks. Both turnover forms come within about 10% of the read points for this set, the printed one
  slightly closer at low f1, so this panel does not tell the two forms apart.
- **Fig. 8A** (p. 9), read: all 10 curves (`fig8a_*`) at f1 = 0.3-300. Calibration: x 37, 0.50 / 0.79
  px; y 10, 0.50 / 0.55 px. The panel is read by its axis label (AC/Ctotal), not the caption
  (`q_fig8_caption_panels`). The red curves are compared with the 3T3 rows of the Figs. 4/5/8 table,
  and the blue curves with rows 1-5 of the Fig. 6/7a table (`q_fig8_cho_sets`). The two top red
  curves coincide below f1 = 10, and both readings there carry the merged-marker interval.
- **Fig. 8B** (p. 9), read: 8 curves (`fig8b_*`). Calibration: x 37, 0.50 / 0.77 px; y 6, 0.50 / 0.58
  px. The red and blue curves near zero (L < 0.01) lie on the axis and are not read. The two red
  curves at 0.14-0.15 merge above f1 = 100, so their f1 = 300 points are left out or flagged.

## What the figures settle

- `q_turnover_formula_misprint`: Figs. 6 and 7A were computed with the corrected form [CB'][A']
  (`q_fig_turnover_formula_settled`).
- `q_fig3_set_both_colours`: no black curve in Fig. 3 has the black2 (= blue1) shape, so the black
  row is the likely misprint (`q_fig3_curves`).
- `gamma_added` (0.1 nm) and `AT_added` (1) reproduce the Fig. 2 transients and come within a few
  percent of the Fig. 8 curves. This is consistent with them, though not proof (`q_fig2_gamma`).
- New: the Fig. 8 CHO curves are the Fig. 6/7a sets, not the CHO rows of the table labelled for
  Fig. 8 (`q_fig8_cho_sets`), and the Fig. 8 caption has panels A and B the other way round from the
  axes (`q_fig8_caption_panels`).
