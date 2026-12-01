# Figures of li2010

All plotted curves and data points with values are read by code (`figures/*.py`, helpers in
`figures/_li.py`) at 1200 dpi. The figures are vector plots: axes and ticks are found in the crop, the major
ticks matched to the printed labels (or, where curves hide ticks at an axis, every tick numbered from the
axis crossing in steps of the minor spacing, Fig. 3(B)); curves of one colour but different dash style are
told apart by the size of their connected pieces.

| Figure | Read | Datum |
|---|---|---|
| 2(A) | three lifetime curves (black, red, blue) | tau_*_fig2a |
| 2(B) | three traction curves | F_*_fig2b |
| 3(A) | bound fraction, slip (solid) and two-pathway (dashed) | bound_*_fig3a |
| 3(B) | Pb(x) at v0 = 2, 5, 25 nm/s | Pb_v*_fig3b |
| 4(A), 4(B) | traction for three kl, three kb | F_kl*_fig4a, F_kb*_fig4b |
| 5 | three model curves; the three sets of data of [25] (markers) | F_r*_fig5, F_*_data_fig5 |
| 6 | N = 2-5 curves (black, red, green, blue) | F_N*_fig6 |
| 8 | the five-layer curve | F_N5_fig8 |
| 8 | the 18 black dots (data of [25], measured) | F_data_fig8 |

Fig. 8 dots (added in the second figure pass, `fig8_data`): same crop and calibration as `fig8_N5`
(6 x ticks 5-30 and 7 y ticks 10-70 matched, misfit 0.8 px and 0.7 px). The curve is the one large black
piece; every other piece is a dot (about 346 px at 1200 dpi), read at its centroid with an interval of 3 px
plus the misfit. One piece of twice that area is two touching dots near 0.8-1.0 nm/s; it is split in two
along its width. All 18 crosses sit on the dots on the overlay; none is hidden by the curve. No error bars
are drawn. Compared with the five-layer model (`cmp_fig8_vs_data`) as fit quality, because kl = 5 pN/nm
was adjusted to these data (p. 10). The caption says these are the Fig. 5 circles: where both readings
resolve a point they agree to about 0.3 pN/um^2, but Fig. 8 resolves the six low-speed points that
overlap in Fig. 5, and one more near 27 nm/s (question `q_fig8_dots_vs_fig5_circles`). The two
readings have different lengths and cannot be compared point by point.

Left out:

- Fig. 1 and Fig. 7: drawings of the model and of the layer scenarios, no values.
- Peak positions of the Fig. 4(A) curves (question `q_peak_scaling_table1`). A figure datum holds a curve's
  values at given speeds, not the speed of its maximum. The scaling of Table 1 is therefore not compared.
  The Fig. 4(A) readings around the peaks show where each curve turns over.
- In Fig. 5 the error bars are hidden inside the markers except one end at the smallest speeds; each point's
  bar is reported as at most its marker. Markers that overlap at the lowest speeds are read as one blob with
  an interval spanning it; a few markers hidden under others are missed.
- Positions where two curves of one colour cross, or a curve runs into an axis band, are not read
  (`y: None` with a note).
