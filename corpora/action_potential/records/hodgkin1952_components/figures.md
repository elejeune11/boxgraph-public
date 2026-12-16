# Figures of hodgkin1952_components

Every panel with values was read by the record's own code (`figures/*.py`, `mode: code`), each
calibrated from marks found in the rendered crop, and checked on its overlay
(`figwork/<reading id>.png`). Most figures in this paper are tracings without axes. Their
calibration is: time from the drawn time bar (or row of dots) and its ticks, matched to the
printed labels; current or conductance from each record's own scale bar (the distance between
the centres of its end caps); and zero from the short flat stroke drawn before t = 0. "Misfit"
is the largest residual of the tick fit; intervals add the line width, the cap thickness and
the scatter of the zero stroke. Inward current is upward (Fig. 1 legend) except in Fig. 13.

The readings of Figs. 4-10 and 12-14 come from an earlier pass and are kept unchanged. This pass
added Figs. 1, 2, 3 and 10 A/C, and the subset `fig5_upper_after`.

## Read

- **Fig. 1 A, B, C, A\*, B\*** (p. 2; axon 25, 5 degC; 41 mV, maintained or cut at 0.85 msec).
  Readings `fig1_A`, `fig1_B_during`, `fig1_B_after`, `fig1_C_before`, `fig1_C_after`,
  `fig1_star_rise` (the solid rise common to A\* and B\*), `fig1_Bstar_tail`, `fig1_Astar` and
  `fig1_Astar_late` (the dashed A\*, chord-interpolated across gaps between dashes, and traced
  again from its last dash after it crosses B\* near 3.7 msec). Time comes from the bottom bar
  with 5 ticks (0-4 msec, misfit 1.6 px of about 656 px/msec). Each record has its own bar:
  1 mA/cm2 (A, B, A\*/B\*) or 0.5 mA/cm2 (C, whose bar already includes its 90% greater gain).
  Typical interval ±0.02 to 0.04 mA/cm2. B\* at 0.95 msec is left out because it crosses A\*
  there. Checks:
  - `cmp_fig1_A_085`: the text's 1.4 mA/cm2 at 0.85 msec. A reads 1.46: close.
  - A\* and B\* recomputed as A − C and B − C, as the legend says. `cmp_fig1_Astar` and
    `cmp_fig1_Bstar_rise` are reproduced; `cmp_fig1_Bstar_tail`, `cmp_fig1_Astar_rise` and
    `cmp_fig1_Astar_late` are close.
  - `cmp_fig1_tau_Bstar`: one exponential to zero, fitted to B\* from 1.0 to 2.0 msec, gives
    0.276 msec against the printed 0.27: close. On the uncorrected B (`cmp_fig1_tau_B`) it
    gives 0.29: not reproduced. The fit window is an added choice (`q_fig1_tau_window`).
- **Fig. 2 A-G** (p. 3; axon 41, 3.5 degC; 97.5 mV for 0.05-2.6 msec).
  - `fig2_tail_tops`: the top of the drawn tail of records C-G. Each top is the highest ink of
    the stroke, lowered by half the line width. Their times (0.19, 0.35, 0.93, 1.71, 2.67 msec)
    fall at the printed pulse durations.
  - Tails `fig2_C_tail` to `fig2_G_tail`, and the current during the pulse in E, F and G
    (`fig2_E_during`, `fig2_F_during`, `fig2_G_during`).
  - Calibration: the time axis is a row of dots 0.25 msec apart. The five digits 0-4 are
    matched to the dots above them, and a line is fitted through those five dots (misfit
    14.4 px = 0.017 msec, because the dots are hand-spaced). One 2 mA/cm2 bar serves all
    records (legend).
  - A and B show no separate tail and are not read.
  - The text's "maximum at 0.5 msec" and "time constant of about 1.4 msec" are approximate and
    get no verdict.
  - Fig. 5 recomputed from the C and D tails by Eq. 1 (÷117 mV; `cmp_fig5_lower_from_fig2C`,
    `cmp_fig5_upper_from_fig2D`, with `align_x` up to 0.02 msec for the dot misfit) has the
    same shape but lies lower. See `q_fig5_vs_fig2`.
- **Fig. 3 A, B** (p. 4; axon 25, 5 degC; 110 mV for 0.28 msec). Readings `fig3_A_during`,
  `fig3_A_after` (the inward tail in sea water), `fig3_B_during` (outward current in choline)
  and `fig3_B_after`. Time comes from the bar with 9 ticks, 0.1 msec apart (labels 0-0.8 under
  every second tick; misfit 5.9 px of about 370 px per 0.1 msec). Each record has its own
  2 mA/cm2 bar; they are drawn at different lengths (432 and 558 px), and each is used for its
  own record. No model in the record predicts these traces. They are measurements for later
  papers (sodium tail at V_Na, and its absence in choline).
