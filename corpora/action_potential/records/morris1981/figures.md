# Figures of Morris & Lecar (1981)

All readings are by the record's own code (`figures/`), at 1200 dpi. The method for the computed
traces is in `figures/_lib.py`: axes from the axis lines and their tick marks, with the printed corner
labels on the axis lines; curves are read as runs of ink per column, a solid line followed by
continuity where other ink touches it. The measured records (Figs. 2a, 3a, 3c, 4) and Fig. 3d use
`figures/_meas.py`, the same method with a stricter tick filter (a tick must lie a whole number of
spacings from its axis line, so a trace edge beside the axis or the end of an axis line is not taken
for a tick). Fig. 4 adds `figures/_fig4.py`, which erases the panel frame and its inward ticks and
reads the one trace left. Each reading lists only the x positions the code can read. The others
(near-vertical strokes such as spike flanks, places where a marker or a second curve touches the
line, gaps between dashes) are left out of `at`.

## Read

- **Fig. 2a** (p. 5, measured; one fibre in Ca++-free ASW with K+ perfusate): `fig2a_I480`,
  `fig2a_I960`, `fig2a_I1200`, the bottom, middle and top traces, 12-220 ms (the stimulus runs from
  ~5 to ~225 ms). The caption lists the currents (480, 960, 1200 uA/cm^2) but does not say which trace
  is which; they are assigned by rank, highest plateau to the largest current. Calibration: y axis
  ticks every 10 mV (x axis line at -30), x ticks every 25 ms; misfit 2.0 px in x, 4.0 px in y
  (0.0384 mV/px). Intervals 0.4-2 mV. Data `V_fig2a_*` (measured), validated against the all-K+ model
  `k_system_eq3_ms` with the Fig. 2b parameters at the measured currents (`val_f2a_*`).
- **Fig. 2b** (computed): `fig2b_I25`, `fig2b_I100`, `fig2b_I400` (earlier pass; unchanged), used by
  k_system_eq3 and its variant.
- **Fig. 3a** (p. 6, measured; high-Ca++ ASW, Cs/TEA/EGTA perfusate): the 240 uA/cm^2 (upper) and the
  60 uA/cm^2 (lower) traces, each split at the end of the stimulus (arrowhead at ~225 ms):
  `fig3a_I240` / `fig3a_I60` from 8 to 222.5 ms, and `fig3a_I240_post` / `fig3a_I60_post` from 225
  to 245 ms. The two traces cross once near 225 ms. The code finds the crossing in the image (227 ms)
  and swaps upper and lower after it. The steep rise of the 240 trace (32-38 ms) is not read.
  Calibration misfit 4.4 px in x, 2.4 px in y (0.0378 mV/px). The during-stimulus parts are
  validated against the corrected all-Ca++ model with the Fig. 3b parameters (`val_f3a_*`). The
  post-stimulus parts are measurements only: every model in the record holds I constant.
- **Fig. 3b** (computed): `fig3b_I15`, `fig3b_I25`, `fig3b_I50` (earlier pass; unchanged).
- **Fig. 3c** (p. 6, measured; two 360 uA stimuli of 100 ms, 1 min apart): `fig3c_first` (upper
  trace, first stimulus) and `fig3c_second` (lower trace), 0.5-19.5 s. The fall of the second at
  ~13.5 s is not read. Calibration: y ticks every 5 mV, x ticks every 1 s; misfit 4.0 px in x, 2.7 px
  in y. These are measurements only: the current is given in uA without the fibre's area, and the
  long plateau and its fall need the Ca++ accumulation model of Eq. 8, which is not runnable.
- **Fig. 3d** (p. 6, computed from Eq. 8): `fig3d`, 0.1-4.9 s, except the near-vertical fall at
  ~3.7 s. Calibration: y ticks every 5 mV (x axis line at -35), x ticks every 0.5 s; misfit 2.9 px in
  x, 2.6 px in y. Datum `V_fig3d` (predicted) has no run because Eq. 8 is not runnable as printed
  (q_eq8_not_runnable). It is kept for a later corrected reading of Eq. 8.
