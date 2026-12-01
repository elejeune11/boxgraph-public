# Figures of yao2014

All readings are by this record's own code (`figures/*.py`), calibrated from tick marks found in the rendered
crop and matched to the printed labels. Every reading was run with `boxgraph figure check` and its overlay
(`figwork/<reading id>.png`) inspected: the marks sit on the points or bar ends meant.

## Read

- **Fig. S2b** (p. 11), `figs2b_unfolding` (red open circles) and `figs2b_refolding` (blue open circles): ln K
  against force, four points each, with their 95% confidence bars (caption). The axes come from the frame
  ticks matched to 4.5-6 pN and -2 to 4; axis misfit 1.6 px (x) and 0.2 px (y) at 1000 dpi, and the frame
  corners read back as -2.000 and 3.999. Data `lnk_unfold_figs2b`, `lnk_refold_figs2b`; the fit models
  (`unfolding_rate_fit`, `refolding_rate_fit`) run on them and reproduce the printed 7.3 and 9.4 nm (cmp_xu,
  cmp_xf; see q_kT_transition_distance). The straight lines drawn through the points are the paper's fits; they
  are not read separately, since their slopes are the printed transition distances already compared.
- **Fig. 2b** (p. 3), `fig2b_wt`: unfolding-force histogram of wild-type R1-R3 at 5 pN/s, 1 pN bins read at the
  bin centres 3-23 pN; y from the ticks 0, 50, 100 (misfit 0.0 px), x from 0-20 pN (misfit 1.2 px). Datum
  `hist_wt_fig2b`.
- **Fig. 2c** (p. 3), `fig2c_ivvi`: the same for the IVVI mutant (y ticks 0, 50). Datum `hist_ivvi_fig2c`. Its
  first peak (bins 7-8 pN) is where the text puts the ~8 pN R3 unfolding of the mutant (f_unfold_r3_ivvi).
- **Fig. 4a inset** (p. 5), `fig4a_inset_steps` (new in this pass; the earlier code failed on the tick search
  and found too few bin edges): the step-size histogram at 40 pN in 10 nM Vd1, bar by bar at the centres of the
  0.6 nm bins. x from the ten long ticks 0.5-5.0 nm, y from the nine long ticks 0-40; misfit 3.6 px and 3.4 px
  at 1800 dpi (a coarse raster in the PDF). Bin edges read at 1.10, 1.69, 2.30, 2.89, 3.50, 4.09, 4.70 nm; counts
  7, 17, 39, 28, 20, 5 (116 steps). The drawn Gaussian is not read. Datum `steps_hist_fig4a_inset`; the
  count-weighted mean of the bars (model `histogram_mean`, reconstructed) is compared with the 'Mean=2.9 nm'
  label (cmp_inset_mean, consistency); see q_inset_mean_method. The reading gives the number of steps (116)
  behind the 2.9 nm mean, which the text does not state, and the spread that the helix-to-coil estimate
  (q_residue_length, cmp_step_vs_mean) can be judged against.
- **Fig. 4b** (p. 5), `fig4b_dissociations`: number of Vd1 dissociation events at 40 pN against Vd1 concentration
  (log axis 0.1-100 nM), mean ± standard deviation (caption); misfit 0.7 px (x, log) and 0.6 px (y). Datum
  `dissociations_fig4b`. The 10 and 100 nM means (2.06 and 2.44) bear on the text's 'typical number ... is 2-3'
  (dissociations_typical_text).
- **Fig. S1b, right marginal** (p. 10), `figs1b_steps` (new in this pass): histogram of unfolding step sizes of
  wild-type R1-R3 at 5 pN/s, horizontal bars read at the right end of each, 29 bars from 11.8 to 42.3 nm (counts
  1 to 45). The step axis from the five long ticks on the panel's left frame, level with the scatter's labelled
  0-40 nm ticks; the count axis from the three long ticks 0, 20, 40 (the 20 and 40 are labelled). The panel is a
  raster of 10 px pixels at 2000 dpi, so the fit to the ticks is exact (misfit 0.0 px) and the intervals carry a
  raster pixel each; bin edges read 0.98 nm apart (see q_figs1b_step_axis). Datum `steps_hist_figs1b`.

## Left out

- Fig. 1 (structure drawings and cartoons), Fig. 2a (set-up drawing), Fig. 5 (cartoon): no values.
- Fig. 3a-d and 3f (p. 4), Fig. 4a main panel and Fig. 4c (p. 5), Fig. S1a and S2a (pp. 10-11): single
  force-extension or extension-time traces of individual tethers, with insets of single traces.
- Fig. 3e (p. 4): unfolding-force histograms at 0, 1 and 10 nM Vd1 normalised by the number of force cycles; the
  density axis has tick marks but no tick labels in any of the three panels, so the heights cannot be calibrated
  (q_fig3e_sample_sizes).
- Fig. S1b scatter (p. 10): a two-dimensional cloud of single unfolding events (force, step size), overlapping
  crosses that cannot be separated into points; its marginals carry its content.
- Fig. S1b top marginal (p. 10): the force histogram has a single labelled count tick (100); its zero is not
  labelled, so a calibration would rest on one label. It is the same kind of data as Fig. 2b (wild-type R1-R3
  at 5 pN/s, the three species at ~5, ~15 and ~20 pN), which is read with two labelled ticks.

## Open questions a figure bears on

- q_residue_length: the inset reading (116 steps, 1.1-4.7 nm) is the spread the 2.9 nm mean carries; a
  standard error of the mean of order 0.07 nm (spread about 0.75 nm) makes the 0.38 vs 0.40 nm per residue
  choice the larger effect on cmp_step_vs_mean.
- q_fig3e_sample_sizes: Fig. 3e stays unreadable for want of density labels.
