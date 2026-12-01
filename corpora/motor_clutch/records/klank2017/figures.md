# Figures of klank2017

Every plot that feeds a check is read by the record's own code: `figures/<reading id>.py`, each a
stub that calls the shared reader `figures/_kit.py` (method in its docstring). The article figures
are vector graphics, rendered at 1200 dpi.

**How the readings are made.** Each axis is calibrated from the image: the axis line is the longest
straight run of the axis colour (black; grey for the right axis of Fig. 4E), its tick marks are short
runs of one common length leaving it, matched in order to the printed labels; a mark at either end off
the regular spacing (a marker's outline at the corner) is dropped, a 0 (or lowest) tick hidden in the
corner is the other axis line, and a tick hidden under a marker is placed on the label grid. Misfits
are 0-1 px (in every value's note).

- Fig. 4B (`fig4b_sim`): black discs; the centre is the widest disc in the black ink near the given
  clutch number (distance transform). SEM bars: the black stem at the disc's column, ended by its cap;
  at 1000 and 1250 the bar never leaves the disc (at most the disc's edge), and at 1250 the lower end
  sits under the x axis and is taken as the mirror of the upper.
- Fig. 4C (`fig4c_*`): coloured markers joined by lines of the same colour. In a band of columns
  narrower than a marker at each sampled time, a marker is a run of rows where its hue fills most of
  the band, grown along the middle column to the marker's tips. The KO+CD44 squares lie under the
  WT+CD44 circles: a square's height is its own width (visible whole), and its centre is half a marker
  from its visible edge on the side where no other colour hides it. Hidden entirely and not read: the
  WT diamond at 0.25 h and the KO+CD44 square at 1.0 h. The black SEM stems of the two overlapping
  cohorts share a column (q_marker_overlap). The points at t = 0 (all at 0) are not read.
- Fig. 4E (`fig4e_motility`, `fig4e_survival`) and Fig. 2B (`fig2b_survival`): one marker per cohort,
  x = cohort (1 KO blue, 2 WT red, 3 KO+CD44 green, 4 WT+CD44 magenta). Motility markers are rings of
  the hue around a grey centre; survival markers are filled. The box middle is the value (a triangle's
  area centroid is also inside the interval). The KO markers sit on a y axis line: their SEM bar runs
  along the line, and its ends are the first strokes reaching out on both sides of it (ticks reach out
  on one side only); in Fig. 2B the single-animal dots drawn over the line are bridged and removed from
  the marker search by an opening wider than a dot. The horizontal bars (median ± CV/√2 of relative
  CD44) are not read: the cohorts are indexed by number.

Every reading was run through the build and its overlay checked (`figwork/ov_<id>.png`, drawn by the
engine's `read_figure`): the marks sit on the markers and bar ends meant. (The `boxgraph figure`
commands were refused in this session; the page renders and overlays were made through the package's
own `digitize.render` and `Builder.read_figure`.)

## Second pass (2026-12-01)

The first pass left out every measurement no model used. This pass reads them all. The first pass's
readings, data and comparisons above are unchanged. The new readings are stubs calling
`figures/_kit2.py`, which loads `_kit.py` (unchanged) for the axis calibration of these Excel plots
and adds readers for bars, step curves, dots, markers with x and y bars, and log axes (method in its
docstring). The series colours are RGB values sampled from each figure and matched within a distance.
Every reading was checked with `boxgraph figure check`, and its overlay (`figwork/<id>.png`) was
looked at: the marks sit on the bars, steps, dots and caps meant. Misfits are given in each value's
note.

One bullet per panel, in figure order:

- **Fig. 1A**: a schematic of plasmids and mice. Left out (a drawing, no values).
- **Fig. 1B left**: a western blot image. Left out (no values to read). **Fig. 1B right**: read,
  `fig1b_density` → `fig1b_density_pts`. The eight bars (cell lines KO 1-2, WT 1-2, KO+CD44 1-2,
  WT+CD44 1-2) are calibrated on y ticks 0-15 (misfit 0.70 px). Each line is the interval between two
  x ticks (misfit 0.46 px), and the value is the bar's top edge. The KO lines show no bar: they read 0,
  with an interval up to the axis line's upper edge. As a check, WT line 2, the normalization
  reference, reads 1.00. The medians of the line pairs are compared with the cohorts' x positions in
  Figs. 2B and 4E (`cohort_median_cd44`, `cmp_cd44_fig1b_vs_fig2b`, `cmp_cd44_fig1b_vs_fig4e`).
- **Fig. 1C, 1D**: micrographs. Left out (images, no values).
- **Fig. 2A**: read, `fig2a_ko`, `fig2a_wt`, `fig2a_kocd44`, `fig2a_wtcd44` → `fig2a_*_km`. These are
  the Kaplan-Meier steps read every 5 days. The y axis is 0-100 (misfit 0.60 px) and the x axis 0-160 d
  (misfit 0.15 px). At each x, the code takes the curve colour's rows in ±2 columns. A run one line
  thick (15-19 px) is a step, whose value is its middle. A taller run is a drop or a marker at that x,
  and the interval spans it. Times where a curve is drawn under another curve, a marker or the axis are
  left out of `at`:
  - KO: days 25, 65, 130 and 140.
  - WT: day 25, and days 110-140 (at 0, under the axis).
  - KO+CD44: days 25 and 130-140.
  - WT+CD44: day 140.

  The steps come out as multiples of 100/n (for example KO at day 30 reads 95.9, which is 23 of 24).
  The p-value table under the panel is printed text, not a plot. It is not recorded, because no model
  uses log-rank statistics.
- **Fig. 2B**: the medians were read in the first pass (`fig2b_survival`). Read in this pass:
  - `fig2b_cd44` → `fig2b_cd44_pts`: each cohort's relative CD44, which is its marker's x (x ticks 0-12,
    misfit 0.00 px). Its horizontal bar ends at caps: the nearest vertical strokes beyond the marker
    that are 30-60 px tall and centred on the marker's row. The black series line leaving the markers is
    not centred like that, so it is not taken for a cap. The KO marker sits on the y axis and shows no
    bar beyond it; its bar is reported as at most the marker's edge. The legend calls the bars
    'median ± CV/√2', which is not one of the schema's error-bar kinds, so the reading says `unstated`
    and quotes the legend.
  - `fig2b_animals_*` → `fig2b_*_animals`: the single animals (small diamonds). Every dot of the colour
    is read. A dot cut by the axis line or the series line is bridged through the black. The median
    markers are left out by their black outline, or by size (more than 4.5 dots). Dots of equal
    survival run together: each blob is one entry, with an interval over its rows. Dots under a median
    marker are not found. The code finds 17 entries of 24 KO animals, 14 of 38 WT, 14 of 29 KO+CD44 and
    14 of 20 WT+CD44; several entries are blobs of 2-3 animals. The values come out at whole days.
- **Fig. 2C**: read.
  - `fig2c_proneural`, `fig2c_proliferative`, `fig2c_mesenchymal` → `fig2c_*_pts`: the single
    patients, 25, 24 and 21 entries. Axes: y 0-500 weeks (misfit 0.45 px) and x 0-6000 (misfit 0.43 px).
    The dashed fit lines are removed by an opening (they are thinner than a dot). A dot cut by the black
    curve is bridged through it. The subtype means (large diamonds) are left out by their black outline.
    A partly hidden dot gets an interval over every centre a whole dot could have. Two pieces of one
    dot are merged, and dots run together are one blob with an interval over its rows. Not found:
    dots almost wholly under the black curve (one proneural dot near CD44 2000) and dots under other
    dots or the diamonds.
  - `fig2c_means_survival` and `fig2c_means_cd44` → `fig2c_means_*_pts`: the three subtype means with
    their SEM bars in y and in x. The red dashed line is drawn over the proliferative diamond's
    horizontal bar and caps, so the bar follower crosses overdrawn colour and takes ink just outside its
    band as the cap. The mesenchymal diamond's lower cap merges with the black curve, and its interval
    spans the curve's rows.
  - `fig2c_quadfit` → `fig2c_quadfit_curve`: the black quadratic fit, read every 500 units. CD44 2500
    is left out because the mesenchymal mean's bar crosses the curve there and the run is ambiguous.
    The subtype p-value table is printed text and is not recorded.
- **Fig. 2D**: read, `fig2d_lin_b`, `fig2d_lin_c`, `fig2d_quad_a`, `fig2d_quad_b`, `fig2d_quad_c` →
  `fig2d_*_est`. Each panel holds one blue diamond with its 95% CI (`ci95`). Each panel's own y axis
  has minor ticks as long as the labelled ones, and every k-th tick is matched to the labels (misfit
  0-0.6 px). The c panels print their three lowest labels without minus signs (`q_fig2d_axis_signs`),
  so they are calibrated on the five upper labels only. The zero line crossing a bar is not taken for a
  cap: it is longer than `line_max`. The linear slope is compared with the text's '−0.02'
  (`single_estimate`, `cmp_slope_fig2d_vs_text`). The quadratic's vertex is not checked
  (`q_fig2c_quad_vertex`).
- **Fig. 3A**: BLI images. Left out (images; the colour bar is a scale, not data).
- **Fig. 3B**: read, `fig3b_ko`, `fig3b_wt`, `fig3b_kocd44`, `fig3b_wtcd44` → `fig3b_*_bli`. These are
  the mean BLI signals at weeks 3 and 4, with SEM bars. The log axis 10^5-10^8 is calibrated on the
  exponents (misfit 0.35 px). The x axis has no ticks, so a cohort's two markers are taken left to
  right as windows 1 and 2. A marker partly covered by a dashed line gets an interval over every centre
  a full marker (sized from the legend) could have. A cap under a dashed line is found as for Fig. 2C.
  For triangles, the interval spans the box middle and the area centroid.
- **Fig. 3C**: immunohistochemistry. Left out (micrographs).
- **Fig. 4A**: single simulated and experimental trajectories. Left out (no values to read).
- **Fig. 4B, 4C**: read in the first pass (`fig4b_sim`, `fig4c_*`).
- **Fig. 4D**: read, `fig4d_ko`, `fig4d_wt`, `fig4d_kocd44`, `fig4d_wtcd44` → `fig4d_*_hist`. These are
  the histogram bars of each cohort per bin; '12+' is indexed as 12. Only 3 of the 6 y ticks are found
  outright (the thick bin boxes hide the others), and they are matched on the label grid (misfit
  0.24 px). Absent bars (KO at 12+) read 0, with an interval up to the axis line's upper edge. As a
  check, every bar comes out as a whole number of cells over n (KO 35/49, 12/49, 1/49, 1/49, 0), and
  each cohort's fractions sum to 1 within the reading precision. The p-value table is printed text.
- **Fig. 4E**: the survival and motility markers were read in the first pass. Read in this pass:
  `fig4e_cd44` → `fig4e_cd44_pts`, each cohort's relative CD44 with its caps, as in Fig. 2B (caps here
  45-75 px tall). It is compared with Fig. 2B (`cmp_cd44_fig4e_vs_fig2b`).
- **Fig. S1A**: TCGA survival against CD44. Left out: several hundred dots overlap into one mass below
  about 1000 days and cannot be told apart. The black quadratic fit is not read, because its
  coefficients are not printed and no model in the record produces it.
- **Fig. S1B**: read, `figS1b_deceased`, `figS1b_living` → `figS1b_*_hist`. This is a raster (JPEG)
  figure with two translucent histograms drawn over each other. In each bin's middle third, each pixel
  is classed as the nearest of white, pink (deceased), light blue (living) or mauve (both). A series'
  bar top is the top of its own colour or the mauve. Calibration: y ticks 0-0.3 (misfit 2.25 px), and
  13 x ticks at the bin edges (misfit 3.02 px). The JPEG edge adds 1 px to each interval.
- **Fig. S2**: BLI of each animal against time, rotated. Left out. The single animals' markers overlap
  heavily in every window and cannot be told apart. The means at weeks 3 and 4 are Fig. 3B. The later
  means are short black bars among the markers, and their cohort cannot be identified.
- **Fig. S3**: a schematic of the model. Left out (a drawing).
- **Fig. S4**: western blots of myosin isoforms. Left out (blot images; no densitometry is plotted).
- **Correction (pp. 11-12)**: has no figure.

**What the figures say about the open questions.**
- `q_mu_definition` and `q_audit_exp_mu_slope`: the Fig. 4D legend says the single-cell coefficients
  are 'calculated from single-cell MSDs over 1.5 hr'. That supports one μ per cell. The histogram's
  bins are too coarse to give each cohort's mean (and '12+' is open), so the figure does not settle
  whether Fig. 4E's means equal Eq. S13 applied to the mean MSD.
- `q_cd44_clutch_map`: the relative CD44 of each cohort is now read (Figs. 1B, 2B, 4E). It runs from 0
  to about 11 times WT line 2 and agrees across the three figures. The paper still gives no mapping
  from CD44 to clutch number.
