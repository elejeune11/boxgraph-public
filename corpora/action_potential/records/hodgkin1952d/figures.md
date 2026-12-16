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
- **Figs. 4 and 5** (p. 12): read in the earlier pass (`fig4_alpha_pts`, `fig4_beta_pts`, `fig4_alpha_curve`,
  `fig4_beta_curve`, `fig5_curve`, `fig5_pts`; code `_fig4.py`, `_fig5.py`); kept unchanged.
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
