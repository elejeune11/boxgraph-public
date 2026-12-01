# Figures of isomursu2022: figure pass (2026-12-01)

Every reading is code (`figures/<id>.py`) calling the shared reader `figures/_kit.py`, whose
docstring states each method. Calibration is from the image only: the article's vector panels
(pp. 3-8) use `boxgraph.digitize.find_axes` or the y-spine tick finder (`y_axis_left`); the
Supplementary panels (embedded raster images, thick or inward ticks) use `raster_axes`. The
printed tick labels are the only values typed in; the misfit of every calibration is below half a
pixel at 1200-1800 dpi (the floor of 0.5 px enters each interval). Every overlay was checked in
`figwork/<id>.png`. Category axes are numbered 1, 2, ... from the left (`condition_index`), as named
in each reading's `what`.

## Article

- **Fig. 1a, 1b, 1e, 1f** (p. 3): schematic, micrographs and hexbin cell-count maps: no values to read.
- **Fig. 1c** (p. 3): read, `fig1c_day0` (red diamonds) and `fig1c_day2` (blue circles): the three
  binned means each, x at each bin's mean bead fluorescence (from the image). Ring-marker reader
  (black outline around a fill of the series colour); s.e.m. caps read where they stand clear of the
  marker (day 2 at ~55 and ~80), otherwise reported as at most the marker. Legend markers left out
  by position. The pale background points (single ROIs) are not read.
- **Fig. 1d** (p. 3): rose plots and FMI violins: not read in this pass. The violins carry median
  and quartile lines in the violin's own colour; no reader for them was written (to do).
- **Fig. 1g** (p. 3): read, `fig1g`: mean line and 95% CI caps of the three regions, on the lower
  segment of the broken y axis (its four ticks 200 to -100). The upper caps of the two 15 kPa
  regions coincide with the dashed zero line (read as ~0).
- **Fig. 1h** (p. 3): migration-distance violins: not read (as Fig. 1d; the medians are vertical lines).
- **Fig. 2a, 2c, 2d** (p. 4): blots and micrographs: no values.
- **Fig. 2b** (p. 4): read, `fig2b_pmlc2` and `fig2b_perk`: bar heights of 8.0 and 50.0 kPa (x = 2,
  3, from the x tick under each bar). The 0.5 kPa bar is the normalization reference (= 1) and its
  top is covered by the open data points; the p-FAK/FAK panel is left out because the points sitting
  on its bar tops break every top edge; s.d. whiskers are not read (open points sit on the stems).
- **Fig. 2e** (p. 4): read, `fig2e_u251` and `fig2e_mda`: box medians (the middle of the three
  box-width lines) and whisker caps (minimum, maximum, as the range), four moduli each.
- **Fig. 3a, 3b, 3e, 3g, 3h** (p. 5): schematics, cell-position scatters and single tracks: no values to read.
- **Fig. 3c** (p. 5): read, `fig3c_traction`, 8 markers (ks 0.1-300 pN/nm, log axis); s.e.m. bars
  hidden in the markers. Compared with the stand-in module (`cmp_fig3c_traction`, reconstructed).
- **Fig. 3d** (p. 5): read, `fig3d_rmc`, 8 markers with their s.e.m. caps. No model in the record
  gives the RMC of a whole cell (rmc_msd needs the simulated tracks).
- **Fig. 3f** (p. 5): read, `fig3f_soft` (blue line) and `fig3f_stiff` (dark grey line) at 9-16.5 h,
  after the two lines part (before 8 h they cross and overlap). The 95% CI bands are not read. Their
  sum is 100% within the reading (`cmp_fig3f_soft_complement`).
- **Fig. 3i** (p. 5): rose plot and FMI violin: not read (as Fig. 1d).
- **Fig. 4a, 4b** (p. 6): read, `fig4a_Nm{10000,7500,6500,4000}` and `fig4b_Nm...`, one reading per
  motor number, at ks = 0.3, 1, 3, 10, 30, 100 pN/nm. Series by fill colour (dark grey-purple
  10,000; magenta 7,500; pink 6,500; white 4,000, as the legend). Partly covered markers are fitted
  with a circle of the markers' size through their visible fill (interval 3 px); wholly hidden ones
  are left out of `at` (4,000 at 0.3 and 10, 7,500 at 30 in Fig. 4a). Each is compared with the
  stand-in module swept over the read ks (`cmp_fig4a_*`, `cmp_fig4b_*`, reconstructed). The 4,000
  curve is flat from 1 to 30 pN/nm (new question q_fold_4000_flat, which bears on q_fold_which_nm).
- **Fig. 4c, 4e** (p. 6): micrographs and hexbin maps: no values.
- **Fig. 4d** (p. 6): read, `fig4d`: mean lines with s.d. caps (stem followed from the mean to its caps).
- **Fig. 4f** (p. 6): read, `fig4f_dmso`, `fig4f_h1`, `fig4f_h5`: three bins each. The markers of the
  three series overlap in the low and middle bins, so their s.e.m. bars are not read there (marker
  extent given instead; q_hidden_markers).
- **Fig. 4g** (p. 6): rose plots and FMI violins: not read (as Fig. 1d).
- **Fig. 5a-c, 5g, 5i** (pp. 7-8): schematic, blot, micrographs, traction maps, hexbin maps: no values.
- **Fig. 5d** (p. 8): read, `fig5d`: mean lines with s.d. caps.
- **Fig. 5e, 5h** (p. 8): histograms with density curves of two conditions drawn translucent over
  each other: bars not separable; their printed medians (0.85 and 0.45 µm², 198.4 and 186.7 nN) are
  already data of the record.
