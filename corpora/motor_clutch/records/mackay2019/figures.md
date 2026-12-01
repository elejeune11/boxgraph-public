# Figures of mackay2019

Every plotted panel with values was read with the record's own code (`figures/*.py`, `mode: code`),
which every build reruns on the page. Each reading calibrates its axes from tick marks found in the
image (`boxgraph.digitize.find_axes`) and matched to the printed labels; the misfit is the residual of
that fit (floor 0.5 px) and enters every interval with the line's half-height and the slope. All
readings were checked on their overlays (`figwork/<id>.png`): every mark sits on the line or point
meant. Verdicts below are those of the build. An earlier pass had read no figure; its eye-read
notes are replaced by these readings.

## Read

- **Fig. S1** (p. 24), `figS1_tau`: the single curve <tau(f)>, 700 dpi; 7 + 7 labelled ticks (0-60 pN,
  0-30 s), misfit 0.5 px; 17 forces. Model `tau_s15` (Eq. S15): `cmp_figS1` reproduced at all 17.
- **Fig. 2A** (p. 5), 1000 dpi, ticks 0-200 and 0.000-0.015 um^2 (misfit < 1 px). The lines are polylines
  with nodes every 10 integrins, so they are read at the nodes.
  - `fig2a_eq2`, the solid Eq. 2 line (thick-line erosion and 40-column continuity separate it from the
    dots): `nullcline_eq2` with Table S2 reproduces all 13 points (`cmp_fig2a_eq2`).
  - `fig2a_map`, the dotted MAP estimate (dot centres fitted within +-18 columns; where a dot merges with
    the solid line the merged run is taken): Eq. 2 was fitted to it, so `cmp_fig2a_map` is fit_quality;
    it misses the sigmoid foot (Nin = 20-30), Nin = 70-80 (60 and 200 close) and Nin = 220, where the MAP
    turns up to the linear "variable density" branch, as the paper says.
  - `fig2a_band_hi`, `fig2a_band_lo`: the edges of the gray 99.95% band (no model; data). The band is the
    run holding the most light-gray pixels; where a black line is drawn on an edge the interval is widened
    by the line thickness.
- **Fig. 2B** (p. 5), `fig2b_eq2` and `fig2b_map`: the solid and dotted Nin/A lines, 1000 dpi, x ticks every 10
  integrins (counted from the one under "50"), y ticks 7000-17000 um^-2. New model `nullcline_density_eq2`
  (Nin/A with Eq. 2): solid line reproduced at 10 points; dotted line fit_quality, missed at Nin = 30 and at
  Nin >= 200 (40 and 80 close), as for Fig. 2A.
- **Fig. 2C** (p. 5), `fig2c_pdf` (black) and `fig2c_cdf` (gray): 1000 dpi; x ticks 7000/12000/17000, y ticks
  every 0.05 counted from the 0.0 label. Data only: the distribution rests on the conditional-expectation
  analysis (P(Nin) and the digitized histograms of ref. 18 are not given), which no model here reruns.
- **Fig. 3A** (p. 7), `fig3a_area`: the rising stable branch A*(C_I), 1100 dpi, log x (ticks 10^2, 10^4, 10^5,
  10^6; the short tick at C_I^‡ is not used), y ticks 0.005, 0.01 and the A = 0 branch as the 0 mark. Printed
  Eq. 3 not reproduced at any of 9 points; the corrected variant reproduced at all 9 (Table S3 region 2,
  Kbind = 8.81). The unlabelled C_I^‡ tick lies at 10^2.58 ~ 376 um^-2 (from its pixel position).
- **Fig. 3B** (p. 7), 1100 dpi, log-log (ticks 10^3-10^5, 10^-4-10^-1 um^2):
  - `fig3b_area`, the solid A*(C_P) (lowest dark run); `fig3b_ainf`, the dotted A^inf(C_P) (dashes fitted).
  - New models `steady_area_cp` (+ corrected variant) and `ainf_from_cp` use phi = C_P/rho - (1 - delta)/Kon
    with the printed rho = 4000: none reproduced. The dotted line implies rho ~ 26,500 um^-2 with
    (1 - delta)/Kon ~ 0.10 (`q_fig3b_rho`): this bears on `q_phi_inconsistent`.
- **Fig. 3C** (p. 7), 1100 dpi, log x (10^4-10^6), y as in 3A:
  - `fig3c_area`, the solid A*([Ligand]) below its plateau: new models `steady_area_ligand` (printed Eq. 3) and
    `steady_area_ligand_corrected` with Kbind = 0.005 [Ligand]: printed form misses 5 of 7, corrected
    reproduces all 7 (`q_figures_settle_eq3`).
  - `fig3c_abar` (thick dotted A-bar* = 0.00693 um^2) and `fig3c_ainf` (thin dotted A^inf = 0.01238 um^2): data
    only, since both are constants (a scalar model output cannot be compared with a curve datum here); the
    printed A-bar* formula gives 0.00664 and h^2 phi gives 0.0120 (`q_figure_area_scale`). The A^inf reading
    agrees with both 0.0124 (Table S2) and the 0.01238 that b and Kon imply, so it cannot separate them.
  - The unlabelled [Ligand]^‡ tick lies at 10^2.30 ~ 200 um^-2, the threshold used in Eq. S30.
