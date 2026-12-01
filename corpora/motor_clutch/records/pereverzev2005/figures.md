# Figures of pereverzev2005

All readings are by the record's own code: `figures/_bw.py` holds the method (axis calibration
from the spines and tick marks matched to the printed labels; markers by shape and fill; curves
traced from a seed; peaks; error bars to their caps), and one small stub per reading names the
panel, the series and the printed axis labels. The stubs pin `_bw.py` by its SHA-256.

| Figure | Read | Left out |
|---|---|---|
| Fig. 1 (p. 2) | — | a drawing of an energy profile, no values |
| Fig. 2 (p. 3) | — | a drawing of a two-barrier energy landscape, no values |
| Fig. 3 (p. 5) | fit line (Eq. 6, Table 1 line 1); open symbols (sPSGL-1); solid symbols (PSGL-1) | the line below 12 pN and at 20-45 and 65-75 pN, where markers crowd it |
| Fig. 4 left (p. 6) | thin line (Eq. 6); thick line (Eq. 18); dotted line (Eq. A6); open and solid symbols | the lines' rising sides, among crowded markers and crossing lines |
| Fig. 4 right (p. 6) | fit line (Eq. 6); open symbols; solid (rescaled) symbols | the marker at the origin (on the axes); the rising side of the line |
| Fig. 5 (p. 7) | the peak force of the model lines in C, E and F; the open squares with error bars in A-F | the peak of B (under the square at about 63 pN); A and D have no peak; the model lines' heights (no axis label and no stated scaling, q_fig5_heights) |

Notes on the readings:

- Symbols are read by fill (open or solid), the three shapes of each fill together: the paper
  fits all of them jointly. Each reading's note gives the shape found for that marker
  (square, circle, triangle by how a marker's width changes from top to bottom). A few markers
  touch and are split at the peaks of the distance map, or reported as one marker when they
  cannot be split (said in the note); a few shapes may be misclassified where a line runs through
  a marker. The legend of Fig. 4 contradicts the text about which fill is which ligand; the
  record follows the text and the figure (q_fig4_legend).
- Fig. 5's squares are found by matching a square outline, since thick model lines run through
  many of them. Two or three squares on the x axis in B, C, E (under the dotted line on the axis)
  are not found. Error bar ends are the caps found along the square's column; where a model line
  runs along a bar its end may not be found (the note says "no bar read", or that one end is
  mirrored from the other), and in a few places (e.g. B at 87 pN, E at 65 pN) a curve may have
  been taken for part of a bar. The error bars are not explained in the paper.
- In Fig. 5 the solid (two-pathway) and heavy dotted (two-well) lines overlap at the peaks in C
  and F; the peak read is the top of the two together, compared with both models.
- Second pass (2026-11-26): the peak of the model lines in Fig. 5E is read (`fig5e_peak`, same shared
  peak code as C and F, y calibrated on 4 ticks with misfit 2.9 px). The line's top shows on both
  sides of the error-bar stem of the square at about 65 pN, with 4 px hidden. It reads 64.5 pN
  [63.6, 66.0] and is compared with the two-pathway model (Table 1 line 3), Eq. 19 and the two-well
  models. The two-pathway model gives about 67.6 pN at 300 K, the same few-pN offset as C and F
  (q_fig5e_peak_offset, which supports q_fig5_peak_offset). The run `run_ramp_peak_E` was written before
  this reading and says E's peak was not read; it is kept unchanged.
  A reading of B's peak was tried and dropped. The tracer locked onto the cap of the error bar
  at 52 pN, and the line's top lies wholly under the square at about 63 pN, so no honest interval
  narrower than about 55-70 pN is possible. `figures/fig5b_peak.py` is that attempt; nothing uses it.
- Fig. 5 panels are rendered at 1200 dpi, giving plot boxes about 1330 px wide (short of 1500);
  calibration misfits are 1.6-4 px.
