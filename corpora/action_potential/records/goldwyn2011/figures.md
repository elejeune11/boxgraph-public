# Figures of goldwyn2011

All readings are by the record's own code (`figures/`), on crops rendered at 1200 dpi; the figures are
vector graphics, so strokes are sharp. Shared helpers: `_g.py` (masks, axes, ticks, steep strokes),
`_fig1.py` (Fig. 1 panels and insets), `_fig2.py` (Fig. 2 points), `_vclamp1.py` (Fig. 1 green curves,
second pass), `_fig4.py` (Fig. 4, second pass). Every reading was checked with `boxgraph figure check`
and its overlay looked at: the marks sit on the curve or error bar meant.

## Fig. 1 (page 5), fixed voltage trajectory

- **1A** read: `fig1a_v`, the Markov chain's voltage trace, 449 times from 30.2 to 89.8 ms (0.05 ms steps
  through the spike). Input curve of every Fig. 1 model and of the spike-time check.
- **1B** read: `fig1b_na` (blue, Na+), `fig1b_k` (green, K+); Eqs. 10, 11. x from the y axis (30 ms) and
  the centres of the "60" and "90" labels; y from the 0.4 and 0.2 ticks and the axis's lower end (0).
- **1C main** read: `fig1c_main_exact` (black, Eq. 12) on the spike; same calibration with the 3E-5 tick.
  The blue, green and red curves on the spike lie under the black and are not read here.
- **1C left inset** read: `fig1c_inset_exact` (black), `fig1c_inset_subunit` (blue),
  `fig1c_inset_syst` (red, under the black), and (second pass) `fig1c_inset_vclamp` (green). Calibrated on
  the box (40 and 60 ms at its sides, 0 and 5E-8 at bottom and top; the bottom edge is under the blue
  curve and is found from the side edges); 3% calibration uncertainty added, since the labels are not on
  ticks.
- **1C right inset** left out: magnified view of the spike with no scale printed on either axis.
- **1D main** read: `fig1d_main_exact` (black), `fig1d_main_subunit` (blue), and (second pass)
  `fig1d_main_vclamp` (green, 67-78 ms; at 68.5 and 80 ms no green shows beside the red and black, so
  those times are not read). Same calibration with the 3E-4 tick.
- **1D inset** read: `fig1d_inset_exact`, `fig1d_inset_subunit`, `fig1d_inset_syst`, and (second pass)
  `fig1d_inset_vclamp` (green), box calibration as in 1C (0 to 1E-5).

## Fig. 2 (page 6), ISI statistics for DC input

- **2A** read: `fig2_A_mc`, `fig2_A_subunit`, `fig2_A_syst`, `fig2_A_current`, and (second pass)
  `fig2_A_vclamp` (green; at 4 uA/cm2 it is wholly under the red and cyan and is not read). x from the
  y axis (0) and the 4, 8, 12 ticks (fitted); y from the axis (0) and the 50 ms tick. Error bars (SEM of
  ten repeats, four for the Markov chain) hardly show beyond the strokes: the stroke's extent is reported
  as the bar. Covered points are read from the model's own visible pixels.
- **2B** read: the same five models (`fig2_B_*`, green `fig2_B_vclamp` in the second pass), y from the
  0.5 and 1 ticks and the axis.

## Fig. 3 (page 6)

- Left out: kinetic schemes (drawings), no values.

## Fig. 4 (page 7), the modified Na+/K+ model, current step at 50 ms (second pass)

Calibration (`_fig4.py`): the y axis is the leftmost long black line and its lower end the x axis. x: the
y axis is the first label (40 ms; 50 ms in E), and the other printed labels are located as glyph clusters
under the axis and refined to their tick marks where the ticks show (fit misfit below 0.01 ms in every
panel). y: the ticks beside the printed labels, plus the x axis as 0 where the 0 label sits on it.

- **4A** read: `fig4a_v`, the Markov chain voltage trace, 46 times from 41 to 69 ms (0.25 ms steps
  through the spike; 50 ms skipped, where the grey stimulus arrow meets the trace). y from the 100 and
  50 mV ticks (the 0 mV tick is under the trace, and 0 mV is above the x axis).
- **4B** read: `fig4b_na` (blue), `fig4b_k` (green). The axis line is hidden under the blue curve, so y
  is from the 0.6 and 0.3 ticks only. The y axis carries a second, unlabelled set of ticks (two overlaid
  axes); each value's interval is widened to include the value on that set (q_fig4b_two_axes).
- **4C** read: `fig4c_markov` (black, partly under the red; 53.25 ms hidden and not read) and
  `fig4c_syst` (red), on the spike 52.25-55.5 ms. y from the 4E-5 tick and the axis; the unlabelled
  middle tick (2E-5) is not used. Elsewhere both curves lie on the x axis.
- **4D** read: `fig4d_markov` (black), `fig4d_syst` (red), 42-69.5 ms. y from the 3E-4 tick and the
  axis; the two unlabelled ticks fall at 1E-4 and 2E-4 on this calibration. Black is read only above the
  x ticks, so a tick is not taken for the curve.
