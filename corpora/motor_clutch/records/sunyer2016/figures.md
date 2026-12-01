# Figures of Sunyer et al. 2016: what was read and what was left out

All readings are `mode: code` at 1200 dpi. Each reading's code (`figures/<id>.py`) holds only the printed
tick labels, the series colour and boxes that keep legends and printed labels out; it runs one reader of
the shared `figures/_kit.py` (hash-pinned). Calibration: the axis lines are found as the longest dark
lines, their tick marks matched one to one, in order, to the printed labels (a count that differs is an
error, not a guess), and value (or log10 of it) is fitted to pixel position. Misfit is the largest tick
residual. Intervals are pixel position +- (2 x misfit + 2 px for a marker or bar top, half the line
thickness for a curve); error bar ends are cap outer edges less half the cap. A lower bar end hidden in
a bar, or clipped by the x axis, is taken as the mirror of the upper end; a bar shorter than its marker is
reported as the marker's extent; each reading's notes say which applies. Main-text figures and most SI
figures are vector graphics (misfit < 1 px); figs. S1, S4E, S5, S6, S7, S9 and S13 contain raster plots
(misfit up to 3.7 px). Every overlay (`figwork/<id>.png`) was inspected.

## Main text

- **Fig. 1A-B, 2A, 2F-G, 3A-B, 4E-F, 4I-J**: left out: phase-contrast images.
- **Fig. 1C-D, 2B**: left out: cell trajectory drawings (no values).
- **Fig. 1E-F, 2E, 2H-I, 4G-H, 4K-L**: left out: angular (rose) histograms with no radial scale.
- **Fig. 1G-H, 3I-N**: left out: kymographs (colour maps).
- **Fig. 3C-H**: left out: traction, displacement and stress maps.
- **Fig. 2C** (tactic index of single cells): read, `fig2c_ti`: the five red points with their SD bars
  (n = 24-63 cells); log x calibrated on 1, 10, 100 (misfit 0.3 px), y on 7 ticks (0.5 px). The grey
  horizontal bars (bin stiffness ranges) are not read.
- **Fig. 2D** (speed of single cells): read, `fig2d_speed`: five red points with SD bars; x on 23 log
  ticks (0.8 px). The lower bars of the two softest bins reach the axis and are mirrored.
- **Fig. 4A-B**: left out: model schematics.
- **Fig. 4C** (model, durotaxis against offset): read, `fig4c_steep` (8 points), `fig4c_shallow` (6),
  `fig4c_uniform` (4): each curve read at each of its error bars (SD of 5 simulations); x on 14 log
  ticks (0.7 px), y on 5 ticks (0.6 px). The first shallow point's bar lies within the line.
- **Fig. 4D** (measured durotaxis): read, `fig4d_steep` (4), `fig4d_shallow` (3), `fig4d_uniform` (2):
  circles/squares with SD bars (n = 3-9); x on 16 log ticks (0.4 px), y (0.2 px). The second uniform-gel
  square is partly behind a blue circle: its centre is taken from its top edge and the side of the complete
  square, its lower bar mirrored. The horizontal bars (edge stiffnesses) are not read.
  Fig. 4C against 4D: `val_fig4c_fig4d_steep` and `val_fig4c_fig4d_shallow` are **close** (model outside
  the measured SD at 13 and 65 kPa steep and 11.7 kPa shallow), see `q_fig4_model_vs_measured`. This
  settles by measurement what `q_sim_tuned_to_experiment` described by eye.

## Supplementary figures

- **S1A, S1D-E**: left out: schematics.
- **S1B** (AFM profiles, log y): read, `figs1b_steep` (11 points), `figs1b_shallow` (15): blurred raster;
  markers found as distance-transform maxima, bar ends from the colour run through each centre (no caps).
  28 log ticks (misfit 3.2 px), x 2.4 px. Bars shorter than the markers are reported as the marker.
- **S1C**: read, `figs1c_fn` (fibronectin, 29 points, dark line at each light-green SD bar, left axis) and
  `figs1c_stiffness` (rigidity profile, right axis 0-150 kPa, 10 points). The last rigidity point (about
  2.3 mm) lies under the green bars and is not read. The S1B steep, S1C and S13A steep profiles are the
  same points: `cmp_s1b_s1c` and `cmp_s13a_s1c` reproduced (`q_figures_replotted`).
- **S2A-B**: left out: kymographs.
- **S2C, S2D**: read, `figs2c_speed`, `figs2d_persistence`: four bars each (soft uniform, soft edge, stiff
  edge, stiff uniform) with SD bars; lower ends mirrored.
