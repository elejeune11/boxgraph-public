# Figures of charlton2019

Figure reading, 2026-12-03. An earlier pass had digitized no figure, because rendering was refused in
that session. Every panel that plots values is now read by the record's own code (`figures/*.py`),
calibrated from the image. The values come from re-rendering the page, never from typing numbers in
from the paper. Readings are in `figures.yaml` and their data at the end of `data.yaml`. Each was run
through `boxgraph figure check` and its overlay inspected (`figwork/<id>.png`).

Shared reading code:
- `figures/_lines.py`: the MATLAB line panels of Figs. 2 and 7, at 1600 dpi. It finds the spines,
  then the inward ticks, checked against the grey grid (where a dashed line hides a tick, the grid
  line itself is used). It traces the solid mean line, chains the dashes into the SD lines (numbered
  from the top) and reads the circle markers of the simulated Fig. 7 curves. Intervals are 95%:
  line centre ± 2 px, wider where lines cross, between dashes and at the cut ends; plus the
  calibration misfit.
- `figures/_ws.py`: the wave-speed panel of Fig. 2, six grey lines in age order.
- `figures/_fig8c.py`: Fig. 8C, coloured hollow circles with SD error bars (stem, caps, ring fit).
- `figures/_fig9b.py`: Fig. 9B, bar charts (fill, outline, zero line).

## Fig. 1 (p. 2)
- Left out. A drawing of the arterial network and single example waveforms, with no values.

## Fig. 2 (p. 3): literature trends used to prescribe the model inputs
Ages read at 25, 35, ..., 75 yr. Every age panel is read for the solid mean line and all four dashed
lines (from the top: +2 SD, +1 SD, -1 SD, -2 SD): reading ids `f2_<panel>_{mean,p2,p1,m1,m2}`, data
`<panel>_<curve>_f2`. In every panel the x ticks 30-70 fit with 0.0 px misfit; the y misfit is
0-0.35 px, except PVC at 1.0 px. Intervals are about ±0.1-0.4% of the axis range.
- Heart Rate (`f2_hr_*`): read. The ±1 SD lines lie 11.2 beats/min from the mean at every age, as in
  Table A2. No closed-form model, because the mean trend is given only in this figure. Compared with
  the Table 1 database means (`cmp_f2_hr_t1`, fit_quality).
- Stroke Volume (`f2_sv_*`): read. Compared with `sv_age` (Table A2) for the mean and ±1 and ±2 SD
  lines (`cmp_f2_sv_*`, consistency).
- LVET (`f2_lvet_*`): read. The lines are flat at 295.3, 319.7/270.9 and 344.2/246.4 ms, which is
  295 ± 24.4 ms. That is the Gerstenblith et al. value the text cites (295 ± 24 ms, p. 4), not the
  282 ± 23.3 ms of Table A2 that the model uses. Both are compared: `cmp_f2_lvet_*` (Table A2) and
  `cmp_f2_lvet_gerst_*` (text). See `q_lvet_fig2`.
- Peak Flow Time (`f2_pft_*`), Reverse Flow Volume (`f2_rfv_*`): read. Compared with the Table A2
  constants ± 1 and 2 SD (`pft_band`, `rfv_band`; `cmp_f2_pft_*`, `cmp_f2_rfv_*`).
- Proximal Aortic Length (`f2_len_*`) and the Asc./Desc. Thor./Abd. Aorta and Carotid diameters
  (`f2_asc_*`, `f2_desc_*`, `f2_abd_*`, `f2_car_*`): read. Table A2 gives these as a percent of an
  unstated 25-yr-old literature baseline in mm, so `length_shape` and `diameter_shape` carry an
  unknown prefactor and the mean and ±1 SD lines are judged on their shape (`cmp_f2_len_*`,
  `cmp_f2_<site>_*`). See `q_fig2_diameter_shape`. The ±2 SD lines are read as data only.
- Carotid-Femoral PWV (`f2_pwv_*`): read, including the skewed SD lines (they converge at 25-35 yr;
  the chains were checked on the overlay). Compared with the Table 1 carotid-femoral PWV
  (`cmp_f2_pwv_t1`, fit_quality: k3 was optimized towards this target).
- Mean Arterial Pressure (`f2_map_*`): read. Compared with the Table 1 brachial MAP (`cmp_f2_map_t1`,
  fit_quality) and with the in vivo MAP of Fig. 7, which is the same McEniery trend (`cmp_f2_f7_map`,
  consistency).
- Peripheral Vasc Comp. (`f2_pvc_*`): read as a scaling factor of the 25-yr value. Compared with
  `pvc_factor_age` (Table A2 percent trend and SD, no free constant; `cmp_f2_pvc_*`).
- Diastolic Blood Pressure (`f2_dbp_*`): read. Compared with the Fig. 7 in vivo DBP, the same McEniery
  trend (`cmp_f2_f7_dbp`). The database DBP is not a target of this trend: diameters are prescribed
  at it (p. 5), so no fit_quality comparison is made.
- PWV vs Diameter (`f2_ws_25` ... `f2_ws_75`): read at 12, 17, 22, 27 and 32 mm, on the flat part,
  off the tick columns. The six lines are told apart by their vertical order, the oldest on top, as
  the legend lists them. Misfit: x 2.0 px (the 45 tick hides under the legend frame, so 0-40 are
  matched), y 0.0 px. Run through `wave_speed_diameter` (Eqs. 2-3 with the k3 age polynomial, built
  from `wave_speed_eq3`, with Rd = D/2) and compared as reproduction (`cmp_ws_*`). This settles the
  pending part of `q_wave_speed_figure` (see `q_wave_speed_read`). The steep part below about 8 mm
  is left out: the six lines run close and steep there.

