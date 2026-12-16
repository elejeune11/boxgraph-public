# Figures of goncalves2020: what was read and what was left out

The first pass read no figure. This pass reads every plot with value axes, with the record's own code
(`figures/*.py`, shared helpers `_ax.py` for calibration). Every panel is a vector (matplotlib)
figure: axes are calibrated on the tick marks next to each spine, matched in order to the printed tick
labels; misfits are 0.5 px (the floor) except Fig. 2d's y axis (5.3 px: its 0.5 tick is 8 px off the
midpoint of the 0.0 and 1.0 ticks). No model in this record produces any of these values (the
inference networks and simulators are not printed; see q_hh_not_runnable), so the data stand as
`run` outputs of the paper's software (and one `measured` observation) for later records, with
consistency comparisons where two panels plot the same thing.

## Read

- **Fig. 2(d)** (p. 6, 1600 dpi): `fig2d_snpe`, `fig2d_smcabc`, `fig2d_rejabc` — relative error of each
  method (blue, orange, teal line) at 10^4, 10^5, 10^6 simulations, the lines' vertices; log x axis
  from the decade ticks; the shaded 95% CI band read as the error bar (error_bars: ci95). Lines cut in
  two where another line crosses are joined; the legend's sample lines are left out.
- **Fig. 2(g)** (p. 6, 1800 dpi): `fig2g_corr` — correlation bars for Prior, SMC-ABC, SNPE, MCMC with their
  grey SD bars. The Prior bar is a zero-height hairline (read at its centre). The SMC-ABC bar is drawn with
  a thick rounded outline, so its value is its top edge minus half the stroke.
- **Fig. 4(c), right** (p. 10, 1600 dpi): `fig4c_obs`, `fig4c_mode`, `fig4c_lowprob` — the seven normalized
  features for each colour (green, purple, magenta). The SD bars show as thin caps 9-10 px beyond a bar
  end; the hidden end is mirrored. Where no cap shows, the bar is reported as hidden. sigma_rpot is a
  hairline near 0 for the mode and the low-probability sample. The observation's sigma_rpot bar leaves no
  ink at all, so that position is left out.
- **Appendix 1-figure 10(d)** (p. 42, 2000 dpi): `app10d_obs`, `app10d_snpe`, `app10d_ibea` — the same
  method; the observation's sigma_rpot is likewise left out. The caption does not state the error bars
  (error_bars: unstated). Compared with Fig. 4c (`cmp_fig_hh_obs`, `cmp_fig_hh_mode`), the readings
  differ for m1, m2 and m4: see q_fig_hh_observation_differs.
- **Fig. 6(e)** (p. 14, 2800 dpi): `fig6e_top` (3 boxes) and `fig6e_bottom` (7 boxes) — the medians of the
  conditional correlations, with whiskers (min, max) as error bars (error_bars: range); the quartiles are
  in each reading's note. In box 1 of the bottom panel (PD-H/LP-PD) the median line merges with the box's
  top edge, so it is read over that merged line.
- **Appendix 1-figure 7** (p. 39, 700 dpi; plot height 1700 px): `app7_mode` (blue) and `app7_fit` (yellow)
  — the CC histograms bin by bin. The bin edges come from the outlines' vertical segments, a 0.01-wide
  lattice from 0.91 to 1.00, plus a first bin from 0.9004 to 0.91. Where the yellow outline lies under the
  blue one, the blue line is read. The blue bins add up to about 349 of 350 models, the yellow ones to
  about 337 (q_fig_app7_fit_count).
- **Appendix 1-figure 13** (p. 44, 1300 dpi): `app13_high` — the purple high-probability path at 11 distances
  from 0.5 to 6.0 (3.5 is skipped because the marker of point 1 covers the line there); `app13_point2` —
  the pink point 2 at the end of the orthogonal path, found as an eroded disc, about (2.42, -53.4). The
  pink line itself is left out: it lies under the purple line up to its drop at about 2.2 and is near
  vertical after it, so it has no y(x) to read.
