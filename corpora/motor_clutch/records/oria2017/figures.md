# Figure readings of oria2017

All readings are code readings (`figures/<id>.py`), rendered at 1200 dpi from the PDF (crop in
`figures.yaml`). Shared code, each with its method in its docstring:

- `figures/_kit.py`: the model panels of Figs. 2-3 (first pass) and the marker panels of Fig. 1g and
  Extended Data Figs. 1d, 3a, 3b (axes from the tick marks; filled/open markers; SEM bars).
- `figures/_blobs.py` (second pass): the marker panels of Extended Data Fig. 4, where open red circles carry
  their caps inside the ring and lie over the black disks. Axes as `_kit.calibrate`; a marker is the
  equator band of its hole-filled mask.
- `figures/_bars.py` (second pass): bar charts (Figs. 1c, 4c, 4f; Extended Data Figs. 2b, 3d) and
  histograms (Extended Data Figs. 1c, 5c, 6c, 6d).

Misfit is the RMS (`_kit`) or largest (`_bars`) residual of the tick fit, in px at 1200 dpi.

## First pass (model panels; unchanged)

Every reading of a model panel is taken at 0.1, 0.5, 1.5, 5, 11, 18, 30 and 150 kPa: the gels of Fig. 1
(0.5-150 kPa; the nominal values are printed under the micrographs of Figs. 1d, 2d, 2f, 3b, 3d) plus
0.1 kPa, where the model lines start. One simulation sweep per configuration is compared with both the
model line and the measurements. A position with no point is read as None with a note.

- **Fig. 2c**: rd_f2c_line50/100/200 (red, black, blue model lines), rd_f2c_data50/100/200 (measured
  adhesion length, the Fig. 1e data drawn again, SEM bars). Log x calibrated on 0.1-100 kPa, the
  'Glass' tick left out.
- **Fig. 2e**: rd_f2e_line50/100, rd_f2e_data50/100: model lines and measured tractions.
- **Fig. 2g**: rd_f2g_line50/100, rd_f2g_data50/100: model lines and measured actin speed.
- **Fig. 3c**: rd_f3c_line_dis (dashed, 50 nm disordered), rd_f3c_data_ord/dis (filled and open points).
- **Fig. 3e**: rd_f3e_line_dis, rd_f3e_data_ord/dis: the same for tractions.
- **Fig. 3g**: rd_f3g_line_dis, rd_f3g_data_ord/dis: 100 nm, adhesion length.
- **Fig. 3i**: rd_f3i_line_dis, rd_f3i_data_ord/dis: 100 nm, tractions.

Notes: the solid (ordered) lines of Fig. 3 are the Fig. 2 lines drawn again and are not read twice; the
ordered points of Fig. 3 are compared with those of Fig. 2 (consistency). Lines are read across the
markers sitting on them; dashed lines from their dashes, and where dashed and solid lines run together
the interval spans both. Many SEM bars are hidden inside the markers and reported as at most the marker.

## Second pass (measurements)

None of these is predicted by a model of this record. They are recorded as measurements (origin
`measured`) for models of other papers.

- **Fig. 1c**: rd_f1c, adhesion length on glass, bars 1-4 (condition_index): homogeneous cRGD (green), 30,
  50, 100 nm (blue, red, black). y ticks 0, 1, 2; misfit 0.2 px. SEM caps read above each bar (short caps
  just above the 50- and 100-nm bars); lower halves are the mirror. No model run: glass has no rigidity
  for the clutch model, and the homogeneous layer has no spacing.
