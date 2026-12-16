# Figure readings: fry2013

All readings use the record's own code (`figures/`). Figs. 3, 4 and 7 are vector graphics, read
at 900 dpi; each axis is calibrated from the tick marks outside the plot frame (`_common.py`),
with a misfit under one pixel everywhere. Fig. 6 is a raster embedded at about 300 dpi, read at
1200 dpi (`_fig6.py`).

- **Fig. 1 (p. 3)**: left out. A schematic of the model's circulation pathway and a drawing of
  the network with its pressures colour-coded, not plotted values.
- **Fig. 2 (p. 4)**: left out. A drawing of the simulated network.
- **Fig. 3 (p. 5)**: read as `fig3_points` (the six solid circles, measured data sets compiled
  by Carlson and Secomb 2005, no error bars) and `fig3_curve` (the fitted curve, read at
  D0 = 10 to 110 um, away from where markers sit in the curve's column). The curve agrees with
  the printed law Cact = 1.30 D0^1.48 to the reading's precision.
- **Fig. 4 (p. 8)**: the seven stacked bars, total height and black (arteriole) part, as
  `fig4_model_total`, `fig4_model_total_ends`, `fig4_model_arterioles`, `fig4_exp_total`,
  `fig4_exp_arterioles` and `fig4_comb_arterioles`. The x axis is categorical: the three
  experimental bars are read at x = 1, 2, 3 (Control, Dilated, Combined; quantity
  `network_state_code`), the four model bars at the printed M0 values. The y axis is calibrated
  from the frame ticks 0 to 120.
- **Fig. 5 (p. 9)**: left out. Spatial maps of flowing and nonflowing vessels, no values to read.
- **Fig. 6 (p. 10), upper panels**: left out. Contour maps of tissue PO2; colour maps of a
  single plane, with no values that can be read at points the record uses.
- **Fig. 6A-D (p. 10), lower panels**: read as `fig6a_hist`, `fig6b_hist`, `fig6c_hist` and
  `fig6d_hist`, the relative frequency of each 10 mmHg bin, read at the bin centres 5 to 95
  mmHg (data `po2_hist_fig6a` to `po2_hist_fig6d`). The earlier pass left these out because
  the bins carry no value labels, but the x axis is labelled 0 to 100 and the bar edges fall on
  multiples of 10. Calibration: y from the left tick marks 0.00 to 0.30 (misfit 2.0 to 2.7 px
  at 1200 dpi, under one image pixel), x from the bottom ticks 0 to 100 (misfit 0.8 to 1.3 px).
  Panel D is clipped at the right in the paper (no right frame line, the 100 tick cut off), so
  its x axis is calibrated from the ticks 0 to 80. The value of a bar is the centre of its top
  outline; where a bar is too low to show grey fill (6A at 0-10, 6B at 90-100) the outline is
  merged into the baseline and its centre is taken half an outline below the band's top edge.
  Intervals: half the outline (12 px), the misfit and one image pixel, about ±0.002. The ten
  bars of each panel sum to 0.999, 1.001, 0.998 and 0.998, a check independent of the
  calibration. 6A's first bin (0.002) agrees with the text's "virtually no hypoxic tissue".
  No runnable model predicts the histograms (the network model is not runnable). Each
  histogram's median, interpolated within its bin (`histogram_median`, reconstructed), is
  compared with Fig. 7D at the same M0 (readings `fig7d_*_1`, `fig7d_*_4`). At M0 = 4 the medians
  come out about 5 mmHg above Fig. 7D in all three cases, with the same steps between cases;
  see q_fig6_median_offset. Which case Fig. 6A shows is not stated, and the figure does not
  settle it (q_fig6a_case).
- **Fig. 7 (p. 11)**: four panels, three marker types each (filled circle, open circle, filled
  down-triangle), classed by shape in `_fig7.py`. Readings `fig7a_*` to `fig7d_*`; added in
  this pass, `fig7d_const_1`, `fig7d_noreg_1`, `fig7d_var_1`, `fig7d_noreg_4`,
  `fig7d_const_4`, `fig7d_var_4` (single points for the Fig. 6 comparisons). Points where
  markers lie on top of one another are left out of the readings: in panel A all three at
  M0 = 1, and the filled circles at M0 = 2, 4, 8 (under the open circles); in panel B the
  triangle at M0 = 1 (under the filled circle); in panel C the cluster at M0 = 0.5 to 2 (except
  the triangle at 0.5 and the filled circle at 1) and the filled circles at M0 = 4 and 8 (under
  the open circles). The triangle's interval includes the offset between its bounding-box
  centre and its centroid, since where the plotting program anchors a triangle is not known.
  The record's Fig. 7C readings cannot settle q_low_demand_hypoxia: the M0 = 0.5 to 2 cluster
  stays unread.
- **Fig. 8 (p. 12)**: left out. A schematic of the two recruitment mechanisms.