- **Fig. 4A** (p. 8), `fig4a_d0`, `fig4a_d13`, `fig4a_d23`, `fig4a_d1`: the four boundaries, 1000 dpi, 33 x ticks
  every 100 um^-2 and 27 y ticks every 1000 um^-2 counted from the axes (misfit < 1 px). Each curve is the
  K-th dark run from the top; the words "Clustered" and the delta labels are avoided. New model
  `cp_threshold_p8` (the p. 8 Delta C_P^‡ relation): with Table S3 inputs none reproduced; the curves follow
  the relation exactly but with rho/Kon ~ 28,460 and b/((1+Kbind)Kin) ~ 370 um^-2 (`q_fig4a_parameters`).
- **Fig. 4B** (p. 8), `fig4b_n1`, `fig4b_n2`, `fig4b_n4`, `fig4b_n8`, `fig4b_n32`: 1000 dpi, x ticks every 200 counted
  back from 5000, y ticks every 0.0005 counted from the axis; each curve is the K-th run from the bottom,
  read where it is apart from its neighbours and its label (n = 8 to C_I = 1400, n = 32 on its rise only).
  n = 1 compared with Eq. 3 (Fig. 3A inputs): corrected not reproduced, printed reproduced from C_I = 1500
  (`q_fig4b_parameters`). n >= 2 are data: the general-n nullcline is not written in the paper.
- **Fig. 5A** (p. 9), `fig5a_black`, `fig5a_gray`: 1100 dpi, linear x (ticks -200, 100, 400; the y axis is at 0),
  y ticks 0.002-0.006. Corrected ligand model (Table S3 region-2 inputs, Kbind = 0.005 [Ligand]) with the
  caption's Kon (black 0.7, gray 0.3): not reproduced; with the colours swapped: both reproduced at every
  point (`q_fig5a_colours`). The open circles sit near [Ligand] = -56 (gray) and +199 um^-2 (black)
  (their pixel centres, not a calibrated reading).
- **Fig. 5B** (p. 9), 1100 dpi, log-log (ticks 10^1-10^4; 10^(1/2)-10^-1):
  - `fig5b_boundary`, the region 1/2 boundary (lowest dark run; tick columns avoided). New model
    `kon_boundary_s13` (Eq. S13 for Kon, phi fixed): reproduced at 3 of 10 points (`q_fig5b_boundary`).
  - `fig5b_stars`, the two asterisks as points (connected components; interval = glyph box): (1762, 0.286)
    and (1759, 0.678), i.e. Table S3's Kon of regions 2 and 3 at Kbind = 0.005 x 1760 = 8.8. Data only.
- **Fig. 6A** (p. 11), 1000 dpi, x from the axis (0) and the ticks under 200 and 600 (misfit < 1 px), y ticks
  0.002-0.008. Thick and thin ink are separated morphologically; dashes are fitted within +-25 columns.
  - `fig6a_thick` / `fig6a_thin` (A_s*, [Ligand] 8050 / 2012.5): `stress_branch` with Kbind0 = 8.81 / 8.81/4
    (added `Kbind0_thin`), Kon = 0.29: both reproduced at every point.
  - `fig6a_thick_u` / `fig6a_thin_u` (A_u*): new model `stress_branch_unstable` (the same equilibria beyond the
    saddle node): both reproduced.
  - The sigma_c tick is at ~463 kPa and the sigma_t tick at ~131 kPa (pixel positions); the record's
    sigma_c = 474.5 kPa (`stress_critical`) against the printed ~470.
- **Fig. 6B** (p. 11), 1000 dpi, x from the axis and the ticks under 100, 200, 400; y ticks every 0.0005
  counted from the lowest (0.0005).
  - `fig6b_thick`, `fig6b_thin` (A_s*, Kon = 0.7): reproduced. `fig6b_thick_u` (A_u*): reproduced.
  - `fig6b_gray`, the gray A-tilde* = 0.00270 um^2: data only (a constant; the corrected Eq. 3 with Kbind = 0
    gives 0.00243, `q_figure_area_scale`). The sigma_c tick is at ~346 kPa against the model's 350.8.

## Left out

- Fig. 1 (p. 3) and Fig. S2 (p. 29): schematics, no values.
- Fig. 6B thin dashed A_u*: it runs on top of the thick dashed A_u* (closer than a line width) over most of its
  length; the two cannot be told apart.
- Fig. 4B plateau beyond C_I ~ 2000 for n = 4-32 and the merged right part of Fig. 3A (C_I > 5 x 10^4): the
  curves merge with each other or with the A^inf line there.
- Fig. 7A-B (p. 12): single random trajectories of the stochastic simulation; the horizontal levels N_s*, N_u*
  and rho A-tilde* are the steady states already read in Fig. 6.

## Open questions the figures bear on

- `q_eq3_linear_term`: settled in favour of the corrected form for the plotted curves (`q_figures_settle_eq3`).
- `q_phi_inconsistent`: Fig. 3B points to rho ~ 26,500 um^-2 (`q_fig3b_rho`).
- `q_kbind_ligand`: Fig. 5B places Kbind = 8.81 at [Ligand] ~ 1760 um^-2 with ratio 0.005 (`q_fig5b_boundary`);
  Fig. 6 is reproduced with Kbind0 = 8.81 and 8.81/4, so its "8050 um^-2" does not mean Kbind = 0.005 x 8050.
- `q_figures_not_read`: done in this pass.
