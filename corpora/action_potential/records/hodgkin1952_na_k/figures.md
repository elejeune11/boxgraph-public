# Figures of hodgkin1952_na_k

Every reading is done by code in `figures/` from a 900 dpi render of the page. Each crop is checked
with `boxgraph figure check`, and the overlays are in `figwork/` (not committed). For each figure
family a sheet drawing all its readings at once (`figwork/sheet_fig3.png`, `_fig4`, `_fig6`, `_fig8`)
was looked at, and every mark sits on its own trace or marker. Values are recorded in the paper's
conventions: V is the displacement from rest, with depolarization negative, and inward current is
positive (inward is drawn upward).

## Read

- **Fig. 1 (p. 3)** and **Fig. 2 (p. 3)**: left out, see below.
- **Fig. 3 a, b, c (p. 5)**: ionic current density against time, axon 20. Three panels, 9 traces
  each: (a) 30 % Na sea water, (b) sea water, (c) 30 % Na after replacing. The readings are
  `fig3{a,b,c}_m<V>` (27), read at t = 0.25 to 4 ms in steps of 0.25 ms. Time comes from each
  panel's axis ticks (0.5 ms grid, 10 ticks, misfit 1.5-1.8 px, about 0.008 ms). Current comes
  from the single 1 mA/cm2 I-beam bar in panel (a), the distance between its end caps, with half
  a cap (3 px) as misfit; the same bar is used for (b) and (c) (q_fig_shared_scale). Each trace's
  zero is its stub drawn before t = 0 (q_trace_zero_stub). Where a stub is detached from its
  trace (the steep traces at large depolarization), the trace is picked up at the tip of the
  stub's leg. Neighbouring traces approach each other at 2-3 ms, for example −72 and −79 mV in (a);
  the sheet confirms each trace was followed along its own curve. Data `d_fig3*`, measured, no
  model in this record predicts them.
- **Fig. 4 a, b, c (p. 5)**: ionic current near the sodium potential, axon 21. Panels: (a) sea
  water, −84 to −112 mV; (b) 10 % Na, −28 to −56 mV; (c) sea water after. The readings are
  `fig4{a,b,c}_m<V>` (12), at t = 0.25 to 4 ms. Each panel has its own scale bar, with 3 ticks
  (0-2, 0-0.4 and 0-2 mA/cm2; misfit 0.2-0.3 px). The time axes misfit by about 1 px. The zero
  is the stub before t = 0. Data `d_fig4*`, measured.
- **Fig. 5 (p. 11)**: left out, see below.
- **Fig. 6 a, b (p. 11)**: potassium current against time. Panel (a) is axon 20 with 7 traces
  (−41 to −127 mV); panel (b) is axon 21 with 8 traces (−14 to −108 mV). The readings are
  `fig6{a,b}_m<V>` (15), at t = 0.5 to 6 ms, or to 4 ms for the traces drawn only to about
  4.5 ms. The 0-2 mA/cm2 bar of panel (a) has 5 evenly spaced ticks (misfit 2.7 px) and is used
  for both panels. The zero is the stub drawn at each label before t = 0. Outward IK is negative.
  Data `d_fig6*`, measured.
- **Fig. 7 (p. 12)**: left out, see below.
- **Fig. 8 a, b (p. 14)**: sodium and potassium conductance against time, axon 20, both panels in
  one crop.
  - (b): `fig8b_m<V>` (7 traces), gK at t = 0.5 to 6 ms, or to 4 ms for −113 and −127 mV. The
    scale bar's 4 ticks are 0-30 mmho/cm2 (misfit 1.0 px, 0.084 mmho/cm2 per px). The zero is the
    stub before t = 0.
  - (a): the traces cross the zero lines of the traces above, so only each trace's peak above its
    own drawn zero line is read: `fig8a_peaks`, plus `fig8a_peak_m99` alone. These use panel (b)'s
    bar. Fig. 9 confirms the shared scale: its axon-20 circles equal the Fig. 8(a) peaks divided by
    Table 2's 22 mmho/cm2 to within 4 % at six V (q_fig_shared_scale).
  - Check against Table 2 (axon 20, at −100 mV, using the −99 mV trace): `cons_f8_t2_gK` gives
    22.0 against 23, close. `cons_f8_t2_gNa` gives 24.6 against 22, not reproduced
    (q_fig8_t2_gNa). Fig. 9 shows the same 1.10 ratio, so this is a difference between the table
    and the figures, not a reading error.
- **Fig. 9 (p. 16)**: peak gNa relative to its value at −100 mV, log ordinate.
  - Calibration: the x ticks (13, 10 mV grid matched to the 0 at the right end) have a misfit of
    4.7 px. The decades are 0.1, 0.01 and 0.001 (the abscissa), with 25 minor ticks, interpolated
    piecewise because the scan stretches the decades unequally; leave-one-out misfit 3.8 px.
  - Markers are classified by the shape of their hole. Read: `fig9_squares` (axon 17, 10
    points), `fig9_circles` (axon 20, 7), `fig9_tri_up` (axon 21, 3) and `fig9_tri_down`
    (axon 21, 1). Markers that touch another marker are left out, because their hole is cut and
    their identity is uncertain. That is most of the cluster at 1.0 and the overlapping triangles
    at −91 and −28 mV. The legend box is excluded.
  - `fig9_dash`: the dashed asymptote, a straight line fitted through 7 dashes, read at −25 to
    −5 mV. Its slope gives an e-fold step of 3.9 mV, which reproduces the printed 4 mV
    (`cmp_efold_na`).