- **Appendix 1-figure 1(a)** (p. 34, 2000 dpi) and **Appendix 1-figure 3(a-d)** (p. 35, 1800 dpi):
  `app1a_true`, `app1a_snpe`, `app3{a,b,c,d}_true`, `app3{a,b,c,d}_snpe` — the ground-truth filter (green
  dots) and the SNPE posterior mean (blue dots) at f0..f8. A green dot partly covered by the blue (or
  yellow) dot is placed half a full dot from its free edge. A dot hidden completely is read as the
  covering blue dot, with an interval of half a dot. The MCMC means (yellow) are left out: wherever they
  agree with SNPE they lie under the blue dots, so they cannot be read without bias. The +-1 SD bands are
  also left out: the SNPE band (light blue) and the MCMC band (grey) overlap, and their edges cannot be
  told apart. Comparisons: the true filter is "the same across panels" (`cmp_fig_filter_true_3b/3c/3d`),
  and panel 3a (1 trial) against Appendix 1-figure 1a (`cmp_fig_filter_true_1a_3a`,
  `cmp_fig_filter_snpe_1a_3a`; the readings agree to the pixel).
- **Appendix 1-figure 12(a, b)** (p. 44, 2600 dpi): `app12a_max/min`, `app12b_max/min` — the top (maximum)
  and bottom (minimum) line of each of the 15 statistic ranges. Where the two lines touch, each is read half
  a line inside the merged run; where a single line shows, both are read as that line. The 'x' marks of
  panel b ("could not be defined") are excluded as non-horizontal strokes.
- **Appendix 1-figure 12(c, d)** (p. 44, 2400 dpi): `app12c_mem_max/min`, `app12d_mem_max/min` (24
  membrane conductances, linear axis 0-1000, values as plotted, i.e. scaled by the factor in each label)
  and `app12c_syn_max/min`, `app12d_syn_max/min` (7 synapses, log axis 10^-2 to 10^2, nS). Panel c has no
  tick marks of its own ("Axes as in panel (d)"), so each crop holds c above d and uses d's ticks. The
  0-1000 axis spans about 1180 px, below the 1500 px the guide asks for: the crop for the two stacked
  panels at 3000 dpi would have been about 54 megapixels. Category 5 (100 x AB-KCa) has no range drawn in
  c or d and is left out.
- **Appendix 1-figure 14(c)** (p. 45, 2600 dpi): `app14c_obs_left`, `app14c_obs_right` — the experimental
  observation (green x, origin measured) for the 15 statistics, z-scored with the training data, in both
  panels (`cmp_fig_stg_obs`). `app14c_post` (purple) and `app14c_fact` (pink) — box-plot medians with
  whiskers. In box 2 of the left panel the caps and the median merge into one run, so it is read as that
  run.

## Left out

- **Fig. 1, Fig. 2(a-c), Fig. 3(a, c, d), Fig. 4(a) left, Fig. 5(a)**: schematics and diagrams. The
  activation and time-constant curves of Fig. 3a have no y axis values.
- **Fig. 2(e, h, i), Fig. 5(b, d), Appendix 1-figure 14(b)**: images (STAs, receptive fields) and single
  voltage or extracellular traces with only scale bars.
- **Fig. 3(b, f, g)**: normalized current traces with only a time scale bar and no current axis. The CC
  values in the titles of Fig. 3g (0.999, 0.994, 0.997, 0.974) are printed numbers, not figure readings.
- **Fig. 4(a) right, 4(c) left, 4(e), 4(f), Appendix 1-figure 10(c)**: single simulated or recorded voltage
  trajectories (one noise draw each, from parameter sets not printed); the guide leaves single trajectories
  out.
- **Fig. 2(f), Fig. 3(e), Fig. 4(b, d), Fig. 5(c), Fig. 6(a, c), Appendix 1-figures 2, 4, 5, 6, 8, 9, 10(a,
  b), 11, 14(a)**: posterior pair plots. The 1-D marginals are densities without a density axis (only an
  x range bracket), and the 2-D marginals are colour maps without a colour scale.
- **Fig. 6(b, d), Appendix 1-figure 1(b)**: correlation or covariance matrices whose values are coded only
  as colour (31 x 31 and 9 x 9 cells). Each cell would have to be inverted through the colour bar, and the
  colour bar of 6(b) runs through white at 0, which cannot be told from the paper's white. They are not
  read.

## Open questions the figures bear on

- q_hh_not_runnable: the figures do not settle it. Fig. 4c gives the features of the parameter sets, but
  not the parameters.
- New: q_fig_hh_observation_differs (Fig. 4c against Appendix 1-figure 10d) and q_fig_app7_fit_count.
