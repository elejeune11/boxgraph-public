# Figures of narahashi1964

The paper has two figures, both of preparation 116-Af (Table I row 10). Both are read.

- **Fig. 1 (p. 4), action potentials and clamp currents, columns A (before), B (tetrodotoxin
  3 x 10^-8 gm/ml), C (after washing).** Read. One crop at 1200 dpi (`[2720, 4440, 8020, 7540]`)
  holds the whole figure and its scale bars; all code is in `figures/_fig1.py`. There are no axes:
  each reading calibrates from the vertical scale bars it finds as the longest vertical dark runs
  at the right of the crop (100 mv bar 284 px, 10 ma/cm^2 bar 292 px). Their ends are uncertain by
  about half a line width (16 px lines), about 5% of the bar length, which is added as a relative
  calibration error. Every value is a displacement from the record's own flat segment before the
  step or stimulus (the holding current, or the resting level), because no zero is drawn.
  - `fig1_ap_A`, `fig1_ap_B`, `fig1_ap_C` -> `ap_A_fig1`, `ap_B_fig1`, `ap_C_fig1`: height of the
    top record's peak above its pre-stimulus baseline (about 144, 142 and 121 mv). The trace is
    taken as the largest connected component of its box, which drops the column letter. Interval:
    half a line width plus 2 px at each end, plus the bar error (about +-12 mv).
  - `fig1_late_A/B/C` -> `im_late_*_fig1`: total membrane current at the end of each clamp step
    (EM = -155, -45, -25, -5, +15 mv, printed at the left), the trace's mean row over the last 6%
    of the step. The step's start and end are found from the trace (it leaves the baseline row,
    then jumps at the end of the step). Interval: half a line width, twice the SD of the rows
    averaged, 2 px, and the bar error (about +-0.4 to 0.9 ma/cm^2).
  - `fig1_early_A/B/C` -> `im_early_*_fig1`: most inward point of the current in the first 35% of
    each depolarizing step (EM = -45 to +15 mv), after skipping the first 1.5% (the capacitative
    surge). The interval is widened to the value read when 4% is skipped instead, which matters
    where the inward peak follows the surge closely (column A at +15 mv, column C at -5 mv). The
    -155 mv step has no transient, only the surge, and is not read for the early current.
  - The overlays (`figwork/fig1_*.png`, zooms `figwork/z_*.png`) show every mark on the trace
    meant: the troughs of the inward transients, the ends of the steps, the AP peaks.
  - No model in the record takes these raw currents: Fig. 2 is the paper's own reduction of such
    records (leakage subtracted), and Table I's conductances come from Fig. 2. They are kept as
    measurements another paper's model (an HH-type lobster or squid axon under TTX) can be judged
    against, as a paired contrast A vs B for the early current and invariance for the late one.
  - The B "action potential" peak stands about as high as A's; the paper calls it blocked by its
    shape, not its height (question `q_fig1B_response_height`). The amplitudes (121-144 mv) are
    within the text's "as high as 170 mv" (`ap_amplitude_sucrose`), which is a maximum over
    preparations and is not compared.
  - Not read: the time course of the traces (no time origin is drawn; the 5 msec bar would give
    times to peak, but nothing in the record uses them), and the tail currents after the steps.

- **Fig. 2 (p. 5), current-voltage relations before, in tetrodotoxin and after washing.** Read by
  the earlier pass; readings and data unchanged. One crop at 600 dpi (`[1360, 1920, 3700, 3680]`),
  code in `figures/_fig2.py`: the I = 0 and EM = 0 axis lines are fitted straight (the scan is
  slightly sheared), the ticks at -150, -100, 50 mv and 10, 5, -5, -10 ma/cm^2 are found on them,
  and each scale is a least-squares fit through zero; misfit 0.03 mv in x and 0.043 ma/cm^2 in y.
  Markers are found by shape (circle, triangle, square) and fill (open, open with dot, filled).
  - `fig2_ina_C`, `fig2_ina_T`, `fig2_ina_R`: peak sodium current (circles), every marker standing
    clear of others; `fig2_ik_C/T/R`: steady potassium current (triangles); `fig2_il_C`, `fig2_il_T`:
    leakage current (squares) outside the dense band at EM = -75 to -40 mv, where merged markers
    cannot be told apart and are left out; the leakage after washing is read only as its line.
  - `fig2_leak_line_CT`, `fig2_leak_line_R`: the authors' straight leakage lines between EM = -3 and
    +33 mv (the solid and dotted lines lie on top of each other and are read as one).
  - These feed the runs that recompute row 116-Af of Table I (gNa, g'K, gL before, in TTX and after
    washing) and ENa. Re-checked in this pass: the overlay of `fig2_ina_C` puts every cross in its
    open circle.
  - Fig. 2 settles the first half of question `q_fig2_not_read` (written before figures could be
    read): the currents are now digitized and gNa, g'K and gL of row 116-Af are compared
    (`cmp_gna_*_fig2`, `cmp_gk_*_fig2`, `cmp_gl_*_fig2`). The model `gna_chord` (single-point chord
    conductance) is still not run; `gna_max_iv` takes its place on the whole curve.
