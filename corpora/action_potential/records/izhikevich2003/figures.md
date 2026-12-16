# Figures of izhikevich2003

Calibrated readings exist for the two thalamo-cortical (TC) panels of Fig. 2, the only panels with a
scale bar and labelled potentials. All five readings use one 1200 dpi crop of both panels and the
shared calibration in `figures/_tc.py`:

- voltage: the vertical "20 mV" bar (dark run 214 px, 11 px wide, so 20 mV = 203-214 px; the
  reading takes the middle and carries the cap ambiguity, about ±2.7%, into its interval), with the
  level set by each panel's labelled flat baseline of v ("-63 mV" left, "-87 mV" right);
- time: the horizontal "40 ms" bar (281 px, 12 px wide), with time zero at the riser of the current
  step drawn under each trace;
- intervals add half a line width (7 px) at each read point and at the baseline or riser.

Panel by panel:

- **Fig. 1** (p. 1): recorded traces (rat motor cortex, RS, IB, FS) beside model traces. No axes,
  no scale bars and no labelled potentials: nothing can be calibrated. Left out.
- **Fig. 2, model box and u/v diagram** (p. 2): drawings. Left out.
- **Fig. 2, parameter panels (a, b) and (c, d)** (p. 2): each cell type is a point placed on a
  labelled tick (the d axis is not to scale: 0.05, 2, 4, 8 are unevenly spaced), so the values are the
  tick labels themselves. Recorded as printed tick labels: b_tc, and now a_tc, c_tc and d_tc for the
  TC runs. No calibrated reading would add to a value that is its own label.
- **Fig. 2, RS, IB, CH, FS, RZ, LTS panels** (p. 2): voltage traces with no axes, no labels and no
  scale bar of their own; the caption does not say the TC panel's bar applies to them, and the
  protocols (step time, duration, the RZ pulse) are not printed. Left out.
- **Fig. 2, left TC panel** (p. 2): read.
  - `fig2_tc_left_peaks`: the apex of each of the 4 spikes: +28.9 mV [25.9, 32.1] each, consistent
    with the +30 mV of Eq. (3) (cmp_tc_left_apex, consistency).
  - `fig2_tc_left_times`: spike times after the step: 12.7, 44.1, 100.5, 154.6 ms (±1.5 to ±4.6
    ms). Compared with Eqs. (1)-(3) under the caption's I = 10 from -63 mV (cmp_tc_left_spike_times):
    the model fires every ~3 ms, so this is not reproduced (q_fig2_tc_left_current).
  - This panel is read with the bars of the right TC panel (q_fig2_tc_bar_shared).
- **Fig. 2, right TC panel** (p. 2): read.
  - `fig2_tc_right_peaks`: apex of each of the 5 burst spikes: +34.6 mV [30.8, 38.6], above the
    +30 mV of Eq. (3) (cmp_tc_right_apex).
  - `fig2_tc_right_times`: burst spike times after the step back up: 8.7, 14.8, 22.0, 31.6,
    47.1 ms. Compared with the model held at -87 mV and released to I = 0 (cmp_tc_right_spike_times;
    the model gives 7 spikes, earlier: q_fig2_tc_right_burst).
  - `fig2_tc_right_tail`: v at 60-150 ms after the step: -56.9 rising to -54.3 mV (±1.6 mV). The
    model settles at -64.4 mV (cmp_tc_right_tail).
  - **Bearing on open questions.** The right panel read with its own label and bar is inconsistent
    with the left panel and with Eq. (3); the figure's own geometry puts the right baseline near
    -93 to -94 mV rather than -87 mV (q_fig2_tc_87_label). This bears on q_tc_label and
    q_tc_hyper_current: the -63 mV label is consistent with the bar and the +30 mV apex, so it is the
    -87 mV label, not the -63 mV one, that the figure itself questions. The post-burst level, drawn
    at the height of the left -63 mV baseline, also suggests the panels' baselines mark the start of
    each run, as q_tc_label supposes.
- **Fig. 3, raster** (p. 3): spikes of one random network run (neuron number vs time). A single
  random realisation of the network, whose draw (MATLAB's generator) cannot be repeated; its mean
  rate is compared through the text's "around 8 Hz". The alpha/gamma episodes have no method
  (q_rhythms). Left out.
- **Fig. 3, v1(t)** (p. 3): the trace of one neuron of that random run, with a time axis but no
  voltage axis. A single random trajectory. Left out.
