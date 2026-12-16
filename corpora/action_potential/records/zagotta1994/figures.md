# Figures of zagotta1994

Every reading is `mode: code` (figures.yaml); the code is in `figures/`, the shared calibration in
`figures/_common.py` (axes found from the image, labelled ticks matched to the printed labels, a
straight line fitted, its largest misfit added to every interval). Each value's `note` gives the
pixels it came from. Overlays were checked with `boxgraph figure check` (magenta marks on the
intended curve or symbols).

## Read

- **Fig. 1 (p. 3)**: left out, schemes of the five model classes (no values).
- **Fig. 2 A (p. 6)**: `fig2a_right` (rightmost Scheme II curve, labelled 0.01 in the figure, 0.1 in the
  legend) and `fig2a_left` (L = 1,000 with its dashed fit), read between the label leader lines; linear
  axes, ticks 0 to 1 and -60 to -20 mV. Compared with `po_scheme2_fig2a` for L = 0.1, 0.01 and 1,000
  (reproduction; `q_fig2a_label`). The middle curves (L = 100, 10, 1) are not read: their label leader
  lines cross them and they run close together; their shape is checked through the printed powers n of
  their fits (`cmp_fig2a_n`).
- **Fig. 2 B (p. 6)**: `fig2b_phi1`, the phi = 1 (independent) curve, against `po_eq3_power_boltzmann`
  with n = 4, K0 = 1,200 (reproduction). The other phi curves (5 ... 2) are not read: they run close
  together and their K0 values are given only by an adjustment rule (equal limiting slopes at low Po),
  not as numbers, so no run here uses them.
- **Fig. 3 A (p. 8)**: `fig3a_po` (filled circles with SEM bars, tail-current Po of the previous paper)
  and `fig3a_models` (the thick bundle of the five class predictions). Bars read cap to cap. Model runs
  for classes A-D: reproduction against the bundle, fit_quality against the data.
- **Fig. 3 B (p. 8)**: `fig3b_po` (the same data on log10 Po), `fig3b_classC` (thin class C line where it
  leaves the bundle), `fig3b_models` (thick bundle at low Po).
- **Fig. 4 A-D (p. 10)**: left out: six normalized current traces per panel drawn over each other with
  a time axis only (no y scale), curves not told apart; the paper uses them only to show the spread.
- **Fig. 5 A (p. 12)**: left out: one current trace with the Scheme V fit drawn on it; the fitted rates
  it yields are the symbols of Fig. 5 B.
- **Fig. 5 B (p. 12)**: lines `fig5b_fast`, `fig5b_slow` (earlier pass) against the printed exponential
  fits (reproduction). New: the per-patch fitted rates, `fig5b_slow_pts` (filled symbols, found as deep
  ink in the distance transform; symbols drawn over each other read as one, interval widened) and
  `fig5b_fast_pts` (unfilled symbols found as enclosed holes; bow-ties as two holes side by side). Both
  calibrated on the log axis of `fig5b_lines.py` (ticks 600-10,000 matched by decade length). Symbols on
  the y axis at 0 mV or overdrawn so that their outline does not close are missed (about a third of the
  unfilled ones). Compared with the printed exponential fits as fit_quality.
- **Fig. 6 A, B (p. 13)**: left out: seven normalized tail traces drawn over each other, time axis only.
- **Fig. 7 (p. 18), Fig. 17 (p. 31)**: schemes; entered as models (`colemoore_fig7`, `colemoore_fig17`).
- **Fig. 8 A (p. 20)**: left out: simulated Po time courses whose voltages are not labelled.
- **Fig. 8 B (p. 20)**: `fig8b_pulse` (unfilled circles, Po from the pulse; bars mirrored from the
  lower end). The filled circles are the tail data of Fig. 3 A, read there (`fig3a_po`). The two model
  curves are left out: between the data columns they are covered by the bar caps (see
  `figures/fig8b_pulse_model.py`, kept as the record of the attempt).
