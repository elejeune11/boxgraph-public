# Figures of Dembo et al. 1988: figure pass (2026-11-26)

Every reading is made by the record's own code in `figures/`, run by the build on the page region rendered at
the reading's dpi. Shared code: `_lib.py` (axis and tick finding, which follows a scan's slightly tilted lines and
ticks split from their axis; curve tracing; marker cores), `_fig789.py` (Figs. 7-9), `_timecourse.py`
(Figs. 2-4), `_profile.py` (Figs. 5-6). Calibration everywhere: ticks are found in the image and matched to the
printed labels; a straight line is fitted and its largest misfit (reported in each value's note) widens every
interval. Overlays checked: `figwork/<reading id>.png`.

- **Fig. 1 (p. 4)**: left out. A drawing of the peel geometry, no values.
- **Fig. 2 (p. 14), main panel**: read. `fig2_T05`: the T_fx = 0.5 pair (both contact thresholds, merged) at
  t = 1.6-1.8, the only ink between y = -7.5 and -6.0; `fig2_T1`: the T_fx = 1 pair at t = 2.8-3.6. y labels 0
  to -10, x labels 0.5-3.5. Value: middle of the merged group of ink; interval: the group's whole extent
  (curves and symbols). Eq. 34 (via `vpl_eq34_steady_in_time`, Eq. 34 unchanged as a function of time in the
  steady state) reproduces the T_fx = 0.5 plateau (-6.56 against about -6.7). The T_fx = 1 curve is still
  rising slowly at the end of the plot (about -0.12), short of its steady state (exactly 0 by Eq. 34, which
  `cmp_eq34_zero_at_tcrit` checks), so it is recorded but not compared.
- **Fig. 2 (p. 14), insert (T_fx = 2)**: read, `fig2_T2`, at t = 30, 35, 40 (both thresholds merged), y labels
  0-2, x labels 10-40. Eq. 34 gives 2.61 against about 2.33: not reproduced, 12% (`q_eq34_fig2_T2`).
- **Fig. 3 (p. 15), main panel and insert (catch-bonds)**: read, `fig3_T05` (plateau about -5.8, the only ink
  between y = -6.2 and -5.2, clear of the curve label and of the insert), `fig3_T1` (t = 7.25-7.75, about 0),
  `fig3_T2` (insert, t = 16-18.5, 0.000 within about 0.002). Not compared: Eq. 34 is not meant for catch-bonds
  (`q_eq34_catch_scope`). The insert's reading supports the caption's statement that the steady peeling
  velocity of catch-bonds above the critical tension is zero.
- **Fig. 4 (p. 16)**: insert read, `fig4_steady`: both curves together at t = 21-24 (after the damped
  oscillations), y labels 3.8, 3.9 and 4.0 (the last level with the insert's top line), x labels 15 and 20.
  Eq. 34 gives 3.85 against about 3.88: reproduced. The main panel (lag phase and overshoot) is not read: the
  transient feeds no model here and its plateau is read more precisely in the insert.
- **Fig. 5(a-c) (pp. 17-18)** and **Fig. 6 (p. 18)**: read, three readings per panel, `fig5a_Y`, `fig5a_T`,
  `fig5a_Ab`, ... `fig6_Ab`: the filled squares (Y hat), circles (T hat) and triangles (A_b hat) on the
  steady-state profiles against arc length; x labels 10-90, y labels 0-3 (3, 2, 1 in Fig. 5(b), whose 0 tick is
  hidden under symbols). Each symbol's kind is told by its overlap with an ideal square, disk and triangle
  (`_profile.py`); a symbol overlapping another, or not clearly of one kind, is left out, so each reading holds
  a subset of the plotted symbols (most are lost where the Y and T curves run together near zero beyond
  s = 50). Fig. 6 insert read, `fig6_ins_Ab` (triangles only; its curve label left out by place; two triangles
  merged with the insert's bottom line are not found). Origin predicted (the full model, not runnable here); no
  model in the record produces these profiles, so they are not compared.
- **Fig. 7(a) (p. 21)**: read. Curves `fig7a_eq34_K0001/K001/K01/K1`: the k-th line from the top at
  T = 1.7, 2.7, 3.5, 4.5 (2.7, not 2.5, where a stray label "1" crosses), taken only where the expected number
  of lines is found; identified with K_eq by the symbols each passes through. Symbols `fig7a_num_*` (squares,
  circles at T = 2, 3, 4; triangles and plus signs at T = 3, 4, where they stand apart): steep strokes left
  after removing line-width runs in a band at each tick, counted top to bottom. y labels 40, 0, -40, -80; x
  labels 1-4. All curves reproduce Eq. 34; symbols agree with it (plus signs: close).
- **Fig. 7(b)**: read only the top curve (K_eq = 1, `fig7b_eq34_K1`, reproduced). Left out: the curves for
  K_eq = 10, 100, 1000 (they run together within a line width above T = 2) and the symbols (crosses, diamonds,
  inverted triangles overlap at every tension).
- **Fig. 8(a)**: read the two upper curves (K_eq = 0.001, 0.01; reproduced) and their squares and circles at
  T = 2, 3, 4. Left out: the K_eq = 0.1 and 1 curves (they cross near T = 4 and cannot be told apart by their
  merged symbols) and the triangles and plus signs (merged). Squares and circles lie 12-22% above Eq. 34:
  not reproduced (`q_fig8a_agreement`).
- **Fig. 8(b)**: read all four curves (K_eq = 1000 only to T = 3.5, where it leaves the frame) and the symbols
  at T = 2 (four) and 3, 4 (three: the inverted triangle is off scale). All reproduced. The curves settle the
  caption's peel angle: they reproduce with 4/5 pi and would not with 1/2 pi (`q_fig8_theta_from_curves`, on
  `q_theta_fig8`).
- **Fig. 9(a), 9(b) (p. 22)**: read all curves and the symbols where they stand apart (as listed in each
  reading's code). All curves reproduce Eq. 34 computed with the two printed terms of Q3: whatever
  O[(F_kappa T)^2] remainder the authors may have used (`q_q3_remainder`) is below the reading's precision
  (about 1-2%) up to T = 4.5. Symbols agree (plus signs of 9(b): close).
- **Insets of Figs. 7-9 (T = 0.6-1.5)**: not read in this pass. They replot, on an expanded scale, the
  numerical symbols near the critical tension, where the four curves cross at T = 1 and the symbols crowd
  within a few symbol widths of each other; the same computations away from T = 1 are read in the main panels.
  A later pass could read the separated symbols at T = 1.2-1.4 and 0.7-0.8.
- **Fig. 10 (p. 24)**: read. `fig10_data`: all 36 measured points (Atherton & Born 1973; filled dots, centres
  from the dots' cores, overlapping dots split; no error bars drawn); `fig10_fit`: the fitted Eq. 36 curve,
  traced, at 11 blood velocities. y labels 20, 40, 60; x labels 800-3200. Eq. 36 with the printed p0, p1, p2
  reproduces the drawn curve (within the rounding of p1 = 18); against the data (`fit_quality`) all points but
  the one nearest p0 (308 um/s, measured 11, Eq. 36 1.6) are within their reading.
