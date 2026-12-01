# Figures of evans1997

Every reading is by the record's own code in `figures/`. The first pass (theory curves of Figs. 6A,
7A, 8A) uses `figures/_evans.py`; the second pass (2026-11-26: simulation points, histograms, arrows,
Figs. 10-11) uses `figures/_evans_pts.py`, which calibrates framed panels with `_evans.py` and adds
readers for open symbols, histogram bars, arrows, open axes and dashed lines. Each stub pins its shared
file by SHA-256. The scan was made at about 300 dpi, so 1200 dpi crops repeat each scanned pixel 4x4;
the misfits below are in 1200-dpi pixels. Every reading was checked with `boxgraph figure check` and
its overlay looked at (`figwork/<id>.png`).

## Read

First pass (unchanged):

- **Fig. 6(A) theory curves**: `fig6a_ipl_constant` (constant damping, ln rf -10 to 0),
  `fig6a_ipl_hydro` (strong hydrodynamics above onset, ln rf -3.5 to -1), `fig6a_ipl_hydro_onset`
  (its steep onset, read across). Inward ticks matched to the labels; misfits a few px.
- **Fig. 7(A)**: `fig7a_harmonic_onset`, the harmonic-well onset read across.
- **Fig. 8(A)**: `fig8a_constant_onset`, `fig8a_hydro_onset`, the two dashed 1-D predictions read
  across.

Second pass:

- **Fig. 3** (`fig3_tlast_tfirst`): open squares, <t_last>/<t_first> against ln rf. Template from one
  isolated square; x from 4 inward ticks (-5..10; the tick at -10 is under symbols), y from 6 ticks
  (1..6), misfits 3.0 and 3.2 px. 85 placements; the paper reports 55 loading rates, so where the
  squares pile up (ln rf > 0, values near 1-2) some placements are probably the same symbol twice and
  the low-score ones are marked ambiguous. SMC output (origin run); no model in the record predicts it.
- **Fig. 4(a)-(d)** (`fig4a_hist` ... `fig4d_hist`): every bar of the four rupture-force histograms
  (16, 18, 14 and 14 bars). Open axes (no frame): the left and bottom lines are found, the outward
  x ticks lie half-way between the printed labels (0.005, 0.015, ... in (a); 0.1, 0.3, ... in (b);
  0.5, 1.5, ... in (c), (d); the labelled ticks hide under the bars), plus the label printed under
  the y axis line (0); y from the outward ticks. A bar is two edges standing on the bottom line joined
  by a top stroke that stops at them (the fitted curve runs on past them). The 0 tick sits 6-10 px off
  the drawn baseline (above in some panels, below in others), so bars read up to ~0.25 off a whole
  count; that offset is added to every interval (`q_histogram_offset`). The fitted curves are not
  read: the caption calls them "optimal fits" whose parameters are not printed. Checked by
  `histogram_total` (each bar rounded to a whole count): every histogram holds exactly the 200
  simulations the paper states (p. 8), reproduced in all four panels.
- **Fig. 5(a)-(d)** (`fig5a_offrate` ... `fig5d_offrate`): apparent mean off rates (arbitrary units)
  against ln rf, every symbol (34, 28, 48 and 56 placements; partly hidden ones flagged ambiguous).
  y from 2-3 ticks plus the frame lines where a label sits on them (0 at the bottom, the top label in
  (a), (b)). SMC output; no model predicts the arbitrary-unit values.
- **Fig. 5 arrows** (`fig5a_critical` ... `fig5d_critical`): the arrow shaft that marks each critical
  rate, read on the ln rf axis and returned as rf (ln rf = -4.91, -1.01, -0.57, 1.76, each +-0.05 to
  0.07). The reading's x is the fi that rate was used to derive (0.003, 0.18, 0.32, 1.5, from the
  captions of Figs. 6-8), so that the paper's own criterion fi/(df/dt) ~ 1/nu(f -> 0) (p. 8) can be
  run at that fi (`critical_rate_*`). This answers `q_critical_rate_criterion`; see
  `q_critical_rate_arrows`.
- **Figs. 6(A), 7(A), 8(A) simulation symbols** (`fig6a_smc_constant`, `fig6a_smc_hydro`,
  `fig7a_smc_harmonic`, `fig8a_smc_constant`, `fig8a_smc_hydro`): the open symbols with nonzero
  strength. The symbols sit on the theory curves and on each other, so the template is the outline
  drawn to the size measured on the image (squares 54x52 px, triangles 64x56, circles 54 in Figs. 6-7;
  70x66 and 84x70 in Fig. 8), a placement must score 0.9, have a mostly white inside (the symbols are
  white-filled) and fit better than the other symbol kind by 0.03; one placement in Fig. 6A
  (`not_here`) was checked on the overlay and is a square stack. Readings are incomplete where symbols
  hide each other (6A: 28 of the squares, 13 triangles; 7A: 12 circles; 8A: 6 squares, 4 triangles).
  Compared with the 1-D theory (validation): 6A squares with `strength_ipl_constant`, 6A triangles with
  `strength_ipl_hydro_fi` (fi 0.003), 8A triangles with `strength_ipl_hydro_fi` (fi 1.5, the paper's own
  dashed curve). The 7A circles and 8A squares have no forward model in the record (only the inverse
  `rate_*` models), so they are data only.
