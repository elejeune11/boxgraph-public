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

- **Plate 1 (p. 3), six photographed records of the response to a constant current** (current
  1.00, 1.06, 1.23, 1.37, 1.65 and 2.20 times rheobase, as labelled at the top of each record).
  Read for the reading request `plate1_trains`; reading `plate1_trains`, datum
  `plate1_impulse_times` (origin measured). The plate is printed sideways: time runs up the page.
  - What was read: the time of every impulse (a long thin line across the trace) after the make
    of the current in its record. One point per impulse, x = the record's label (current relative
    to rheobase), y = time in seconds; within a record the points are in order of time. 225
    impulses: 1, 2, 14, 30, 63 and 115 in the six records.
  - Calibration: the four ticks of the time scale at the right (0, 1, 2, 3 sec.) give 1906.6 px/s
    at 1200 dpi (0.5245 ms per px); misfit rms 2.1 px, max 3.2 px (1.7 ms). The scan itself is
    300 dpi, so one scanned pixel is 4 px (2.1 ms). There is no second axis: the records are told
    apart by their order from the left.
  - Impulses: a line counts where every part of a band 160-215 px from the trace centre is dark
    on both sides, beyond the reach of the make and break artefacts (which are shorter and are
    not counted). The lines are not square to the trace (slope 3 to 4 %), so each is carried along
    its slope to the trace centre. The closest lines (about 9 ms, 17 px apart) are resolved.
  - Time zero is the make in each record, not the 0 of the scale: the row where the trace centre
    leaves its resting line, moved 13 px to where the make artefact is seen, +/- 15 px. This is
    most of each value's interval (about +/- 8 ms) and is common to all values of a record, so
    the intervals between impulses are much better known (about +/- 2 ms) than the times.
  - Doubts: in record 2.20 the first lines after the make are faint and crowd into the make
    artefact; a line within 15 px of the make is not counted, so the first impulse of that record
    may be missing, and four of its lines are marked "faint line" in their notes. In record 1.37
    two short lines at the break (about 2.3 s) are taken as the break artefact, not impulses. The
    last intervals of record 2.20 are irregular on the plate itself (pairs and gaps), not a
    reading fault.
  - No model of this record gives impulse times, so there is no run or comparison. The trains
    give what the text states only as isolated rates (p. 5: from as high as 80/sec. down to a
    lower limit of about 6/sec.).

- **Plate 2 (p. 4), six photographed records of the response to a constant current** (current
  1.00, 1.05, 1.55, 1.78, 2.70 and 4.54 times rheobase, as labelled at the foot of each record).
  Read for the reading request `plate2_trains`; reading `plate2_trains`, datum
  `plate2_impulse_times` (origin measured, the axon of Text-fig. 2a and Pl. 2). The plate is
  printed sideways like Plate 1: time runs up the page. Code `figures/plate2_trains.py`, the
  method of Plate 1 written out again for this plate's thinner traces and closer lines.
  - What was read: the time of every impulse (a long thin line across the trace) after the make
    of the current in its record. One point per impulse, x = the record's label, y = time in
    seconds; within a record the points are in order of time. 392 impulses: 11, 33, 75, 68, 110
    and 95 in the six records.
  - Calibration: the four ticks of the time scale at the right (0, 1, 2, 3 sec.) give 2326 px/s
    at 1200 dpi (0.4300 ms per px); misfit rms 5.2 px, max 7.4 px (3.2 ms): the tick at 2 sec.
    is drawn about 11 px from the middle of its neighbours. The scan itself is 300 dpi, so one
    scanned pixel is 4 px (1.7 ms). There is no second axis: the records are told apart by
    their order from the left.
  - Impulses: the darkness of a band 80-165 px from the trace centre on each side, carried along
    the slope of the lines (1.6 to 4.5 %) to the centre, and the lesser of the two sides; a line
    is a peak standing at least 0.075 (of black) above the gaps beside it. The halftone of the
    photograph reaches 0.05, the faintest line counted 0.10 (record 4.54, its third; marked
    "faint line"), the next 0.12. The closest lines (record 4.54, about 11 ms, 25 px apart) are
    resolved, each with its own mark on the overlay.
  - Time zero is the make in each record, not the 0 of the scale: the short artefact line across
    the trace, found as the first place from the foot where the dark of the trace widens, and
    taken 8 px above its lower edge, +/- 12 px. With the line itself (+/- 6 px) this is most of
    each value's interval (about +/- 6 ms, growing to +/- 9 ms at 3 s with the scale's misfit),
    and it is common to all values of a record, so the intervals between impulses are better
    known (about +/- 4 ms) than the times.
  - Doubts: record 1.00 has no break on the plate, and its last line (3.20 s) follows an interval
    of 0.34 s where the ones before are 0.19 to 0.26 s; it is as long as the other impulse lines
    and is counted as an impulse. In records 1.78, 2.70 and 4.54 the first impulse follows the
    make by 12 to 28 ms, hardly more than the make's own uncertainty. In the other records the
    last line before the break artefact (a short blob on the trace) is the last impulse.
  - The steady intervals of record 1.05 are about 75 ms, which is the text's "about 13/sec. at
    this strength" (p. 8) seen on the plate itself; no comparison is entered, since no model of
    this record gives impulse times and the text's rate is not printed as a table of the plate.
  - The request's reason names the class 2 and class 3 axons, but the record's own data place
    the axon of Pl. 2 in class 1 (specimen "axon of Text-fig. 2a and Pl. 2").

