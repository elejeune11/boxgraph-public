# Figures of chen2012: what was read and what was left out

Two passes of reading code, both in `figures/`:

- First pass (`figures/_c12.py`, unchanged): calibrates each axis from its major ticks, finds open and filled
  markers by colour and shape, and fits dashed lines by RANSAC (Fig. 6 A-G).
- Figure pass of 2026-11-28 (`figures/_c12p.py`): measured plots. Axes from the ticks found (with the other axis
  line as the origin tick where the origin tick merges with it), the evenly spaced subset matched in order to the
  printed labels; misfit (largest tick residual, px) added to every interval. Open markers by outline template
  matching in the series' colour, kept only if the outline is closed in at least 6 of 8 sectors. Error bars by
  walking the marker's centre column to the farthest cap. Bars by the top profile of ink connected to the axes,
  with narrow runs (stem, cap, a touching label) removed by a grey closing. Each reading file sets the series'
  colour, marker shape and size in px, measured on the image. Lower ends of error bars hidden inside filled bars
  are taken as the mirror of the upper end, and the reading's note says so. In the overlays from this pass the
  magenta span through each cross is the error bar that was read, not the value's own interval.
- Every reading of this pass was checked with the build's figure check (overlays in `figwork/<id>.png`). All
  values were found and the marks sit on the intended markers, bars and caps.

## Read

- **Fig. 2 E** (p. 4): `fig2e_disp`, six bars (up K562, PMN, Jurkat; down, same order) with SEM. Ticks 0-20,
  misfit < 1 px. The lower SEM ends are read inside the open and hatched bars and mirrored in the black bars.
