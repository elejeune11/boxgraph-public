# Figure readings: sabass2010

Two passes. The first read Figs. 2(a), 3(a) and 4(a) at **110 dpi** on the record's page images
(the rendering commands were not available then); those readings and their data are kept as they
were. The second pass rendered the PDF at **800 dpi** (vector MATLAB plots, so lines and markers are
sharp) and read the panels the first pass had left out, plus the Fig. 2(a) mean-field curves where
the markers crowd. Its shared code is `figures/_hd.py` (frame, ticks, colour masks, marker finding),
with one helper per panel (`_fig2a_hd.py`, `_fig2b.py`, `_fig2c.py`, `_fig2d.py`, `_fig3b.py`,
`_fig4a_power.py`, `_fig4b.py`) and one small file per reading. Every reading was checked with
`boxgraph figure check` and its overlay looked at.

How the second pass works:

- **Calibration.** MATLAB draws ticks inward on all four edges. Major ticks are the longest short
  strokes leaving an edge; they are matched in order to the printed labels, and a frame edge is
  added only where it carries a label and agrees with the tick spacing. Where a curve or an inset
  covers one edge's ticks, the opposite edge is used (said in each helper's docstring). Misfits
  (largest residual of the fitted line) are given below and in every value's note.
- **Lines.** Pixels of the curve's colour in a window around each x; a straight-line fit gives the
  centre; the 95% interval is the line's half-thickness (98th percentile of the residuals) plus the
  calibration misfit plus slope times the x misfit. Dashed black lines that coloured lines run over
  get 5 px more (half the dash width).