- **Text-fig. 1 (p. 6), records A to H, the response of one axon to a rectangular current** (1.00,
  1.16, 1.34, 1.83, 2.44, 3.66, 6.10 and 12.2 times rheobase, as printed beside each record). Read
  for the reading request `textfig1_trains`; reading `textfig1_trains`, datum
  `textfig1_impulse_times` (origin measured). Code `figures/textfig1_trains.py`.
  - What was read: the time of the peak of every impulse after the make of the current. One point
    per impulse, x = the record's label, y = time in ms; within a record the points are in order
    of time. 63 impulses: 1, 2, 4, 7, 9, 12, 14 and 14 in records A to H. Every record has at
    least one.
  - Calibration: the 50 cyc./sec. wave under each column of records. The sweep slows down along
    the trace (from about 12 px/ms at its start to 4 px/ms at its end, at 1200 dpi), so time is a
    polynomial of degree 6 in the distance from the left end of the sweep, fitted to the 12
    crests, the 11 troughs and the phase of the first rise. Misfit: left wave (A to F) rms
    0.32 ms, max 0.88 ms; right wave (G, H) rms 0.35 ms, max 0.76 ms. There is no second axis:
    the records are told apart by their place on the page.
  - A record is laid on the wave by the left end of its sweep. The sweeps differ by about 3 % in
    length, but the break of the current falls at about the same distance from the left end, so
    the left ends are taken to be the same moment and nothing is stretched.
  - Time zero is the make, not the start of the sweep: in records G to L the trace starts 20 to
    26 px (mean 22.7) to the right of the resting line's end; in A to F the two run together and
    the same distance is used, +/- 8 px (0.7 ms).
  - Intervals: about +/- 1.1 ms early in a record, growing to +/- 2.4 ms at its end. Much of this
    is common to neighbouring impulses, so the intervals between them are better known.
  - Check: the impulse of record A comes at 96.3 ms (93.9 to 98.8); the text gives a delay of
    98 msec (p. 7, datum `fig1_delay_A`), which was not used in the calibration.
  - Doubts: in record H the first impulse follows the make by less than the make's uncertainty
    (0.5 ms, 0 to 1.6), so its delay is only an upper limit. In F, G and H the last impulse is at
    the break of the current; it has a full peak and is counted.
  - No model of this record gives impulse times, so there is no run or comparison.
  - Records I to L were not asked for and are not read: they are at ten times the amplification,
    with a rheobase 22 % higher.

- **Text-fig. 4 (p. 10), records A and B, the response of one axon to a constant current** (1.08
  and 1.00 times rheobase, as printed beside each record). Read for the reading request
  `textfig4_trains`; reading `textfig4_trains`, datum `textfig4_impulse_times` (origin measured).
  Code `figures/textfig4_trains.py`.
  - What was read: the time of every impulse after the make of the current. One point per impulse,
    x = the record's label, y = time in seconds; within a record the points are in order of time.
    49 impulses: 34 in A and 15 in B. Records C and D (anodic, -0.835 and -1.67) have none.
  - The spikes are not drawn. At each impulse the trace breaks off at its upper end and starts
    again below, 13 to 25 ms to the right. The value is the middle of that gap and the interval
    reaches both ends; the two ends are in each value's note. The marks on the overlay therefore
    sit in the gaps, not on ink.
  - Calibration: the five ticks of the scale under the records (0 to 4 sec.) give 1087.1 px/s at
    1200 dpi (0.92 ms per px); misfit rms 4.3 px, max 7.1 px (6.5 ms). There is no second axis:
    the records are told apart by their place on the page. Record B runs past the 4 sec. tick, so
    its last two impulses lie on the scale extended in a straight line.
  - Time zero is the make in each record, not the 0 of the scale: the foot of the first rise, apart
    from the resting line in A and joined to it in B, +/- 8 px (7 ms).
  - Intervals: about +/- 18 to 28 ms. Half of the gap (6 to 12 ms) and the make are much the same
    for all impulses of a record, so the intervals between them are better known.
  - Check: the first impulse of B comes at 0.944 s (the gap is 0.931 to 0.956 s); the text says the
    local activity rose "during 950 msec." (p. 10), which was not used in the calibration.
  - What the trains show: in B the intervals are about 0.19 to 0.27 s for most of the train and
    lengthen to 0.36 and 0.59 s at its end; in A they shorten from 0.13 s to a steady 0.07 s.
  - Not counted: the last stroke of A, which falls back without a gap at the break of the current,
    and the last stroke of B, where the record ends before another impulse.
  - No model of this record gives or takes impulse times, so there is no run or comparison.

