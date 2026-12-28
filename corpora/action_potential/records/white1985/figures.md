# Figures of white1985

Every reading is made by the record's own code (`figures/*.py`) on a 1200-dpi rendering. The overlay of every reading was
looked at: the marks sit on the points or curves meant.

- Plots with axes: axis lines are fitted as straight lines, so a small tilt is taken out. Ticks are matched to their
  printed labels. Markers start from a rough pixel position seen on the crop and are refined to the best match of a
  disc, ring or triangle.
- Current traces of Figs. 1, 2, 3B and 6A (`figures/_records.py`): each is read against its own pair of scale bars. With
  two bars there is no misfit to report; half a stroke of the bar's length goes into each interval. Zero time is where
  the trace leaves its earlier level, or its first point; no figure marks it.

Potentials are absolute, holding potential -60 mV, 20 degC, except where said. Gating-current potentials are corrected for a
-7 mV junction potential, ionic ones are not; for the traces the paper does not say whether the printed potentials are
nominal (`q_junction_potential`). Leak was subtracted with P/-4 or P/4 pulses from -140 mV.

- **Fig. 1, upper (p. 3)**: read. `fig1_Ig_MS`, `fig1_Ig_NO3`: gating current, -60 to +20 mV, before and after nitrate;
  the top of the spike and the decay from 0.2 ms. Bars 20 uA/cm2, 1 ms. Zero is the level before the step.
- **Fig. 1, lower (p. 3)**: read. `fig1_I_MS`, `fig1_I_NO3`: ionic current (K and Na) of another axon, same pulse, 6 degC,
  external Na 88 and 104 mM. Bars 500 uA/cm2, 5 ms. The blip of gating current at the start is not read. No model of
  the record has a Na current, so only the two peaks are used (`run_nitrate`, `q_nitrate_half`).
- **Fig. 2, ON (p. 4)**: read. `fig2_on_K` (bars 500 uA/cm2, 4 ms) and `fig2_on_g` (35 uA/cm2, 4 ms), -60 to 0 mV. The spike
  of the gating current is not read. The arrows set where the fits start.
- **Fig. 2, OFF (p. 4)**: read. `fig2_off_K` (150 uA/cm2, 4 ms), 0 to -60 mV: drawn inverted and recorded as drawn, relative
  to its final level, since no zero is drawn. `fig2_off_g`, against the one pair of gating bars, which stands between the
  ON and OFF traces.
- **Fig. 3A (p. 5)**: read. `fig3a_a` (triangles that are not hidden), `fig3a_b`, `fig3a_c`. Tick misfit 1.6 px (y), 5.3 px (x).
  Triangles covered by circles at -100, -90 and -70 mV are not read. Open circles mostly hidden at -100, -90 and 0 mV have
  wider intervals.
- **Fig. 3B (p. 5)**: read. `fig3b_on` (pulse to 0 mV after 5 ms at -110 mV, from 0.3 ms) and `fig3b_off` (return to -60 mV, from
  0.2 ms). Bars 25 uA/cm2, 2 ms. Zero is the level before the pulse; the tail settles below it. The separate dots of the
  spike and those marked by the arrow are Na channel gating current and are not read.
- **Fig. 4 (p. 7)**: read. `fig4_fo` (17 solid circles) and `fig4_Q` (26 open circles), with error bars (SEM). Tick misfit 4.0 px
  (y), 2.7 px (x). A bar is taken only where both caps are seen beyond the marker; elsewhere it is at most the marker. The
  curves were drawn by eye and are not read. Only the 0, 50 and 100 mV ticks can be seen; markers cover the others.
- **Fig. 5 (p. 8)**: read. `fig5_on_K`, `fig5_on_g`, `fig5_off_K`, `fig5_off_g`: one axon per set, no error bars. Tick misfit
  0.5 px (ON) and 4.7 px (OFF) on y, 5.3 and 3.3 px on x. The dashed curves are not read.
- **Fig. 6A (p. 8)**: read. `fig6a_D03`, `fig6a_D1`, `fig6a_D10`. Bars 0.4 mA/cm2, 2 ms. No level before the pulse is drawn, so
  zero is the common final level. The middle trace is read up to 2 ms, where it merges with the others; the outer two
  are read on through the merged stroke. The dotted first 0.1 ms is not read. The pulse diagram has no other values.
- **Fig. 6B (p. 8)**: read. `fig6b`, 16 points. The abscissa is broken between 2 and 5 ms, so each side has its own
  calibration (misfit 2.8 px on y, 0.1 px on x). The point just left of the break is read on the left scale (2.5 ms). The
  first and last points agree with the text's 260 and 600 us.
- **Fig. 7 (p. 9)**: read. `fig7`, the gating current from 0.2 ms on. Bars 5 uA/cm2, 1 ms. Zero time is where the trace leaves its
  level before the step, which the figure does not mark. Zero current is that level.
- **Fig. 8 (p. 12)**: read. `fig8_f` and `fig8_Q` (y misfit 1.1 px, x from two ticks), and the four current traces against the
  1 ms bar (`fig8_ionic`, `fig8_ionic_pp`, `fig8_gating`, `fig8_gating_pp`). The traces have no ordinate. Ionic traces are
  scaled from their start to their common end, and gating traces from their common end to the peak of the trace labelled
  PP. The single-channel record is a random trajectory and is left out.
- **Scheme 1 (p. 12)**: a state diagram, no values.

## What the figures say about open questions

- `q_time_bars` asked for the late phase of Figs. 2 and 7 against their bars. Both are slower than Fig. 5, Fig. 2 by about
  1.5 to 2.5 times; Figs. 3B and 6A are close to Figs. 5 and 6B. See `q_fig2_time_bars`. Why Fig. 8 is too fast is not settled.
- The OFF gating tail of Fig. 2 holds about five times the printed maximum charge (`q_fig2_charge`).

## Models run on the traces

The 16-state model is compared with the gating traces of Figs. 1, 2, 3B and 7 in absolute units, using the printed Qmax, and with
Fig. 6A up to one size factor. The two ionic traces of Fig. 2 are compared only through their time constants.
