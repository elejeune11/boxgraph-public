# Figures of sens2013

Every plot with values is read with the record's own reading code (`mode: code`). The shared
code is `figures/_sens.py` (axes, tick strokes, colour masks, curve tracing, markers); each panel
has a calibration file (`_fig2.py`, `_fig3b.py`, `_fig3cd.py`, `_fig4.py`) and each reading a
small file naming the curve or markers. Axes are calibrated from the major tick strokes found on
the axis lines (told apart from minor ticks by their length), matched to the printed labels and
fitted linearly. The misfit is the largest distance of a tick from the fit. All crops are
vector plots rendered at 1200-1800 dpi, so misfits are below half a pixel. Every reading was run
with `boxgraph figure check` and its overlay (`figwork/<id>.png`) inspected: the marks sit on the
intended line or marker.

An earlier pass read no figure (the rendering tools were not available to it); its notes are
replaced by this file. The open question q_figures_not_read is answered by q_figures_read.

- **Fig. 1 (p. 2)**: left out. A sketch of the model, with no values.
- **Fig. 2 (p. 3), main panel, r_on = 2**: read, 1200 dpi. x: ticks 10-40 (4 marks, misfit
  0.20 px); y: ticks 0.1-0.4 (4 marks, misfit 0.15 px).
  - `fig2_eq6`: the blue curve (Eq. 6), read between the dots at 12 positions. Compared with
    `friction_eq6` (cmp_fig2_eq6).
  - `fig2_eq2`: the red curve (Eq. 2), at the same 12 positions. Compared with `friction_eq2`
    (cmp_fig2_eq2).
  - `fig2_sim_mean`: all 11 blue dots, the simulation means of note [22], at v/v_beta = 0.5, 1,
    2.5, 5, 10, 15, 20, 25, 30, 40, 50 (origin run). Every drawn thing is opened with a disk, so
    lines crossing a dot do not move its centroid. Compared with Eq. 6 (cmp_fig2_sim_eq6,
    validation) and Eq. 2 (cmp_fig2_sim_eq2, approximation). Not the corpus's own simulation:
    note [22] lacks the units to rebuild it (q_sim_ref22).
  - `fig2_sim_std`: all 11 black squares (standard deviation of the force, origin run). The
    squares at 0.5 and 1 overlap each other; each is placed by its visible edges and the 36 px
    side of the free squares. No model predicts them. What the label std(f/f*) means is
    q_fig2_std_label.
  - The dotted vertical line at v* is not read: it is a single x position, not a y value.
- **Fig. 2 (p. 3), insets (A), (B), (C)**: left out. Single stochastic force-time traces with
  unlabelled time axes.
- **Fig. 3(a) (p. 4)**: left out. A sketch.
- **Fig. 3(b) (p. 4)**: read, 1200 dpi. x: ticks 40, 80, 120 (3 marks, misfit 0.17 px);
  y: ticks 0.03, 0.06, 0.09 (3 marks, misfit 0.33 px).
  - `fig3b_ron5` (olive), `fig3b_ron1` (purple-red), `fig3b_ron01` (blue): the stability
    boundaries. Each is compared with `stability_eq8` at its r_on (cmp_fig3b_*). Positions where
    the lines meet the axis, or cross each other near v0/v_beta ~ 17, are not read.
  - `fig3b_dots`: the two dots for the traces of Fig. 3(c), at v0/v_beta about 14 (stable) and
    17.3 (unstable), both at K/(N k_b) 0.050 (origin reported). No v0 is printed for them, so
    they are recorded but not used as run inputs (q_fig3c_inputs).
  - The black dot marking v* on the axis is not read, for the same reason as Fig. 2's v* line.
- **Fig. 3(c) (p. 4)**: read in part, 1800 dpi. x: ticks 5-20 (4 marks, misfit 0.00 px);
  y: ticks 0.2-0.8 (4 marks, misfit 0.30 px).
  - `fig3c_stable`: the plateau of the purple-red (stable) trace, at k_off^0 t = 14-19.5.
  - `fig3c_mean`: the dashed blue line, the average force in the stick-slip regime, found as
    the densest row band of the blue mask.
  - Neither is compared, because their v0 is given only by the Fig. 3(b) dots
    (q_fig3c_inputs).
  - The blue sawtooth and the early ringing of the stable trace are left out. They are single
    deterministic trajectories from an unstated initial state, and their steep flanks give no
    stable value at a fixed time.
- **Fig. 3(d) (p. 4), r_on = 5**: read, 1800 dpi. x: ticks 50-250 (5 marks, misfit 0.00 px);
  y: ticks 0.2-0.8 (4 marks, misfit 0.00 px). Each line is cut into segments at its dots.
  - Stable segments, compared with the stationary point of Eq. 7, `soft_puller_stationary`
    (Eq. 2 with v = v0), as the caption says they follow Eq. 2: `fig3d_eq2` (the thin blue
    Eq. 2 line where uncovered), `fig3d_K008_stable` (black, right of the upper dot),
    `fig3d_K005_low` (red, left of the lower dot) and `fig3d_K005_high` (red, right of the upper
    dot).
  - `fig3d_dots_K008` and `fig3d_dots_K005`: the four large dots that end the stick-slip
    ranges, compared on their y with the same model.
  - Stick-slip segments: `fig3d_K008_unstable` (black) and `fig3d_K005_unstable` (red), the
    time-averaged force. Compared with `eq7_mean_force`, a numerical integration of Eq. 7. Its
    settings are the reader's (q_eq7_numerics), refined in refinements.yaml.
  - The steep drop of the red line near v0/v_beta = 16-20 is not read: it is nearly vertical.
- **Fig. 4 (p. 5), top**: left out. A sketch.
- **Fig. 4 (p. 5), bottom, r_on = 5**: read, 1500 dpi. x: the y axis (label 0) and ticks 1, 2,
  3 (4 marks, misfit 0.40 px); y: ticks 0.4 and 0.8, the only two, so the misfit cannot be
  measured. As a check, the fit puts y = 0 exactly on the x axis row, where the curves start.
  - `fig4_v1` (purple-red, v0 = v*), `fig4_v5` (olive, 5v*) and `fig4_v02` (blue, v*/5):
    compared with `substrate_friction`, which is Eq. 2 at v~0' = v~0 Ea/(k_b + Ea), with v* from
    Eq. 4 (cmp_fig4_*). Positions near the crossing of the olive and purple-red lines
    (Ea/k_b ~ 0.8) are not read.
  - `fig4_dashed`: the unlabelled dashed line near 0.8, compared with F_max/(N f*) = W(r_on/e)
    of Eq. 4 (`fmax_normalized_eq4`, cmp_fig4_fmax). The olive line's maximum touches it, as the
    text says (maximum equal to F_max when v0 > v*).
