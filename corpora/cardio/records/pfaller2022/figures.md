# Figures of pfaller2022

The first pass read no figure (question `q_figures_not_read`). This pass reads every plot that has values:
Fig. 1 and all 72 waveform panels of Figs. 8-12 (218 readings), each by code in `figures/`. Figs. 8-12 are
outputs of the paper's own 3D, 1D and 0D simulations, not measurements (origin `run`); none of the record's
models can recompute them (the geometries and boundary conditions are not printed). What the readings make
checkable is (a) the text's numbers that come from these figures and (b) the ROM-to-3D agreement the text
describes. The ROM-vs-3D comparisons (`cmp_<panel>_1d_vs_3d`, `cmp_<panel>_0d_vs_3d`, purpose
`approximation`, 144 in all) are verification, model against model; they are not expected to agree within
reading precision and a "not reproduced" there measures the ROM's approximation error, not a fault of the paper.
As built: 1D vs 3D, 6 panels reproduced, 2 close, 64 not reproduced; 0D vs 3D, 2 reproduced, 70 not reproduced.
The comparisons with the text's numbers: Fig. 9 coarctation drop, 3D close (37.8 vs 37 mmHg), 1D reproduced
(32.4 vs 32), 0D not reproduced (29.5 vs 27); Fig. 10 Marfan 3D drop close (9.4 vs 10 mmHg).

## How the waveform panels are read (Figs. 8-12)

All share `figures/_panel.py` (see its docstring); each reading file gives only the curve and the tick labels.

- Crop: one panel's frame with its outward tick marks, at 2100 dpi (plot box 1560-2150 px on its shorter side).
- Calibration: the frame is found as the longest dark rows and columns; the tick marks are the short dark runs
  standing outward from the bottom and left frame lines. Every panel has its own tick marks; the labels are
  printed only on the leftmost panel of a row (y) and the bottom panel of a column (x), and are matched in
  order. Misfit of the linear fit: at most 2.6 px in x and 2.4 px in y over all panels (a tenth of a line width;
  added to every interval).
- Curves told apart by colour (legend): 3D solid blue, 1D dash-dot orange, 0D dashed red. Each value has a
  state: `line` (colour present: line centre +- (2 px + w/5), w the line width, about 25 px; the panels of
  Figs. 8-10 and 12 are blurred raster images), `hidden` (under another curve: interval = the covering ink run),
  `gap` (a dash gap: interpolation +- half its end difference + 3 px), `edge` (within 3 line widths of a curve's
  end). Over all panels (5172 values): 74% line, 18% hidden, 6% gap, 1% edge.
- Positions: time panels every 0.025 s (Fig. 8), 0.05 s (Fig. 10 top), 0.01 s (Fig. 12); vessel-path panels at
  0.02, 0.05, 0.10, ..., 0.95, 0.98. The three curves of a panel are read at the same positions; positions where
  one of them could not be read (a curve end at the frame, or a 3D flow line hidden under both ROM lines over a
  long stretch, Figs. 9 and 10 bottom flows) are left out of all three.
- Checked: every reading's overlay (`figwork/<id>.png`) and per-panel composites with the three curves' marks;
  each mark sits on its curve.

## Panels

- Fig. 1 (p. 7), right: cross-sectional area along an aortic inlet branch. Read: `fig1_slicing` (red, area from
  slicing) and `fig1_misr` (blue, pi MISR^2), 36 positions from 0.1 to 5.2 cm, 1000 dpi; vector art, calibrated
  on the tick stubs at "Inlet" (taken as 0), 2 and 4 cm and at 3-6 cm^2 (misfit 0.2 px x, 0.0 px y); intervals
  about +-0.01 cm^2. The text's claims hold on the readings: near the inlet the slicing area (6.1 cm^2) is 2.5
  times the MISR area (2.47 cm^2), "more than two" (p. 7), and the MISR area is below the slicing area all along
  the branch (a lower bound). No printed number to compare with, so no comparison.
  Left and middle of Fig. 1 are renderings (no values).
- Figs. 2-4 (pp. 8-9): drawings of surfaces, centerlines, branches, junctions, segments. No values.
- Fig. 5 (p. 11): renderings of the 72 geometries. No values.
- Fig. 6 (p. 12): four pie charts of the study set (anatomy, state, treatment, literature source). The counts are
  printed as labels in the slices, not plotted against an axis, and some labels (the 1s of the thinnest slices)
  overlap; they describe the study set and no model uses them. Not recorded.
