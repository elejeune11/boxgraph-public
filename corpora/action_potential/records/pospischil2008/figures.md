# Figures of pospischil2008

All the readings use code (`figures/_fi.py`, shared). Each panel is a vector line plot with a vertex every
0.1 nA, rendered at 1200 dpi. The axes are calibrated from the axis lines and the tick marks found in the
image, matched to the printed labels and fitted by least squares; the misfit is given below. A curve is
read by its colour at each 0.1 nA; the 95% interval is the full drawn line width plus the misfit and 1 px.
Every reading was checked with `boxgraph figure check`; the magenta marks sit on the intended curve.

- **Fig. 1b** (p. 6, recorded RS cell, ferret V1 in vitro): read.
  - `fig1b_isi1`: the red "1st spike" curve, 0.2-0.8 nA.
  - `fig1b_isi2`: the cyan second curve, 0.2-0.8 nA.
  - Calibration: x from 4 marks (misfit 1.1 px), y from 6 marks (misfit 0.4 px).
  - Data `fig1b_isi1_rate` and `fig1b_isi2_rate` (measured), validated by `cmp_fig1b_isi1` and `cmp_fig1b_isi2` against cell_pulse.
  - The 3rd-10th curves cross and overlap repeatedly and have no model counterpart beyond ISI 2 in cell_pulse; not read.
- **Fig. 1d** (p. 6, RS model): read.
  - `fig1d_isi1`: the red top curve, 0.2-0.8 nA.
  - `fig1d_isi2`: the light-blue second curve, 0.3-0.8 nA. At 0.2 nA it lies on the axis under the grey and black curves.
  - Calibration: x from 3 marks (misfit 0.3 px), y from 6 marks (misfit 0.6 px).
  - Reproduction comparisons `cmp_fig1d_isi1` and `cmp_fig1d_isi2`. V_T is added (`VT_fig1_added`): see q_vt_fig1_fig3 and q_fi_vt.
- **Fig. 3b** (p. 8, recorded FS cell): read.
  - `fig3b_isi1`: the red "1st spike" curve, 0.4-0.8 nA. At 0.6 and 0.8 nA it is partly hidden, so the interval is widened by a line width.
  - Calibration: x from 5 marks (misfit 0.0 px), y from 4 marks (misfit 0.2 px).
  - Validated by `cmp_fig3b_isi1`.
  - The cyan second-ISI curve runs under the green and other curves (hidden at 0.4, 0.6, 0.8 nA); not read.
- **Fig. 3d** (p. 8, FS model): read as a stack.
  - `fig3d_isi1`: the ten ISI curves overlap (no adaptation), and the red one shows only as an edge. The reading is the centre of the whole ink stack, and its extent is the interval.
  - At 0.8 nA the stack splits into two lines and the upper one rises above the 100 Hz tick. This pass widened the code's search window above the plot box (`read_bundle`) so that the interval covers it (99.6-102.4 Hz).
  - Calibration: x from 4 marks (misfit 0.2 px), y from 6 marks (misfit 0.2 px).
  - Reproduction comparison `cmp_fig3d_isi1`.
- **Figs. 1a, 1c, 3a, 3c**: single voltage traces; left out (single trajectories).
- **Fig. 2a, 2b** (p. 7): voltage traces of recorded and model RS cells; left out. The parameters in the caption are compared with Table 1.
- **Fig. 4** (p. 8): voltage traces. The steady frequencies are printed in the caption and already compared (`cmp_fig4_f_*`); nothing more to read.
- **Figs. 5, 6, 7, 8, 9** (pp. 9-12): voltage traces of bursting and LTS cells and models; left out (single trajectories). The baseline labels printed beside the traces are recorded as data (Fig. 5, Fig. 9 caption).
- **Fig. 10a, 10b, 10d** (p. 13): voltage traces, a morphology drawing and a micrograph inset; left out.
- **Fig. 10c** (p. 13): one passive voltage-clamp current trace with its one-compartment fit (from Destexhe et al. 1998). It is a single trajectory, and its fitted parameters are not printed here; left out.

What the figures settle: q_fi_not_read is now answered (q_fi_read). The read curves do not settle the
unstated V_T of Figs. 1 and 3 (q_vt_fig1_fig3). With any V_T from -56 to -63 mV the printed models are
silent at 0.2 nA, where both model panels show firing (q_fi_vt).
