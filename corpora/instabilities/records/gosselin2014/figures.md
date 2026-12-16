# Figures of gosselin2014

The first reading could not render pages, so no figure was digitized then and no eye-read data
exist. The figure pass of 2026-12-16 reads Figs. 3, 4 and 6 by code: 33 readings in `figures.yaml`,
code in `figures/`, with the helpers shared by all of them in `figures/_figlib.py`.

How the code calibrates: it finds each panel's frame as the long dark lines of the crop. It takes
the tick marks as dark runs attached to the bottom and left frame lines, matches them in order to
the printed tick labels, and fits each axis by least squares. In Figs. 3 and 4 the 0 tick of the
upper panel is hidden under the curves, so that axis is fitted to the other four ticks. Misfits are
at most 0.7 px (Figs. 3, 4 at 1000 dpi) and 0.3 px (Fig. 6 at 2400 dpi). Coloured curves are read
by their jet-map colour, with tolerance 60. Pixels within 3 px of any other ink are dropped,
because red antialiased on black looks dark red. Legends are blanked. In each column the value is
the centre of the curve's ink and the interval is the ink's full extent, widened by the misfit.
Short gaps (dashes, crossings) are interpolated from both sides. A position whose ink is hidden for
more than 60 px is not read, so the `at` lists hold only positions the code can read. Every reading
was checked with `boxgraph figure check`, and its overlay (in `figwork/`) shows the marks on the
intended curve.

- **Fig. 2** (photographs and modelled shapes, p. 3): left out. These are drawings and photographs
  with no axes. The frame times in the caption were recorded earlier as printed values.
- **Fig. 3(a)** (measured extrusion force C0 against t, seven speeds, p. 3): read.
  `fig3a_U90` … `fig3a_U360`, one per legend colour, every 0.05 s to each curve's end. They are the
  data `C0_fig3a_U*`, origin measured: averages of five runs with no error bars. The U = 90 mm/s
  curve is compared with C0 = zeta U^2 t at the printed zeta = 6.12 Pa s (`cmp_drag_fit_U90`,
  fit_quality, rms residual 0.0046 N, no verdict because there are no error bars; see
  q_fig_zeta_fit). Each curve also feeds the Fig. 3 to Fig. 4 consistency check below.
- **Fig. 3(b)** (measured bending energy K against t, p. 3): read. `fig3b_U90` … `fig3b_U360`
  (data `K_fig3b_U*`). Near t = 0 all curves lie on top of each other at K = 0, so the early
  positions of the slower speeds are hidden and not read.
- **Fig. 4(a)**, measured curves (C0 l^2/B against tU/l, p. 3): read. `fig4a_U90` … `fig4a_U360`
  (data `F_fig4a_U*`), every 0.25. Where all seven overlap (tU/l < 5), each colour is partly hidden.
  Those positions are interpolated with wide intervals or left out (`fig4a_U135` has 21 points).
  Compared (1) with Fig. 3(a) made dimensionless with the printed B, zeta and U (`nondim_force_curve`,
  consistency: mean differences within 0.05 at every speed, see q_fig_bending_length), and
  (2) with the rerun model at kappa0 = 0.001 and 1 (`extrusion_curves`, validation, all not
  reproduced point by point; see q_fig4_validation).
- **Fig. 4(a)**, model curves: read. `fig4a_model_k0small` is the solid black line, the widest
  connected piece of black ink, followed column by column and sampled every 0.5 with extra points
  at 8.6 to 8.9 around the peak. `fig4a_model_k0large` is the dashed black line, the black ink
  left after removing the solid curve. Where its dashes disappear into the solid line on both sides
  (tU/l 12 to 13.5), it is read on the solid line. It is not read at 1.5 to 5.5, where it is hidden
  under the solid line and the data, or beyond 17. Compared with the rerun (`cmp_F_curve_k0small`,
  `cmp_F_curve_k0large`, reproduction; see q_fig4_model_curves).
- **Fig. 4(b)**, measured curves (K l/B, p. 3): read. `fig4b_U90` … `fig4b_U360` (data
  `Kd_fig4b_U*`). The three slowest speeds lie under the faster ones along K = 0, so only 3, 6 and 8
  of their points are visible. Compared with Fig. 3(b) made dimensionless (`nondim_energy_curve`,
  mean differences within 0.02) and with the rerun model (validation).
- **Fig. 4(b)**, model curves: read. `fig4b_model_k0small` (solid, 3 to 19.5; before 3 it is hidden
  under the data along K = 0) and `fig4b_model_k0large` (dashed, 1 to 17; above 17 it leaves the
  panel). Compared with the rerun (`cmp_K_curve_k0small`, `cmp_K_curve_k0large`). The dashed curve
  starts at K l/B of about 0.2 at tU/l = 1, against 0.5 for a uniform curvature 1 on a unit length.
  This bears on the open question q_kappa0_one (see q_fig4_model_curves).
- **Fig. 5** (contour plot of curvature in the (tU/l, s/l) plane with dashed inflection loci, and
  an inset of shapes, p. 5): left out. The colour bands are quantized into about 13 levels between
  -1.3 and 1.3 with no smooth scale, so curvature values cannot be read to useful precision. The
  inflection loci could be traced, but no model in the record outputs them. The inset shapes are
  drawings.
- **Fig. 6** (base curvature against tU/l, p. 5): read. `fig6_base_curvature`, every 0.5 from 2 to
  69.5, rendered at 2400 dpi. The y axis is calibrated on the long ticks labelled 1.0, 0 and -1.0,
  and the x axis on the long ticks 10 to 60. Compared with the rerun of Eqs. 2-5 to tU/l = 70
  (`base_curvature_history`) with both sign conventions (q_fig6_sign). Neither sign reproduces
  the curve: the first excursion has the opposite sign and the phase drifts (q_fig6_phase).

Open questions the figures bear on: q_zeta_fit (now checked, q_fig_zeta_fit), q_frame_spacing (the
bending length of Fig. 4 is the printed one, so the mismatch is not in l, q_fig_bending_length),
q_kappa0_one (the initial energy of the printed kappa0 = 1 curve is below that of the rerun's
imposed shape) and q_peak_vs_critical (the measured departures from the linear rise lie at tU/l of
about 6.75 to 7.5, inside 7 +- 1, while the kappa0 = 0.001 model peaks at 8.8).
