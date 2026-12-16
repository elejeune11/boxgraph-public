# Figures of connor1977

Every reading below is made by the record's own code (`figures/*.py`), which every build runs on the page.
Intervals combine the line or symbol size with the misfit of the axis calibration.

## Read

- **Fig. 1A** (p. 84), measured Na steady states of Callinectes, three preparations pooled
  (`fig1a_h`, `fig1a_m`). The axes are calibrated from the image. The x axis uses the five labelled ticks
  (-80 to 0 mV; misfit 1.7 px). The y axis uses the nine labelled ticks 0.1 to 0.9 plus the x axis as 0;
  the tick spacing in this scan is uneven (198 to 232 px per 0.1), which gives a misfit of 7.6 px (about 0.004).
  Symbols are found by filling their holes and opening wider than the drawn lines, and merged symbols are
  split at their distance-transform peaks. The h and m letters, their oo and the arrows are excluded. The
  three preparations use mixed symbols on both branches, so a point is assigned by position:
  - Above the height where the drawn falling curve meets the upper rising curve (about -51 mV, 0.30), a point
    left of the crossing is h_oo and a point right of it is m_oo.
  - Below that height the sides swap.
  - About seven points within 2.5 mV of the crossing and below 0.45 are left out: their branch cannot be told.
  
  A partly printed symbol near -50 mV, 0.38 does not survive the opening, and one cluster of three symbols
  near -26 mV reads as two. Compared (fit_quality) with the Appendix m_oo and h_oo, whose shifts were chosen
  on these points (p. 85).
- **Fig. 1B** (p. 84), Cancer (`fig1b_h`, `fig1b_m`). Calibrated by the same method (eleven x ticks every
  10 mV, -90 to +10, misfit 2.8 px; y misfit 1.3 px; opening radius 15 px because the lines are thicker).
  Here fill decides the branch: the filled symbols lie on the falling branch and the open ones on the
  rising branch throughout. Not read: the cluster of open symbols at 0 to +10 mV, near 1.0, which merges
  with the two converging curves, and two open symbols inside the cluster at -48 mV. Fit quality as in 1A.
- **Fig. 4** (p. 88), measured delayed K currents (nA) of one crab axon for steps of 73, 62, 52 and 39 mV
  (`fig4_73`, `fig4_62`, `fig4_52`, `fig4_39`). The time axis uses the long ticks at 1.6 to 8.0 ms (the
  last label prints as "8.0"; the text layer reads "80"), misfit 5.5 px. The current axis uses the long
  ticks 50 to 250 nA plus the x axis as 0, misfit 7.9 px; the axis lies about 2 nA from where the ticks put
  0, and that is inside the misfit. The points stand in shared sample columns (0.5 ms apart, then 1 ms),
  and the four traces never cross, so candidates are assigned in top-to-bottom order. Crosses (62 mV) and
  filled symbols are found by an opening. Not read: the points at t = 0 (on the origin), and the lower
  traces' points at 0.5 to 1 ms, which are hidden at zero in the axis. No model in the record predicts
  these currents (they are in nA for a whole axon, not per area); they are recorded for later models.
- **Fig. 6A, 6B** (p. 90), simulated I_A + I_K under voltage clamp from -100 mV, steps to 20, 0, -20 and
  -40 mV, with gA = 47.7 (A) and 33 (B) (`fig6a_20` ... `fig6a_m40`, `fig6b_20` ... `fig6b_m40`; panel B
  uses the same code files as A).
  - Current axis: anchored at its labelled top (2000), and every 100 uA/cm^2 dot or tick fitted (misfit
    3.4 px in A, 1.9 px in B).
  - Time axis: the axis is t = 0, and the long marks at 10 and 20 ms (misfit 4 to 4.5 px).
  - The x axis of B is drawn slanted (about 40 px over the plot) and is fitted as a line.
  - Read at 1 to 12 ms, where the four curves are separate. The step labels stand beyond 13 ms, and the
    -40 mV curve merges with a frame line from 10 ms, so it is read only to 8 ms.
  - Where a printed line has a gap, a column within 10 px is used.

  Compared (reproduction) with a closed-form voltage-clamp model, `vclamp_ka`.