- **Text-fig. 6 (p. 12), records A to G, the response of a class 2 axon to a rectangular current**
  (A, B and C 1.00, D 1.05, E 1.23, F 1.54 and G 2.46 times rheobase, as printed beside each
  record). Read for the reading request `textfig6_trains`; reading `textfig6_trains`, datum
  `textfig6_impulse_times` (origin measured). Code `figures/textfig6_trains.py`.
  - What was read: the time of the tip of every impulse after the make of the current. One point per
    impulse, x = the record's label, y = time in ms; within a record the points are in order of
    time. 96 impulses: 0, 5, 9, 14, 19, 23 and 26 in records A to G. Record A has none, which is a
    result but gives no point. B and C have the same label: the first five points at 1.00 are B,
    the next nine C, and each point's note names its record.
  - Calibration: the 50 cyc./sec. wave under each column. The sweep slows down along the trace, so
    time is a polynomial of degree 6 in the distance along the sweep, fitted to the 12 crests, the
    12 troughs and the phase before the first trough. Misfit: left wave (B to E) rms 0.29 ms, max
    0.60 ms; right wave (F, G) rms 0.34 ms, max 0.71 ms. There is no second axis: the records are
    told apart by their place on the page.
  - A record is laid on its wave by both ends of the sweep. The waves are 1171 and 1209 px long and
    the records 1221 to 1239 px, but both waves begin and end at the same phase and their crests
    fall at the same fractions of the length (within about 0.4 %), so a sweep is taken to last the
    same time whatever its printed length. (In Text-fig. 1 the left ends alone were used.) Without
    the stretch the times would be 5 to 8 % longer in B to E and 1 to 2 % longer in F and G; half
    of that difference is in each interval, and the unstretched time is in each note.
  - Time zero is the make, the left end of the trace, seen apart from the resting line in every
    record. The spikes lean by a few px from foot to tip, one way or the other by record; this is
    in the intervals (6 px) and not corrected.
  - Intervals: about +/- 1.4 to 2 ms early in a record, growing to +/- 7 ms at the end of B and
    +/- 2.7 ms at the end of G. Most of the growth is the scale, common to a whole record.
  - Check, not used in the calibration: the mean rates over the trains are about 93/sec. in B and
    in C and 154/sec. in G; the text (p. 13) gives 90/sec. at rheobase and 150/sec. at 2.41
    rheobase. The strength printed beside G is 2.46, not 2.41. In E the mean rate is about 119/sec.,
    some 28 % above C, where the text (p. 12) says 19 %; the rate in E falls from about 130/sec. at
    the start of the train to about 110/sec. at its end, and the text does not say which part of
    the train it measured.
  - Doubts: in G the last impulse is at the break of the current; it has a full peak and is counted.
  - No model of this record gives or takes impulse times, so there is no run or comparison.
  - Records H to J were not asked for and are not read: they are at higher amplification, with a
    rheobase 2 % higher.

Left out, as having no values to read:

- Text-figs. 1 (except the impulses of A to H, above), 4 (except the impulses of A and B, above), 5 and 6 (except the impulses of A to G, above) (pp. 6, 10, 11, 12): oscilloscope records of single potential traces
  at the stimulating electrode, one per current strength. The numbers the text reads from them
  (delays, spike heights, subthreshold depolarization, oscillation frequency) are recorded from
  the text.
- Text-figs. 7 and 8 (p. 15): traced single records; their currents are recorded from the
  captions, and the critical depolarization and action potential heights from Table 2 and the
  text.