- **Markers.** Squares and triangles survive a morphological opening by a disk of radius 8 px,
  dots one of radius 4 px; lines (5-7 px) survive neither. Asterisks (thin strokes) are found as
  pixels from which the colour continues in at least 7 of 8 directions at 8 px. For a triangle the
  interval adds the distance between its centroid and its bounding-box centre (which of the two
  MATLAB puts on the data point is not known). Markers merged into a larger blob, and markers of
  one colour hidden under another colour's, are left out; a dot inside a triangle of its own
  colour is reported as within that triangle (interval: the triangle plus the dot's radius).

## Read

| Panel | Reading ids | What | Calibration (misfit) |
|---|---|---|---|
| 2(a) | fig2a_mf_k1, _k10, _k30; fig2a_sim_k1, _k10, _k30 (110 dpi, first pass) | falling branch, v* = 60-140: dashed mean field and the markers that stand apart | frame + ticks, 0.3-0.5 px |
| 2(a) | fig2a_hd_mf_k30, _k10, _k1 (800 dpi) | the black dashed mean-field curves on the rising branch and around the maximum, v* = 1.5-50, read on the dashes between the markers; the curves are told apart by non-overlapping y bands | x: ticks 50, 100 + frame 0, 150 (1.3 px); y: right-edge ticks 5-35 (0.4 px) |
| 2(b) | fig2b_approx | black dashed mean-field location of maximal friction, log10 k+* = -1.9 to 1.5 (hidden under the coloured lines above) | x: ticks -1..2 + frame -2, 3 (0.3 px); y: ticks 1, 2, 3 (0.3 px; the bottom frame sits 4 px off and is not used) |
| 2(b) | fig2b_sim_xi1_N50, _xi1_N1, _xi01_N50, _xi01_N1, _xi002_N50, _xi002_N1 | simulation markers (triangles N = 50, dots N = 1) at log10 k+* = -2, -1.5, ..., 3; those hidden under other colours (mostly k+* >= 10, where all curves meet) are left out | same |
| 2(c) | fig2c_approx_k10, _k1 | the two black dashed mean-field lines where they show | x: ticks -2, -1, 0 (0.0 px; the right frame is 1.6 px off and not used); y: ticks 25-100 + frame 0 (0.0 px) |
| 2(c) | fig2c_sim_N50_k10, _N50_k1, _N10_k10, _N10_k1 | every square / asterisk of each colour that stands alone | same |
| 2(d) | fig2d_approx_k10, _k1 | the two black dashed mean-field lines where they show between the red markers | x: ticks 1, 2 + frame 0, 3; y: ticks 10-50 + frame 0, 60 (1.6-1.7 px) |
| 2(d) | fig2d_sim_{xi1,xi01,xi002}_{k10,k1} | every square / asterisk of each colour that stands alone | same |
| 3(b) | fig3b_N50, fig3b_N25 | border of the 'jump' regime (blue dashed N = 50, green N = 25); the blue curve is followed left to right past the blue words '"jump"' and '"continuous"' | x: ticks -0.5..3.5 + frame 4 (1.0 px); y: ticks 0.01-0.08 + frame 0, 0.09 (1.6 px) |
| 4(a) | fig4a_speed_xi1, _xi005 (110 dpi, first pass) | solid speed curves | frame + ticks, 0.4 px |
| 4(a) | fig4a_power_xi1, fig4a_power_xi005 (800 dpi) | the dotted friction-power curves; the thick solid curves of the same colours are removed first | x: ticks -2, 0 + frame -4, 4; y: ticks 0.2-0.8 + frame 0 (the ticks at 1 and at 2 are covered) |
| 4(b) | fig4b_FD100, _FD50, _FD25, _FD10, _FD5, _FD1 | binding rate at the transition against xi*, one curve per F_D* | x: bottom ticks -2, -1, 0 + frame 1; y: left ticks 0-3 + frame 4 (0.6 px) |
| 4(b) inset | fig4b_inset_xi002, _xi1, _xi10 | the inset's three dashed curves against log10 F_D* | own crop; x: bottom ticks -2..2 (0.8 px); y: left ticks -1..4 + bottom frame -2 (0.0 px) |

Runs and comparisons added with the second pass: the mean-field location of maximal friction
(`mf_vmax`) against fig2b_approx (reproduction) and against the xi* = 1 simulation markers of
Fig. 2(b) (approximation: the paper says they agree well); the same location as a function of xi*
(`mf_vmax_xi`) and of N (`mf_vmax_N`), which the paper states it does not depend on, against the
'approx.' lines of Figs. 2(c) and 2(d) (reproduction) and against the xi* = 1 simulation markers of
Fig. 2(d) (approximation); `mf_friction` against fig2a_hd_mf_* (reproduction).

## Recorded without a run

- **Fig. 2(b), xi* = 0.1 and 0.02; Fig. 2(c) all simulation markers; Fig. 2(d), xi* = 0.1 and
  0.02.** Simulated locations of maximal friction. The record's simulation is not set up to search
  for the maximum over F_D* at every point, and the paper says these curves depart from the mean
  field (low xi*), so comparing them with it would only restate that. Kept as data for later models.
- **Fig. 3(b).** Found by the paper's numerical criterion d<f*>/dF_D* <= -5.5 over runs at many
  F_D*; reproducing it needs that scan. The caption calls the N = 50 line 'dotted'; it is drawn
  dashed.
- **Fig. 4(a), friction power.** The record's simulation does not return the friction power, and
  adding it would rerun every cached simulation.
- **Fig. 4(b) and inset.** Each point needs a search over k+* by simulation for the half-maximum
  transition.

## Not read

- **Fig. 1**: a schematic.
- **Fig. 3(a), heat map**: a colour-coded histogram whose colour bar carries no values.
- **Fig. 2(a), simulation markers on the rising branch** (v* below about 35-60): at 800 dpi too
  the light-blue markers of one curve overlap into a continuous band, so single markers cannot be
  told apart; the mean-field dashes there are read (fig2a_hd_mf_*).
- **Fig. 2(b)-(d), markers hidden under markers of another colour**, and merged clusters of
  squares (Fig. 2(c), log10 xi* = -0.4 to 0): left out, as above.

## What the figures say about open questions

- **q_fig2b_unread**: Fig. 2(b) is now read at 800 dpi (fig2b_approx and the six simulation
  series), so the mean-field location of maximal friction is compared with the curve the paper drew.
- **q_vmax_kzero_digits** (2.568 printed, about 2.586 computed for k+* -> 0): the figure cannot
  settle it. The leftmost readable point of the 'approx.' curve is at k+* = 0.0126, not the limit,
  and its interval (2.59-2.69) is far wider than the 0.02 at stake.
- **Panels agree with each other** where they share parameters (not a recorded comparison, since
  the curves are indexed by different quantities): the 'approx.' lines of Figs. 2(c) and 2(d) and
  the 'approx.' curve of Fig. 2(b) at k+* = 1 and 10 give the same constants (about 4.4-4.7 and
  19.2-19.5); Fig. 4(b) at xi* = 1 (F_D* = 1, 10, 100: k+* about 0.11, 0.79, 16.6) agrees within the
  reading intervals with the inset's xi* = 1 curve at the same F_D* (0.13, 0.93, 17.9); and the
  F_D* = 10 curve of Fig. 4(b) at xi* = 1 (k+* about 0.79) and near xi* = 0.05 lies where the speed
  curves of Fig. 4(a) cross half their maximum.