- **4E** read: `fig4e_markov` (black) and `fig4e_syst` (red), spike-time histograms (mean of ten
  histograms of 500 spike times, 0.15 ms bins, SEM bars, caption p. 7), bin by bin from 51.65 (51.8 for
  black) to 54.35 ms. Each point is the midpoint of its error bar's two caps, the caps its bar ends;
  where the caps merge with the line (small counts, or a black bar covered by red) the stroke's extent
  bounds the bar. Black is not read at 51.65, 52.55 (under the red peak) and 54.35 ms (no black visible
  under the red near the axis). The grey arrow (the deterministic model's spike time, about 53 ms) marks a
  time on the x axis, not a plotted count, and is not read.

## What the second pass adds to the open questions

- q_vclamp_model: the green curves are now read and compared with the exact variances (Eqs. 12-13 run
  on the Fig. 1A trace), and the green CV points with the Markov chain's (purpose approximation), though
  the model still cannot be run (q_vclamp_read_not_run). The green mean-ISI points are read but not
  compared: hidden points leave no set of currents the two series share. The paper's claim about the right inset of Fig. 1C stays unchecked (no scale).
- q_fig4_model: the paper's statements about Fig. 4 (SDE vs Markov chain variances, spike-time bias
  before 52 and after 53 ms) are now checked between the two plotted models (q_fig4_read_not_run); the
  model itself still cannot be run.
- fig1c_inset_syst_second (second, independent reading of fig1c_inset_syst; no datum): Fig. 1(C), left inset,
  the red curve ('Syst. Size') under the black, at 41 to 59 ms in steps of 1 ms. Own crop at 2400 dpi and own code
  (figures/fig1c_inset_syst_second.py). The inset has no ticks but one on its top edge; its labels sit at the box
  corners, so the axes are calibrated on the centre lines of the box edges (40 and 60 ms left and right, 0 and 5E-8
  bottom and top). Misfit: the top tick, taken as 50 ms, lies 0.25 px (0.0025 ms) from where the two edges put it;
  the bottom edge is hidden under the blue curve and is placed from its lower border where it shows under the blue,
  which agrees with the end of the right edge line to within 1 px (allowed 3 px, 1.1E-10, in each interval). The
  curve is read as the middle of the thick red stroke (both edges show beside the thinner black at 13 of 19
  positions; at 41, 42, 47, 48, 52 and 58 ms one edge is hidden by the black and the stroke thickness of the
  nearest column showing both is used, with a wider interval).
- fig1d_inset_syst_second (second, independent reading of fig1d_inset_syst; no datum): Fig. 1(D), inset, the red
  curve ('Syst. Size') under the black, at 41 to 59 ms in steps of 1 ms. Own crop at 2400 dpi and own code
  (figures/fig1d_inset_syst_second.py). All four edges of the inset's box show here (the blue curve lies above the
  bottom edge), and its labels sit at the box corners, so the axes are calibrated on the centre lines of the edges
  (40 and 60 ms left and right, 0 and 1E-5 bottom and top). Misfit: the box has one small tick in the middle of its
  top edge and one in the middle of its bottom edge; taken as 50 ms, both lie 0.00 px from where the side edges put
  it. The y axis has no third mark to check it; 2 px per edge centre line is allowed in each interval (box line
  16.5 px thick; 1 px is 7.3E-9). The red stroke is drawn over the green and under the black, and is read as the
  middle of the stroke: both its borders show at 16 of 19 positions; at 50, 56 and 57 ms one border is under the
  black and the stroke's median vertical thickness (81 px) is used from the other, with a wider interval.
- fig2_A_syst_second (second, independent reading of fig2_A_syst; no datum): Fig. 2(A), the red points
  ('Syst. Size') at 0 to 12 uA/cm2 in steps of 1. Own crop at 2400 dpi and own code
  (figures/fig2_A_syst_second.py). x is fitted to the centre lines of the y axis (0) and of the 4, 8 and 12 ticks:
  largest misfit 0.70 px (0.003 uA/cm2). y is set by the centre lines of the x axis (0) and of the 50 ms tick, 24.5 px
  per ms; two marks leave no misfit to report, and the 100 ms tick is hidden under the error-bar caps at x = 0, so
  1 px is allowed on each line. The red is drawn over the black, blue and green and under the cyan. At 1 to 5 both
  borders of the error-bar caps show and the point is their middle. At 6 to 12 the cyan covers one border: the point
  is the middle between the joining strokes extended to it and the visible cap border less half a stroke (the two are
  1.0 to 3.9 px, at most 0.16 ms, apart), with a wider interval; the error bar there is only an estimate. At 0 the
  point is read from the steep stroke alone and its bar from the upper cap's lower border (interval 0.34 ms). The
  first reading's calibration note under Fig. 2 above was seen while this one was made; its values, code and images
  were not.
