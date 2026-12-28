# Figures of adelman1969

98 calibrated readings, all by code: one small file per reading in `figures/`, which calls `figures/_plots.py` (rough pixel
positions and axis labels of each plot) and `figures/_lib.py` (axes, markers, curves). Pages are rendered at 1200 dpi; the scan is
black and white, one of its dots is about 7 px. Every overlay in `figwork/` was looked at. No figure has error bars.

How: each axis is a straight line fitted to its own pixels, so tilt is taken out; ticks are matched to the printed labels and each scale is a
least-squares line. "Misfit" below is its largest tick residual; it is part of every interval. Markers are matched with a template of their shape;
triangles are read at their centroid (`q_figure_choices`). Potentials are absolute (inside minus outside), 3.5 degC, 230 mM Na; no junction
correction is mentioned. Holding potentials are printed for Fig. 2 only.

- **Fig. 1**: circuit drawing. No values. Left out.
- **Fig. 2 A** (5 mM K, I_p against prepulse duration, axon 68-50, printed sideways): `fig2a_m120` ... `fig2a_m40` (nine time courses, each its
  own reading) and `fig2a_hold` (the line at the holding level). Misfit 2.5 px in I_p, 6 px (0.06 msec) in time. Left out: solid circles
  near 0.5 msec that are merged where the curves leave their common start and cannot be assigned.
- **Fig. 2 B** (25 mM K): `fig2b_m120` ... `fig2b_m70`, `fig2b_m50`, `fig2b_m40`, `fig2b_hold`. Misfit 4 px, 2 px.
- **Fig. 2 C** (50 mM K): `fig2c_m120` ... `fig2c_m50`, `fig2c_hold`. Misfit 2 px, 2 px. Left out: one solid circle near 1 msec that could belong to
  -80 or -60 mV.
- **Fig. 2, drawn curves**: left out. They are drawn through the points, without an equation; the points are the measurement and the time
  constants taken from the curves are Fig. 4.
- **Fig. 3 A** (h_oo): points `fig3a_K0`, `fig3a_K5`, `fig3a_K25`, `fig3a_K50_open`, `fig3a_K50_top`, `fig3a_K50_bottom`, `fig3a_K100`; drawn curves
  `fig3a_K0_curve` ... `fig3a_K100_curve`, between the circles. Misfit 5 px (0.0016), 4 px (0.2 mV). The two kinds of half-filled circles settle
  `q_h5_symbols` (`q_h5_symbols_read`). For 100 mM K no circle is visible at -50 mV.
- **Fig. 3 B** (h'_oo): points `fig3b_K5`, `fig3b_K25`, `fig3b_K50`, `fig3b_K100`; curves `fig3b_K5_curve` ... `fig3b_K100_curve`. Misfit 4 px, 2 px.
  Left out: the nested circles at -140, -120 and -30 mV, which stand for several solutions at 1 or 0. The half potentials of the 50 and
  100 mM K curves differ from the text (`q_half_fig3b`, on `q_half_50`).
- **Fig. 4** (tau_h): points `fig4_K5`, `fig4_K25`, `fig4_K50`; drawn curves `fig4_K5_curve`, `fig4_K25_curve`, `fig4_K50_curve`, the dashed
  continuation `fig4_K50_dashed`, and the H & H curve `fig4_HH` (arbitrary amplitude: only its shape is compared). Misfit 7 px (0.02 msec), 3 px.
  The H & H curve settles `q_hh_dashed_curve` (`q_hh_dashed_read`).
- **Fig. 5** (I_p against prepulse duration at -120 mV, axon 68-27): points `fig5_K0`, `fig5_K5`, `fig5_K10`, `fig5_K25`, `fig5_K50`, `fig5_K100`; the
  arrows that mark tau_h, `fig5_arrows` and `fig5_arrow_K0`. Misfit 9 px (0.0025 mA/cm^2; the 0.8 tick is off), 2 px. The K-free arrow
  disagrees with the 1.35 msec of the text (`q_tau_Kfree`). Drawn curves left out, for the reason given for Fig. 2.
- **Fig. 6** (tau_h against log [Ko]): points `fig6_6827`, `fig6_6850`; lines `fig6_6827_line`, `fig6_6850_line`. Misfit 4 px (0.005 msec), 3 px.
  The dashed K-free level is the 1.35 msec of the text and is not read again. The drawn line gives the printed 1.25 mM (`q_Ks_line_read`, on
  `q_fig6_line`).
- **Fig. 7** (alpha_h): points `fig7_K5`, `fig7_K25`, `fig7_K50`; curves "plotted from equation 5" `fig7_K5_curve`, `fig7_K25_curve`,
  `fig7_K50_curve`. Misfit 8 px (0.0015 msec^-1; hand-drawn ticks), 1 px. Left out: the symbols merged at -40 mV and the triangle hidden on the
  axis at -50 mV. All three curves are Eq. 5 with (E + 80), not with the printed (E - 40) (`q_eq5_offset_read`, on `q_eq5_offset`).
- **Fig. 8** (log alpha_h against [Ko]): `fig8_K5`, `fig8_K25`, `fig8_K50` (the circles) and `fig8_K5_lines`, `fig8_K25_lines`, `fig8_K50_lines` (the
  drawn lines), each at one [Ko] and listed against the potential that labels the line. Misfit 4 px, 1 px.
- **Fig. 9** (alpha_h against log [Ko]): `fig9_K5`, `fig9_K25`, `fig9_K50` and `fig9_K5_lines`, `fig9_K25_lines`, `fig9_K50_lines`, listed the same way.
  Misfit 2 px, 2 px. Left out: the circle for -70 mV at 50 mM, hidden between its neighbours, and the dashed ends of the lines.
- **Fig. 10** (beta_h): points `fig10_K5`, `fig10_K25`, `fig10_K50`; curves "plotted from equation 9" `fig10_K5_curve`, `fig10_K25_curve`,
  `fig10_K50_curve`. Misfit 4 px (0.0005 msec^-1), 7 px (0.3 mV). At -40 mV the three symbols are one black square; the 5 mM circle at -60 mV
  is half hidden. The curves for 25 and 50 mM K are not read beyond -65 mV, where they merge.
- **Fig. 11** (beta_h against log [Ko]): `fig11_K5`, `fig11_K25`, `fig11_K50` and `fig11_K5_lines`, `fig11_K25_lines`, `fig11_K50_lines`, listed as for
  Fig. 8. Misfit 3 px (upper) and 1 px (lower), 1 px. Left out: the circles at 5 mM for -120 to -80 mV, which overlap; Fig. 10 has them.

The eye-read tables of the first reading are kept in `data.yaml`; the calibrated data are named after quantity and figure (`h_3a_K5`, `tau_4_K25`,
`alpha_7_K50_curve`, `Ip_2a_m120`). Checks between figures: the rates plotted twice (Figs. 7, 8, 9 and Figs. 10, 11) agree within a few thousandths of a msec^-1,
except a few of beta_h in 50 mM K, where they differ by up to about 0.01.