- **Fig. 2 F** (p. 4): `fig2f_freq`, all 17 bars (order in the reading's `what`; the KIM185 Mn2+ down bar is "N.D.")
  with binomial SEM, upper ends read and lower ends mirrored. Three of the four frequencies printed on p. 2 agree
  with their bars. The fourth, Ca2+Mg2+ down, has a visibly larger error bar than the printed ± 0.1 %
  (`q_fig2f_sem_down_camg`; bears on `q_binomial_sem_n`).
- **Fig. 3 C** (p. 5): `fig3c_relstiff`, three open bars with SEM (lower ends read inside the bars). The p-value
  bracket floats and is ignored.
- **Fig. 3 F** (p. 5): `fig3f_normstiff`, six bars with SEM; `fig3f_stretch_up` is its first bar alone. That bar is
  compared (consistency, `cmp_stiff_ratio_3f`) with the ratio of the printed stretch-method means, 0.56/1.1 =
  0.509 (model `stiffness_ratio`). It reads 0.508 (SEM bar 0.457-0.559). This makes the check that
  `q_fig3f_ratio_unchecked` asked for.
- **Fig. 4 B, D** (p. 6): `fig4b_tsw_mean`, `fig4b_tsw_expected`, `fig4d_t0_mean`, `fig4d_t0_expected`, the open
  (mean, SEM) and filled (expected, 95% range) bars of the same two panels. The ticks are very short (minimum tick
  length 3 px). The tops of the filled bars give the expected values printed on pp. 6-7, except the Mn2+ bending
  ones: `q_fig4d_t0_bend_mn` (2.28 s against the printed 2.1 s, which explains the rounding of 0.13 in
  `q_K_mn_rounding`) and `q_fig4b_tsw_bend_mn`. The small error bars of some bars are within the stroke and are not
  given.
- **Fig. 4 K** (p. 6): `fig4k_unbend` (cyan circles), `fig4k_bend` (red squares), seven forces each, no error bars.
  The x ticks are short and partly hidden, so the calibration uses only the 0 and 30 ticks (two marks, no misfit).
  The legend's sample markers are excluded by a box in axis units. The crossover near 8 pN and the peaks at 15 pN
  (p. 7) can be seen in the read values.
- **Fig. 5 A-F** (p. 8): `fig5a_stiff`, `fig5a_soft`, `fig5a_all`, `fig5b_*` (the same three series, no error bars
  drawn), `fig5c_extended`, `fig5c_bent`, `fig5d_*`, `fig5e_postbend`, `fig5e_postunbend` and `fig5f_*`: every
  marker with its SEM bar. Ticks: misfit < 1 px. Not read: the points at 0 pN in A and B where three series overlap
  (only the red circle in A and the grey diamond in B are found), and the blue square near 29 pN in B behind the
  grey diamond. Two magenta circles overlap near 2-4 pN in D, and that reading uses a smaller separation
  (`sep 0.9`, `max_open 0`).
- **Fig. 6 F, G** (p. 10): `fig6f_postunbend` (cyan down-triangles) and `fig6g_postbend` (cyan up-triangles), the
  calculated mean lifetimes of the switched groups. The calibration is the first pass's (major ticks). A triangle is
  placed at its bounding-box centre. Not compared (`q_fig6fg_post_unmodelled`).
- **Fig. 6 H** (p. 10): `fig6h_chi2`, the reduced chi-squared bars, three-state 0.028 (SEM bar to 0.033) and
  two-state 0.094 (to 0.115). The F-test p = 0.003 still cannot be recomputed: the degrees of freedom are not
  printed.
- **Fig. S1 A, C** (p. 17): `figs1a_tension`, `figs1c_tether`, three grey bars each (PMN, Jurkat, K562) with SEM.
- **Fig. S2 C** (p. 18): `figs2c_stiff`, the blue squares (relative stiffness, left ordinate) against KIM127 staining
  intensity on a log axis (decade ticks). The values (0.72, 0.95, 1.00) are those of Fig. 3 C, replotted. The 0.0
  tick sits off the even spacing and is not used.
- **Fig. S3 A-D** (p. 19): `figs3a_*` to `figs3d_*`, both series with SEM, versus the preswitch force f0. Legend
  markers inside the plot are excluded with a y limit. B draws thick connecting lines through the markers
  (`inside_max 0.6`). Not read: the blue square near 22 pN in C, which is hidden by the red circle.
- **First pass, Fig. 6 A-G** (unchanged): the nine dashed Bell lines of A-C, the Fig. 6 A points, the fractions of D
  and E and the mean lifetimes of F and G (see `source.yaml` notes).

## Left out

- **Fig. 1** (p. 3): a micrograph, a drawing and single representative traces (force, displacement and variance
  against time). There are no values to read.
- **Fig. 2 A, C** (scatter of hundreds of individual events) and **B, D** (sideways histograms with Gaussian fits).
  The scatters cannot be read point by point. The histograms were attempted with a rotated bar reader
  (`figures/fig2b_hist.py`, `fig2d_hist.py`, no longer referenced) that could not separate the touching bins
  reliably. Their means ± SD are the solid and dashed lines of A and C, and Fig. 2 E gives the Jurkat means with SEM.
- **Fig. 3 A, B, E** (stiffness histograms): touching bins of 0.05-0.1 pN/nm, overlaid by the Gaussian fits and the
  threshold line. The same attempt (`fig3a_hist.py`, `fig3b_hist.py`, no longer referenced) read merged and split
  bins, so the readings were removed. Remain to read: the 0.5 pN/nm threshold is printed, and n = 418, 333, 154
  and 65 are recorded.
- **Fig. 3 D**: five points on a broken log axis ("0" then 10^0-10^3 nM) and two dashed reference lines with end
  error bars. Not read in this pass. The Ca2+Mg2+ line should equal the printed 0.46 pN/nm (kmol_mean_camg), and
  remains to read.
- **Fig. 4 A, C, E-H**: semilog survival plots of hundreds of individual events, overlapping per force bin. The
  expected values they give are read as the bars of B and D.
- **Fig. 4 I, J**: mean and expected markers drawn on top of each other (`q_fig4_ij_not_read`). The
  `fig4i_*`/`fig4j_*` code files are an unreferenced attempt.
- **Fig. 5 G** and the Fig. 6 inset: tables of drawings.
- **Fig. 6 B, C points and the half-filled series of 6 D-G**: these heavily overlapping half-filled markers are left
  out, as in the first pass (`q_fig6fg_post_unmodelled`).
- **Fig. S1 B, D-F; Fig. S2 A, B**: single representative traces, and flow-cytometry histograms (four overlapping
  curves; the mean intensities they give are the x positions of S2 C).
- **Fig. S2 C, red circles** (mean lifetime, right ordinate): the reading code calibrates only a left axis.
  Remains to read.
- **Fig. S4**: 22 small survival and rupture-probability panels with fitted curves (`q_survival_fits_not_read`),
  left out again for their number and size.
- **Fig. S5** (two-state model analysis, the counterpart of Fig. 6). Not read in this pass. Its points are fitted
  per group, and Table S1 prints only the global two-state fit. Remains to read.

## Relevance to the corpus

The Fig. 5 and S3 lifetime means and long-lifetime fractions are measurements of single LFA-1/ICAM-1 bonds against
force, with SEM, in groups by conformation. They are the validation targets for any catch-bond or clutch model
that uses integrin lifetimes. They are short (<10 s) means and >10 s fractions, not the mean lifetime that
`mean_lifetime_states` gives (Fig. 6 F, G), so they are not compared with it here. Fig. 5 A-B are data of Chen et
al. 2010 (from_source).