- **S2E, S2F**: read, `figs2e_stiff`, `figs2e_soft`, `figs2f_stiff`, `figs2f_soft`: the dark mean lines
  read every 0.5 h (19 points each). Their light SD bars (one per 10 min, overlapping the other series and
  each other) are not read.
- **S3A-B**: left out: phase-contrast images. **S3C-D**: left out: rose histograms with no radial scale.
- **S4A**: read, `figs4a_prolif`: four open squares with vertical SD bars (18 log ticks, misfit 2.7 px);
  the horizontal bars (stiffness spread) are not read.
- **S4B, S4C**: read, `figs4b_nuclei`, `figs4c_cm`: two bars each with SD bars.
- **S4D**: read, `figs4d_0h` (15 bins, the lavender histogram in front) and `figs4d_10h` (22 bins, the
  purple histogram behind it; bins whose top is hidden behind the t = 0 h bars are not read).
- **S4E**: read, `figs4e_spreading`: six bars with SD bars; raster with a blurred light outline, so the
  bar top carries an extra 10 px in its interval.
- **S4F**: left out: micrographs. **S4G**: left out: rose histograms with no radial scale.
- **S5A, S5B**: read, `figs5a_ti_acat`, `figs5b_speed_acat`: the orange alpha-catenin points with SD bars
  (n = 26-85). The grey siCT points lie behind the orange markers and are drawn in the grey of the
  stiffness-range bars; they cannot be told apart and are left out.
- **S5C-D**: left out: rose histograms. **S5E-F**: left out: track drawings. **S5G-J**: left out: kymographs.
- **S5K, S5L, S5M**: read, `figs5k_cm`, `figs5l_speed`, `figs5m_persistence`: two bars each with SD bars.
- **S6A, S6C**: read, `figs6a_fa_length`, `figs6c_actin_flow`: two bars each with SD bars (thin grey
  axes: ticks found with a lighter ink threshold). **S6B, S6D**: left out: micrographs and kymographs.
- **S7A**: left out: image. **S7B**: left out: rose histogram.
- **S7C**: read, `figs7c_500` (4), `figs7c_200` (3): circles with black SD bars (16 log ticks, 3.7 px).
- **S7D** (model): read, `figs7d_500` (8), `figs7d_200` (8), curves at their error bars (raster; thin
  light stems read with a wide colour tolerance). S7D-500 and S7C-500 re-plot Fig. 4C and 4D steep:
  `cmp_s7d500_fig4c`, `cmp_s7c500_fig4d` reproduced. Model against measurement for 200 um clusters:
  `val_s7d_s7c_200` reproduced.
- **S8A-F**: left out: tracks and kymographs.
- **S8G, S8H, S8I**: read, `figs8g_speed`, `figs8h_persistence`, `figs8i_cm`: two bars each with SD bars.
- **S8J**: read, `figs8j_stiff` (1-15 h), `figs8j_soft` (2-15 h; at 1 h it lies under the green line).
- **S9A**: read, `figs9a_001`, `figs9a_01`, `figs9a_1`: one circle each with its vertical SD bar; the
  horizontal (FN fluorescence) bars are not read.
- **S9B** (model): read, `figs9b_model`: three squares with SD bars. Not compared with S9A: the model's
  ligand density has no stated relation to the measured fluorescence (`q_ligand_density_units`).
- **S10, S11, S12A-B, S14, S15**: left out: images, maps, kymographs and a mesh drawing.
- **S12C**: read, `figs12c_cm`: two bars with SD bars.
- **S13A**: read, `figs13a_steep` (11), `figs13a_step` (5; the first step point, on the axis, is not
  separated). **S13B**: read, `figs13b_ti`: two bars with SD bars. **S13C**: left out: rose histogram.
- **S16A, S16C**: left out: model schematics.
- **S16B** (model example): read, `figs16b_stiff`, `figs16b_soft`, `figs16b_cm`: three black lines told
  apart by their order from the top, read at 2-10 h (at 1 h they merge); their printed labels are masked.
  The centre of mass at 9.9 h (about 50 um, offset 14 kPa, steep) is of the size of Fig. 4C steep at
  14 kPa (about 52 um); not compared, since S16B is one example run.
- **S16D, S16E**: left out: single example traction profiles in arbitrary units, flat except for spikes at
  the edges (and at each junction in E); there is no curve to read beyond the spike heights of one run.
- **S16F** (model): read, `figs16f_cm`: two bars with SD bars (n = 5 simulations).