- **Fig. 7** (p. 91), four-branch circuit (gA = 0), 7.4 and 7.5 uA/cm^2 drawn over each other (`fig7_74`,
  `fig7_75`). The Vm axis uses its labelled ticks every 20 mV, with the 0 mV line as 0 (misfit 3 px). The
  time axis uses all marks on the 0 mV line (every 2 ms, labelled every 8; misfit 6.4 px), numbered from
  the Vm axis. The traces coincide up to the second spike of the 7.5 train (about 17 ms). After it, the 7.4
  trace (which does not spike again) is the upper line in 18-24 and 31-37 ms. The 7.5 trace is the lower
  line there and the upper line at 27-29.5 ms. Read only between spikes. Compared (reproduction) with the
  trajectory model `five_branch_trace` (one simulation, V at the read times).
- **Fig. 9A** (p. 93), standard model at 8.18 uA/cm^2 (`fig9a`): the broken trace between its spikes
  (about 610 and 1210 ms). Vm misfit 1.9 px; time from the labelled 300 ms ticks (the small dots between
  them are not found), misfit 0.9 px. Compared with `five_branch_trace`.
- **Fig. 9B** (p. 93), 8.4 uA/cm^2 (`fig9b`). Its Vm axis carries no labels, but its long ticks stand at
  the same rows as panel A's labelled ticks, so they are taken every 20 mV with 0 at the time axis (misfit
  3.5 px). Time from the labelled 100 to 500 ms ticks (misfit 4.7 px). Read between spikes (about 160, 300
  and 450 ms).
- **Fig. 11A** (p. 95), gbar_K halved, 8.4 uA/cm^2 (`fig11a`). The Vm axis is slanted, and its labelled
  ticks are unevenly spaced (394 to 426 px per 20 mV), giving a misfit of 10.6 px (about 0.5 mV). Time
  from the labelled 50 to 250 ms ticks (misfit 9.1 px). Read between its eight spikes, away from the steep
  pre-spike upstrokes.
- **Fig. 11B** (p. 95), tau_B times 3, 8.4 uA/cm^2 (`fig11b`). The slanted Vm axis is followed row by
  row. Its labelled ticks +40, +20, -20 and -60 are found (-40 and -80 are not), with a misfit of 7.9 px
  (uneven print spacing). Time from the dots every 50 ms (misfit 10 px). Read before and between its two
  spikes (about 685 and 940 ms).
- **Fig. 3A** (p. 87; first pass): measured tau_B and time-to-peak points of three preparations
  (`fig3a_tauB`, `fig3a_tp`) and the two drawn curves (`fig3a_tauB_curve`, `fig3a_tp_curve`). The ms axis
  is tilted by the scan and is followed row by row. Points are assigned to tau_B or t_p by the traced curve
  they lie nearer.
- **Fig. 3B** (p. 87; first pass): measured A_oo^3 and B_oo points (`fig3b_A3`, `fig3b_B`). One circle that
  overlaps its neighbour near -58 mV is not read.
- **Fig. 5** (p. 89; first pass): measured crab tau_n points of four preparations (`fig5_taun`). A few
  overlapping symbols are not read.
- **Fig. 5, drawn squid curves** (p. 89; third pass): `fig5_squid_upper` (2 x tau_N) and
  `fig5_squid_lower` (tau_N). Calibrated as `fig5_taun`: the tilted ms axis is followed row by row, the
  x axis across columns. The x ticks every 20 mV fit with a misfit of 3.1 px; the ms ticks every 0.5 ms
  (top one labelled 3) fit with 0.9 px. Each curve is traced from -70 mV, where the two curves are the only
  lines, by straight-line prediction. This bridges the symbols lying on the upper curve and the ms axis
  at 0 mV.
  - Compared (reproduction) with the Appendix tau_n at 18 degC, unshifted (`nshft_zero`, alternative -4.3 mV),
    times 2 and times 1 (`tn_factor_2`, `tn_factor_one`).
  - The peaks (about 3.02 and 1.52 ms near -75 mV) and the values above 0 mV agree. Between -60 and -20 mV the
    drawn curves lie up to about 5 per cent below the expression: see q_fig5_squid_shape.
- **Fig. 8A/B** (p. 92; first pass): the I_A curve and the total steady-state current curve (`fig8a_ia`,
  `fig8b_total`), at positions away from crossings and from the steep end of I_total.
