# Figures of novikova2013

All readings are by the record's own code (`figures/`), sharing `_axes.py`: axes are the
longest dark lines of the crop (Fig. 3: the lowest long horizontal line), ticks the short strokes
on them, the labelled ticks the long ones. Every reading was checked on its overlay
(`figwork/<reading id>.png`, not committed).

- **Fig. 1 (p. 2)**: read. `fig1_curve`, the fitted line (Eq. 2) at 10-55 pN; `fig1_points`, the nine
  measured lifetimes of Kong et al. (ref. 12). Left out: the line below 0.05 s, too close to the axis
  to separate from it.
- **Fig. 2 (p. 4)**: read. `fig2_g1_Ns`, the solid grey stable branch (gamma = 1); `fig2_g1_points`,
  `fig2_g01_points`, the blue Gillespie points of both series with their RMSD bars (earlier pass).
  Added now: `fig2_g1_Nu` (dashed grey, Phi = 250-4700) and `fig2_g01_Nu` (dashed black,
  Phi = 300-1300), the unstable branches. Dashes are found as grey/black components of one dash's
  size lying below the topmost ink of their columns; a value is a local quadratic fit to the dash
  centre lines within +-40 px; x misfit 0.15 px (5 ticks), y misfit < 0.01 px (4 ticks); intervals
  +-2-5 N from the line width and the fit scatter. Left out: the solid black branch (gamma = 0.1),
  hidden under the blue points almost everywhere (the points are read instead); the black dashed line
  above Phi = 1300 and both dashed lines below Phi = 250, where they merge with each other or a solid
  line; the points on the axis after detachment (both series overlap there).
- **Fig. 3 (p. 5)**: read (new). `fig3_Ns_1450`, `fig3_Nu_1450`, `fig3_Ns_450`, `fig3_Nu_450`: the
  four horizontal mean-field levels, read once each in a band at t = 25.6-26.2 s where no trajectory
  is drawn (rows with >= 30% ink in the band); x misfit 0.24 px (6 ticks), y misfit 0.20 px (8 ticks),
  intervals +-0.5 N. They are compared with Eq. 6 through `levels_fig3` (the roots of Eq. 6, constant
  in t), which settles the reading part of q_unread_mean_field_curves for Fig. 3. Left out: the
  stochastic trajectories themselves (single random runs).
- **Fig. 4(a) (p. 6)**: left out. U(N) is defined only up to a constant the paper does not fix; the
  barrier of panel (b) carries the same information.
- **Fig. 4(b) (p. 6)**: read. `fig4b`, the barrier Delta U at Phi = 5-180.
- **Fig. 5 (p. 6)**: read. `fig5_solid` (Eq. 12) at 20-140, `fig5_dashed` (Eq. 11) where it is clear of
  the solid line, `fig5_points`, the eleven magenta Gillespie points. Left out: the solid line below 20
  and above 140, where it merges with the dashed line or a point.
- **Fig. 6 (p. 7)**: read. `fig6_solid` (Eq. 12) at 100-1300, `fig6_dashed` (Eq. 11) at 300-1000 and
  1300. Left out: the dashed line below 300 (steep, interleaved with the solid line) and near the
  crossing at 1150.
- **Fig. 7 (p. 7)**: read (new), markers only. `fig7_points` (black discs), `fig7_squares` (blue),
  `fig7_diamonds` (magenta), `fig7_triangles` (green): the computed lifetimes for the four force
  distributions. Markers are colour masks opened with a disk wider than the joining lines; only whole
  markers (area within 0.88-1.15 of the series' median) are read, at their centroid (triangles: at the
  middle of the bounding box, with the centroid offset added to the interval). x: y axis = 0 and the
  1000, 1500 ticks, misfit 0.32 px; y: x axis = 0 and the 10^5, 2 x 10^5 ticks, misfit 2.2 px (0.4% of
  the scale). No model in the record produces them (q_fig7_model); they are recorded for a later
  reconstruction (q_fig7_values). Left out: markers merged with or partly hidden by another (near
  Phi = 40-60 in every series, the diamond near Phi = 150, and the tails lying on the axis), and the joining lines, which do not pass
  through every marker.
- **Fig. 8 (p. 8)**: left out. A drawing.
- **Fig. 9 (p. 8)**: read. `fig9_1fJ`, the solid line at 5-140 kPa (earlier pass). Added now:
  `fig9_7fJ_dashed` and `fig9_13fJ_dotted`. The dashes (about 45 px) and dots (about 15 px) are told
  apart by the size of their pieces; each line's vertical drop is found as a stack of narrow pieces in
  one column (7 fJ at 84.4 kPa, 13 fJ at 34.4 kPa); before the drop a value is a local quadratic fit
  to the pieces' centre lines, past it the line lies on the x axis and is read as 0. x misfit 0.04 px
  (y axis = 0.01 and the 50, 100 ticks); y from the 0.4 and 0.8 ticks (the 0.1 tick is hidden by the
  curves). Intervals are wide (+-0.013-0.017) below 5 kPa, where the lines are steep. The drops fix
  K_CSK/L at about 120 kPa (q_fig9_kcsk_from_drops), which also bears on q_fig9_inputs and
  q_sensor_range. The earlier unused attempts `figures/fig9_7fJ.py` and `fig9_13fJ.py` are kept but
  no reading uses them.
