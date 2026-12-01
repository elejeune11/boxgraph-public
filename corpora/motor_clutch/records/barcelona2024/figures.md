# Figures of barcelona2024

## Read (figures.yaml)

### Model predictions, which the paper shows only as plots (first pass, unchanged)

- **Supplementary Fig. 15a, b** (p. 26): adhesion size and actin flow against viscosity, three series
  (0, 75, 750 HAVDI ligands), 16 viscosities 5 per decade from 10^-6 to 10^-3 N s/m. Read by marker
  colour; markers hidden under another series are bounded by what covers them (see `q_hidden_markers`).
- **Fig. 3f** (p. 6) and **Fig. 4d** (p. 8): the same predictions as bars at 10^-6, 10^-4 and 10^-3 N s/m.
  Read at the middle of each bar's top outline; a bar with no visible height is read at the axis line.

These readings are by `figures/_common.py`: it finds the axis lines and the tick marks in the image and fits the
printed tick labels to them, finds each series by its legend colour, and gives each value an interval from the
marker's or outline's extent in pixels plus the axis-fit misfit.

### Measurements in the Supplementary Information (this pass)

No source-data sheet covers these panels (the workbook of barcelona2024_data has the main-figure panels only), so
they are read from the figures. Every one is a plot of group means with SD bars (as each caption says, except
Supplementary Fig. 2, whose caption does not say: `error_bars: unstated`). x is the group number left to right
(`condition_index`); each reading's `what` names the groups. Each datum carries the mean (with its interval) and
the SD bar's two ends. No model of this record predicts them (see below).

How they are read: `figures/_dotplot.py`. The y axis is the leftmost long unbroken dark column; its ticks are the
dark runs touching it from the left, fitted by least squares to the printed labels (misfit reported and added to
every interval; it is below 0.5 % of the axis range in every panel, at most 19 um^2 on a 6000 um^2 axis for
Supplementary Fig. 9a and 3.3 on 5000 for 4b). Two ways of finding the groups:
`read_groups` takes the mean lines left to right (used for the vector panels, Supplementary Figs. 1, 3a, 5, 7);
`read_grid` places the groups on the grid of the category ticks under the x axis (spacing = the commonest distance
between neighbouring wide segments) and in each group's window takes the widest short black segment whose error
bar stem runs about equally far up and down (mean +/- SD is symmetric; caps and bracket feet have a stem on one
side only). The mean is the segment's centre row, its interval the segment's thickness plus the misfit; the SD bar
ends are the caps' centre rows, widened to their outer edges plus the misfit. Lower ends that reach the x axis are
reported as clipped. Every reading was checked on its overlay (`figwork/<reading id>.png`): the magenta marks sit
on the mean lines.

- **Supplementary Fig. 1** (p. 13), hMSC cell area, 9 groups: `s01_area_read`. Group 2's SD is within its
  mean line's thickness and is reported as such (the small caps are buried in the dots).
- **Supplementary Fig. 2h** (p. 14), ligand intensity, 7 bars: `s02h_intensity_read` (`figures/s02h_intensity.py`):
  bar top = top of the coloured fill beside the stem; error bar = the dark stem (black or black blended into the
  fill) above and inside the bar. Bars 1-3's error bars are too short to separate from the bar edge and are not
  read; the bar heights are.
- **Supplementary Fig. 2j** (p. 14), bilayer diffusion coefficient before / after neutravidin at 0, 1, 5 %
  functionalisation: `s02j_before_read`, `s02j_after_read` (`figures/_colourpoints.py`: marker = tallest run of
  rows of the series' colour wider than a stem; bar ends = caps of the series' colour). The red 'After' marker at
  0 % lies entirely under the blue one and is not read. These are the measured bilayer diffusion coefficients
  from which a surface viscosity follows in bennett2018's approach; this record's models take the ligand
  viscosity as given, so no run uses them.
- **Supplementary Fig. 3a** (p. 15), hMSC N-cadherin intensity, 9 groups: `s03a_ncad_read`.
- **Supplementary Fig. 4a, b, c** (p. 16), hMSC cell area at 0.02, 0.2, 2 % RGD with five (a, b) or four (c)
  HAVDI conditions per surface: `s04a_area_read`, `s04b_area_read`, `s04c_area_read` (9, 9 and 6 groups). The
  groups drawn with filled black dots or thick open circles are left out: their mean lines and stems are lost in
  the black marks (low-resolution raster). Which four HAVDI conditions panel c shows is not printed
  (`q_fig_s4_labels`).
