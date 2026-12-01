# Figures of huang2017

Every reading is made by this record's own code in `figures/` at 1200 dpi, and every one was checked on
its overlay (`boxgraph figure check`, images in `figwork/`, not committed). Helpers: `_fig2.py` (Fig. 2,
S11), `_s6.py` (Fig. S6), `_mat.py` (MATLAB vector panels: Fig. 3D, S1, S7) and `_s8.py` (raster survival
panels: Fig. S4, S8, S9).

## Read

- **Fig. 2A** (p. 3; first pass, checked again in the second): `fig2a_curve`, the red model curve for T12
  vinculin at 30 loads, and `fig2a_circles`, every blue bin-mean circle (no error bars; circle area is the
  number of events). Ticks found on both axes; misfit 0.5 px (x), 0.2 px (y). The two smallest circles (at
  about +1 and +17 pN, a few pixels across) are not found.
- **Fig. 2B** (p. 3): `fig2b_curve`, `fig2b_circles`, the same for Vt; misfit 0.2 px on both axes.
- **Fig. S11** (p. 35): `figs11_curve`, `figs11_circles`, single-step T12 events; misfit 1.3 px (x),
  1.1 px (y).
- **Fig. S6A, S6B** (p. 30, raster): `s6a_k10`, `s6a_k12`, `s6a_k20`, `s6a_k21`, `s6b_k10` ... `s6b_k21`,
  each transition-rate curve by its colour. The force axis has no tick marks, so it is calibrated on the
  centres of its 23 printed labels (misfit 13.6 px, about 0.09 pN; the rate axis line falls at +0.03 pN);
  the rate axis on its ticks (misfit 2.7-3.0 px), with the zero-rate row as a check (-0.01 and -0.02 /s).
  The inset of panel A is left out; columns where one curve hides another (k10 under k12 above 14 pN in A,
  the cusps at 0) are not read. Compared with `transition_rate` and Table 1: all eight reproduced (Vt k20
  close). The Vt k10 curve rises under pointed-end load although Table 1 prints x10 = 0: see
  `q_vt_x10_m_figure`, which settles `q_vt_x10_m`.
- **Fig. S7A, S7B top** (p. 31): `s7a_top`, the symmetric catch bond's lifetime (red), and `s7b_top`, the
  asymmetric slip bond's. Ticks found (misfit 0.5/0.4 px and 0.3/0.3 px; the -8 tick of B lies under the
  curve and is not used). `s7a_top` is reproduced by `catch_bond_two_state` with Table 1's (-) end
  distances in both directions; the slip bond's parameters are not given, so `s7b_top` is data only.
- **Fig. S7A, S7B bottom** (p. 31): `s7a_bot`, `s7b_bot`, every red square of the simulated fraction of
  filaments with the barbed end forward (10 and 20 squares). Misfit 3.0/2.9 px and 0.5/2.8 px (the dashed
  line at 0.5 leaves the axis like a tick and is dropped as off the even spacing). Data only: the simulation
  is not runnable (`q_sim_not_runnable`).
- **Fig. 3D** (p. 4): `fig3d_squares`, all 25 red squares, and `fig3d_circles`, 17 of the 19 grey control
  circles, found by a ring template (the circle touching the y axis at -13.4 um and the one under a red
  square at -11.9 um are not found). Misfit 0.5 px (x), 1.1 px (y; the 0.2 tick sits in the corner and is
  not used). Data only, as for Fig. S7. The two rose-plot insets are left out (below).
- **Fig. S1B, S1C** (p. 24): `s1b_survival`, `s1c_survival`, the blue survival line of the low-force
  events at 78 times from 0.01 to 2.7 s (inward ticks; those under the blue line are not used; misfit
  0.5/0.3 px and 4.6/0.2 px). On the steep start the line is a vertical staircase and the interval covers
  the whole step. The area under each line (`survival_area`) is compared with the printed means 0.22 and
  0.37 s: close for T12 vinculin, not reproduced for Vt because the 8 s event is not drawn (`q_s1c_area`).
  The red vertical lines mark the printed means, which are already data.
- **Fig. S4A, S4B** (p. 27, raster): `s4a_double`, `s4b_double` (red, sum of two exponentials) and
  `s4a_single`, `s4b_single` (grey dashed, single exponential, read on dashes away from the circles). The
  log axis is calibrated on the four decade labels 10^0 ... 10^-3 (about 810 px per decade), the lifetime
  axis on its labels (misfit 1.2 and 1.0 px). The fits' parameters are not printed. The Table 1 model at
  6 pN does not reproduce the double exponentials (`q_s4_vs_table1`; direction `q_s4_direction`).
- **Fig. S8, S9** (pp. 32-33, raster): `s8_1pN` ... `s8_20pN`, `s9_1pN` ... `s9_20pN`, the red model line of
  every panel at 1 to 6 times each (one shared code file, `survival_red.py`). Log axis from the 10^0 and
  10^-2 labels (335-370 px per decade), lifetime axis from its labels (misfit at most 1.3 px). Where the
  circles cover the line (mostly the first seconds) it is not read. Compared with `survival_two_state` at
  each panel's load with the Table 1 (-) end parameters: 38 of 40 reproduced, 2 close (T12 3 and 14 pN).
  These lines also support the initial-state choice of `q_initial_state` (`q_initial_state_figure`), and
  are survival curves rather than "mean lifetimes" as the caption says (`q_red_lines_caption`).

## Left out

- **Fig. 1A, 1B; Fig. S2; Fig. S5; Fig. S12; Fig. 3A-C; Fig. S1A**: drawings of the assay, the vector model
  and the energy landscape, single force and stage traces, one sample trajectory of the simulation, and one
  representative low-force power trace. They have no values to read.
- **Fig. 1C, Fig. S3, Fig. S10**: scatter plots of individual binding events (lifetime against force),
  hundreds of overlapping points per panel. Their counts and the Fig. 1C pooled means are data; the binned
  means of the same events are read from Fig. 2 and S11.
- **The blue circles of Fig. S4, S8 and S9**: each circle is one event's place on the empirical survival
  curve, and at short lifetimes they overlap into a solid band, so the set cannot be read completely; a
  partial set would misstate the distribution. The events' bin means are read from Fig. 2, and the
  survival of the low-force events from Fig. S1.
- **The rose-plot insets of Fig. 3D**: polar histograms of filament angles at -12 and -1 um with only one
  labelled radial ring each (200, 600) and the lower bins of the right one clipped; no model in the record
  could produce them (the simulation is not runnable), and their counts cannot be read reliably.
- **Fig. 2 inset**: the kinetic scheme, a drawing.
