# Figures of brette2015 (Brette 2015, PLoS Comput Biol)

Every figure in this paper is a low-resolution bitmap. Rendered at the working dpi, each one is
made of blocks of 7 to 14 px, and every reading interval is at least half a block. All readings
are `mode: code`. Calibration comes from each image's own ticks, and the misfit given below is the
largest distance of a tick from its fitted line. Overlays are in `figwork/<reading id>.png`.

## Fig. 1 (p. 2)
- **1A**: left out. It shows voltage traces of three models for one input current. These are single
  trajectories, and their parameters are not printed.
- **1B**: left out. It is a drawing of the models' empirical content.

## Fig. 2 (p. 4)
- Left out. It is a drawing (a diagram of the models' empirical content).

## Fig. 3 (p. 6)
- **3A**: left out. It shows single spike waveforms: three overlaid recorded traces that the
  caption does not identify, and two model traces drawn with scale bars only.
- **3B**: read. The data are measured and come from ref. 20.
  - `fig3b_red` reads the red circles (somatic voltage clamp). Datum: `peak_iv_somatic_fig3b`.
  - `fig3b_black` reads the black circles (axonal channels inactivated). Datum:
    `peak_iv_axonal_inactivated_fig3b`.
  - The positions are -60 to 20 mV in steps of 5.
  - Calibration: x ticks at -60 to 20 below the axis, and y ticks at 0, -0.5 and -1 left of it.
    Misfit under 1 px; each interval adds half a block (6 px).
  - Markers are found by matching disks. The black markers are drawn over the red ones.
  - The red markers at -20 and 0 mV are wholly hidden and are not read. Five other red markers
    are partly hidden and get wider intervals (see `q_fig3b_hidden_points`).
  - No model in this record predicts these points.
- **3C**: left out. It shows spike trains (single traces). The printed percentages are already
  in the record's notes.
- **3D left**: left out. It is a single voltage and current trace.
- **3D right**: read. The data are measured and come from ref. 23. Both axes are log scales.
  - Calibration: the long ticks are matched to the labels 1, 0.1, 10 and 100, and the minor ticks
    to k x 10^d. Misfit 3.7 px.
  - `fig3d_sine_noise` reads the 7 navy points with their error bars (n = 14). Datum:
    `vector_strength_sine_noise_fig3d`. `error_bars: unstated`.
  - Most bars do not reach beyond their markers, so they are reported as at most the marker.
    Only the lower bar at about 385 Hz stands clear of its marker.
  - `fig3d_noise_only` reads the grey curve (n = 18) at 2 to 10 Hz, where it is clear of the
    navy line. The middle of its solid line is the value, and its hatched band is the error bar
    (unstated). Datum: `vector_strength_noise_only_fig3d`.
  - The grey curve from about 12 to 550 Hz runs under the navy line and is not read.
  - The earlier pass left this curve out as "a shaded band whose points cannot be told apart".
    Its solid line can in fact be read where it stands clear of the navy line.
  - No model in this record predicts these points.

## Fig. 4 (p. 8)
- **4A**: read. These are model curves from ref. 40.
  - `fig4a_lambda0` reads the navy curve (lambda = 0), `fig4a_lambda2` the green one
    (lambda = 2) and `fig4a_lambda4` the black one (lambda = 4). Data:
    `activation_lambda{0,2,4}_fig4a`.
  - Calibration: x ticks at the top edge, plus the box edges at -80 and 20; y ticks on the left
    edge at 0 to 1. Misfit 4.8 px.
  - Positions are left out where a curve is hidden under another one or under the red line at 1.
  - The curves for lambda = 10 (cyan) and lambda = 40 (red) are vertical dashed jumps at about
    -46 and -52 mV, so there is no curve to read along x. They are left out.
- **4B**: left out. It shows voltage traces at many positions along a cylinder (single
  trajectories that cannot be told apart).
- **4C**: read. These are model points from ref. 39, at 0, 10, 20, 25, ..., 65 um.
  - `fig4c_uniform` reads the filled circles, `fig4c_soma_axon` the open circles and
    `fig4c_dend_soma_axon` the stars. Data: `onset_rapidness_*_fig4c`.
  - Calibration: labelled ticks 10, 20, 30 and 0 to 70, with the minor ticks matched to
    multiples of 5. Misfit 4.6 px.
  - Open circles and stars are found as the white holes inside them, told apart by size. Filled
    circles are found by their dark core.
  - From 35 um on, the filled circles are partly or wholly covered by the open ones. There each
    one is read from its visible lower edge less its radius, with an interval one block wider.

## Fig. 5 (p. 10)
- **5A**: left out. It shows two recorded spike traces (from ref. 41) with a scale bar only.
- **5B, 5C**: left out. They are drawings.
- **5D**: read. These are model curves from ref. 31.
  - Calibration: inner ticks matched as an evenly spaced row, plus the labelled box edges.
    Misfit 5.6 px (left panel) and 2.8 px (right panel).
  - `fig5d_left_dots` and `fig5d_right_dots` read the intersection dots, 6 in each panel. Data:
    `intersections_{20,40}um_fig5d`.
  - `fig5d_left_na` and `fig5d_right_na` read the red Na current where it is clear of the black
    lines and dots. Data: `na_current_{20,40}um_fig5d`.
  - Counting the black lines in code along I = 0.45 and 0.47 nA finds **six lines** in each
    panel, about 2.5 mV apart in Va. The caption says 5. This settles `q_fig5d_line_count`; see
    `q_fig5d_six_lines`.
  - Along I = 0.45 nA the lines in the right panel (40 um) run about twice as far from their
    I = 0 crossings as those in the left panel (20 um). This fits the caption's statement that
    the depolarization is proportional to Ra, and so to distance. It is a by-eye remark, not a
    recorded value.
- **5E**: read. These are model curves from ref. 31.
  - Calibration: ticks at -70 to -35 plus the right edge at -30; y ticks 0.2 to 0.8 plus the
    edges at 0 and 1. Misfit 3.3 px.
  - `fig5e_soma` reads the blue curve, -57 to -31 mV in 1 mV steps. `fig5e_20um` reads the green
    curve and `fig5e_40um` the red one; neither is read under its text label. Data:
    `open_fraction_{soma,20um,40um}_fig5e`.
  - `fig5e_dotted_upper` and `fig5e_dotted_lower` read the two dotted levels left of the curves.
    Data: `dotted_upper_fig5e` and `dotted_lower_fig5e`.
  - This settles `q_fig5e_span_check`. The levels read about 0.733 and 0.271 and are compared
    with the printed 73% and 27% (`cmp_fig5e_level_upper`, `cmp_fig5e_level_lower`).
  - The soma curve crosses those levels at about -46.1 and -34.3 mV, a span of about 12 mV
    (`run_fig5e_soma_span`, compared with "about 12 mV" in `cmp_fig5e_span_12mV`). The printed
    value is approximate, so this comparison has no verdict.
- **5F**: read. These are model curves from ref. 31.
  - Calibration: ticks at -70 to -50 and 0 to 0.3. Misfit 4.9 px.
  - `fig5f_soma`, `fig5f_20um` and `fig5f_40um` read the blue, green and red somatic I-V curves.
    Data: `somatic_iv_{soma,20um,40um}_fig5f`.
  - The vertical rise of the red curve near -55.5 mV is not read along x.
  - The model curves of Fig. 4 and Fig. 5D-F come from refs. 31, 39 and 40, whose models are not
    in this record. They are recorded so that records of those papers can be compared with them.
