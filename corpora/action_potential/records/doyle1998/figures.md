# Figures of doyle1998

Second pass (2026-12-10), every figure page (PDF pp. 2, 3, 5, 6, 7, 8) checked on the page
images. The paper has no plot: no figure has an axis, tick labels or plotted points, curves, bars
or error bars, so there is nothing to calibrate and `figures.yaml` holds no reading. The eye-read
values in `data.yaml` with "~" (`cavity_diameter_p2`, `helix_end_distance_p5`) are printed in the
text, not read from a figure, so they stay as they are.

- Fig. 1 (p. 2): a sequence alignment; no axes, no values. Left out.
- Fig. 2A-C (p. 3): stereoviews of the experimental electron-density map (micrograph-like
  renderings); no axes or scale. Left out.
- Fig. 3A, B, D (p. 5): ribbon drawings of the tetramer; no axes or scale. Left out.
- Fig. 3C (p. 5): ribbon drawing in a grey membrane slab with a printed dimension line "34 Å".
  Not a plot, so not digitized; the printed label is recorded as a datum,
  `membrane_thickness_fig3c` ("34", origin estimated, the slab between the aromatic belts). The
  dimension line could in principle calibrate lengths in this panel, but the panel is a
  perspective drawing and shows neither the cavity nor the filter ions, so no other distance
  (e.g. the TEA site's ">50% of the physical distance", `tea_physical_distance`) can be read from it.
- Fig. 4 (p. 6): mutagenesis sites coloured on a ribbon drawing; no values. Left out.
- Fig. 5A (p. 6): molecular surface coloured by electrostatic potential, with no colour scale bar;
  no values. Left out.
- Fig. 5B (p. 6): HOLE rendering of the pore radius drawn inside a stick model, with no axis or
  scale, so the radius profile cannot be read as numbers. Left out.
- Fig. 6a-c (p. 7): difference-Fourier and electron-density maps (Rb+, Cs+, cavity) with no
  axis or scale; the 7.5 A ion separation and 2.6 A inner-peak separation are given in the text
  and recorded from it (`ion_separation_p3`, `ion_separation_p7`, `inner_peak_sep_p3`). Measuring
  them on the map would need the 7.5 A itself as the scale, so it cannot check them. Left out.
- Fig. 7 (p. 7): a schematic of two stabilization mechanisms. Left out.
- Fig. 8A-C (p. 8): stereoviews and a section of the selectivity filter (maps and stick models),
  no axis or scale. Left out.

No figure can settle one of the record's open questions: none of them (`q_spacing_convention`,
`q_filter_voltage_assumption`, `q_inner_peaks`, `q_ion_separation_conditions`, `q_pore_segments`)
turns on a value a figure plots.