- **Supplementary Fig. 4e-j** (p. 16), integrin alphav cluster area: `s04e_cluster_read` ... `s04j_cluster_read`.
  The first group (filled black dots) is left out in every panel, and in panel j also the last (a solid blob of
  open circles); the open-circle groups of e-i show their mean line and caps and are read. Panel i's title says
  DPPC, the caption glass (`q_fig_s4_labels`).
- **Supplementary Fig. 5** (p. 17), hMSC YAP ratio, 9 groups: `s05_yap_read` (blurred raster; read correctly).
- **Supplementary Fig. 6b-e** (p. 18): left out. Intensity profiles along one line through one adhesion of one
  representative cell (single traces).
- **Supplementary Fig. 7a, b, c** (p. 19), hMSC differentiation markers (P-RUNX2/RUNX2, SOX9, PPARgamma), 9 groups
  each: `s07a_runx2_read`, `s07b_sox9_read`, `s07c_ppar_read`. (The page's text layer also holds an older,
  hidden version of a Y201 figure; only what the page shows is read.)
- **Supplementary Fig. 8a** (p. 20), hMSC FA number, 9 groups: `s08a_fanum_read`.
- **Supplementary Fig. 9a-i** (p. 21), Y201 cell area, FA length, YAP, and differentiation markers with RGD
  density or HAVDI, 9 groups each: `s09a_area_read` ... `s09i_ppar_read` (coarse raster, about 11 px per source
  pixel at the render; intervals include that).
- **Supplementary Fig. 10a** (p. 22), N-cadherin of talin-overexpressing Y201, 9 groups: `s10a_ncad_read` (thin
  mean lines; read with a lower thickness threshold). **10b, c**, Y201 FA length with Jasplakinolide on DOPC and
  DPPC, 6 groups each: `s10b_falen_read`, `s10c_falen_read`.
- **Supplementary Fig. 11a** (p. 23), beta-catenin, 3 groups: `s11a_bcat_read`. **11b**, Y201 FA number, 9 groups:
  `s11b_fanum_read`, 6 read; groups 1 and 4 (SD within the dot cluster, no line found) and 8 (mean line not
  distinguished from the stem among the dots) are left out.
- **Supplementary Fig. 12a, c, e** (p. 24), SCFS adhesion force: `s12a_scfs_read` (8 of 9: the last group's mean
  line is not found), `s12c_scfs_read`, `s12e_scfs_read` (its middle category tick is lost in the raster and is
  placed halfway between the outer two, which the found groups confirm). Panel e's cell type is uncertain
  (`q_fig_s12e_cells`). **12b, d, f**: left out, representative single force curves.
- **Supplementary Fig. 13a** (p. 25), Y201 actin flow, RGD / + high HAVDI / + N-cadh Ab on three surfaces:
  `s13a_flow_read`, 8 of 9 (the open-circle N-cadh Ab group on glass is not found). It bears on `q_flow_claim`:
  see `q_fig_s13_flows`.

### Why no runs or comparisons for the measurements

The record's models predict adhesion size and actin flow as functions of the ligand viscosity, for 0, 75 or 750
HAVDI ligands. The measured plots are indexed by substrate (DOPC, DPPC, glass) and by ligand percentages, not by a
viscosity, and the paper gives a viscosity only for DPPC (10^-4 N s/m) and none for glass; so a sweep over these
data's x positions cannot feed the models, and no comparison is made. The quantitative gap between model and
measured flows is recorded as `q_flow_claim` (main figure, source data) and `q_fig_s13_flows` (Supplementary
Fig. 13a). The measurements stay in the record for later papers' models.

## Not read here

- **Measured data with source data.** Figs. 1c–g, 2b–e, 2g–i, 3d, 3e, 3g–i, 4a–c, 4f, 4g: the paper's
  source-data workbook (`corpus/motor_clutch/data/barcelona2024_data.xlsx`, one sheet per panel, e.g.
  'Figure 4c' for actin flow, 'Figure 3e' for FA length, 'Figura 4a' for SCFS adhesion force) has the
  per-cell values; they belong to the separate record barcelona2024_data, which is read from those sheets,
  not from the plots. The workbook's sheet 'Figure 3f' only says "Model" (no values), so the model panels
  are read here.
- **Drawings, micrographs, kymographs and single traces**: Figs. 1a, b, h; 2a, f; 3a–c; 4b (representative
  SCFS curves), 4e; Supplementary Figs. 2a–g, i (fluorescence images), 3b, c, 4d, 6a (micrographs), 6b–e
  (single intensity profiles), 8b, 11c, 13b (images and kymographs), 12b, d, f (single force curves), 14.
- Individual groups inside read panels, listed above, where the mean line is hidden by black dots or circles.
