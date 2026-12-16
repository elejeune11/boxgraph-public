# Figures of prinz2003

Every plot of values in the paper was read with calibrated reading code (`figures/*.py`, shared
helpers `_cal.py`, `_hist.py`, `_inset.py`, `_f7f.py`, `_f7d.py`, `_f8b.py`, `_f9b.py`,
`_f9circ.py`, `_f10.py`), and every reading was checked with `boxgraph figure check`: the
overlays in `figwork/` show the magenta marks on the meant markers, bar tops, disc centres or
cells. Pages 7, 11 and 13 are vector-drawn but some panels are embedded rasters (Figs. 4B, 4C
insets, 4E, 7D); pages 14 and 15 are scans of print. The figure values are database statistics or
model outputs (origin `predicted`) except the PD-neuron PRC of Fig. 9B (`measured`).

## Panels

- **Fig. 2A-E, 3, 5, 7A-B, 8A, 8F, 9C-E** - single voltage traces of named neurons: left out
  (traces with no axis values to read beyond scale bars; the Fig. 2E inset numbers are printed text
  and are in `data.yaml`).
- **Fig. 2F** - scatter of about 270,000 points (area against peak): left out, a density cloud with no
  individual values.
- **Fig. 4A** - 3-D pie chart: left out; its percentages are printed as labels (63%, 3%, 0.5%, 16%,
  17%), and the slice angles are distorted by the perspective.
- **Fig. 4B** - `fig4b_rest_hist`: black histogram of resting potentials of silent neurons, log
  axis (raster). x: the major ticks -100 ... 150 mV and the 10-mV minors on one grid, misfit 2.7 px;
  y: the decade ticks 10^0 ... 10^5 fitted in log10, misfit 2.2 px. Read at 1-mV steps (half-integer
  mV); the gray reversal-potential lines are excluded by colour (fill gray < 80). Positions in empty
  bins (no value on a log axis) and at bin edges falling on the gray lines were dropped (55 of 191).
- **Fig. 4C (main)** - `fig4c_freq_hist`: spike-frequency histogram of spiking neurons, 1-Hz steps,
  0.5-129.5 Hz. x: ticks every 10 Hz with majors 0, 50, 100, misfit 2.3 px; y: 1000-neuron ticks
  with majors 10^4, 2x10^4, misfit 2.7 px.
- **Fig. 4C insets** - `fig4c_inset_{cat,cas,kca}_{slow,fast}`: six bar charts, % of slow / fast
  spikers at each grid value of ICaT, ICaS, IKCa (embedded rasters, read at 2400 dpi). y: the 11 ticks
  0 ... 100 (misfit 2.4-5.1 px: the raster places ticks on a coarse grid); bars in 6 equal slots,
  read at their edge columns clear of the white labels inside tall bars. Each inset sums to 100%
  within the readings (99.7-103%). The slow-spiker CaT inset reads 100% at 0 and 0 elsewhere, as the
  caption says ("Slow spikers have no ICaT").
- **Fig. 4D** - scatter of burst duration against period for about a million bursters: left out (a
  point cloud; no individual values).
- **Fig. 4E** - `fig4e_maxima_hist`: black histogram (maxima > 0 mV) of maxima per period, log axis
  (raster); x ticks 0 ... 500 (pointing down; the bars standing on the axis are not taken as ticks),
  misfit 1.6 px; y decades, misfit 1.2 px. Read at 3-40 and every 5 to 200; the bins at 1 and 2
  maxima reach the top of the frame (clipped, only a lower bound) and were dropped. The gray
  distribution (all maxima) is hidden behind the black one wherever it is lower and is not read.
- **Fig. 6A-B** - activity type on 2D slices of the grid (symbols): left out, categories rather than
  values on an axis; they could be checked by simulating the 36 grid points of a slice with
  stg_neuron, which would need an activity-type output (q_type_examples).
- **Fig. 7C** - a printed table; its 16 counts are entered as printed (`t7c_*`).
- **Fig. 7D** - `fig7d_{silent,tonic,bursting,irregular}`: the four segments of the stacked bars at
  0, 3 and 6 nA (raster). y: ticks every 0.1x10^6 with the long ticks at 0 and 10^6 carrying their
  labels, misfit 2.1 px; segment boundaries by grey level at columns clear of the printed words; the
  top outline of each bar (as wide as its side outlines) is taken half in, +-half. The same code read
  at 0 and 3 nA only (`fig7d_*_03`) is checked against the Fig. 7C table (`table_margins`,
  `cmp_fig7d_*_vs_table`): the 0-nA bars should be the table's column sums and the 3-nA bars its row
  sums.
- **Fig. 7E** - scatter of maxima in the first second against steady-state frequency for all neurons:
  left out (a dense cloud of about a million points; the two insets are traces).
- **Fig. 7F** - `fig7f_curve1` ... `fig7f_curve5`: the five fI curves at 0, 3 and 6 nA (vector).
  Broken y axis: each segment fitted on its own (upper 40, 45 and 1-Hz minors, misfit 1.9 px; lower
  0, 5, 10 and 1-Hz minors, misfit 2.3 px); x: majors 0, 3, 6 and 1-nA minors, misfit 0.5 px.
  Markers are found as bands of ink in a +-32-px window around each current and identified by their
  order from the top; at 0 nA the asterisk (3) and circle (5) overlap in one blob and are located
  from its top and bottom edges with the marker sizes measured at 3 nA (wider interval). Compared
  with the new model `stg_fi` (`cmp_fi_curve1..5`).