- **Fig. 4 alpha-delta, A-D** (p. 6): `fig4_*` (earlier pass). Trace tracings with per-row
  scale bars. gamma, delta, C and D were recomputed from alpha/beta/A/B (`cmp_fig4_*`).
- **Fig. 5** (p. 6): `fig5_common`, `fig5_upper`, `fig5_lower` (earlier pass; open circles,
  y axis 0-40 mmho/cm2, time bar 0-0.6 msec). Added `fig5_upper_after`: the same circles of
  the upper curve, keeping only those right of its highest circle (after repolarization at
  0.32 msec), so that they can be compared with the D tail of Fig. 2.
- **Fig. 6** (p. 7): `fig6_A_circles`, `fig6_A_dots`, `fig6_alpha_crosses`, `fig6_A_line`,
  `fig6_alpha_low` (earlier pass; crossing axes, 10 mV and 0.1 mA/cm2 ticks). The intersections
  at -29 and -106 mV are reproduced.
- **Fig. 7** (p. 9): `fig7_A_circles`, `fig7_choline_crosses`, `fig7_A_line`, `fig7_D_line`,
  `fig7_B_curve`, `fig7_C_curve` (earlier pass). B and C are reproduced from A by the
  independence principle. The choline crosses are validated (`val_fig7_C_crosses`: 9 of 15).
- **Fig. 8 A-F, alpha-zeta** (p. 11): `fig8_*` (earlier pass). The conductances are reproduced
  from the currents ÷ (V + 100 mV).
- **Fig. 9** (p. 12): `fig9_axon25_41`, `fig9_axon25_110`, `fig9_axon31_29`, `fig9_axon31_100`
  (earlier pass; four marker kinds).
- **Fig. 10 A, C** (p. 13; axon 17, 6 degC): `fig10A_tops` (six tails) and `fig10C_tops` (five
  tails). These are the tops of the tails of inward current standing clear of the envelope.
  Time comes from the B and D time bars under each half (0-3 msec), which the legend puts on
  the same scale. Current comes from each panel's own 1 mA/cm2 bar (926 and 494 px). The
  earliest tails (two in A, one in C) merge with the rising envelope and the pulse-end marks,
  so they are not read. Divided by 112 mV, every tail read reproduces its circle in B and D
  (`cmp_fig10B_from_tops`, `cmp_fig10D_from_tops`; 6/6 and 5/5 per value; the circles without
  a tail top set the overall verdict). See `q_fig10_tops`.
  The envelope (continuous curve) of A and C is not read on its own. It crosses every tail and
  pulse-end mark, and the conductance curves of B and D derived from it are read.
- **Fig. 10 B, D** (p. 13): `fig10B_circles`, `fig10B_curve`, `fig10D_circles`, `fig10D_curve`
  (earlier pass).
- **Fig. 12** (p. 17): `fig12_A_circles`, `fig12_A_dots`, `fig12_alpha_crosses`,
  `fig12_A_line`, `fig12_alpha_curve` (earlier pass). The +13 mV crossing and Eq. 2 currents
  are reproduced.
- **Fig. 13 A, B** (p. 17): `fig13_A_curve`, `fig13_B_curve` (earlier pass). B is recomputed
  from A by the legend's equation (`cmp_fig13_gk`; see `q_fig13_tail`).
- **Fig. 14** (p. 20): `fig14_axon23`, `fig14_axon24`, `fig14_axon26`, `fig14_axon28` (earlier
  pass).

## Left out

- **Fig. 1 a, b, c** (left column): drawings of the applied potential steps, with no values
  beyond the printed -41, 0 and +41 mV.
- **Fig. 1 C after 0.85 msec, the transient itself**: a capacity spike a few line widths wide.
  The record is read before the step and after the transient (`fig1_C_before`,
  `fig1_C_after`).
- **Fig. 2 A, B**: their tails are not separable from the step (B shows only a notch). The
  short slanted strokes of C and D during the pulse are each one stroke too short to read.
- **Fig. 3 C**: the capacity record in choline for an increase of 110 mV. It has no scale bar
  of its own, and the legend does not say that B's bar applies, so it has no calibration. The
  text's claim that the surges of B and C are "almost perfectly symmetrical" is left
  unchecked for that reason.
- **Fig. 6 inset**: a drawing of the double step, with no values.
- **Fig. 10 A, C, the two or three earliest tails and the envelope**: see above.
- **Fig. 11 A-G, a-e**: small photographic oscillograph records (with calibration sine waves)
  of axon 26 in choline. The dots in a-e (ionic current after correcting for capacity current)
  are the instantaneous currents that the paper itself plots in Fig. 12 (line A), which is
  read. The traces are too small and too thick to read independently.