- **Fig. 4** (p. 7, measured; thirteen framed panels, one trace each): `fig4ai`, `fig4aii`,
  `fig4aiii`, `fig4bi`, `fig4bii`, `fig4biii`, `fig4biv`, `fig4ci`, `fig4cii`, `fig4ciii`, `fig4civ`,
  `fig4cv`, `fig4cvi`. Calibration from each panel's own frame: the left side carries ticks every
  5 mV (labels 20 ... -40, the bottom side at -40), the bottom side carries ticks every 25 ms
  (civ: 100 ms, cvi: 250 ms) from t = 0 at the left side. Time labels are printed only under aiii, biv
  and each of ci-cvi. The unlabelled panels (ai, aii, bi-biii) share their column's frame and take the
  tick step of the labelled panel below them, but their own tick positions are found in their own
  image. Spike flanks steeper than about 6 line widths per column are not read. Calibration misfit
  is about 3 px in each panel (0.09 mV/px). Intervals have a median of 1-3 mV and run up to ~15 mV
  on steep flanks. Data `V_fig4*` (measured) carry the stimulus current (uA) and, for panel b,
  [Ca++]o as conditions. They are not compared: the currents are whole-fibre currents in uA with no
  area, and the paper gives no model parameters for these fibres. They are recorded for later
  models (oscillation period, amplitude and damping against current and [Ca++]o).
- **Fig. 5a** (p. 10, computed; V,N phase plane of the all-K+ system): the solid nullclines
  `fig5a_I0`, `fig5a_I25`, `fig5a_I100`, `fig5a_I400` (V-dot = 0 for the currents written on the
  curves) and `fig5a_Ninf` (N-dot = 0). The dashed trajectory is not read. Calibration: the frame's
  left side at V = -50 with ticks every 0.2 in N; the bottom side, at N = -0.2, with ticks every
  10 mV (`figures/_fig5a.py`, the Fig. 4 tick options). Each curve is read in segments between its
  crossings, followed from a seed in each segment, 1 mV apart. Intervals are about 0.01 in N.
  Compared with the closed-form nullclines of Eq. 3 and Eq. 2 (`nullclines_eq3`). With the
  caption's VL = 50 none of the four V-nullclines is reproduced; with VL = -50 (Fig. 2b) all four
  are. This settles q_fig5a_VL toward a lost minus sign (new question q_fig5a_nullclines_VL).
  N_inf comes out close. Two points of the I = 0 curve where it meets the frame's bottom side and
  its -30 mV tick (-30, -28 mV) are left out of `at`: the tracker slips onto the frame there.
- **Fig. 6** (computed): `fig6_solid` (earlier pass; unchanged).
- **Fig. 9a** (computed): `fig9a_I100` (earlier pass; unchanged).
- **Fig. 10a, 10b** (computed): `fig10a_control`, `fig10a_dashed`, `fig10b_dashed` (earlier pass;
  unchanged).
- **Fig. 11** (computed): `fig11` (earlier pass; unchanged).
- **Fig. 12b** (computed): `fig12b_boundary` (earlier pass; unchanged). Its tick marks are too short
  to find in the scan, so its closed frame (0 and 20 on both axes, labelled) is the calibration.

## Left out

- **Figs. 5b, 5c, 7, 9b**: phase-plane sketches. In Fig. 5b the M-dot = 0 and V-dot = 0 isoclines
  cross at the marked points, the separatrix is "sketched in approximately", and the dashed isocline
  and dotted trajectory overlap the solid curves near A and B. Fig. 5c's nullclines are drawn for
  degrees of Ca++ accumulation that the caption calls "arbitrarily" chosen and that come from Eq. 8,
  which is not runnable. Figs. 7 and 9b show nullclines with a spiral trajectory wound over them on
  axes without numbered ticks on one side. The model functions behind them (Eqs. 2, 4, 11) are
  tested by the trace, boundary and Fig. 5a readings.
- **Fig. 6, broken (+) line**: the + markers overlap the solid line and each other; only the solid
  line is read.
- **Fig. 8**: the eigenvalue plot has no numbered axes (only the currents written beside the points),
  so it cannot be calibrated.
- **Fig. 9a, traces 200, 400, 475**: dashed and solid lines of similar weight interleave and cross on
  every cycle; only the 100 trace, which lies below the others after 35 ms, is read.
- **Fig. 10c and 10d, dashed lines**: the dashed and solid lines cross on every cycle. Erasing the
  followed solid line leaves fragments of it that the code takes for the dashed line, so neither
  dashed line is read. (`figures/fig10c_dashed.py` and `fig10d_dashed.py` are those trials; no
  reading uses them.)
- **Fig. 12a**: the regions are shaded and cross-hatched, with a hand-sketched dashed boundary; their
  edges cannot be separated from the hatching reliably.