- **Figs. 6(C), 7(C), 8(C) simulation symbols** (`fig6c_smc_constant`, `fig6c_smc_hydro`,
  `fig7c_smc_harmonic`, `fig8c_smc_constant`, `fig8c_smc_hydro`): f* against linear rf for the
  symbols at rf above ~3000, the ultrafast regime; the vertical stack at rf ~ 0 is blanked (it repeats
  the B panels, unreadable at this scale). x from the ticks at 0 and 25000 and the right frame (50000).
  No model in the record gives f* in the ultrafast regime (the record's laws are the Kramers laws, in
  ln rf), so these are data for later models.
- **Fig. 10(A)-(C) force lines** (`fig10a_force_line` ... `fig10c_force_line`): the thick dashed
  straight line with the arrow labelled f = 60, 280, 400 pN. Open axes with the position axis along the
  top (4 inward ticks, 0.0-1.5 nm) and a left axis (4 ticks; in (B), (C) below the axis break only);
  misfits 1-2.4 px. A line is fitted through the dashes near two end points picked on the image (stopped
  before the arrowhead and, in (A), before the landscape curve meets the line). `tilt_force` turns each
  slope into the force it draws, f = -kBT dE/dx, with the record's added kBT = 4.1 pN nm.
- **Fig. 11** (`fig11_lower`, `fig11_upper`): the computed biotin-avidin strength curve on its two
  straight stretches (ln rate -18 to -1 below the OT label; 12 to 26 from the AFM label to the vertical
  rise), traced with `_evans.py` (framed, 3 x ticks and 4 y ticks, misfits 2.7 and 1.6 px).
  `strength_slope_length` gives x_ts = kBT/slope for each, against the printed ~1.3 and ~0.6 nm.

## What the second-pass readings settle

- **`q_critical_rate_criterion`** (open question of the audit): the Fig. 5 arrows give the critical
  rates, and the paper's criterion with the caption fi gives rates 5, 10, 3 and 0.25 times off them
  (implied prefactors of the `~` law; no verdict by design). No single constant fits all four, so the
  printed fi agree with the arrows only to about an order of magnitude in rate under nu(0 + fi). See
  `q_critical_rate_arrows`.
- **Histograms**: all four hold the stated 200 simulations (reproduced).
- **Fig. 10 tilt lines**: with kBT = 4.1 pN nm their slopes give 66, 280 and 430 pN against 60, 280 and
  400 pN: (B) reproduced, (A) and (C) not (`q_tilt_lines`; kBT is an added input, `q_kT`).
- **Fig. 11 slopes**: x_ts = 1.41 nm (lower stretch) and 0.55 nm (upper) against the printed ~1.3 and
  ~0.6 nm (approximate values, no verdict; within 10%).
- **Theory against simulation points (validation)**: Fig. 6A constant damping close over the whole range
  (a few points not reproduced, the theory slightly above the slowest points); strong hydrodynamics
  (reconstructed with fi) off near its onset, and in 3-D (Fig. 8A, fi 1.5) its onset lies right of the
  points read, as `q_fi_how` found from the curves (`q_smc_vs_theory`).

## Left out, and why

- **Fig. 1**: drawings (energy landscapes, no axes with values).
- **Fig. 2(A)**: a 3-D illustration. **Fig. 2(B)**: illustrative distributions for rf = 0.01 to 10 with
  no scale on the event axis and an off rate the paper does not give, so nothing can be calibrated in y
  or computed.
- **Fig. 4 fitted curves**: "optimal fits" whose parameters are not printed; only the bars are read.
- **Figs. 6(B), 7(B), 8(B)**: squares and triangles (circles) lie stacked on one curve over the whole
  range; the kinds cannot be told apart reliably, and the theory curves there are already compared in
  ln-ln form through the A panels.
- **Closed symbols at ln f* = -15 (Figs. 6A, 7A, 8A)**: they mark zero strength, which a log axis cannot
  carry; the critical rates they bound are read from the Fig. 5 arrows instead.
- **Fig. 7(A), 7(C) open triangles**: "results taken from Fig. 6" (caption); read there.
- **Fig. 9(A)**: one MD trajectory of instantaneous energies (a single noisy record).
- **Fig. 9(B)**: the thin coarse-grained average and the thick polynomial fit lie on each other over
  most of the path and cannot be separated at the scan's resolution; the polynomial's coefficients
  are not printed. The landscape curves of Fig. 10 are the same curve tilted; only the tilt lines are
  read.
- **Fig. 11 star, MD point and vertical rise**: single marks whose values the text gives only
  approximately (~400 pN, ~450 pN, ~10^12 pN/s), already in the record as printed values.