- Fig. 7 (p. 14): scatter of per-model cap errors (flow vs pressure, log axes), 0D and 1D, average and maximum.
  Left out: each model is drawn as a thumbnail of its geometry rather than a marker, so a point's position (which
  pixel of the icon is the value) is undefined, and the 72 icons overlap heavily in each panel. Their means are
  printed in Table 1, which is recorded.
- Fig. 8 (p. 15), model 0075_1001, caps over one cycle: 6 pressure + 6 flow panels, 3 curves each, read
  (`f8_p_<cap>_<3d|1d|0d>`, `f8_q_...`). The text says "0D slightly underestimating pressure": on the readings
  the 0D systolic peak is below the 3D peak in 4 of 6 caps (ascending aorta 97.4 vs 101.0 mmHg) but above it in
  the descending aorta and left subclavian (by 1.3-1.8 mmHg); flows of the three models agree within the line
  width.
- Fig. 9 (p. 15), model 0069_0001 at peak systole along vessel paths: 5 pressure + 5 flow panels, read
  (`f9_p_...`, `f9_q_...`). The descending aorta pressures give the coarctation drop (model
  `coarct_drop_from_curve`, max - min on the path, q_drop_definition): about 37.8 (3D), 32.4 (1D) and 29.5 (0D)
  mmHg, against the text's 37, 32 and 27 mmHg (`cmp_dp_coarct_*_fig_vs_text`, consistency). The 0D figure value
  differs from the text: new question `q_coarct_0d_figure`, which bears on the open questions q_coarctation_0d
  and q_coarctation_1d_vs_0d (the 1D-0D gap in the figure is about 3, not 5 mmHg).
- Fig. 10 top (p. 16), model 0129_0000, caps over one cycle: 6 pressure + 6 flow panels, read (`f10a_...`). As
  the text says, 1D and 0D underestimate the 3D systolic peak at every cap but the descending aorta (0D by
  4-9 mmHg, 1D by 1.5-2.8 mmHg).
- Fig. 10 bottom (p. 16), same model at peak systole along vessel paths: 7 pressure + 7 flow panels, read
  (`f10b_...`). The descending aorta pressures give the drop the text calls 10 mmHg in 3D (datum `dp_marfan_3d`,
  model `marfan_drop_from_curve`): about 9.4 (3D), 7.7 (1D), 2.2 (0D) mmHg; `cmp_dp_marfan_3d_fig_vs_text`
  (consistency) and the 1D and 0D drops against the printed 3D drop (approximation). New question `q_marfan_1d`.
  In the 3D flow panels the blue line lies under the two ROM lines near the start of the path; those positions
  (0.02, 0.05 in four panels) are left out.
- Fig. 11 (p. 16), model 0074_0001 at peak systole, automatic stenosis detection (top) and n = 10 segments per
  branch (bottom): 14 pressure panels, read (`f11_auto_...`, `f11_n10_...`). On the readings, refinement lowers
  the largest 1D-3D difference in all 7 branches (e.g. ascending aorta 2.7 to 0.3 mmHg) and the largest 0D-3D
  difference in 6 of 7; in the descending aorta the 0D difference stays at about 1.3-1.4 mmHg, as the text says
  the refined 0D model cannot represent the local variation there.
- Fig. 12 (p. 17), model 0069_0001 cap pressures with rigid (top) and compliant (bottom) walls: 10 panels, read
  (`f12_rig_...`, `f12_cmp_...`). As the text says, the 3D peaks are higher and earlier with rigid walls (about
  0.07-0.09 s vs 0.11-0.13 s); with rigid walls the ROMs underestimate the 3D peak at 4 of 5 caps (the
  descending aorta is the exception, 1D and 0D above 3D by 1.5-1.9 mmHg), and with compliant walls both
  overestimate it at all 5 caps (the 0D peak by only 0.2 mmHg at two caps, within the reading).
- Fig. A1 (p. 18): a circuit drawing of the Poiseuille resistor element. No values. The rest of the appendix and
  the references (pp. 18-25) hold no plots.

No figure settles q_eq14_sign, q_eq14_square, q_area_change or q_rigid_k1: the stenosis coefficients, the area
change and the Olufsen parameters are not plotted.
