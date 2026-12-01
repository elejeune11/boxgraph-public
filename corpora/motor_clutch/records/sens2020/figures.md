# Figures of sens2020: what was read and what was left out

All plots in this paper are model output (it reports no measurements of its own). Every reading below is
`mode: code` (shared code in `figures/_sens.py`): the gray axis lines are found as the longest gray runs,
the tick marks as short strokes standing on them, the longer (major) ticks are matched to the printed labels,
and, where the tick spacing puts 0 at the crossing of the axes (checked to within 1 px), the crossing is
added as a mark. Curves are picked by colour and followed column by column from a start point near the
curve wanted. Dots are found by eroding the mask with a disc wider than the joining line. Misfit is the
largest distance of a calibration mark from the fitted axis. Each overlay (`figwork/<id>.png`) was checked:
the marks sit on the intended curve or dot. Verdicts are those of the build.

## Main text

- **Fig. 1** (p. 2): a sketch. Left out: no values.
- **Fig. 2A** (p. 3): read. `fig2a_k0` (black line, k_sigma -> 0), `fig2a_k1`, `fig2a_k5`, `fig2a_k10` (gray lines,
  lowest to highest). x: 5 major ticks (5-25), misfit 0.0 px; y: 4 major ticks (500-200), misfit 0.3 px. Compared
  with `stick_slip_boundary_eq6` (Eq. 6 / S10 minimised over r_p): all reproduced.
- **Fig. 2B** (p. 3): read. `fig2b_a450` (black, alpha_1 bar = 450) and `fig2b_a150` (gray, 150), r_on = 5. Two labelled
  ticks per axis plus the axis crossing (0); misfit 0.33 px (x) and 0.26 px (y). Readings avoid the dashed
  construction lines, the dots and the labels. Compared with `force_velocity_curve_eq3`: reproduced.
- **Fig. 2C, 2D** (p. 3): single time courses L(t) of viscoelastic protrusions and an inset trajectory. Left out:
  single trajectories (q_fig2c_rp says why their parameters cannot be checked either).
- **Fig. 3A** (p. 4): left out. The panel is an embedded raster image with shaded regions under the lines. Its
  thick black boundary (k_sigma -> 0) is the same v_slip / v_stick pair read precisely in Fig. S5c. The red k_sigma = 10
  boundaries and the steady-crawling / bipedal limits come from Eq. S19 numerics, which the record does not model.
- **Fig. 3B, top left** (p. 4): read. `fig3b_AC`, the solid curve v_cell(v_p), r_on = 10, alpha_1 bar = 500. x 4 marks
  misfit 0.3 px; y 4 marks misfit 1.1 px. Compared with `steady_crawling_eq7` (branch A-C): reproduced. The gray
  dots (bipedal motion, from simulations) and the dashed unstable branches are not read. The other panels of 3B,
  and 3C-D, are kymographs, a sketch and a single noisy trajectory: left out.
- **Fig. 4A, 4C** (p. 5): a sketch and kymographs. Left out.
- **Fig. 4B** (p. 5): left out. The stability boundaries come from the numerical linear stability analysis of Eq. S30,
  and the record has no model of it. The axes are normalised by the Eq. 10 limits, which are compared from the
  caption already (kinf_fig4, zinf_fig4).
- **Fig. 5A-C** (p. 6): a sketch and front profiles at successive times. Left out: single trajectories.
- **Fig. 5D** (p. 6): read. `fig5d_vfront`: the 22 dots, v_front bar against the axis labelled sigma_m bar. x: 4 major ticks,
  misfit 0.15 px; y: the 0 tick is under the x axis, so every major tick is numbered from the x axis line, giving
  6 marks with misfit 0.16 px. No model in the record produces them (PDE Eq. 11; q_vfront_figures_model). The
  reading locates the transition at 541.5 ± 0.6, inside the force window 516-599 of Eq. 3. This supports
  q_fig5_sigma_m (the axis is 2 sigma_m bar), and gives |v_front bar| ≈ 3.6 at 2 × 285 = 570, which bears on
  q_vfront_sigma_m_reading (see q_fig5d_axis).

## SI Appendix

- **Fig. S1(a)** (p. 13): read. `figS1a_bc0`, the black beta_c = 0 line, which the caption says is Fig. 2A's boundary.
  x 5 marks, misfit 0.20 px; y 5 marks, misfit 0.20 px. The magenta dot hides the line at r_on = 10, so it is read at
  8 and 12. Reproduced by `stick_slip_boundary_eq6` with k_sigma -> 0. The catch-bond lines (beta_c = 0.2, 1, 5) are
  left out: the catch-bond law (Eqs. S4-S6) is not modelled in the record.
- **Fig. S1(b)** (p. 13): left out. Its parameters are those of the pink dot in (a) (alpha_1 bar ≈ 222 at r_on = 10), which
  are not printed, and three of its curves need the catch-bond law.
