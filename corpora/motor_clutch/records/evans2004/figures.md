# Figures of evans2004: what is read and what is left out

All readings are `mode: code`, rendered at 1200 dpi. The article's figures are rasters embedded at
about 150 dpi (one image pixel is an 8 x 8 block at 1200 dpi); Supporting Fig. 6 is coarser (about
14 px per image pixel). That block, not the rendering, sets every interval. Shared code:
`figures/_hist.py` (histograms, bar by bar) and `figures/_points.py` (markers, lines, curves);
each reading file pins the shared file by its sha256. Axes: the axis lines are found in the image;
each tick named with its printed label is searched for in a +-40 px window and located as the
centroid of its ink; the axis (linear or log10) is fitted through the ticks. Misfits are the
largest tick residual, in px at 1200 dpi. Every reading was checked on its overlay
(`figwork/<id>.png`).

## Read

- **Fig. 1A** (p. 2): micrograph; left out (no values).
- **Fig. 1B, 1C** (p. 2): single force-time traces of one test each; left out (single trajectories).
- **Fig. 1D** (p. 2): `fig1d_steady` (5 filled red triangles) and `fig1d_jump` (open red triangles),
  attachment frequency vs log ramp rate. x: 10^1 and 10^3 ticks (misfit 0, two marks); y: 0.2-1.0
  ticks (misfit 0.7 px). Measured; no model in the record predicts it. Three of the four open
  triangles are read: the one near 0.45 is cut by the dashed line and its outline is not closed.
  The dotted red "estimate" curve is not read (its model, a rapid ≈10 pN/sec dissociation within
  the first bin, is not stated in a runnable form).
- **Fig. 2A** (p. 3): left out. Its two small bars are drawn in grey beside the off-scale magenta
  bin and under the black curve; at ~150 dpi they are 2-3 image pixels wide and cannot be separated
  from the curve and the magenta bin by colour.
- **Fig. 2B-F** (p. 3): `fig2b_hist` ... `fig2f_hist`, the yellow bars (counts per bin, measured),
  with error bars where a cap is found above the bar (kind unstated); `fig2d_jump`, `fig2e_jump`,
  `fig2f_jump`, the black jump-phase bins (forces below 40 pN only). Misfits x/y: 2B 0.3/0.0,
  2C 6.2/3.5 (the 250 pN tick lies at the crop edge; x is the bin centre and carries no interval),
  2D 1.4/1.3, 2E 1.3/3.5, 2F 0.4/2.5 px. The magenta first bin rises off scale (legend) and is not
  read. Where the black model curve lies on a bar top, the top is hidden: the value is the middle
  of the hidden span and the interval spans it (the reading's note says so). The dashed red and
  solid black densities are not read: they are scaled to counts with an unstated normalization
  (`q_figure_counts_unnormalized`). The 2B label reads 210 pN/sec (`q_fig2b_label_read`).
- **Fig. 3A** (p. 4): `fig3a_steady` (4 solid red triangles), `fig3a_jump` (4 of 5 open red
  triangles; the one near 400 pN/s overlaps its neighbour and the red line), `fig3a_zero` (2 green
  wedges, read at their lower edge), `fig3a_line` (the solid red line at 2500, 4000, 12000 pN/s,
  between markers). x log: 10^1, 10^3, 10^5 (misfit 1.0 px); y: 50, 100, 150 (3.0 px). Error bars
  (kind unstated) where a cap shows outside the marker; a hidden end is reported as the marker edge.
  Compared with `bell_peak_force` (PSGL-1, f_beta 18 pN, 1/toff 0.37/s): steady and jump/ramp peaks
  fit_quality, line reproduction: all reproduced. The wedges and first triangle place the jump near
  200-300 pN/s, as printed, not at the ≈650 pN/s the two-pathway equation gives
  (`q_fig3a_transition_read`, which leaves `q_transition_rate` open).
- **Fig. 3B** (p. 4): conceptual energy landscape; left out (a drawing).
- **Fig. 4A-F** (p. 5): `fig4a_hist` ... `fig4f_hist`, yellow bars with error bars (SGP-3 800 and
  8000, GP-1 240 and 800, b-sLeX 8000 and 40000 pN/sec). Misfits x/y: 4A 0/0.4 (two x marks: the
  250 tick is outside the crop), 4B 0/0.3 (two x marks), 4C 0.6/0.7, 4D 0.4/1.5, 4E 0/2.6, 4F
  0/2.3 px. In 4E-F the yellow fill is one image pixel wide; those bars are measured with their
  outlines. Measured; densities not read (as Fig. 2).
- **Fig. 5A** (p. 5): `fig5a_psgl1` (solid black), `fig5a_gp1` (dashed blue), `fig5a_slex` (dotted
  dark red), `fig5a_tau2` (red dashed line "~ 3 exp(- f/18pN)"). x: 30, 60, 90 (0.3 px); y log:
  1, 0.1, 0.01 (1.6 px). Dashed and dotted curves are read by a straight-line fit to the curve's
  pixels within +-24 px of x; search windows in lifetime keep the labels PSGL-1, GP-1 and sLeX out.
  Compared (reproduction): PSGL-1 with `two_pathway_rate` (range midpoints) close at 15-25 pN and
  reproduced elsewhere; sLeX with `krup_exponential` (90/s, 20 pN) reproduced; the pathway-2 line
  with `krup_exponential` (0.37/s, 18 pN) close, about 10% above, as its label's prefactor 3 would
  give (`q_fig5a_tau2_prefactor`). GP-1 is read but not compared: its switch parameters are not
  printed (`q_audit_gp1_switch_unstated`).
- **Fig. 5B** (p. 5): `fig5b_one_bond` (solid), `fig5b_two_bonds` (dashed, at 72-90 pN beyond the
  markers), `fig5b_neutrophils` (open red squares, data of ref. 8, measured). x: 30, 60, 90
  (0 px); y log (1.5 px). One- and two-bond curves reproduce with `two_pathway_rate` and
  `two_bond_lifetime` (k1 7/s, 0.45/s, 18 pN, crossover 17.5 pN, f12 added 5 pN); the squares come
  out close to the two-bond curve (fit_quality). For `q_fig5b_f12_unstated`: the plotted curves
  are consistent with the added f12 = 5 pN and the printed values; whether 4 or 6 pN would also
  reproduce them is not tested here. Only three of the eight squares are read: the others touch each other and merge. The open
  blue circles (microbeads) are left out: the thin navy circles lie under the squares and the black
  error bars and no circle is separable as a whole (`figures/fig5b_microbeads.py` is an unused stub).
- **Supporting Fig. 6A** (p. 9): `fig6a_points` (3 red diamonds, light grey error bars where found)
  and `fig6a_line` (dashed regression line at 2000, 3000, 15000 pN/s). x log (0 px), y (1.0 px).
  Compared with `bell_peak_force` (SGP-3, 16 pN, 0.2/s): points fit_quality and line consistency,
  both reproduced.
- **Supporting Fig. 6B-C** (p. 9): `fig6b_hist` (40000 pN/sec; misfits 0/3.2 px, two x marks) and
  `fig6c_hist` (800 pN/sec; 0.2/0.2 px), yellow bars with error bars. Measured; the fitted
  densities (dashed red, solid navy, black curves) are not read (`q_figure_counts_unnormalized`).

## Kept from the earlier pass

The eye-read datum `tau2_prefactor_fig5a` ("~3", the line's label) is kept; the line itself is
now read in `fig5a_tau2`.