- **Fig. 10 (p. 16)**: peak gK relative to −100 mV, read the same way.
  - Calibration: x misfit 3.5 px; the decades 1.0, 0.1, 0.01 and 0.001 with 24 minor ticks,
    leave-one-out misfit 5.2 px.
  - Read: `fig10_plus` (axon 15, 5 points; plus signs found by their arms, which must end at
    about 30 px), `fig10_squares` (axon 17, 7), `fig10_diamonds` (axon 18, 6), `fig10_circles`
    (axon 20, 5) and `fig10_triangles` (axon 21, 4). The legend gives axon 18 at 22 °C and Table 2
    gives 21 °C (q_axon18_temperature).
  - `fig10_dash`, read at −20 to +5 mV, gives an e-fold step of 5.1 mV, which reproduces the
    printed 5 mV (`cmp_efold_k`).
- **Fig. 11 (p. 18)**: maximum rate of rise of gNa, axon 41.
  - Calibration: x 12 ticks, misfit 5.5 px; left scale 16 ticks, misfit 3.2 px; right scale 5
    ticks, misfit 1.5 px.
  - `fig11_circles` (8 points, left scale). The circles sitting on the abscissa at −30, −20 and
    −10 mV are not read, because their holes are cut.
  - `fig11_crosses` (2 points, right scale): the two lowest circles re-plotted on 100 times the
    scale.
- **Fig. 12 (p. 18)**: maximum rate of rise of gK.
  - `fig12_circles` (axon 17, left scale 0-10, 10 points) and `fig12_triangles` (axon 21, right
    scale 0-20, 10 points). The thick-stroked small triangles leave rounded holes of about 18 px,
    which are classified by being wider at the bottom.
  - Misfits: x 1.1 px, left 3.1 px, right 2.9 px. The two circles on the abscissa are not read.
- **Fig. 13 a, b, c (p. 21)**: test of Eq. 12.
  - The readings of the earlier pass are kept unchanged (crosses, circles, curves A, B and C at
    the circles' V; tick-grid calibration with misfits of 2.2-3.4 px, see `_fig13.py`), with one
    exception: `fig13b_A` no longer asks for −109 and −106 mV, where curve A is dashed and hidden
    under crosses. The validator refused those unreadable points.
  - New readings use the same code at x lists that the compared curves share, leaving out points
    within 3 mV of VNa, where Eq. 12 is 0/0: `fig13a_A_atB`, `fig13b_{A,B,C}_atA`,
    `fig13b_A_atO`, `fig13b_circles_atA` and `fig13c_{A,B,C,circles}_n`.
  - Eq. 12 run on curve A with the caption's VNa, f and temperature (ratio 0.3, 0.1, or 0 for
    sodium-free choline sea water, an added input) reproduces curves B and C in every panel; a
    few points in (c) are close (`cmp_f13*`).
  - Against the measured circles, B is not reproduced (`val_f13*`), as the paper says. C, with
    the authors' f, fits only partly (`fit_f13*`; q_fig13_fit_C).
  - The earlier readings `fig13b_{A,B,C}` and `fig13c_{A,B,C}` are left without data, because the
    `_atA` and `_n` readings replace them for the comparisons. This gives the 6 validator warnings.

## Left out

- **Fig. 1 (p. 3)** and **Fig. 2 (p. 3)**: photographed oscilloscope records, halftone. Fig. 1
  has three records and a 1 kc/s timing wave; Fig. 2 is a grid of records with dotted reference
  lines. At the scan's resolution the trace is about 0.1-0.2 mA/cm2 thick, with no drawn zero
  apart from the dots. The same clamps (axon 21, 8.5 °C) are given as drawn curves in Figs. 4-6
  and as peak values in Fig. 13. They could be read with more effort, and a later pass could add
  them.
- **Fig. 5 (p. 11)**: an illustration of the separation of Eqs. 4-6 at two V, axon 21.
  - In panels (a) and (b) the sea-water and low-sodium curves are drawn on one zero and cross or
    run on top of each other for most of the time, so they cannot be told apart reliably.
  - Panel (c) (IK = I'K) repeats the −56 and −84 mV traces of Fig. 6(b), which are read.
- **Fig. 7 (p. 12)**: a single photographed record (axon 24, choline sea water, −84 mV) with a
  1 mA/cm2 bar and a timing wave. The paper uses it qualitatively, for the early outward hump and
  the maximum at about 0.2 ms. It is left out as a single halftone record whose zero level is not
  marked.

## Open questions settled or raised by the figures

- q_fig13_not_read is answered by q_fig13_read: Eq. 12 is now run and reproduces curves B and C.
- New: q_fig13_fit_C, q_fig_shared_scale, q_fig8_t2_gNa, q_axon18_temperature, q_trace_zero_stub.