- **Fig. S2(a)** (p. 14): read. `figS2a_k0` (black, Eq. S3), `figS2a_k1` (blue), `figS2a_k40` (red). x 6 marks, misfit
  0.3 px; y 4 marks (with the crossing at 0), misfit 0.0 px. All reproduced by `stick_slip_boundary_eq6`.
- **Fig. S2(b), (c)** (p. 14): a phase-space trajectory and a time course. Left out: single trajectories.
- **Fig. S2(d)** (p. 14): read. `figS2d_ks`, `figS2d_a1`, `figS2d_vp`: the blue dots of the three panels. Axes have 5-7
  marks each, misfit at most 0.48 px. Overlapping dots are not read: two at k_sigma bar ≈ 0.1, four at
  alpha_1 bar < 330, and six crowded near v_p bar = 100. Compared with a simulation of Eq. S7 (`oscillation_period_s7`,
  `oscillation_period_s7_vp`; numerics in q_figS2d_numerics, refinements settle). The periods against alpha_1 bar and
  v_p bar are reproduced, and so are 8 of the 9 frequencies against k_sigma bar. The dot at k_sigma bar = 30 lies beyond
  the Hopf threshold 26.3, where Eq. S7 does not oscillate (q_figS2d_ks30).
- **Fig. S3(a), (b)** (p. 15): left out. The Maxwell (Eq. S15) and Kelvin-Voigt (Eq. S17) stability lines are not
  modelled in the record. The caption of (a) gives alpha_1 = 10^3 while alpha_1 bar is the plotted axis. The phase-space
  trajectory and L(t) of (b) are single trajectories.
- **Fig. S4** (p. 16): x_1, x_2(t) time courses and phase-space trajectories. Left out: single trajectories. The gray
  force-velocity curve in (e)-(f) is the same curve as Fig. S5a, and it is crossed by the trajectories.
- **Fig. S5(a)** (p. 17): read. `figS5a_ff`: the blue, red and green branches read as one curve (r_on = 10,
  alpha_1 bar = 500). x 5 marks, misfit 0.0 px; y 4 marks, misfit 0.2 px. Reproduced by `force_velocity_curve_eq3`.
- **Fig. S5(b)** (p. 17): read. `figS5b_AC` (solid), `figS5b_AB` (short dashes), `figS5b_BC` (long dashes). Each
  axis has 4-5 marks, misfit at most 0.2 px. The dashed lines are read by a quadratic fit through full dash runs
  over ±40 px. All reproduced by `steady_crawling_eq7` on the matching branch.
- **Fig. S5(c)** (p. 17): read. `figS5c_vstick` and `figS5c_vslip`, the two black lines. x 6 marks, misfit 0.2 px;
  y 8 marks, misfit 0.2 px. Reproduced by `force_velocity_extrema_bar`. The red (bipedal, k_sigma -> 0) and green
  (bistability) limits come from the crawling-stability numerics (Eq. S19) and are left out.
- **Fig. S6(a), (e)** (p. 18): a sketch and kymographs. Left out.
- **Fig. S6(b)** (p. 18): read. `figS6b_fs`: x 6 marks, misfit 0.35 px; y 6 marks, misfit 0.0 px. Reproduced by
  `substrate_force_curve_s5` with r_on = 10, including the maximum of about 1.16 = W(r_on/e). This settles
  q_s5_lambert in favour of the variant (q_figS6b_lambert).
- **Fig. S6(c)** (p. 18): read. `figS6c_vcell`: x and y 4 marks each, misfit at most 0.2 px. Eq. S24 as printed is not
  reproduced (it gives twice the plotted v_cell). The variant with v_cell = (v1 - v2)/2 from the main text is
  reproduced at every point (q_s24_vcell). The gray line v_cell = v_p is a guide and is not read.
- **Fig. S6(d)** (p. 18): left out. The boundaries come from Eqs. S22 (dashed) and S25 (solid, numerical). The record has
  no model of S22-S25, and the dashed curves fold back in v_p.
- **Fig. S7(a), (b), (d), (e)** (p. 21): front profiles and binding fractions at successive times. Left out: single
  trajectories. The insets of (a)-(b) are the Eq. 3 curve without labelled parameters.
- **Fig. S7(c)** (p. 21): read. `figS7c_a1_pos`, `figS7c_a1_neg` (against alpha_1 bar, r_on = 10) and `figS7c_ron_pos`,
  `figS7c_ron_neg` (against r_on, alpha_1 bar = 230): the dots above and below v_front = 0. x 7 marks, misfit at most
  0.27 px; y numbered from the x axis, misfit at most 0.2 px. Three dots on each side lie on the y axis near
  r_on ≈ 0-1 and are not read. There is no model (PDE Eq. S39; q_vfront_figures_model). The upper plot starts
  just above the Eq. S3 threshold, as expected. The lower plot shows fronts up to r_on = 120, where Eq. 3 has no
  stick-slip at alpha_1 bar = 230 (q_figS7c_ron).

## Earlier pass

The first reading could not render figures and listed the panels above as readable. They are now read, apart
from Fig. 3A (raster image; its black boundary is read in Fig. S5c) and Fig. S6d, whose boundaries need
Eqs. S22-S25.
