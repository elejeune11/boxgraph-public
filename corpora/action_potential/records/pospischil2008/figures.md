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
- **Fig. 1b, second reading** (p. 6, recorded RS cell): `fig1b_isi1_second`, made without looking at the first (`second_of: fig1b_isi1`), to measure the reading band.
  - The red "1st spike" curve, 0.2-0.8 nA, with its own crop and its own code (`figures/fig1b_isi1_second.py`, not `_fi.py`): the centre line of each straight segment is fitted and evaluated at the vertices. The two segments meeting at a vertex agree within 1.1 px (0.2 Hz).
  - Calibration: x from the 4 labelled ticks (misfit 0.7 px, 0.0002 nA), y from the 6 labelled ticks (misfit 0.4 px, 0.07 Hz).
  - No datum: the build compares it with the first reading.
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
- **Fig. 9a, top panel** (p. 12, recorded LTS cell, rat somatosensory cortex): spike times read, `fig9a_spikes` (own code, 2400 dpi). The other panels of Fig. 9 stay left out, as above.
  - One point per spike: x is the current of the pulse, y the time from the start of that trace's pulse to the peak. 1 spike at -0.015 nA (red), 8 at 0.067 nA (green), 20 at 0.13 nA (blue).
  - The traces carry no labels. Their currents are the caption's, in order from the lowest trace to the highest; this is the reader's matching, and the spike counts rise in the same order. The currents (x) are typed from the caption, not measured.
  - Calibration: the 500 ms bar, 714 px long (0.70 ms per px). One bar gives a scale and no misfit; its ends are taken as known to 1 px each (0.3%). As a check, the three pulses measure 1995, 1994 and 1989 ms, equal within 6 ms (the paper does not print the duration).
  - The start of a pulse is the vertical jump of its trace, found separately for each. The interval is half the line width (6 px) at the jump and at the peak, plus the scale: 6 ms for the early spikes, 11 ms for the last ones.
  - Two green peaks touch or lie under the blue trace (spikes 5 and 6, about 718 and 1158 ms). They are timed from the clear left edge of the line lower down, with a wider interval.
  - Datum `fig9a_spike_times` (measured). No run or comparison: no model of this record gives a spike train of this cell. `cell_pulse` has no I_T and no DC current, and `cell_held` gives only the steady potential.
- **Fig. 10a, 10b, 10d** (p. 13): voltage traces, a morphology drawing and a micrograph inset; left out.
- **Fig. 10c** (p. 13): one passive voltage-clamp current trace with its one-compartment fit (from Destexhe et al. 1998). It is a single trajectory, and its fitted parameters are not printed here; left out.

What the figures settle: q_fi_not_read is now answered (q_fi_read). The read curves do not settle the
unstated V_T of Figs. 1 and 3 (q_vt_fig1_fig3). With any V_T from -56 to -63 mV the printed models are
silent at 0.2 nA, where both model panels show firing (q_fi_vt).