## Figs. 3-6 (pp. 6, 7, 8, 10)
- Left out. Single simulated or measured pulse waveforms (Fig. 3: one-at-a-time ±1 SD waves; Fig. 4:
  an illustration of fiducial points; Fig. 5: waves at many sites; Fig. 6: literature against
  simulated wave shapes). These are not the database values the paper reports, and the record has
  no model that produces a waveform (the 1D model is not runnable).

## Fig. 7 (p. 11): in vivo (McEniery et al., ref. 99) against simulated, mean ± 1 SD
All 20 panels are read (10 characteristics, in vivo and simulated) for the mean and both SD lines,
at 25, ..., 75 yr: `f7_<panel>_{iv,sim}_{mean,p1,m1}`. In vivo data have origin measured
(from_source ref-99), simulated data predicted. The x ticks 30-80 fit with ≤0.24 px misfit; the
y misfit is 0-0.2 px, except the in vivo AIx and AP panels, at 1.6 and 0.9 px. The simulated mean
is read at its circle markers: the midpoint of each marker's top and bottom edges, ±3 px.
- Simulated means against Table 1 (`cmp_f7_<panel>_t1`, consistency), for aortic SBP and PP,
  brachial SBP, PP, DBP and MAP, PPamp, Tr, AIx and AP.
- Simulated against in vivo means (`cmp_f7_<panel>_iv`): validation, except brachial MAP
  (fit_quality, since the vascular beds were tuned to the McEniery MAP). The database also dropped
  subjects outside the McEniery mean ± 2.575 SD (p. 5), so this validation is not wholly
  independent.
- The SD lines are read as data. No model in the record produces them.

## Fig. 8 (p. 12)
- A, B: left out. 3D waterfall plots of single pressure waves along the arm, with no values to read
  on calibrated axes.
- C (`f8c_red`, `f8c_blue`, `f8c_black`): read. Hollow circles (mean) with error bars, which the
  caption calls mean ± SD (`error_bars: sd`), for the red, blue and black series at each age. The
  series are drawn 0.6 yr left (red) and right (black) of the age, and recorded at the age. The
  axes fit with 0.2 px (x) and 0.0 px (y) misfit. The bar ends are taken at the middle of each cap.
  The blue markers at 55-75 yr lie partly under the black ones, but the ring fit still finds them
  (71-78% of the ring on ink). The black series (PPamp) is compared with the Table 1 PPamp means
  (`cmp_f8c_ppamp_t1`, consistency). Its error bars give about ±0.15, ±0.16, ±0.13, ... against the
  Table 1 SDs of 0.15, 0.16 and 0.13, by eye on the check output, with no verdict. The red and blue
  series are data only.
- D-F: left out. Scatter clouds of the 3,837 subjects with no individual values to read, and the
  record has no model of them.

## Fig. 9 (p. 13)
- A: left out as values. Scatter clouds of the subjects with regression lines; the lines are hidden
  in the dense clouds. The R² values printed inside the panels are recorded as printed data
  (`r2_*_f9`).
- B (`f9b_ri`, `f9b_si`, `f9b_agi`): read. Six bars per index, at 1800 dpi, indexed by bar_position
  1-6 (HR, SV, duration of systole, large artery diameter, PWV, peripheral vascular resistance). The
  y misfit is ≤0.2 px, and the zero line reads 0.00 ± 0.01 as a check. No model in the record
  produces them, since they need the 1D database.

## Fig. 10 (p. 13)
- Left out as values. Scatter of estimated against reference CO for thousands of subjects, with
  overlapping red and blue subsets. The MAPEs printed in the panels are recorded (`mape_*_f10`) and
  compared with the same values in the text (`cmp_mape_*`, consistency).

## What the readings show (build of 2026-12-03)
- Reproduced:
  - Fig. 2 SV, PFT, RFV and PVC, every line, from the Table A2 equations.
  - Fig. 2 length and the descending and abdominal diameters, in shape.
  - The wave-speed curves of all six ages from Eqs. 2-3 (5.81 to 10.23 m/s on the plateau).
  - The Fig. 7 simulated means of all 10 characteristics, from Table 1 (PPamp is close at the third
    decimal).
  - The Fig. 8C black series, from Table 1 PPamp.
  - The Fig. 10 MAPEs, from the text.
- Not reproduced:
  - The Fig. 2 LVET lines from Table A2. They match 295 ± 24 ms instead (`q_lvet_fig2`,
    `q_lvet_band_rounding`).
  - The shape of the ascending aorta and carotid diameters (`q_fig2_diameter_sites`, which bears on
    `q_diameter_trend`).
  - The database HR, MAP and carotid-femoral PWV against their Fig. 2 targets at most ages
    (fit_quality: `q_selection_shift`, `q_pwv_target`).
  - The Fig. 2 MAP and DBP against the Fig. 7 in vivo values, by 0.15-0.4 mmHg at some ages
    (`q_fig2_fig7_interpolation`).
  - The simulated means against the in vivo means of Fig. 7 (`q_fig7_differences`, `q_fig7_selection`).

## Figs. A1, A2 (pp. 16, 18)
- Left out. Single example PPG and aortic flow waveforms. The legend values of Fig. A2 were already
  recorded as printed numbers.
