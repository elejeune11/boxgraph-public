# Figures of mathur2024

Figure pass of 2026-12-03. Every reading is made by the record's own code in `figures/`, which every build
runs on the page region rendered at the reading's dpi; `figwork/` holds scratch renders and the check
overlays (magenta marks), which were inspected for every reading. Only printed tick labels are typed into
the code. An earlier pass had left reading code for Fig 2B and Fig 3D but no `figures.yaml`; that code is
kept, with fixes to its axis finding (Fig 2B: the rotated y-axis title and the '0.0' label were taken for
axis and tick; Fig 3D: the solid median line, which joins both outlines, was not found).

No model in the record can produce any of these values (the FEM solver `angiomt_fem` acts on the authors'
images, not attached; `q_fem_not_runnable`), so no run or sweep uses them; they are recorded for later
models and for consistency checks.

## Fig 1 (p. 4)

- **1A** process-flow drawing; **1B** segmented image; **1C** boundary overlay on a micrograph; **1D-E**
  meshed domains and edge nodes; **1F** element-quality colour map: drawings and images, no values to
  read. Left out.
- **1G** read: `fig1g_img1`, `fig1g_img2`, `fig1g_img3` (datums `quality_fig1g_img1..3`), one per violin
  (Image # 1 red, 2 orange, 3 yellow). For each violin: x = 0, the left end of the coloured line (smallest
  element quality, if the violin is drawn to the data range: the paper does not say) and x = 50, the thick
  black dashed median line. Calibrated on the x ticks labelled 0.0, 0.5, 1.0 (1st, 3rd, 5th of five
  ticks), misfit 0.0 px at 1650 dpi. Values: minima 0.268, 0.268, 0.020; medians 0.979 for all three
  (+-0.004-0.007). The thin dotted quartile lines are too faint to read. The means printed inside the panel
  (0.9670, 0.9672, 0.9669) are recorded as `quality_mean_img1..3`; they are not drawn, so there is nothing
  to compare them with. Together they support the p. 6 claim (`q_fig_printed_stats`) that average element
  qualities are "greater than 0.9", although image 3 holds elements down to about 0.02.

## Fig 2 (p. 8)

- **2A** micrographs, binarized images and oxygen colour maps: no values. Left out.
- **2B** read: `fig2b_vessel` (yellow 'Vessel' trace, datum `vessel_ox_fig2b`) and `fig2b_tissue` (red
  'Tissue' trace, datum `tissue_ox_fig2b`), at vessel coverage 10, 15, ..., 65, 69. Vector art at 900 dpi;
  calibrated on the x ticks 0-80 and the y ticks 0.0, 0.5, 1.0, misfits 0.3 px (x) and 0.2 px (y). The
  trace joins one point per image of the 500, so below coverage ~45 neighbouring images scatter widely. Each
  value is therefore the middle of every inked row of that colour within +-2 px of the coverage, and its
  interval spans them all (up to +-0.17 at coverage 20-25). Above coverage 50 the traces are single lines
  (vessel ~0.92-0.97, tissue ~0.71-0.76).

## Fig 3 (p. 9)

- **3A** brightfield image and pO2 colour micrograph (Itoh 1994); **3B** binarized image and AngioMT colour
  maps; **3C** schematic: no values. Left out.
- **3D** read: `fig3d_constant` (upper violin) and `fig3d_nonlinear` (lower violin): the dashed, solid
  and dashed vertical lines, read as the 25th, 50th and 75th percentiles (datums
  `ratio_quartiles_constant_fig`, `ratio_quartiles_nonlinear_fig`). Raster at 900 dpi, calibrated on the
  ticks 0-4 (misfit 0.4 px), with half the raster's blur (2 px) added to each interval. The statistics
  printed inside the panel are recorded as `ratio_quartiles_*_printed` and `ratio_mean_*`, and compared
  with the drawn lines (`cmp_fig3d_constant_quartiles`, `cmp_fig3d_nonlinear_quartiles`, consistency):
  drawn 0.825 / 0.997 / 1.243 against printed 0.816 / 0.990 / 1.234 (constant), and 0.856 / 1.012 / 1.197
  against 0.844 / 1.000 / 1.185 (non-linear). All six agree within the reading interval (+-0.015), but
  every drawn line sits 0.007-0.012 above its printed value: a common offset of about 4 px. That could be
  where the plotting software placed the lines against the ticks, or a shift in the raster; the printed
  numbers are not in doubt. The drawn interquartile ranges (0.42 constant, 0.34 non-linear) confirm the
  printed ones, which bears on the "reduced variance" claim of p. 10 (`q_fig_printed_stats`): with
  non-linear kinetics the interquartile range is smaller, as claimed.