- **Fig. 8B** - `fig8b_prc1` ... `fig8b_prc4` (earlier pass): the four example PRCs at the 10
  simulated phases; broken y axis, each segment fitted to its own ticks; markers by morphological
  opening. Compared with the new model `stg_prc` (`cmp_prc_prc1..4`).
- **Fig. 8C** - `fig8c_delay_hist` (all bars) and `fig8c_bar100` (the 100% bar): bars at 0, 10, ...,
  100%. y: majors 0 ... 3x10^5 with 0.5x10^5 minors, misfit 1.6 px; bars may carry an outline, so
  their top is read a quarter of the axis-line width below the edge, +-a quarter. Checked: the 100%
  bar against the 7,197 PRCs with delays at all phases (`value_at`, `cmp_fig8c_bar100`); the 0% bar
  is empty, as the text says (no PRC with advances only). The sum of the bars is not compared with the
  1,065,225 PRCs (q_figure_sums).
- **Fig. 8D** - `fig8d_neutral_hist`: histogram of neutral phases at 0.01 steps, 0.005-0.795; misfit
  2.2 px (x), 1.2 px (y). It is empty from 0.755 on, consistent with "All bursters respond with delays
  to inputs in last 20% of their period", and drops between 0.6 and 0.7 as the text says.
- **Fig. 8E** - `fig8e_min_hist` (black) and `fig8e_max_hist` (gray, fill gray 100-160): histograms of
  the minimum and maximum phase response, 0.01 steps; misfit 2.7 px (x), 1.8 px (y). The gray is read
  from 0.155 on, clear of the black tail.
- **Fig. 9A** - nested, overlapping circles for the 5 search steps: left out; their counts (1,679,616,
  1,120,235, 200,986, 8,047, 80) are printed in the text, and the stages are not values on an axis.
- **Fig. 9B** - `fig9b_pd_measured` (the PD-neuron dots, measured, n = 3, every dot; no error bars)
  and `fig9b_bestfit` (the thick black line at the 10 phases), earlier pass. Compared with `stg_prc`
  run on the Fig. 9D conductances: `cmp_prc_fig9d` (reproduction of the black line) and
  `cmp_prc_fig9d_vs_pd` (fit quality against the dots, at the dots' phases). The 34 dark-gray and 45
  light-gray model PRCs are left out: their conductances are not printed and the lines cannot be told
  apart.
- **Fig. 9F, 9G** - `fig9f_black`, `fig9f_white`, `fig9g_black`, `fig9g_white`: circles whose areas
  give candidate counts per INa / IH grid value, against the printed scale circles (10,000; 100).
  Disc areas by pixel count (filled), the white disc by its hole; +-2 px on every edge for the ink
  spread of the scanned print. Not compared (no model gives counts per grid value); their sums
  against the printed counts of the search steps are discussed in q_figure_sums. The 9F white discs
  are absent at INa = 0 and the 9G white discs put all candidates at IH = 0.01 mS/cm2, as the text
  and caption say.
- **Fig. 10** - the conductance table is printed text (in `data.yaml`); the similarity matrix is
  read row by row (`fig10_row1` ... `fig10_row9`) by matching each cell's grey to the legend
  swatches (8 = white ... 2 = black; all seven levels distinct by 42 grey units), and compared with the
  counts of identical conductances computed from the table (`similarity_row`, `cmp_similarity_row*`).
  The decoded matrix is symmetric with 8 on the diagonal.

## What the readings found

- fI curves (Fig. 7F, `stg_fi`): curves 1, 2, 3 and 5 reproduced at all three currents; curve 4 not
  at 6 nA (q_fi_curve4).
- PRCs (Figs. 8B, 9B, `stg_prc`): the Fig. 9D best fit and PRC 2 reproduced point by point; PRC 3
  reproduced only within the input-rounding bands (a skipped burst at phases 0.1-0.2,
  q_prc3_skipped_burst); PRC 1 and PRC 4 not reproduced, parallel but shifted (q_prc_offsets). The
  best-fit PRC against the PD-neuron dots: fit quality passes at every dot, within wide rounding bands.
- Fig. 7D against the Fig. 7C table: silent, bursting and irregular reproduced, tonically active
  close. Fig. 8C 100% bar against 7,197: reproduced. Fig. 10 matrix against its table: all 9 rows
  reproduced.

## What the figures settle

- **q_input_current_sign**: Fig. 7F settles it. With the injected current taken as depolarizing for
  positive values (stg_fi adds I to the membrane equation with the sign opposite to the printed
  "-I_input"), curves 1, 2, 3 and 5 are reproduced; with the printed sign the 3- and 6-nA steps would
  hyperpolarize these tonically firing neurons and lower their frequencies. See q_fig7f_current_sign.
- The neighbour statements of p. 15 were the only check on the Fig. 10 matrix; the matrix itself is
  now compared with the table cell by cell, and agrees.
- The text's statements that no PRC advances at all phases, that every burster is delayed by inputs
  in the last 20% of its period, and that IH must be about 0.01 mS/cm2 for the final candidates, agree
  with the readings of Figs. 8C, 8D and 9G (empty 0% bar; no neutral phase above 0.75; white discs only
  at 0.01).
