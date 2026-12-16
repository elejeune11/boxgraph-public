# Figures of mackinnon1991

Every panel with values is read by the record's own code (`figures/`, shared helpers in
`figures/_mk.py`), on crops rendered at 1200 dpi (the paper is a scan of about 300 dpi, so the
ink comes in blocks of about 4 x 4 px). Axes are calibrated from the image: the axis line is the
darkest row or column in a band, the ticks are the short marks leaving it, matched to the printed
labels, and the fit's largest residual is the misfit carried into every interval. Each reading
was checked on its overlay (`figwork/<id>.png`): the marks sit on the curve or the markers meant.
Verdicts below are from the model values at the read positions against the read intervals.

- **Fig. 1** (p. 2), fraction of unblocked K+ current against CTX (0-100 nM). x ticks 0-100,
  misfit 4.4 px; y ticks 1.00-0.25 plus the x axis as 0.00, misfit 6.2 px (about 0.003).
  - `fig1_wt_points`: the three wild-type filled circles (morphological opening), with error bars
    (followed from the marker edge; the bars at about 8 nM are hidden in the marker and reported
    as at most the marker). Error bars not defined in the legend (`unstated`). Datum `U_wt_fig1`;
    fit_quality against Eq. 4, K = 3.7 nM: the points at 3 and 8 nM lie above the curve by 0.035
    and 0.007, within their bars.
  - `fig1_mix_points`: the five 1:1 open squares (template score), bars where they show (at about
    8 nM). Datum `U_mix11_fig1`; fit_quality against Eqs. 1-2 with the legend's K_i: the 3 nM point
    (0.85) lies well above the fit (0.77) and the 100 nM point 0.027 above it, both outside their
    bars; the 8, 16 and 50 nM points lie within 0.015 and inside their bars.
  - `fig1_mut_points`: the two D431N open circles (50 and 100 nM). Datum `U_mut_fig1`; both above
    Eq. 4 with 1,020 nM by 0.012-0.018.
  - `fig1_wt_curve`, `fig1_mut_curve`, `fig1_mix_curve`: the three drawn fits, traced from seeds
    (dashes bridged, markers and labels blanked; gaps of a dash interpolated and widened by 2 px).
    Reproductions: the wild-type curve agrees with Eq. 4 (K = 3.7 nM) at all 7 positions; the 1:1
    curve agrees with Eqs. 1-2 up to 40 nM and is high by 0.005-0.009 from 60 to 90 nM; the D431N
    curve is high by 0.007-0.013 from 20 to 90 nM (question `q_fig1_mut_curve_above_eq4`).
- **Fig. 2a** (p. 3): current traces with scale bars only; left out (no axes with values).
- **Fig. 2b** (p. 3), single-channel current against voltage. x ticks -40, 0, 40, 80; y ticks 1.4
  and 0.7 with the x axis as 0 (the two intervals are equal on the image).
  - `fig2b_wt_points`: the 11 wild-type filled circles, -40 to +60 mV (the one near +20 mV is
    merged with a mutant square and read as one marker). Datum `I_wt_fig2b`, measured.
  - `fig2b_mut_points`: the two D431N open squares that stand clear of the circles (about -40 and
    +60 mV); the others show only a corner above a circle and are not read. Datum `I_mut_fig2b`.
  - No model in this record predicts these; they back the text's "single-channel conductance
    properties are essentially identical" and can serve a later model. The straight line through
    them is not read (no equation or slope is printed for it).
- **Fig. 2c** (p. 3): current traces with scale bars only; left out.
- **Fig. 3a** (p. 3), U against U*[CTX] (0-300 nM). x ticks 0-300, misfit about 7 px; y ticks
  1.00-0.25 plus the x axis as 0.00. The legend says the standard errors are smaller than the
  points, so no bars are read. A new model, `mixture_fig3a_transform`, solves the legend's
  transformation of Eq. 3 for U at a given U*[T] (with f_mut = 1, R = 0 it is the mutant line).
  - `fig3a_mut_points` (5 open circles, datum `U_mut_fig3a`): the three lower ones agree with
    K_n = 1,020 nM; the two highest lie above (question `q_fig3a_mut_high_points`, which bears on
    `q_Umut_400_vs_Kn`).
  - `fig3a_mix_points` (5 filled squares, datum `U_mix91_fig3a`): the two highest agree with the
    fit; the three lowest miss by 0.01-0.036 (fit_quality). The point at U*[CTX] near 197 nM is
    U = 0.489, the Table 1 value 0.49 +/- 0.012.
  - `fig3a_mut_line`: reproduced at all 7 positions (within 0.0025).
  - `fig3a_mix_curve`: reproduced from 50 to 240 nM (within 0.003); high by 0.017 and 0.007 at 10
    and 30 nM, on the steep start where the curve runs nearly vertical.
- **Fig. 3b** (p. 3), the Eq. 5 left-hand side against CTX (0-500 nM). Grey axes (threshold 200,
  faint ticks found in a second pass); x ticks 0, 100, 300, 400, 500 (200 not detected), misfit
  7.3 px; y ticks 0-5, misfit 2.4 px.
  - `fig3b_points`: the five filled squares with their bars (grey, partly dotted; all ten ends
    found). Error bars not defined in the legend (`unstated`). Datum `nest_fig3b` (origin derived:
    the paper computed it from the Fig. 3a data, the 25 nM point with a computed U_mut). All five
    lie off the theory by 0.07-0.29 but within their bars. The points sit about 2.6 nM right of
    round concentrations (question `q_fig3_x_offset`). The 400 nM point (3.77) agrees with
    Table 1's 3.8 +/- 0.3.
  - `fig3b_curve`: the theory curve; it lies below Eq. 5 with the Fig. 3a parameters by about
    0.02 from 300 to 480 nM and more on its steep start (question `q_fig3b_curve_below_eq5`); it
    agrees at 150 and 250 nM.
  - The dotted line at 4 is a reference line (n = 4), not read.
- **Fig. 3a dotted line**: the straight asymptote below the mixture curve is a construction
  (the mixture data "approach a straight line which runs parallel"), without a stated equation;
  not read.

Open questions: `q_figures_not_read` is settled by these readings (`q_figures_read`).
