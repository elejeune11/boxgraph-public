# Figures of golowasch2002

Every figure is on PDF page 2. The figures are coarse bitmaps embedded in the PDF: one of their
pixels is about 8 px at 1200 dpi (16 px for Fig. 3A's frame line), so every reading carries half a
raster pixel in its interval. All readings are code (`figures/`), calibrated from the figure's own
ticks matched to the printed labels; the helpers are `_g.py` (axes), `_fig1.py`, `_bars.py`,
`_fig3a.py` and `_hist.py`, each with its method in its docstring. Every reading was checked with
`boxgraph figure check`, and its overlay was inspected: the marks sit on the intended triangle, bar
top, square or oval point.

- **Fig. 1** (measured peak conductances of IKd, IKCa/3 and IA in 22 IC neurons; triangles):
  read as `fig1_kd`, `fig1_kca3` and `fig1_a` (data `*_data`, origin measured). y axis from the five
  ticks 0-4 nS (misfit 1 px). Most triangles overlap into one blob per column, so only the lowest
  and the highest triangle can be read, at x = preparation rank 1 and 22. The marker height (76 px)
  is measured on the isolated triangles, and the interval includes h/6, the uncertainty in which
  point of the triangle marks the value. Processing models `fold_range_*` give largest / smallest,
  which is compared (consistency) with the caption's 3.1-, 4.0- and 2.9-fold ranges. The reading's
  interval is not carried into the ratio; see `q_fig1_fold_uncertainty`. The printed means and SDs
  cannot be checked because the points in between cannot be told apart.
- **Fig. 2A and 2B, left panels** (voltage traces): left out. These are single traces whose
  spike-per-burst labels are printed and compared (`cmp_*_label`). The 50 ms insets have no
  calibrated time axis apart from their width.
- **Fig. 2A and 2B, right panels** (bar charts of gmaxNa and 4 x gmaxKd for neurons 1-3 and the
  averaged neuron): read bar by bar as `fig2a1_na`, `fig2a1_kd4` ... `fig2b_kd4`, eight readings. The
  y axis comes from the five ticks 0-400 (misfit 0.5-3.6 px). The x axis line steps by a raster
  row, so each bar's height is measured from the axis line under it. Compared (consistency) with
  the caption's printed conductances through `bar_na` and `bar_kd4` (4 x gmaxKd, as the caption
  says).
- **Fig. 3A** (gmaxNa against gmaxKd for 2000 neurons, coloured by spikes per burst): the dots
  overlap by the hundreds and are left out. The red square, the mean of the one-spike bursters, is
  read in both coordinates (`fig3a_mean_na`, `fig3a_mean_kd`). The black 1 SD covariance ellipse is
  read by a robust conic fit to the whole line (spurs from touching dots dropped): its top and
  bottom (`fig3a_ellipse_top`, `fig3a_ellipse_bottom`, in gmaxNa) and its rightmost point
  (`fig3a_ellipse_right`, in gmaxKd). The left end is cut off at gmaxKd = 0. The axes come from the
  ticks that the dots leave visible, matched to an evenly spaced grid (3 y ticks and 4 x ticks
  found, misfit 0.5 px). A 1 SD covariance ellipse reaches exactly mean +- SD along each axis
  whatever the covariance, so `ellipse_na` and `ellipse_kd` compare these points (consistency) with
  the printed means (283, 38.0) and SDs (241, 50.6). The ellipse's tilt, which reflects the unprinted
  covariance (`q_ellipse_unprinted`), could in principle be measured from the fitted conic. It is not
  recorded here because the comparisons above need only the axis extremes.
- **Fig. 3B** (voltage traces of neurons 4 and 5): left out, for the same reason as the Fig. 2 traces.
  Their labels (two- and four-spike bursters) are printed and compared.
- **Fig. 3C** (histograms of gmaxNa and gmaxKd over the one-spike bursters, 16 bins each): read at
  every bin centre as `fig3c_na` and `fig3c_kd` (origin predicted), from the top of each bar's
  outline. y ticks 0-25 and 0-75 (misfit 3.2 and 0.5 px), x ticks 0-800 and 0-200. `hist_total_*`
  adds the bins, each rounded to whole neurons, and compares the total (consistency) with the
  printed 164. Both histograms add up to one more than 164; see `q_fig3c_total`. This answers the
  part of `q_figures_not_read` about Fig. 3C. The histograms' means and SDs are not compared with the
  printed 283 +- 241 and 38.0 +- 50.6, because binning alone (up to half a bin, 25 and 6.25 mS/cm2)
  exceeds the printed precision. The record's `stg_population` model could predict these histograms,
  but its 240-neuron runs give only about 20 one-spike bursters, too few to compare bin by bin.
  The readings therefore stand as data, so the validator warns that they are never compared with a
  run.