- **Fig. 8A, other curves** (p. 92; third pass): I_K, I_Na and I_L (`fig8a_ik`, `fig8a_ina`,
  `fig8a_il`), with the same code and calibration as `fig8a_ia`. The crop is extended down to the
  -40 tick, so the y fit uses four marks plus the axis (misfit 1.5 px); the x misfit is 1.2 px.
  - I_K is read from where it leaves the axis (-56 mV) to the top of the panel (-45 mV), skipping its crossing
    with I_A near -50 mV.
  - I_Na is read from -52 mV to the bottom of the panel (-44 mV), skipping its crossing with I_L near -48.5 mV;
    long runs are allowed in a column, because the lower part is steep.
  - I_L is traced as a straight line, which bridges its gap near -57 mV and the I_Na crossing.
  - Values within about 0.3 uA/cm2 of the axis (I_K and I_Na below -56 mV, I_L above -26 mV) merge with it and
    are not read.
  - Compared (reproduction) with `ss_currents`. By a direct run, I_K and I_Na agree within the reading
    intervals. I_L agrees except at -76 mV, where the drawn line lies about 0.8 uA/cm2 below 0.3(V + 17).
- **Fig. 10** (p. 94; third pass): ion currents along the trajectory, the curves labelled I_A (lower panel;
  `fig10_ia`), I_K, I_L and I_Na (upper panel; `fig10_ik`, `fig10_il`, `fig10_ina`). One crop holds both
  panels.
  - The printed vertical lines lean (the axes and the spike line alike, about 0.013 columns per row in the
    upper panel), and each panel's axis is fitted as a line.
  - Current: each panel's labelled ticks every 10 uA/cm2, numbered from that panel's 0 line. The upper panel
    uses four ticks + the 0 line (misfit 4.6 px, about 0.07 uA/cm2). The lower panel uses three ticks + the
    time axis (misfit 5.6 px); its 20 tick is hidden under the I_A curve.
  - Time: from the long marks labelled 200 to 800 ms under the lower panel and the axis as 0 (misfit 5.8 px,
    about 1.6 ms). The upper panel's 0 line has the same marks unlabelled; the time of a column is taken
    along the lean.
  - Each curve is traced from a seed before the spike (near 460 ms) and one after it. Not read: the first 25 to
    50 ms, where the curves leave the axis; the spike itself (off scale); I_K and I_A in the last 20 ms before
    the spike; I_Na below 300 ms and from the spike to 650 ms, where it lies inside the 0 line; and the
    broken stretch of I_Na at 380-440 ms.
  - Recorded as predicted data with no run: the stimulus is not stated (q_fig10_stimulus, q_fig10_trajectory).
- **Fig. 12** (p. 96; first pass): the three trajectories of the I_A + leak + capacitance circuit
  (`fig12_70`, `fig12_711`, `fig12_72`). The Vm axis is calibrated through its labelled ticks because its
  tick spacing is uneven.
- **Fig. 13** (p. 97; first pass): the f-I points of the main plot and of the inset (`fig13_main`,
  `fig13_inset`).

## Left out

- **Fig. 1, drawn curves** (p. 84): the squid h_oo placed by eye over the data, and the squid m_oo with and
  without its shift. Their placement is not printed; the text's summary of it (a 9 mV shift, an
  intersection rising from 0.2 to about 0.3) is recorded and compared instead.
- **Fig. 2** (p. 86): raw current traces of one axon. They have no axes, only a 4 ms bar and two current
  bars (40 nA and 100 nA, for different traces), and no zero-current level for any trace, so no current
  value can be read.
- **Fig. 4, drawn curves** (p. 88): fourth-power fits whose parameters are not printed. The measured points
  are read.
- **Fig. 9C** (p. 93): two traces (I = 10 and 20) drawn over each other with no way to tell which line
  belongs to which current, on an unlabelled Vm axis.
- **Fig. 9D** (p. 93): I = 50 on an unlabelled Vm axis whose ticks do not line up with a labelled panel.
  Only spike times could be read, and the record has no spike-time output to compare them with.
- **Fig. 10** (p. 94): left out by the second pass; read by the third (above), but still not compared,
  because no run can be set up without its stimulus.
- **Fig. 1, 2, 4 drawn parts, 9C, 9D**: as above. The third pass re-examined Fig. 9C and 9D and keeps them out.
  In 9C, two trains (I = 10 and 20) are drawn over each other with nothing to tell them apart. In 9D, only
  spike times could be read, and there is no model output for them.
