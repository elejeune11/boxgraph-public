# Figures of adebowale2021

Every reading is by the record's own code in `figures/`. First pass: `_common.py` (shared
helpers) and one file per reading. Second pass (2026-12-01): `_violin.py` (violin and
scatter medians), `_bars.py` (bar charts) and `_markers.py` (scatter points and curves).
All axes are calibrated from the tick marks in the image, matched to the printed labels
that each reading file lists. The misfit is printed in every value's note and is part of
its interval. Every reading was checked with `boxgraph figure check`, and the overlay
(`figwork/<id>.png`) was inspected: the magenta crosses sit on the median lines, bar tops,
markers or curves meant.

## Read

### First pass (unchanged)
- Fig. 1c: `fig1c_t_half`. Measured stress-relaxation half times, open bars with s.e.m.
  The log axis is calibrated on all its tick marks. The medium and fast error bars are
  hidden in the points and the outline, so they are taken as the outline's thickness.
- Fig. 5h: `fig5h_fast`, `fig5h_med`, `fig5h_slow`. Simulated MSD, shortest delay only
  (~26 min).
- Fig. 5l: `fig5l_bond_lifetime`. Simulated bond lifetime against tau_s, ten points with
  s.e.m. bars.
- Fig. 6b, c (simulated) and 6e, f (measured): median lines of the fast and slow columns.

### Second pass: violin plots (dashed median lines, `_violin.violin_medians`)
Categories come from the tick marks under the x axis. Panels drawn without ticks use the
centres of the inked column groups (the violins), as each note says. The median is the
darkness-weighted centre of a thin band of grey dashes. Its interval is half the line's
thickness at half darkness (8–16 px at 1200 dpi) plus the y misfit (0.0–1.6 px).
- Fig. 1f `fig1f_speed`, 1h `fig1h_speed`, 1j `fig1j_speed`, 1l `fig1l_speed`: measured
  speeds (HT-1080 on IPNs; HT-1080 on PA and glass; MDA-MB-231; MCF-10A). All categories
  were read.
- Fig. 2c `fig2c_circularity`, 2d `fig2d_area`: all six categories.
- Fig. 3d `fig3d_multi_protrusions`; 3h `fig3h_speed`; 3j `fig3j_speed`: all categories.
- Fig. 4d `fig4d_traction`: only Fast. The slow violin is squeezed against zero, and its
  median is hidden in its outline.
- Fig. 4e `fig4e_traction`, 4g `fig4g_speed`, 4h `fig4h_speed`, 4i `fig4i_speed`: all
  categories.

### Second pass: scatter plots with solid median lines (`_violin.scatter_medians`)
A median line is a band of grey rows (at most 40 rows) that spans at least half the
category band, sits inside it and is centred on it. The markers can hide parts of the
line. A category is left out when the line is hidden in its markers.
- Fig. 3c `fig3c_protrusions` (both; the slow median lies on the axis, among the markers);
  3g `fig3g_myosinx` (both).
- Fig. 4b, bottom `fig4b_na_area`: Slow only. The fast and glass medians are inside dense
  clouds of markers. The glass markers are black, the same colour as the line.
- Fig. 5b `fig5b_cms_speed`, 5d, 5e: both columns. Fig. 5c: 40-kPa only (the 2-kPa line
  is hidden in the red markers). Fig. 5f: Fast only (the -myosin line, near 0.1, is hidden
  in the markers). These are CMS predictions, origin `predicted`.
- Supplementary Fig. 2b `sfig2b_calcium`: slow and matrigel. The fast line is hidden in its
  markers, and the glass line among the open black squares.
- Supplementary Fig. 4a `sfig4a_aspect`, 4b `sfig4b_area` (CMS cell shape): both columns.
  These SI panels are raster images with thick spines; the ticks are found from the spine's
  outer edge over all rows.

### Second pass: bars (`_bars.py`)
- Fig. 1a `fig1a_modulus`: Young's modulus, four open bars on a log axis that is
  calibrated on all of its ticks (misfit 1.5 px). The bar top is the topmost row that the
  colour fills to 95% of the bar width; rows of markers leave gaps. The s.e.m. caps cannot
  be separated from the markers, so each bar is reported as the outline's thickness. The
  readings, 1.52, 1.57, 1.60 and 1.71 kPa, agree with Supplementary Table 1 (1.6, 1.6,
  1.7 and 1.8 kPa ± s.d.).
- Fig. 5n `fig5n_detachment`: detachment probability. Both bars are read with their black
  95% CI caps: fast 0.219 [0.163, 0.282], slow 0.367 [0.301, 0.441].

### Second pass: markers and curves (`_markers.py`)
Log axes are calibrated in one of two ways. Where the labelled decades are the longest,
evenly spaced ticks (vector panels), those ticks are used. On the raster panels, every
tick, major and minor, is fitted to 1–9 × 10^k positions counted from the box corner,
which carries the first label. The misfit is 0.2–2.9 px in x and 0.2–4.8 px in y.

