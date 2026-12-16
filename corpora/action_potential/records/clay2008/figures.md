# Figures of clay2008

Three passes. The first read Figs 3, 4 and 6 at 110 dpi, the resolution of the ingested page images.
The second rendered Fig. 5 at 1200 dpi but never used its readings. The third (this one, 2026-12-10)
rendered every plotted figure from the PDF at 1200 dpi. It added Figs 1, 2, 4 (curves) and 7(a), and
repaired the Fig. 5 readings. Every reading is the record's own code in `figures/`. Each was checked
with `boxgraph figure check`, and on each overlay the marks sit on the line meant.

## Read

- **Fig. 1** (p. 2, the squid axon in current clamp, measured): `fig1_trace` reads the trace at 10-70 ms
  after the spike's peak. Voltage comes from the vertical bar (top end 0 mV, bottom end -50 mV, 868 px);
  time comes from the 80 ms bar (3251 px). The interval is half the line plus 2 px for each bar end.
  Datum `fig1_trace_d`, against the revised and HH models at 15 uA cm^-2 (`cmp_fig1_trace_rev15`,
  `cmp_fig1_trace_hh15`, validation). The 80 ms bar runs exactly from the step up to the step down in the
  trace, so it marks the pulse itself. That supports the added pulse duration `dur_fig1` (80 ms). The level
  on the figure differs from the printed -58 mV (new question `q_fig1_level_figure_vs_text`), which bears
  on `q_fig1_validation`.
- **Fig. 2** (p. 2, three I_K records under TTX, measured): `fig2_15`, `fig2_m5` and `fig2_m25`, one per record.
  The figure has no current axis. Zero is the records' common flat start (the three starts agree within
  9 px). The current scale is the three I_o bars matched to their printed labels (3.0, 1.8 and 0.8 mA cm^-2),
  fitted as a line through zero with a misfit of 0.013 mA cm^-2. Time comes from the 5 ms bar. Time zero is
  each record's left end, and the comparisons allow a 0.5 ms shift because the caption says the steps'
  starts are offset. Data `fig2_*_d` are compared with the Fig. 5 caption formula (new model
  `ik_kinetics_fig5`) for HH and for the revised V_o (`cmp_fig2_*`, validation). The +15 mV record is not
  shown against the models in the paper. **On `q_io_normalization`:** the bars sit where the printed I_o
  labels put them, to within 0.013 mA cm^-2. So the printed I_o are what the figure shows, and that
  question's doubt stays with the normalization (0.151) or the Fig. 4 points. **On
  `q_vstep_text_vs_figure`:** the figure cannot settle it. After its first 1.5 ms, the read top record lies mostly between the
  HH and revised curves for a 15 mV step, and the record does not test a 5 mV step.
- **Fig. 3** (p. 3): `fig3_ik` (the 7 circles, measured) and `fig3_ghk_curve` (the drawn GHK fit), from the
  first pass at 110 dpi, kept unchanged. The straight line labelled (V-E_K) is not read: the paper gives
  no constant for it, so no model in the record predicts it.
- **Fig. 4** (p. 3): `fig4_gkv` (the 17 circles, measured) from the first pass, kept. In the third pass,
  `fig4_hh_curve` and `fig4_revised_curve` read the two drawn curves at 9 potentials each, chosen clear of
  circles, leader lines, labels and the 0.5 tick. The x axis is calibrated from the ticks at -40 and -20, the y
  axis (at 0 mV) and the end tick at 40 mV (misfit 0.05 mV). The y axis is calibrated from the x axis (0),
  the 0.5 tick and the 1.0 tick (misfit 0.001). Against `ninf4` with V_o = 80 and 19.7 mV
  (`cmp_fig4c_hh`, `cmp_fig4c_rev`, reproduction), the drawn curves follow the printed rate functions to within
  the line width. **On `q_midpoints`:** the curves are drawn from the printed equations, so the misses of the
  printed midpoints are not explained by the paper having used different curves.
- **Fig. 5** (p. 4, I_K kinetics: data and the HH and revised predictions): six readings, three lines in each
  of panels (a) V_step = -5 and (b) -25 mV. Their ids come from the second pass: `fig5a_data`, `fig5a_hh`,
  `fig5a_revised`, `fig5b_data`, `fig5b_hh`, `fig5b_revised`. The second pass's code (`figures/_fig5.py`
  and its wrappers, kept on disk) lost the coloured curves at most positions and failed validation. The
  readings now use the third-pass code `figures/_fig5c.py`. It assigns pixels to colour classes (magenta
  HH, blue revised, black data) and, at each time, takes the run of the class nearest the data's row. The
  scale is the L bar of panel (a) (3 ms; 0.4 mA cm^-2). Zero and time zero are the common flat foot and
  left end of each panel's lines. The interval is half the run plus 3 px (the figure is an embedded raster
  at about 200 dpi) plus 1% for the bar. Positions where a curve runs under the data or meets its label's
  leader line are left out of that curve's `at`. Data: the `fig5*_d` series. The curves are checked
  against `ik_kinetics_fig5` with the printed rates, V_h = -75 mV and I1 n_oo^4 = I_o of Fig. 2
  (`cmp_fig5a_hh`, `cmp_fig5a_rev`, `cmp_fig5b_hh`, `cmp_fig5b_rev`, reproduction). The data are checked
  against the same formula (`cmp_fig5*_data_*`, validation). The early rise matches the formula. The
  plateaus on the 0.4 mA cm^-2 bar sit a few per cent below the printed I_o (new question `q_fig5_scale`).
- **Fig. 6** (p. 4): `fig6a_peaks` (HH spike times) and `fig6b_level` (revised trace) from the first pass at
  110 dpi, kept unchanged.
- **Fig. 7(a)** (p. 5): `fig7a_peak2`, the HH model's second spike. The first peak (shared by both traces)
  and the second peak are found on the traces' upper envelope, and their separation is measured against
  the 3 ms bar (414 px). Datum `fig7a_peak2_d`, against the HH train's peak times (`cmp_fig7a_peak2`,
  reproduction). This is a finer reading than Fig. 6(a) gives. The simulated peak falls just outside its
  interval (new question `q_fig7a_peak2`).

## Left out

- **Fig. 7(b)-(d)**: these panels have no scale bars of their own. In (c) and (d) the traces are amplified 2x
  and shifted by eye. The one number the panels carry, the 1.2 ms shift, is printed in the caption and
  recorded from there.
- **Fig. 7(a), beyond the second spike's time**: the two traces lie on top of each other except for the
  HH second spike. Their subthreshold parts are separated by less than a line width over most of the panel,
  so they cannot be told apart reliably. The revised trace after the spike is read from Fig. 6(b) instead.
- **Fig. 8** (I_K and I_Na near threshold, and the voltage over the last 3 ms): (a) has a 3 ms bar but no
  voltage scale; (b) and (c) have no current scale and no time bar. There are no values to calibrate.