- **3E, 3F** left out. The scatter panels hold tens of thousands of overlapping pixel pairs (a solid
  cloud, no single points), and the r printed on them (0.359, 0.597) is already a datum. The diagonal
  histograms of grayscale values (0-255) have bars about one grey level wide, narrower than the embedded
  raster's own pixels, so they cannot be told apart.

## Fig 4 (p. 11)

All four panels are rasters enlarged about 5.5 times at 1650 dpi (native pixel 6 px, measured from the
image). Each holds a box plot in its own axes above a density histogram with a KDE line, over the
500-image dataset.

- **4A** read: `fig4a_hist` (datum `flux_hist_fig4a`), 6 bars of width 1/6 from 0 to 1, and `fig4a_box`
  (datum `flux_box_fig4a`): whisker ends at 0.00 and 1.00, quartiles 0.378 and 0.629, median 0.506.
- **4B** read: `fig4b_hist` (datum `vessel_ox_hist_fig4b`), 6 bars of width about 0.163, and `fig4b_box`
  (datum `vessel_ox_box_fig4b`): ends -0.018 and 1.00, quartiles 0.174 and 0.863, median 0.417.
- **4C** read: `fig4c_hist` (datum `tissue_ox_hist_fig4c`), 6 bars of width about 0.128 from 0 to about
  0.77, and `fig4c_box` (datum `tissue_ox_box_fig4c`): ends 0.005 and 0.751, quartiles 0.082 and 0.606,
  median 0.242.
- **4D** read: `fig4d_hist` (datum `connectivity_hist_fig4d`), 8 bars of width about 0.126, and
  `fig4d_box` (datum `connectivity_box_fig4d`): minimum, first quartile and median all at about 0.00. The
  left box edge and cap lie under the green median line; this matches the first bar's 70% share. Third
  quartile 0.515, maximum 1.00.
- How the histograms are read. The bars are found by the fill colour (the commonest coloured pixel above
  the x axis). The bin edges come from the faint separator columns between bars; their equal-bin grid
  fits within 1-8 px. Each bar's top is the highest row shared by at least 15% of its inner columns,
  because the thick KDE line hides the top in other columns. The y axis is read piecewise between
  neighbouring ticks, and each interval also covers a straight-line fit. This matters in 4A, whose
  1.75-2.00 tick gap is wider than the others (misfit 24.6 px; `q_fig4_axes`). The bar areas sum to
  0.973, 0.982, 0.993 and 0.985, close to the 1 a density histogram must give.
- How the box plots are read. The box edges are the blue columns, the median the green one, and the
  whisker caps the black ones. The whisker ends are read as minimum and maximum, since no outlier points
  are drawn. The box axes have no tick labels, so they are read on the histogram's x calibration,
  assuming the two axes share x. In 4B this looks off by about 0.02: the left cap sits below 0 and below
  the first bin edge (`q_fig4_axes`).
- Cross-checks with Fig 2B. 'Vascular Oxygen' and 'Oxygen Delivery' (Figs 4B, 4C) are the per-image
  vessel and tissue oxygenation of Fig 2B (same quantities in this record). Fig 4C's range (0 to 0.75)
  matches Fig 2B's tissue trace, which tops out near 0.77. Fig 4B's maximum of 1.00 is above every value
  the Fig 2B vessel trace reaches (about 0.98 at most). This is within the box-plot offset noted above,
  so it is not a finding.
- **4E** left out. The heatmap of the three variables for each of the 500 images is drawn as stripes
  narrower than the raster's native pixels and cannot be told apart. The micrographs and the
  growth-factor table beside it hold no plotted values.

## Fig 5 (p. 13)

- **5A** segmented image; **5B, 5C** oxygen colour maps without and with the islet: images, no values to
  read (a colour map could only be sampled pixel by pixel). Left out. Supplementary S1-S3 Figs and S1-S4
  Tables are not attached.