Markers are colour blobs (with holes filled; an opening removes fit lines of the same
colour), read at their centroids. The interval is a quarter of the marker size plus the
misfit. A marker is left out when it is overlapping, clipped, or partly hidden behind
another series (its height and width differ by more than a third). In Fig. 1e, g, i, k
this drops the first delay (10 min, clipped by the spine) and the dense run of markers
past ~100–140 min.
- Fig. 1e `fig1e_fast`, `fig1e_slow`; 1g `fig1g_2kpa`; 1i `fig1i_fast`, `fig1i_slow`; 1k
  `fig1k_fast`, `fig1k_slow`: measured MSD against delay. The delays come out at 20, 30,
  ... min to within 0.5 min, which checks the x calibration.
- Fig. 5h `fig5h_fast_all`, `fig5h_med_all`, `fig5h_slow_all`: every simulated MSD marker
  (the first pass read only the shortest delay). Slow loses one marker, merged with a fit
  line.
- Fig. 5i `fig5i_msd`: ten simulated MSDs against tau_s, with their error bars (the bar
  type is not stated).
- Supplementary Fig. 1c `sfig1c_fast`, `sfig1c_slow` (normalized storage modulus) and 1d
  `sfig1d_fast`, `sfig1d_med`, `sfig1d_slow` (loss tangent) against frequency.
- Fig. 1b `fig1b_fast`, `fig1b_med`, `fig1b_slow` at 1, 10, 100, 1,000 and 10,000 s, and
  `fig1b_elastic` at 1 to 1,000 s, which is where its curve ends. Each curve is a band of
  overlapping markers. The value is the middle of the band in a 7-px column, and the
  interval is the band's half-height. This test agrees with Fig. 1c: the normalized stress
  crosses 0.5 at roughly 60 s (fast), 200 s (medium) and 3,000 s (slow), against t1/2 ≈
  100, 240 and 2,200 s for a single representative test.

## What the readings settle
- q_alpha_fit: the Fig. 1e–k readings now let the exponents be refitted, but the fit range
  is still unstated. Between 20 and 120–140 min, the slope of `fig1e_fast` is about 1.6
  (printed 1.44) and that of `fig1e_slow` about 0.86 (printed 0.75), so the printed values
  probably used a wider or later range. Nothing was refitted.
- q_fig5i_delay: Fig. 5h cannot give the delay of Fig. 5i. No single delay fits all three
  substrates; see the new question q_fig5i_vs_fig5h.
- No new run or comparison was added. The measured speeds, morphology, adhesion,
  traction, calcium and rheology data have no model in this record that predicts them.
  The CMS predictions (Fig. 5b–f, Supplementary Fig. 4) come from the non-runnable CMS
  (q_cms_not_runnable). The 1D model's MSD cannot reach the long delays of Fig. 5h at an
  affordable cost (q_mc1d_runlength). Fig. 5i has no stated delay. These data are recorded
  for models in later papers.

## Left out, and why
- Fig. 1d, 2a, 2b, 3a, 3b, 3e, 3f, 3i, 4a, 4c, 4f, 5k, 6a: micrographs, cell outlines,
  western blots and displacement maps, with no values to read.
- Fig. 5m, Supplementary Figs. 5, 6 and 7: single random (stochastic) simulated
  trajectories; Fig. 5m also has no axis values. Supplementary Fig. 6's
  printed labels τ_life ~3 and ~10 min are labels on one trajectory.
- Fig. 1e, medium series (`figures/fig1e_med.py`, not used): the orange squares are hidden
  behind the fast circles at almost every delay. Fig. 1g, 40-kPa (open grey triangles) and
  glass (open black squares) series (`fig1g_40kpa.py`, `fig1g_glass.py`, not used): open
  markers in grey and black cannot be told apart from anti-aliased text and lines by
  colour. Supplementary Fig. 1c, medium series (`sfig1c_med`, not used): hidden behind the
  fast circles. Supplementary Fig. 1c, d, elastic (open red diamonds): not separated from
  the box line at 1.0 and the axis at 0.
- Fig. 2e, 5a, 5g, 5j, 6h: schematics.
- Fig. 4b, top (`fig4b_pa_number.py`, not used): the fast and slow medians are hidden in
  their marker clouds. The glass median line cannot be told from rows of three touching
  open black squares, which are of the same width and colour.
- Fig. 6d, g: scatter plots of individual filopodia; their Pearson r values are recorded as
  printed. The points of 6d overlap along a line. The medians of 6g's two axes are the
  readings of Fig. 6e and 6f.
- Supplementary Fig. 1a (`sfig1a_tand.py`, not used): the bar tops of the medium and slow
  bars are covered by their markers. The same loss tangents are printed in Supplementary
  Table 1 (recorded).
- Supplementary Fig. 1b (`sfig1b_tand.py`, not used): three points, the averages printed in
  Supplementary Table 1 and Fig. 1c. The crop's ticks were not found, and the values are
  printed elsewhere.
- Supplementary Fig. 3: clouds of hundreds of overlapping single-cell points. Its quadrant
  percentages are printed labels, not data to read.
- Supplementary Fig. 8: raw western blots.
