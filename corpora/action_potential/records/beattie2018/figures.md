# Figures of Beattie et al. 2018: what was read and what was left out

All readings are the record's own code (`figures/*.py`), run on the crop at the dpi given in
`figures.yaml`; every reading was checked with `boxgraph figure check` and, because the check's
magenta crosses vanish on magenta and same-coloured lines, also with a high-contrast overlay of
rings and interval bars (scratch images in `figwork/`). Calibration is always from the frame and its
inward ticks matched to the printed tick labels; the misfit printed in each value's note was at most
0.5 px on every axis read in this pass.

## Read

- **Fig. 5D** (p. 9; first pass, `figures/_fig5d.py`, 1000 dpi): all four summary panels for Cell 5,
  the new model (blue bold) and the experiment (red dashed): `fig5d_iv_model`, `fig5d_iv_exp`,
  `fig5d_inact_model`, `fig5d_inact_exp`, `fig5d_deact_model`, `fig5d_deact_exp`,
  `fig5d_rec_model`, `fig5d_rec_exp`. Reproduced by running the model (Table F11, Cell 5) through
  Pr3-Pr5; the experimental curves validate it (Pr3-Pr5 were not used in fitting). In the I-V panel
  the experimental point at +20 mV is hidden under the model line and a tick mark and is left unread.
  Unchanged in this pass. See q_pr5_minus90_point for the -90 mV points of the Pr5 panels.
- **Fig. 7B** (p. 12; `figures/_cellgrid.py`, 2400 dpi, one crop per cell panel): for each of the
  nine cells, the cell-specific model (bold solid line, `f7b_c<n>_model`) and the experiment
  (dashed line, `f7b_c<n>_exp`), at the seven Pr3 voltages; the averaged-data model (thin black line,
  `f7b_avg`) from the Cell 1 panel. Model and experiment share the cell's colour; they are told apart
  by marker detection (distance transform) and by which candidate path covers its segments without
  gaps (solid) or with gaps (dashed). Where the split is uncertain the interval spans both lines
  (noted per value); points where the dashed line is in a gap with no marker of its own are left out
  (Cells 8 and 9 at -40 mV), and the black line is left out where it lies under the coloured lines or
  the top frame (-60, 40, 60 mV). Runs: each cell's Table F11 parameters (and the averaged model's)
  through Pr3; reproduction against the model lines, validation against the dashed lines, and the
  Cell 5 panel against Fig. 5D (consistency).
- **Fig. F12** (p. 39; deactivation tau, Pr5, log axis; same code, 2400 dpi): cells 1-5, 7-9 (the
  sixth panel is empty), model and experiment (`f12_c<n>_model`, `f12_c<n>_exp`); averaged model
  `f12_avg` from the Cell 2 panel. Read at -120, -110, -100, -80, -70, -60 mV: no line has a marker
  at -90 mV (q_pr5_minus90_point). Runs: Pr5 for each cell and for the averaged model.
- **Fig. F13** (p. 40; recovery-from-inactivation tau, Pr5): as F12 (`f13_c<n>_model`,
  `f13_c<n>_exp`, `f13_avg` from the Cell 9 panel); compared with the tau_rec output of the same Pr5
  runs.
- **Fig. F14** (p. 41; instantaneous-inactivation tau, Pr4): all nine cells and `f14_avg` (Cell 3
  panel), at -50 to 50 mV in 10 mV steps (markers every 10 mV; the x axis is calibrated from the inner
  ticks -40...40 only, the frame edges are not labelled). Left out: Cell 2 experiment at 10 mV and
  Cell 9 experiment at -20 mV (dashed line in a gap beside the model marker). Runs: Pr4 for each cell
  and the averaged model.
- **Fig. E9** (p. 35; Pr4 peak-current I-V, Cell 5; `figures/_rings.py`, 900 dpi; hollow-ring markers
  found by circle matching): the experiment (red dashed, `e9_exp`, -80 to 40 mV; at -100, -90 and
  50 mV the red rings are covered) and the new model, read from the green line under which the
  caption says it lies (`e9_model`; q_e9_model_from_green). Run: the new model `herg_pr4_iv`
  (q_e9_e10_summary for the unstated peak definition).
- **Fig. E10** (p. 35; Pr4 steady-state I-V, Cell 5; same code): the new model (bold blue, filled
  dots, `e10_model`; -90 and -50 mV covered) and the experiment (`e10_exp`; the red rings at -100
  to -90, -70 to -40 and 30 mV are covered by other curves' markers). The 0.2 y tick is covered on
  both sides and is not used in the calibration.
- **Fig. H17 D** (p. 46; five-state model, Cell 5; read with the Fig. 5D code at 1600 dpi): all four
  summary panels, the five-state model (blue bold, `h17_<panel>_model`) and the experiment (red
  dashed, `h17_<panel>_exp`; +20 mV of the I-V hidden as in Fig. 5D). The five-state model's
  parameters are not printed, so its curves are recorded without a run (q_h17_parameters); the
  experimental curves are compared with Fig. 5D's (consistency).

## What the figures settle

- **q_f12_column_labels**: the captions of Figs. F12 and F14 give deactivation as Pr5 and
  inactivation as Pr4, as the rest of the paper does, which supports the swapped-heading reading of
  Table F12 (q_f12_labels_figures).
- The Cell 5 curves are drawn three times (Figs. 5D, 7B/F12-F14 Cell 5 panels, H17 D experiment);
  the consistency comparisons check that the independent readings agree where they were read at the
  same voltages: 7B model vs 5D; F12/F13 model and experiment vs 5D; H17 experiment vs 5D (I-V,
  deactivation, recovery); F14 experiment vs H17 (both -50 to 50 mV). Fig. 5D's inactivation
  reading (-40 to 40 mV) and its I-V experiment (no +20 mV) have other voltage sets and are not
  paired.

## Left out

- **Fig. E8** (p. 34; Pr1/Pr2 peak current against step duration, log time axis): the experimental
  points (red) lie at 0-0.08 on a 0-1.5 (A) or 0-0.8 (B) axis and are covered, at nearly every step
  duration, by the model's and literature models' markers (the caption's legend and the plot show
  only short red dashes); the curves cannot be told apart. The normalisation (to the peak current in
  the first deactivation step of the sine-wave protocol) is described only in words, so no run is
  attempted either.
- **Fig. 1, Fig. 3, Fig. 6 (B, D, E), Fig. 4A/D, H15, H16, B5, B6, Fig. 5B/C, H17 B/C**: current
  traces in time, sampled at 10 kHz and drawn as dense, overlapping lines (29 literature models in
  Figs. 1 and 3). Their quantitative content is the recorded current, which is in the released data
  (not yet attached), and the errors of Tables D2-D10 and F12, which the record uses as printed.
- **Fig. 2, Fig. 4B, Fig. A1, Figs. B2-B4, Fig. 5A, H17 A**: diagrams and voltage protocols; the
  protocols are taken from the text of Appendix B1.4.
- **Fig. 4C, Fig. C7, Fig. F11, Fig. H15C**: posterior histograms. Their peaks are the printed
  parameter values of Table F11; their widths are a few pixels at any resolution (said to be under
  0.2% of the value) and the y axis is in arbitrary units; checking the widths needs the MCMC chains.
- **Fig. 7A** (log-scale parameter scatter): the same numbers as Table F11, which are printed exactly
  and used as printed.
- **Fig. 5D and H17 D literature-model curves** (ten Tusscher, Mazhari, Di Veroli, Wang, Zeng), and
  the literature curves of E9/E10: models of other papers, not in this corpus.
