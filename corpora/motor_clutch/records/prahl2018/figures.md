# Figure readings, prahl2018

All readings are by the record's own code (`figures/<id>.py`). The first pass's shared code is
`figures/_kit.py` (prahl2020's kit extended with `read_line`, `read_bar_tops`, `read_open_circles`
and `read_means_by_label`); it is unchanged. The second pass added `figures/_kit2.py`, which loads
`_kit.py` and adds: `calibrate_anchored` (y axis anchored at the x axis line and matched to the ticks
found, for plots whose markers sit on the axes and break the axis lines), `calibrate_box` (a closed
box with labelled corners), `read_colour_band` (a coloured curve covered in places by markers or
with vertical steps: median row of the colour in a narrow column band), `read_means_equal_caps`
(dot plots whose mean line and SEM caps are drawn equally long) and `read_bars_on_ticks` (histogram
bars placed at their tick). Crops are rendered at 1200 dpi. Misfits are printed in each value's
note by `boxgraph figure check`; every overlay in `figwork/<id>.png` was looked at.

## Read

### First pass (unchanged)

| Reading | What | Used by |
|---|---|---|
| fig3g_dmso, fig3g_ptx, fig3g_vbl | simulated traction (Fig. 3G), 7 stiffnesses | mc_ssa / mc_ssa_scaled sweeps |
| fig3h_dmso, fig3h_ptx, fig3h_vbl | simulated F-actin flow (Fig. 3H) | same runs |
| fig4c_bars | simulated traction at ksub = 10, seven parameter sets | mc_ssa_by_condition(_scaled) |
| fig5c_nx75, fig5c_nx250, fig5c_nx750 | simulated flow with cross-linkers (Fig. 5C) | mt_mc_ssa(_scaled) |
| figs2a-d_means | measured strain energy per MTA dose (Fig. S2) | dose_fit_s2 (the printed linear fits) |
| fig4b_means | measured strain energy, seven treatments | group_ratio (the '2-fold' CAL decrease) |
| fig3d_dmso/ptx/vbl | measured strain energy against gel modulus | peak_modulus (the text's maxima) |
| fig3f_dmso/ptx/vbl | measured F-actin flow against gel modulus | data only |
| fig2d_dmso/ptx1/ptx100, fig2g_dmso/vbl3/vbl30 | measured random motility coefficient | data only |

Notes from the first pass: Fig. 3H DMSO is read in the right panel; Fig. 4C bars are outlined (value
= centre of the top stroke); open black circles are white holes in black ink, coloured markers by
colour, with error bars of coloured markers mostly hidden behind black outlines ("bar not read");
markers hidden under another marker are left out of the positions; Fig. S2 and 4B are read at the
black mean lines with SEM caps.

### Second pass (this reading)

- **Fig. 1C** (`fig1c_means`, p. 4): EB1 comet velocity, five groups; black mean line and SEM caps
  (`read_means`, black threshold 60 so the grey DMSO dots are not taken for lines). y axis: every
  second tick labelled (-200 to 600), misfit 1.4 px. Data only (no model of the per-group velocity).
- **Fig. 1F** (`fig1f_fit`, p. 4): the red exponential fit of one FRAP experiment, at 0.5-7 s, by
  `read_colour_band` (the black data circles cover the red line in places, so a trace breaks); red
  ink above 0.17 is the legend line and is left out. x calibrated on the ticks 0-6 (7 and 8 are lost
  behind the mobile-fraction arrow and the axis end), misfit 3.8 px; y misfit 0.8 px. The circles
  themselves lie on the line, overlap each other and are not read separately. Datum origin `fitted`;
  Eq. 3 has no printed parameters, so no run (q_frap_eq3).
- **Fig. 1G** (`fig1g_means`, p. 4): tubulin mobile fraction, three groups, mean lines and SEM caps.
  The minor ticks are found only from 0 to 0.5 (p-value bars above), so 0, 0.2, 0.4 are matched to
  every second tick; misfit 0.7 px. Data only.
- **Fig. 2B, 2C, 2E, 2F** (`fig2b_*`, `fig2c_*`, `fig2e_*`, `fig2f_*`, p. 5): spread area and aspect
  ratio against gel modulus, same plot style and code as the first pass's 2D/2G; y misfits 1.8-2.8 px,
  x at the box corners (read-back x of each marker in its note, 0.69-0.70 for 0.74 kPa and 181-190 for
  195 kPa, as in the first pass). Left out as hidden: 2E DMSO at 195 kPa (under the 30 nM VBL
  square), 2E 3 nM VBL at 9.3 and 98.5 kPa (under the circle and the square), 2F 3 nM VBL at 0.74 kPa
  (under the square). Coloured markers' SEM bars are hidden behind black outlines (not read). The
  DMSO data of 2E/2F are compared with 2B/2C (the legend says they are reproduced): `cmp_2e_2b_dmso`,
  `cmp_2f_2c_dmso`.
- **Fig. 5B** (`fig5b_nx750`, p. 9): traction for nx-link = 750, the only curve of the panel clear of
  the others, by `read_colour_band` (its vertical steps and the crossing arrow stop a trace). The
  minor x ticks below 1 merge at this resolution, so runs up to 120 px wide are accepted as ticks;
  misfits x 2.5, y 1.7 px. Compared with the existing runs `run_mt_nx750` / `run_mts_nx750`, which
  already produce traction at these stiffnesses.
- **Fig. 5C, black** (`fig5c_nx0`, p. 9): flow for nx-link = 0 (the plain model with the DMSO set),
  black `read_line` with an opening of 11 px that removes the thinner arrow; the interval widens where
  the arrow crosses (x = 3) and on the steep rise (x = 30). Compared with `run_mc_dmso` /
  `run_mcs_dmso` (same stiffnesses).
- **Fig. 5G** (`fig5g_means`, p. 9): measured flow without and with microtubules, mean lines and SEM
  caps; misfit 2.4 px. Data only.
- **Fig. 6B-G** (`fig6b_dmso`, `fig6b_ptx`, `fig6c_ptx`, `fig6d_dmso`, `fig6d_ptx`, `fig6e_vbl`,
  `fig6f_vbl`, `fig6g_vbl`, p. 11): CMS predictions (mean, SEM over runs) at ksub = 0.1-100 pN/nm.
  Calibrated by `calibrate_anchored`: the markers at ksub = 0.01 sit on the y axis line and break it,
  and a marker on the x axis breaks that line, so the y axis is anchored at the x axis line and
  matched to the ticks found (4-6 of 5-6 matched, misfits 1.2-2.1 px) and the x axis runs between
  the box corners followed across gaps. Left out: every point at 0.01 (split by the axis line), 6B
  DMSO at 1 (under the triangle), 6C DMSO (all circles under the PTX triangles), 6D DMSO at 0.1 (what
  looks like its bar is the steep line and the triangle above), 6G VBL at 100 (the square is clipped
  by the axis line). Not compared: the record has no runnable CMS (q_cms_not_run, q_cms_figures).
- **Fig. S1D** (`figs1d_bars`, p. 25): histogram of the frame-to-frame length changes of one
  microtubule end. Bar heights by `read_bar_tops`; each bar is placed at its x tick (bins centred at
  -50 to 125 nm, every second tick labelled; the ticks are found on the top box line, the bottom ones
  being covered by the bars), misfit 0.2 px. The bars read as multiples of 1/34 (34 increments in
  10.2 s at 0.3 s). Their weighted mean is compared with the legend's 44 nm (`cmp_s1d_mean`).
- **Fig. S3D, S3E** (`figs3d_means`, `figs3e_means`, p. 28): spread area and aspect ratio of the
  seven treatments on 9.3 kPa gels. The mean line and both SEM caps are drawn equally long, so
  `read_means_equal_caps` takes the middle of three strokes; where a cap merges with the mean line
  (S3E VBL, VBL+BBS, PTX) the interval covers the merged stroke and the note says so. Misfit 0.55 px.
  Data only.
- **Fig. S4C** (`figs4c_curve`, p. 30): traction against nmotor at nclutch = 750, ksub = 10 pN/nm,
  red curve, on a closed MATLAB box (`calibrate_box`: the corners carry 0 and 1400, 10^2 and 10^4;
  5 inner y ticks matched, misfit 0.2 px). The crop starts right of the rotated y title and stops just
  below the x axis (the title's letters and the "10^4" label would otherwise join the box lines).
  Compared with `run_mc_s4c` / `run_mcs_s4c` (new sweeps over nmotor); see q_s4c_read.
- **Fig. S4F, S4G, S4I, S4J** (`figs4f_dmso`, `figs4f_ptx`, `figs4g_ptx`, `figs4i_vbl`, `figs4j_vbl`,
  p. 30): microtubule-motor-clutch model traction and flow for the DMSO set with nx-link = 250 (black;
  the Fig. 5 condition, so compared with `run_mt_nx250` / `run_mts_nx250`), the PTX set with
  nx-link = 450 (blue) and the VBL set with nx-link = 125 (red), as labelled in the panels. Read by
  `read_line` (opening 11 px removes the label text and arrows); intervals widen where an arrow
  crosses (S4F black at 30, S4G blue at 1 where the black curve runs under the blue). Misfits under
  1.1 px. New runs `run_mt(s)_s4_ptx`, `run_mt(s)_s4_vbl`.
- **Fig. S6A-F** (`figs6a_dmso`, `figs6a_ptx`, `figs6b_ptx`, `figs6c_dmso`, `figs6c_ptx`,
  `figs6d_vbl`, `figs6e_vbl`, `figs6f_vbl`, p. 34): CMS predictions for the alternative PTX and VBL
  sets (knuc,0 = 10 /s), same code as Fig. 6. Left out: points at 0.01, S6A DMSO at 1 (under the
  triangle), S6B DMSO (under the triangles), S6C PTX at 1 and S6F VBL at 1 and 100 (on the x axis line,
  clipped). In S6F the corner-based x scale is stretched (read-back 8.2 for 10), so the marker search
  window is widened to 45 px; values are assigned to the printed stiffnesses. The reference (DMSO)
  points are compared with Fig. 6 (the legend says they are the same runs): `cmp_s6a_6b_dmso`,
  `cmp_s6c_6d_dmso`.

## Left out

- Figs. 1A-B, 1D-E, 2A, 3A-C, 3E, 4A, 5A, 5F-F', 6A-A', S1A-B, S3A: images, kymographs and schematics
  (Fig. 3B: schematic curves without axis values).
- Fig. S1C: a single microtubule tracking trajectory (its increments are Fig. S1D, which is read).
- Fig. 5B (nx-link = 0, 75, 250): the three curves overlap and cross below ~10 pN/nm; their traction
  for nx-link = 250 is read in Fig. S4F instead. Fig. 5D-E (kMT varied): four purple shades lie on top
  of each other.
- Figs. S3B-C: spread area and aspect ratio every 3 min for three groups; the markers and their SEM
  bars overlap along the whole time course, so single series cannot be followed.
- Figs. S4A-B: colour phase maps (heat maps of flow and log10 traction over nmotor, nclutch), no
  curves or points. Figs. S4D, S4E, S4H, S4K: force on the microtubule spring, which the record's
  microtubule model does not output (adding the port would change model code that every cached run
  depends on); S4E's four purple curves also overlap. S4I-J black: the same curve as S4F-G black.
- Fig. S5 (15 panels: motility, aspect ratio and module number for CMS variants): CMS outputs that no
  model of this record can run (q_cms_not_run); the reference set and the PTX/VBL sets are read in
  Figs. 6 and S6. Not read in this pass.
- Fig. 7: proteomics heat map, volcano plot and networks.
