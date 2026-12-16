# Figures of FitzHugh 1961: what was read and what was left out

Every reading is made by the record's own code in `figures/`, run on the page as the build
renders it. Axes are calibrated from tick stubs found in the image and matched to the printed
labels; the misfit (largest distance of a tick from the fitted scale, at the reading's dpi) is
added to every interval. Curves are followed column by column from a seed found in the image.
Columns where another line crosses or merges with the curve are not read. The paper prints no
measurements: every figure is a computed (model) result, so every comparison is a reproduction.

## Read

- **Fig. 1** (BVP phase plane, z = 0; third pass, 900 dpi):
  - `fig1_ynull`: the broken straight y nullcline, read dash by dash with `_dashline.py`. That
    helper fits a straight line to the accepted dashes and reads each value from its own dash.
    It reads x = -0.2 to 1.3, leaving out x = 1.2 and 1.4 near P, where the line merges with
    other curves.
  - `fig1_xnull`: the dashes of the x nullcline around its left knee, x = -1.35 to -0.8. It
    leaves out -1.05 to -1.0 (a gap between dashes) and x = -1.4 and -0.75, where trajectories
    cross.
  - Calibration: the y labels 1, 0, -1 and the x labels -1, 0, 1, 2, with -2 under the y axis.
    Misfit x 3.6 px, y 0.5 px.
  - Compared with Eqs. 4 and 5 (`cmp_fig1_ynull`, `cmp_fig1_xnull`).
- **Fig. 2, middle** (`fig2_bvp_train`, first pass, 600 dpi): the BVP train for z = -0.4, x
  against t, read every 5 t units. Calibrated from the 2/0/-2 ticks of its own axis and the
  0-400 time ticks. Near-vertical strokes are not read. See `q_fig2_sign` and `q_fig2_time`.
- **Fig. 3** (`fig3_ynull`, `fig3_xnull`, second pass, 900 dpi): the straight y nullcline and the
  middle branch of the x nullcline for z = -0.128, on their dashes.
- **Fig. 4** (`fig4_ynull`, `fig4_xnull`, second pass): the same for z = 0.
- **Fig. 5** (`fig5_cycle_top`, `fig5_xnull`, `fig5_ynull`, second pass): the upper branch of the
  stable limit cycle C for z = -0.4, and the nullclines near the left knee.
- **Fig. 6, left** (`fig6l_path`, third pass, 900 dpi): the (n, h) path of the action potential.
  - Its outgoing and returning branches lie within a few line widths of each other and cross,
    so the loop is read as one band: runs closer than 60 px are joined, and each interval covers
    both branches.
  - Calibration: the h labels 1.0 and 0.5, with h = 0 at the corner; the n labels 0.5 and 1.0,
    with n = 0 at the h axis. Misfit x 1.5 px, y 2.0 px.
  - It reads n = 0.36 to 0.76. Left out: n = 0.34 and 0.46 (the line h + n = 0.85 and a broken
    projection line merge with the band), 0.32 and 0.72 (arrowheads), and 0.66 to 0.70 (a
    projection line).
  - Compared with the HH path after the added shock (`hh_nh_path`, `cmp_fig6l_path`).
  - n = 0.30 is not compared: the drawn path runs beyond rest to about n = 0.27, but the HH
    equations at 6.3 degC never fall below n = 0.31. This bears on the unstated temperature
    (`q_hh_unstated`, `T_hh_added`): see the new question `q_fig6l_recovery`.
  - The printed statement "within 0.1 of h + n = 0.85" stays checked by `cmp_hn_line`.
- **Fig. 6, right** (third pass, 900 dpi): the (V, m) reduced HH phase plane (6.3 degC, I = 0).
  - The scan is a halftone with light-gray lines, so ink is gray < 175 here (`_fig6r.py`).
  - Calibration: the m scale runs from the axis row (m = 0) to the stub labelled 1. Its four
    unlabelled stubs fall at fifths (misfit 2.6 px). The V scale runs from the stub labelled
    -100 to the m axis (V = 0, label "0" under it). Its unlabelled stubs fall at -60, -20 and
    +20 mV (misfit 1.9 px).
  - `fig6r_mnull`: the m nullcline, V = -75 to -35 mV. Left of -75 it merges with the
    horizontal line from C at m = 1. Right of -35 it falls steeply and the column tracker loses
    it to the broken projection lines.
  - `fig6r_vnull`: the lower, gently falling part of the V nullcline, V = -100 to -20 mV.
    Left out: -95 (gap), -70 (a projection line crosses) and > -20 (near A and B, where many
    lines meet).
  - Compared with m_inf(V) and with the V nullcline of the reduced system (h and n at rest), in
    `hh_vm_nullcline`.
- **Fig. 7** (`fig7_top`, third pass, 900 dpi): the upper branch (ABSOLUTELY REFRACTORY) of the
  outermost impulse path in the HH (u, w) state diagram, u = -130 to 0.
  - Calibration: the w labels 0.2, 0, -0.2 (the 0.4 tick is not found as a stub) and the u
    labels -100, -50, 0, with -150 at the w axis. Misfit x 4.3 px, y 1.2 px.
  - Compared with the HH path after the added shock (`hh_uw_shock_path`). The upper branch is
    the same for every suprathreshold shock to within 0.001.
- **Fig. 8** (`fig8_top`, `fig8_low_235`, `fig8_low_24`, second pass): the upper branch shared by
  the -2.35 and -2.4 paths, and the lower branch of each.
- **Fig. 9** (`fig9_top`, third pass, 900 dpi): the upper branch of the anodal-break impulse
  after the +5 uA/cm2 pulse, u = -130 to 0.
  - Calibration: the w labels 0.2, 0, -0.2 and the u labels -100, -50, -150 at the w axis.
    Misfit x 0.7 px, y 1.0 px.
  - Compared with `hh_uw_pulse_path`. The pulse duration is not printed: it is added as
    `tp_fig9_added` = 20 ms, with 10 and 50 as alternatives. The branch moves by < 0.002 in w
    over 5-100 ms.
- **Fig. 10** (`fig10_cycle_top`, `fig10_cycle_low`, `fig10_path_low`, second pass): the HH limit
  cycle for I = -10 uA/cm2 (both branches) and the lower branch of the first impulse from rest.
- **Fig. 11** (second pass): all four panels.
  - Above left: `fig11_zx_reduced`, `fig11_zx_complete`.
  - Above right: `fig11_xclamp`, compared with the printed x-clamp solution and with its
    corrected variant (`q_xclamp_y`).
  - Below left: `fig11_iv_reduced`, `fig11_iv_complete`.
  - Below right: `fig11_vclamp`.
  - The clamp levels x2 and V2 are marked on the figure only, and are added (`x2_added`,
    `V2_added`).
- **Fig. 12** (`fig12_I5` ... `fig12_I400`, first pass, 600 dpi): the six HH voltage traces for
  steps of -5 to -400 uA/cm2, read every 1 ms. One voltage scale bar (-100 to 0 mV) is drawn,
  beside the top trace, and is used for all six. Each trace's V = 0 is where it starts at t = 0.
  See `q_fig12_5`.

## Left out

- **Fig. 1, trajectories and the rest of the x nullcline:** the trajectories start from
  instantaneous shocks whose sizes are not given. The middle and right branches of the x
  nullcline are drawn on top of the separatrix and of the refractory trajectory, so they cannot
  be told apart from them.
- **Fig. 2, top** (BVP single impulse and subthreshold response at z = 0): the size of the
  instantaneous shock is not given, and the trace shares the time-axis question (`q_fig2_time`).
- **Fig. 2, bottom** (van der Pol, a = b = z = 0): the initial condition is not given, and the
  trace shares `q_fig2_time`.
- **Figs. 3-5 and 8-10, the remaining trajectories:** paths from unstated shocks, and the small
  spirals around the resting point (Fig. 8, -2.2 and -2.3; Fig. 9's return loop), drawn within
  line widths of each other.
- **Fig. 6, right, trajectories:** they come from FitzHugh 1960 ("modified") with unstated
  initial conditions. The thick broken lines are projection lines (u = const), drawings with
  no values.
- **Fig. 7, the inner paths and lower branches:** they start from shocks of unstated size on the
  dotted line; only their shared upper branch is shock-independent.