- **Fig. 9 A (p. 21)**, open-duration histograms: `fig9a_m90`, `fig9a_0`, `fig9a_p50`. **Fig. 9 B**,
  closed-duration histograms: `fig9b_m40`, `fig9b_0`, `fig9b_p50`. Square-root y axis calibrated on the
  square roots of the tick labels (unlabelled intermediate ticks assigned by that spacing, checked by the
  misfit); log x axis on the decade ticks (the origin tick taken as 0.01 by the even decade spacing). Bars
  are read from their flat tops, told from the smooth model line by the corners where a top meets a bar
  side; the bin grid (1/8 decade in every panel) is fitted to the bar sides (misfit at most 4 px). A bin
  is left unread where the model line runs along or across its top (most of the open-time bars at 0 and
  +50 mV, the peak bins of the closed-time panels); bins with no ink above the axis are read as 0. The
  model's histograms need the missed-event correction of Blatz and Magleby (1986), not entered, so these
  are recorded as measurements without a comparison.
- **Fig. 9 C (p. 21)**: `fig9c_m40`, `fig9c_0`, `fig9c_p50`, the cumulative first-latency curves at 2000
  dpi; observed (thick) and model (thin) lines overlap almost everywhere, so the reading is the band of
  both (where they part, the thicker). +50 mV: the x axis line slants and thickens, so ticks are taken as
  ink running at least 30 px below it. Compared (validation) with `first_latency_fig7` from -100 mV
  (`q_fig9c_holding`); the observed curves exceed 1 (scaling in the legend, `q_fig9c_scaled_above_one`).
- **Fig. 10 A, B (p. 23)**: left out: macroscopic currents (pA) with the model superimposed; the model's
  currents need a channel count and the assumed linear i(V), and those of B were scaled to the data.
- **Fig. 10 C, 13 A-C, 16 A, B (pp. 23, 26, 29)**: left out: simulated time courses without a y axis.
- **Fig. 11 (p. 24)**: left out: the tail data "were scaled to fit the model's prediction", so they carry
  no independent values, and the six model curves merge with the noisy traces near the origin.
- **Fig. 12 A, 14 (pp. 25, 27)**: left out: gating-current traces with scale bars only.
- **Fig. 12 B (p. 25)**: `fig12b_q` (filled circles, 19 patches, bars unstated) and `fig12b_model`
  (line), against `q_fig7_equilibrium` (reconstructed: the equilibrium charge as a stand-in for the 16 ms
  integral) with theta = 9.4 and 43.
- **Fig. 15 A, C (p. 28)**: left out: single-experiment current traces fitted with rates adjusted by hand
  for that patch (legend), with simulated traces drawn over them; B has no y axis.
- **Fig. 16 C (p. 29)**: `fig16c_data` (markers of several patches), `fig16c_fig7` (solid line),
  `fig16c_fig17` (dashed line). New in this pass: the lines are compared with the full kinetic schemes
  (`colemoore_fig7`, `colemoore_fig17`; reproduction) and the data with both (validation for Fig. 7,
  fit_quality for Fig. 17, whose eta was chosen for this relation). The schemes reproduce both lines from
  -120 to -60 mV and miss at -50 mV (`q_fig16c_half_time`). The figure settles the paper's claim in numbers
  (`q_fig16c_settles_cooperativity`).

## What the figures settle

- `q_kinetic_model_plotted_only` and `q_fig17_not_entered`: the figures are now read and both kinetic
  schemes are entered (`q_kinetic_models_entered`).
- `q_fig2a_label`: both readings of the rightmost Fig. 2 A curve are compared (L = 0.1 and 0.01).
- `q_classA_fig3_K0`: the plotted class A curve lies with the others (`cmp_fig3a_models_classA`), which the
  printed constants do not give.
- `q_alpha0_two_values`: the drawn slow line of Fig. 5 B is compared with both 1,140 and 1,000 at 0 mV
  (`cmp_fig5b_slow`, `cmp_fig5b_slow_p24`).
