# Figure readings: grolman2020

Every reading is by the record's own code in `figures/`. The code calibrates the axes from the image: it matches tick marks in order to the printed labels, fits a line and reports the misfit. Each value gets a 95% interval from the mark's size plus that misfit. Every reading was checked with `boxgraph figure check`, which draws magenta crosses (and green bar ends) on `figwork/<id>.png`. Each overlay was opened, and the crosses sit on the intended curve, box line or bar top.

There were three passes:
- **First pass:** Fig. 5B and Fig. 2F at 110 dpi, the page-image resolution.
- **Second pass:** 1200 dpi readings of box charts, bar charts and relaxation curves.
- **Third pass (this file's update):** panels the earlier passes had left out.

The figures are embedded bitmaps; several of them are upscaled rasters with 6 × 6 px blocks at 1200 dpi. A finer render therefore adds no detail, and one source pixel enters the intervals where that matters.

Shared readers:
- `_box.py`: box charts.
- `_box_margin.py`: box charts whose points cover the box middle. It reads the box lines in the box margins.
- `_bars.py`, `_bars2.py`: bar charts; `_bars2.py` also handles caps isolated from the markers.
- `_fig4f.py`: the Fig. 4F histograms.
- `_s14.py`: the S14 relaxation cycles.
- `_fig5b.py`, `_fig2f.py`, `_curve.py`: from the earlier passes.

What a box's line and edges mean is never stated. Every box is read as "line inside the box, bar = box bottom to top", with `error_bars: unstated`. `_box_thick.py` is an unused helper from this pass; `_box_margin.py` replaced it.

## Article

- **Fig. 2A** (Young's moduli by rheology, bars), read in the second pass:
  - `fig2a_10kda`: the four 10 kDa gels, misfit 0.5 px. Covalent 3.84, dynamic-bis 3.80, dynamic 4.07, non-binding 3.82 kPa.
  - `fig2a_5kda`: the two 5 kDa gels.
  - The upper error-bar ends are read. A lower end hidden in a black bar is mirrored.
- **Fig. 2B** (strain-step protocol): read, `fig2b_strain`. The black line is read at 500, 1000 and 1500 s against the 0-1.0 strain and 0-2000 s ticks (misfit 0.5 px). It reads 0.400 (interval 0.394-0.407), matching the "40%" of the Fig. 2C caption (`strain_fig2c_caption`). This is recorded in `q_fig2b_strain`, not as a comparison, because a curve cannot be compared with a single value here.
- **Fig. 2C** (stress relaxation): read in the second pass as `fig2c_cov`, the blue (covalent) curve, which is drawn over the red and black ones. The other two are hidden and left out.
- **Fig. 2D** (torque profile of the repeated creep test): left out. It is a protocol trace. Its only value is the torque level (about 83 µN·m), and the stress it stands for (10 Pa) is printed.
- **Fig. 2E** (repeated creep at 10 Pa, three series): left out. The black, red and blue series overlap almost everywhere, so no series can be followed through a whole cycle. The plasticity it would give also needs an unstated choice of residual and total strain.
- **Fig. 2F** (plasticity against stress), read in the first pass at 110 dpi:
  - `fig2f_nonbinding`: the non-binding gel at 1, 5, 10, 20 and 40 Pa.
  - `fig2f_dynamic`, `fig2f_covalent`: the dynamic and covalent gels at 10, 20 and 40 Pa.
  - The 1 and 5 Pa squares of the dynamic and covalent gels lie under each other's markers and are not read.
- **Fig. 3A-F** (gene expression): left out.
  - A is a heat map.
  - B is a pie chart whose only values are its printed percentages (14.29, 10.62, 15.02%).
  - C is a printed table of FDR values.
  - D-F are volcano plots of individual genes with no summary values.
- **Fig. 4A, 4E**: micrographs, left out. The plasticity labels on the 4A images are recorded as `fig4a_plasticity`.
- **Fig. 4B, 4C, 4D, 4G**: read in the second pass with `_box.py`: `fig4b_aspect`, `fig4c_nuclear`, `fig4d_volume`, `fig4g_11`, `fig4g_36`, `fig4g_80`. Misfits are 1.5-5.2 px.
- **Fig. 4F** (FAK cluster nearest-neighbour distance histograms), read in this pass:
  - `fig4f_means`: the yellow mean markers. All three panels are in one crop, split at the blank columns, and each panel is calibrated on its own x ticks (misfit 0.5-4.5 px). The markers read 1.84, 1.01 and 1.06 µm against the printed 1.8, 0.99 and 1.1 µm (`fig4f_means_printed`). In `cmp_fig4f_mean_markers_vs_labels` the non-binding and covalent gels are reproduced. The dynamic gel is "not reproduced" by 0.02 µm, about one source pixel of this upscaled bitmap, so it is not a finding about the paper.
  - `fig4f_nb`, `fig4f_dyn`, `fig4f_cov`: each histogram read as a step curve at 0.25-4.5 µm. Bin edges cannot be located: a bin is about 6 source pixels wide, and a grid fit locked onto the raster blocks. Each value is therefore the bar top over that x, and its interval spans every bar top within ±0.05 µm.
  - Distances under the yellow marker are hidden and left out of `at`.
  - Y misfits are 2.5-5.2 px. In the middle panel some major ticks are drawn 12 px and others 24 px long; capping tick lengths at 12 px solves this.
- **Fig. 5A** (schematic): left out.
- **Fig. 5B**, read in the first pass at 110 dpi:
  - `fig5b_kmc`: the red KMC band at 22 plasticities.
  - `fig5b_exp`: the four measured speeds with their bars.
  - `fig5b_plast`: the x positions of the covalent, dynamic and non-binding points.
  - This pass adds `fig5b_plast_bis`, the dynamic-bis point (position 1), with the same code: 0.251 (interval 0.246-0.256). It was left out before because it has no Fig. 2F curve, but a measurement is recorded even without a comparison. It agrees with the ~0.25 used in `q_dynamic_bis` and `q_kmc_dynamic_bis_miss`.
- **Fig. 5C-E, 5H-J**: read in the second pass with `_box.py` (`fig5c_aspect`, `fig5d_aspect`, `fig5e_aspect`, `fig5cde_0uM`, `fig5h_yap`, `fig5i_yap`, `fig5j_yap`). The 5 µM boxes of 5H and 5I are near-white outlines behind the points and are not read.
- **Fig. 5F-G** (schematics without axis values) and **Fig. 6A** (micrograph): left out.
- **Fig. 6B** (polar histograms of fibre angle): left out. They are stacked rose diagrams with no radial scale labels, so no count can be calibrated.

## SI Appendix

- **S1-S10, S16, S17**: reaction schemes, NMR and GPC spectra, the GPC table (S9) and photographs or stained sections. These are chemistry or images with no values that bear on mechanics or spreading; left out.
- **S11a/b** (Young's modulus by nanoindentation and rheology), read in the second pass (`s11a_nanoindent`, `s11b_rheology`). The covalent ("Permanent") boxes are single lines and are left out.
- **S12** (frequency sweeps at increasing strain): left out.
  - The left panel is the frequency protocol.
  - On the right, the three series overlap within every sweep, and the blue series is drawn over the others.
- **S13** (stress relaxation at 10% and 40% strain), read in the second pass: `s13_10_cov`, `s13_40_cov` (covalent curves on top), plus the printed half-time table.
- **S14** (repeated stress relaxation, 6 cycles × 3 gels), read in this pass as `s14_<gel>_c<cycle>`:
  - Each cycle is read by its colour, sampled from the curves (grey, red, blue, green, purple, gold), at 0.2-50 s.
  - Y is calibrated on 0-1.0 (misfit 2.1-2.2 px) and x on the 0.1-100 s decade ticks (misfit 0.5-0.8 px).
  - The value is the middle of the marker band, and the interval is the band.
  - Where gold (cycle 6) is drawn over purple (cycle 5), only purple's visible part is read; the narrower band shows it.
  - Cycle 6 of the dynamic gel ends before 50 s, so it is read only to 20 s.
  - The half-times of cycle 1 (`run_halftime_s14_*_c1`) come out as 3.4, 5.5 and 9.1 s, against 8.1, 7.1 and 8.5 in the S13 table: not reproduced (`q_s14_halftimes`).
- **S15a** (hydrogel mass, day 0 and 3), read in this pass: `s15a_nb`, `s15a_dyn`, `s15a_cov` (`_bars2.py`, misfit 1.7 px). The value is the middle of the bar's top outline.
  - The upper error-bar cap is read only where no marker sits on it: day 3 for non-binding and dynamic. The others are left without an error bar, and the note says so.
  - Lower caps are hidden in the hatching and are mirrored.
- **S15b** (fluorescence in gel / background, 0, 24, 72 h), read in this pass: `s15b_nb`, `s15b_dyn`, `s15b_cov`.
  - The ticks are 26 px thick, so `_bars2.py` uses its own tick finder (misfit 0.8 px).
  - The value is the middle of the black top outline. Where markers on top of the bar cover it, the value is the top edge of the fill, and the note says so.
  - Many caps carry markers, and those error bars are not read.
- **S18a, S18c** (stained cells, nuclei images): left out.
- **S18b** (cells per 0.022 mm³ at 0, 72, 168 h), read in this pass: `s18b_nb`, `s18b_dyn`, `s18b_cov`.
  - The bars are found from their fill standing on the axis (adjacent bars touch). The value is the top edge of the fill (misfit 2.1 px).
  - The error bars are mean ± s.d. according to the caption.
  - Upper caps are read. Lower caps are read where visible inside the red or blue bars and mirrored inside the black ones.
- **S18d** (violin plots of nuclear nearest-neighbour distance): left out. The quartile and median marks are faint dotted lines inside the violins, so no line could be told from the outline.
- **S19** (3D reconstructions): images, left out.
- **S20** (storage and loss moduli against frequency, 9 panels, dual y axes): not read in this pass. The curves can be told apart (black storage, blue loss), but each panel has its own two axes with labels to match, and the two series merge at low frequency. This is the main panel still open for a later pass. Reading it would show whether the storage moduli (about 1.1-1.6, 3.6-4.6 and 7.7-10.5 kPa) are what the "1.1, 3.6, 8.0 kPa" panel titles refer to.
- **S21**:
  - The bottom row (cell volume) was read in the second pass.
  - This pass adds the top row (nuclear aspect ratio): `s21_nuclear_nb`, `s21_nuclear_dyn`, `s21_nuclear_cov` (`_box_margin.py`, misfit 2.0 px). The covalent panel's axis has no 0 label and is matched on 1-7.
  - In the dynamic 3.6 and 8.0 kPa boxes, the line inside lies on an edge. The value is then the box middle and the interval the whole box.
  - The 3.6 kPa values (non-binding 1.74, dynamic 1.85, covalent 1.92) sit near Fig. 4C (1.73, 1.78, 1.83). They are not entered as a comparison: the reading is indexed by modulus, Fig. 4C by gel.
- **S22** (equations): left out; they are recorded in the model.
- **S23** (volume / surface area of cell collections at 12-72 h): left out. The y axes have tick marks but no printed labels, so nothing can be calibrated. This also bears on `q_speed_measurement`: how a speed in µm/hr was derived from this figure cannot be checked.
- **S24** (FAK cluster volume, log axis, 0 and 15 µM blebbistatin), read in this pass: `s24_fa_0uM`, `s24_fa_15uM` (`_box_margin.py`, misfit 2.2 and 1.7 px). The plain box reader failed for two reasons: points on the axis broke its x-axis search, and the dark navy box outline needed its own colour. The dynamic 0 µM box's sides run on below its bottom line to about 0.11 µm³. The box is read between its horizontal lines, and the datum says so.
- **S25** (cell volume, 0 and 15 µM):
  - Non-binding and dynamic were read in the second pass.
  - This pass adds the covalent panel, `s25_volume_cov` (`_box_margin.py`, misfit 1.2 px). At 15 µM the line inside lies on an edge, so the value is the box middle and the interval the whole box.
- **S26**: read in the second pass (`s26_aspect_nb`, `s26_aspect_dyn`, `s26_aspect_cov`).
- **S27**: micrographs, left out. Its caption duplicates S26's, and its plasticity labels are those of Fig. 4A.

## Open questions a figure settles or sharpens

- `q_fig2b_strain` (new): the Fig. 2B step is 0.40, as the caption says.
- `q_s14_halftimes` (new): the S14 first-cycle half-times disagree with the S13 table and rank the gels differently.
- `q_dynamic_bis`: the dynamic-bis plasticity on Fig. 5B now has a calibrated reading (0.251), but it still has no source curve.
- `q_speed_measurement`: S23 has no y-axis labels, so the speeds cannot be traced to it.
