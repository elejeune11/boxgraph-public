# Figures of hoshi1990

All readings are code (`figures/`), checked with `boxgraph figure check` (overlays in `figwork/`,
not committed).

**Box plots.** Every box plot in the paper is a notched box plot (ref. 17, Velleman and Hoaglin)
on a vertical axis with tick marks. The y axis is calibrated from its own tick marks, matched to
the printed labels, with a straight-line fit (`_box.py`).

- The first pass (`_box.py`) takes the median as the horizontal line nearest the middle of the
  outlined box.
- The second pass (`_box2.py`) anchors on the shaded band instead. The band is the 95% interval
  of the median, median ± 1.58 IQR/√n, so it is symmetric about the median. The value is the line
  at the band's centre when there is one (within 6 px); otherwise it is the band's centre, ± 6 px
  plus the misfit.
- In fully stippled boxes, the first-pass rule took stipple rows for the median line (e.g.
  Fig. 4B Δ6-9 delta: 3260 instead of the visible thick line at 3195). The second-pass rule fixes
  this.
- Calibration misfits: 1.0 to 2.4 px at 1200 to 1500 dpi.

## Read

- **Fig. 1C, left, tail distributions a (control) and b (trypsin):** `fig1c_control`, `fig1c_trypsin`.
  First pass.
- **Fig. 1C, right, box plots of mean open duration (ShB, ShB after trypsin):** `fig1c_box`.
  - Medians: ShB 0.92 ms (0.89 to 0.96), trypsin 2.52 ms (2.50 to 2.54).
  - The two boxes are drawn in one column; they are split by blank rows and numbered from the
    bottom (`read_stacked`).
  - Axis: seven ticks 0.0 to 3.0 ms, misfit about 1 px.
  - Settles part of q_control_open_duration; see q_box_medians_vs_printed_means.
- **Fig. 3B, mean open durations (Δ23-37, Δ25-33, Δ28-34, ShB, 2x31-71):** `fig3b`.
  - Medians: 0.45, 0.60, 0.78, 0.94, 1.25 ms.
  - Axis: ticks 0.0 to 2.0 ms, misfit 1.0 px.
  - The outliers (circle, asterisk) are not read.
- **Fig. 3C, kappa (same five channels):** `fig3c`.
  - Medians: 1900, 1139, 668, 604, 445 /s. ShB (604) agrees with Fig. 4B's 609.
  - Axis: ticks 0 to 3000, misfit 1.0 px.
  - A stray dot of the scan is dropped by the minimum box width.
- **Fig. 4B, kappa (O → I), gamma (C ← O), lambda (O ← I):** `fig4b_kappa`, `fig4b_gamma`,
  `fig4b_lambda`. First pass, unchanged.
- **Fig. 4B, delta (C → O):** `fig4b_delta`.
  - Medians: 3571, 3039, 2450, 3302, 3249, 3195 /s (ShB, Δ14-40, Δ6-60, Δ6-57, Δ6-46, Δ6-9).
  - Axis: ticks 2000 to 5000, misfit 1.9 px.
  - Feeds `coi_burst_curve`.
- **Fig. 5B, mean open durations (ShB, Δ22-30, Δ17-30, Δ16-30, Δ6-46):** `fig5b`, and `fig5b_ch`
  (ShB and Δ6-46 only, at their Fig. 4B positions 1 and 5).
  - Medians: 0.94, 0.97, 2.38, 2.48, 3.84 ms.
  - The x axis line is skipped when finding the boxes. Misfit 2.1 px.
- **Fig. 5C, mean burst durations (same channels):** `fig5c`, `fig5c_ch`.
  - Medians: 1.57, 1.45, 8.8, 14.6, 31.6 ms.
  - Δ22-30 is drawn as a single line (taken as a collapsed box). Misfit 1.6 px.
- **Fig. 6B, mean open duration (ShB, K18Q:K19Q, R14Q:R17Q):** `fig6b`.
  - Medians: 1.00, 0.85, 1.40 ms. Misfit 2.2 px.
- **Fig. 6C, mean burst duration (same channels):** `fig6c`.
  - Medians: 1.79, 2.22, 7.98 ms; all are band centres (no line visible in the stipple).
  - Misfit 2.4 px.
- **Fig. 6D, mean interburst duration (same channels):** `fig6d`.
  - Medians: 32.7, 25.1, 16.9 ms. The axis starts at 15 ms. Misfit 1.7 px.
- **Fig. 7B, mean open duration (ShB, L7Q, L7K, L7E, Δ6-46):** `fig7b`, `fig7b_ch`.
  - Medians: 1.00, 1.58, 2.51, 2.87, 3.90 ms.
  - The x axis line is skipped when finding the boxes. Misfit 2.2 px.

## Compared with a model

`coi_burst_curve` runs the C-O-I scheme on the Fig. 4B medians:

- mean open duration 1/(γ+κ): predicts 0.98 (ShB) and 3.8 ms (Δ6-46);
- mean burst duration 1/κ + γ/(κδ): predicts 1.8 and about 35 ms.

These are checked (`validation`) against the ShB and Δ6-46 boxes of Figs. 5B, 7B and 5C. The κ
of Δ6-46 is read only within 14 to 48 /s (q_kappa_small_boxes), so its burst duration is loose.
The other box plots are recorded as measurements with no model here; a later model of
N-type inactivation can be validated against them.

## Left out

- **Figs. 1A, 2B, 3A, 4A:** single-channel records (single random trajectories).
- **Fig. 1B:** ensemble averages drawn with only scale bars (0.05 probability, 10 ms). There is
  no axis, and the step onset is not marked to set time zero; two noisy traces.
- **Fig. 2A, and the sequences under Figs. 5A, 6A, 7A:** amino-acid sequences and deletion bars
  (drawings).
- **Fig. 2C:** three-dimensional scatter plot. The points cannot be placed on three axes from one
  projection.
- **Figs. 5A, 6A, 7A:** families of four macroscopic current traces (-30 to +30 mV).
  - The traces overlap and cross during the decay, so they cannot be told apart.
  - There are only scale bars and no marked time zero.
  - Figs. 6A and 7A are rescaled to equal peaks at +50 mV, with no current scale at all.