- **Fig. 1e**: not read again. Its points are the Fig. 2c data (caption of Fig. 2c: 'data points, from
  Fig. 1e'), already read as rd_f2c_data*. Its glass points are left out: glass has no Young's modulus
  on the axis.
- **Fig. 1g**: rd_f1g_50/100/200, nuclear/cytosolic YAP ratio, red/black/blue filled points at 0.5-150 kPa
  with SEM bars. Log x 0.1-1,000, y 0.5-3.5. At 0.5 kPa the three markers overlap (blue on top); each is
  found by its own colour, and hidden bar ends are mirrored (noted).
- **Fig. 4c**: rd_f4c, adhesion length at 150 kPa, 100 nm: control, 5 uM, 15 uM blebbistatin (bars 1-3;
  black, grey, light grey, each with a ~9 px black outline whose centre is the value). Misfit 0.0 px.
- **Fig. 4f**: rd_f4f, adhesion length at 30 kPa, 100 nm: control, 1 nM calyculin A. The 0.0 tick lies on
  the x axis line and is not found; the four ticks above it calibrate the axis (misfit 0.2 px). The model's
  prediction for Figs. 4c, f is given only in words and as the schematic curves of Figs. 4a, d (no axis
  values), so no run.
- **Extended Data Fig. 1c**: rd_ed1c_glass (outlined bins: 100-nm pattern on glass), rd_ed1c_gel (red bins:
  30 kPa gel). Outlined bins from their dark sides standing on the axis (5 bins, 65-115 nm); filled bins on
  the lattice of those sides (13 bins). Not read: the bins under 1% drawn along the axis (glass, 115-145 nm;
  their tops merge with the axis line) and the red bin at 65-75 nm, hidden under the glass bin at the
  axis. Misfit 2.4 px (y), 1.0 px (x).
- **Extended Data Fig. 1d**: rd_ed1d, mean nanodot distance (100-nm pattern) on gels at 1.5, 5, 11, 30 kPa,
  with bars that the caption does not define (error_bars: unstated).
- **Extended Data Fig. 2b**: rd_ed2b, % spread cells, bars 1-4: cRGD + nanodots, RGE + nanodots, cRGD -
  nanodots, cRGD + nanodots + anti-a5b1 (black, green, orange, blue; outlined). SEM. Misfit 1.1 px.
- **Extended Data Fig. 3a**: rd_ed3a_50/100/200, phospho-paxillin recruitment. The red and black points at
  0.5 kPa lie behind the blue one and are not read; glass points not read.
- **Extended Data Fig. 3b**: rd_ed3b_50/100/200, cell spreading area. The red points at 0.5, 1.5 and 30 kPa
  are hidden behind the black ones (only slivers and caps show) and are not read; glass not read.
- **Extended Data Fig. 3d**: rd_ed3d_50/100, GFP-paxillin adhesion length at 30 and 150 kPa (grouped bars;
  x = the printed group rigidity). The black bars' outline is taken from the red bars beside them
  (`ref` bars, ~18 px stroke). Misfit 1.6 px.
- **Extended Data Fig. 4b, d, f, h**: rd_ed4{b,d,f,h}_50 (red open) and _100 (black filled), adhesion length
  of myoepithelial cells on GFOGER (b, at 1.5, 30, 150 kPa) and of HUVECs, MEFs, MCF 10As on cRGD (d, f, h,
  at 5, 30, 150 kPa). Read with `_blobs.py`. Where the red ring lies over the black disk (b at 1.5 kPa; d, h
  at 5 kPa) the black marker is read from its visible part with +- r as interval (noted). Most SEM bars of
  the red rings stay inside the ring and are reported as at most the marker. Glass points not read. No
  run: the model is calibrated on breast myoepithelial cells with cRGD; the paper says the thresholds
  'varied' between cell types and gives no parameters for them, so a run would be a cross-cell-type
  prediction the paper does not make.
- **Extended Data Fig. 5c**: rd_ed5c_30 (outlined, 30 kPa) and rd_ed5c_150 (red, 150 kPa), distances between
  phospho-paxillin clusters (STORM), 19 and 20 bins. Misfit 2.1 px (y), 2.2 px (x).
- **Extended Data Fig. 6c, d**: rd_ed6c_ord/dis (50 nm) and rd_ed6d_ord/dis (100 nm), interparticle distances
  of ordered (outlined) and disordered (red) patterns on glass. The 0 tick of Fig. 6c lies under the y axis
  and is not used. The bins under 1% drawn along the axis (6d ordered, 115-145 nm) are not read.

Findings
- rd_ed1c_glass and rd_ed6d_ord read the same bin by bin: one measurement drawn twice
  (cmp_ed6d_ord_vs_ed1c_glass; q_glass_histogram_twice).
- Extended Data Fig. 6 is the figure the Methods mean for the klink distribution (q_disorder_figure_reference
  says Fig. 4 is cited instead). Its histograms are now read, but they cannot settle q_disorder, because the
  rule turning a distance into klink is not stated (q_disorder_histograms).

## Left out

- **Fig. 1a, 1b, 1d, 1f; 2d, 2f; 3b, 3d, 3f, 3h; 4b, 4e**: drawings, micrographs, traction maps and
  kymographs.
- **Figs. 2a, 2b, 3a, 4a, 4d**: schematics with no axis values.
- **Extended Data Figs. 1a, 1b, 2a, 3c, 4a, 4c, 4e, 4g, 5a, 6a, 6b**: micrographs.
- **Extended Data Fig. 5b**: pair-correlation functions g(r) of single adhesions (one colour per adhesion);
  five curves per panel cross and overlap throughout, and each is one adhesion's sample, like a single
  trajectory.
