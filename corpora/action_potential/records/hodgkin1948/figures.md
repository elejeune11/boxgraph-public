# Figures of hodgkin1948

Every reading is done by the record's own code (`figures/*.py`) on the page rendered at 1200 dpi.
The scan is tilted, so each axis is fitted as a straight line and a point is carried to each axis
parallel to the other before it is converted. Overlays were checked by eye
(`figwork/<reading id>.png`): every mark sits on the curve or marker meant.

- **Text-fig. 2 (p. 7), recovery curves, excitability (%) against shock interval (ms).** One panel,
  shared calibration in `figures/_fig2.py`: 25 x ticks every 1 ms (rms 1.7 px, max 4.7 px, 188 px/ms)
  and 16 y ticks every 10 % (rms 1.8 px, max 3.6 px, 18.7 px/%).
  - `fig2a_curve`: the drawn curve a (class 1 axon of Pl. 2), traced between 3.8 and 5.8 ms, where
    it crosses 1/1.05 of normal. Interval about +/- 0.9 % (line thickness and calibration).
    Datum `fig2a_recovery_curve`.
  - `fig2b_curve`: the drawn curve b (class 2 axon of Text-fig. 6), 1.7 to 23 ms: the steep rise
    (traced row by row, wider intervals), the supernormal hump and the subnormal tail. Datum
    `fig2b_recovery_curve`.
  - `fig2a_points` (5 open circles) and `fig2b_points` (9 filled dots): the measured points, by
    marker centre. Data `fig2a_recovery_points`, `fig2b_recovery_points`. No error bars drawn.
  - Runs: `refractory_only_frequency` on each curve and each point set gives the frequencies the
    text derives from this figure (240/sec for curve a at 5 % above rheobase, 540/sec for curve b
    at rheobase). The drawn curves give about 233/sec and 537/sec; linear interpolation between
    the sparse points gives about 202/sec and 490/sec (question `q_fig2_read`, which answers
    `q_fig2_not_read` and `q_class2_excess_zero`). `supernormal_features` on curve b gives a peak
    about 29 % above normal near 3.7 ms and a return to normal near 11.1 ms, against the text's
    "nearly 30 %", "about 3.5 msec" and "about 11 msec" (approximate, so no verdict).
- **Text-fig. 3a (p. 9, drawn as an inset in the upper right of panel b), log10(current/rheobase)
  against interval (ms).** Shared code `figures/_fig3.py`: 9 x ticks every 10 ms (rms 1.1 px,
  38 px/ms), 6 y ticks every 0.1, the zero tick recognised as the long one (rms 0.3 px, 3818 px per
  unit); the right frame's ticks, off by rms 5.1 px, widen every interval.
  - `fig3a_curve1`: the 8 open circles (curve 1, response time). Datum
    `fig3a_strength_response_time`. Circles half covered by a filled dot are fitted from their
    visible inner edge, with wider intervals.
  - `fig3a_curve2`: the 6 filled dots (curve 2, interval between 1st and 2nd impulses). Datum
    `fig3a_strength_first_interval`.
- **Text-fig. 3b (p. 9), same axes.** 10 x ticks (rms 1.2 px, 38 px/ms), 11 y ticks (rms 1.2 px);
  right frame off by rms 7.0 px. The top label 1.2 does not sit on the regular tick spacing
  (`q_fig3b_top_label`): the two highest points have intervals spanning both readings.
  - `fig3b_curve1`: the 9 open circles. Datum `fig3b_strength_response_time`.
  - `fig3b_curve2`: 6 filled dots. Datum `fig3b_strength_first_interval`. It misses the dot near
    19 ms, merged with the open circle of curve 1 and the lines into one blob; that dot is read
    by `fig3b_curve2_hidden` (a circle of the clean dots' diameter fitted to half of its outer
    edge, rms 1.1 px), datum `fig3b_strength_first_interval_hidden`.
  - The shortest plotted repetition interval in panel b is about 6.2 ms, below the text's "never
    became less than 6.5 msec" (`q_fig3b_min_interval`).
  - No model in this record predicts Text-fig. 3. The points are the measured strength-latency
    and strength-interval relations of two class 1 axons, recorded for other papers' models.

Left out, as having no values to read:

- Plates 1 and 2 (pp. 3-4): photographic records of discharges (single trains).
- Text-figs. 1, 4, 5 and 6 (pp. 6, 10, 11, 12): oscilloscope records of single potential traces
  at the stimulating electrode, one per current strength. The numbers the text reads from them
  (delays, spike heights, subthreshold depolarization, oscillation frequency) are recorded from
  the text.
- Text-figs. 7 and 8 (p. 15): traced single records; their currents are recorded from the
  captions, and the critical depolarization and action potential heights from Table 2 and the
  text.
