# Figures of kobayashi2015

Readings are in `figures.yaml`, with their code in `figures/` (shared code `_bars.py`; `_fig3.py` picks
the Fig. 3 series). Each panel is a raster image in the PDF, cropped at 1200 dpi. Calibration: the y
axis is the leftmost long grey column, the tick marks are the grey runs standing left of it, matched
bottom to top to the printed tick labels, with a straight-line fit. Each bar's top is the first row of
bar colour (or dark label text inside it) climbing from the x axis, median over the central half of
the bar; the interval is the tick thickness (8 px) + the fit misfit + the spread of the column tops.
The x axis is the bar position, quantity `sex_bar_position` (1 women, 2 men). None of the bars has an
error bar; the SDs appear only in the labels, which are recorded as printed data (`*_sd`).

- **Fig. 1** (p. 3): a schematic of the pressure wire measurement. No values; left out.
- **Fig. 2, CFR panel** (p. 5): read, `fig2_cfr` -> datum `fig2_cfr_bars` (measured). 6 ticks (0-5),
  misfit 1.5 px (0.003 CFR units). Bars read 3.80 and 4.81 against the labels and Table 1 values 3.8
  and 4.8: compared by `run_fig2_cfr` / `cmp_fig2_cfr` (consistency).
- **Fig. 2, IMR panel** (p. 5): read, `fig2_imr` -> `fig2_imr_bars`. 6 ticks (0-25), misfit 1.5 px.
  Bars read 20.7 and 19.1 against 20.7 and 19.1: `run_fig2_imr` / `cmp_fig2_imr`.
- **Fig. 3** (p. 5): read, `fig3_trest` (dark red / dark blue resting bars) -> `fig3_trest_bars` and
  `fig3_thyp` (light red / light blue hyperemic bars) -> `fig3_thyp_bars`, one crop; the touching
  resting and hyperemic bars are split where the profile of bar tops jumps. 7 ticks (0-1.5 s), misfit
  1.3 px (0.001 s). Read 1.05 and 1.31 s resting, 0.29 and 0.29 s hyperemic, against the text values:
  `cmp_fig3_trest`, `cmp_fig3_thyp`.
- **Fig. 4** (p. 7): 3-D bar charts of CFR, IMR, resting and hyperemic Tmn in four subgroups (A women /
  smaller vessel, B women / larger, C men / smaller, D men / larger), each bar labelled with its mean
  ± SD, and the ANOVA p per panel. Left out of the code readings: the bars stand at two depths (front
  row women, back row men) inside a perspective box whose ticks sit on the front-left edge, so a bar
  top maps to a value only through a reconstructed 3-D projection, and the front bars hide parts of the
  back ones; any such reading would be less precise than the printed labels. The labels are recorded
  as printed values (`f4_*`, `p_anova_*`); in the IMR panel the B label is partly hidden by bar D and
  is read as 22.1 ± 10.4, and in the resting Tmn panel the B label as 1.17 ± 0.44, from the page image.
  The post hoc p values (A vs D for CFR; A vs C and A vs D for resting Tmn) are left out: they need the
  subgroup sizes and the post hoc test (Tukey HSD or Games-Howell), neither printed.

The bar readings of Figs. 2 and 3 settle the earlier `q_figures_not_read` for those figures (new
question `q_figures_read_by_code`): the bars agree with their printed labels within the reading
intervals.