- **Fig. 5f** (p. 8): read, `fig5f_ctrl` (orange), `fig5f_tln` (light blue) and `fig5f_bg` (open grey
  background circles, read at a lighter ink threshold, no error bars). siCTRL at 0.5 kPa is wholly
  hidden; at 2.0 and 9.6 kPa it is partly covered and read from its visible fill; bars sharing a
  column are not read.
- **Fig. 5j** (p. 8): read, `fig5j_ctrl` (diamonds) and `fig5j_tln` (circles): three bins each.

## Supplementary Information

- **Suppl. Figs. 1, 4, 15-17** (pp. 21, 24, 38-40): schematics, chemistry, blots: no values.
- **Suppl. Fig. 2b** (p. 22): read, `s2b_edu`: the three black mean lines (no error bars drawn); the
  three points per condition are not read.
- **Suppl. Fig. 3a, 3b, 3e** (p. 23): images and tracks: no values. **3c**: read, `s3c_fraction`, the six
  bar heights; they agree with the percentages printed in the table of 3d (`s3d_table_pct`,
  `cmp_s3c_table`), a direct check of the bar reader.
- **Suppl. Fig. 5c, 5e** (p. 25): images. **5d**: read, `s5d_modulus`, six markers with s.d. caps where
  visible; 14.5 kPa at 0 s and 8.3-8.4 kPa from 300 s, the "~15" and "~8 kPa" of the text
  (E_photo_stiff, E_photo_soft). **5f**: the fibronectin profile (mean ± s.d. band) is not read: a
  control showing a flat profile, no model uses it.
- **Suppl. Fig. 6a-c, 6e** (p. 26): images and blots. **6d**: read, `s6d_talin1`, `s6d_talin2`,
  `s6d_vinculin`, `s6d_pmlc2`: U-2 OS and MDA-MB-231 (x = 2, 3); U-251MG is the reference at 1 by
  construction. **6f, 6g**: read, `s6f_12g10`, `s6g_area`: four conditions each, mean and s.d.
- **Suppl. Fig. 7a** (p. 28): model setup. **7b**: read, `s7b_keff`: the 11 red diamonds (force to the
  soft side); the blue circles lie under them and are not separable. fe_step_keff is not runnable,
  so there is no comparison; the curve (1.9 to 18.0 pN/nm, steepest at the interface) is what the
  paper uses to justify the error-function profile of Eqs. S6-S9.
- **Suppl. Fig. 8a** (p. 29): schematic. **8b**: read, `s8b_modules`: box medians and whisker range;
  the medians of stiff and soft (127 and 241 pN) agree with the medians printed in 8c (125.6 and
  241.4 pN, recorded as `s8c_median_stiff`, `s8c_median_soft`; not compared, one is a curve).
  **8c**: overlaid translucent histograms, not separable. **8d**: violins, not read (as Fig. 1d).
- **Suppl. Fig. 9a, 9b** (p. 30): read, `s9a_traction`, `s9b_rmc`. The legend says "as in Fig. 3c-d";
  Fig. 3c interpolated at 9a's stiffnesses reproduces 9a (`cmp_s9a_fig3c`), so the two are the same
  simulations. **9c, 9d** (right panels): read, `s9c_*`, `s9d_*` (grey stiff and blue soft lines,
  2-16 h and 7-16 h); soft + stiff = 100% (`cmp_s9c_soft_complement`, `cmp_s9d_soft_complement`).
  Left panels: cell-position scatters, no values.
- **Suppl. Fig. 10a-c, 10f** (p. 31): schematics. **10d**: four small panels (traction and connected
  clutches against angle and length, mean ± s.e.m.): not read in this pass (to do). **10e**: a 3-D bar
  chart in perspective: not readable with a planar calibration. **10g**: single filopodium length
  traces, color-coded, overlapping: left out. **10h**: read, `s10h_up` (red) and `s10h_down`
  (black), five open squares each (colour mask, holes filled, lines removed by opening); s.e.m. bars
  not read.
- **Suppl. Fig. 11a, 11c** (p. 33): schematic and per-filopodium rose plots. **11b**: read,
  `s11b_length`, `s11b_traction`: 21 filopodium locations each (y calibrated on the two ticks clear
  of the box corners); s.e.m. bars not read. **11d, 11e**: colour-map phase diagrams: values only as
  colour on a continuous scale; not read.
- **Suppl. Fig. 12a-c** (p. 34): images and tracks. **12d**: read, `s12d_dmso`, `s12d_bleb5`,
  `s12d_bleb25`: three bins each with s.e.m. caps where visible.
- **Suppl. Fig. 13a, 13b, 13d** (p. 36): blot, images, hexbin maps. **13c**: read, `s13c_fa`.
  **13e**: a scatter of single ROIs without means: not read (no summary drawn).
- **Suppl. Fig. 14a, 14b** (p. 37): traction maps and images. **14c**: read, `s14c_ctrl`, `s14c_tln`:
  the black mean lines (no error bars), x as the printed moduli of the categories.

## What the figures settle

- q_fold_which_nm: Fig. 4a's 4,000 curve has no defined maximum, the 6,500 maximum is one grid
  step above the 10,000 and 7,500 maxima (new question q_fold_4000_flat).
- q_fig3_nm: Fig. 3c's values match none of Fig. 4a's motor numbers (new question q_fig3c_vs_fig4a).
- q_figures_unread is answered by this pass for the panels listed above.
- Fig. 3f's two lines do not add to exactly 100% at some times (new question q_fig3f_not_complement),
  while Supplementary Fig. 9c-d's do.
- The stand-in module against the read CMS curves: q_standin_figs (reconstructed, reported apart).
