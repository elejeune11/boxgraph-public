# Figures of drion2015: what was read and how

All readings are `mode: code`, rendered at 1200 dpi from the PDF (born-digital vector figures). None of
the paper's panels has tick marks: every axis is calibrated from its printed end labels, from lines the
figure draws at labelled values (zero lines, the 130 Hz line, the Vth line) and from the axis lines, and
where these disagree the interval covers every reading (the misfit or the spread is printed in each
reading's note). The paper reports simulations only; there are no measurements, so every datum read is
`predicted`. Overlays are in `figwork/<reading id>.png`; each was checked by eye.

## Fig. 1 (p. 2)
- Top (Vm and Iapp traces, three panels): left out: single example trajectories.
- Bottom (three schematic FI curves labelled Type II, Type I, Type II*): left out: the axes carry no values
  (only "Firing rate" and "Applied depolarizing current"), so nothing can be calibrated. The same FI curves
  are drawn with values in Fig. 2A and Fig. 4B, which are read.

## Fig. 2 (p. 2)
- A Left (nine FI curves, gA = 0-210, gCa = 0): read as three features per curve, the curves taken left to
  right in the order of their labels: `fig2a_gA_threshold` (column of the dashed jump, or the foot of a curve
  that rises from the axis), `fig2a_gA_fmin` (lower end of the solid curve; 0 where it reaches the axis),
  `fig2a_gA_i130` (crossing of the dotted 130 Hz line). y from the axis (0), the 130 line and the label 200
  (misfit 5 Hz, added); x from the labels -10 and 80, with the y axis line as the alternative for -10 (the
  two differ by about 3 uA/cm2, covered by the intervals). Dashes touching a curve's end are told apart by
  width (16 px against 23 px or more). Compared with `cs_fi` (run_fig2a_gA).
- A Right (four FI curves, gCa = 0.8, 0.4, 0.2, 0): same three features, `fig2a_gCa_*`; x from -20 and 0.
  Compared with `cs_fi` (run_fig2a_gCa).
- A Middle (spike trains a-e): left out: single example trajectories.
- B Left (IV curves gA = 0, 90, 210): `fig2b_gA0`, `fig2b_gA90`, `fig2b_gA210`, the main panel's curves (the
  lowest run of each colour, below the zoomed inset); y from the lower dotted line (0) and the labels 80 and
  -80 (misfit 0.75); x from -80 and -30 with the y axis as alternative. Points hidden by other curves left
  out. Compared with `cs_iv_shifted` (the shift to a common resting potential is an added choice, q_iv_shift).
- B Right (IV curves gCa = 0, 0.4, 0.8): `fig2b_gCa0`, `fig2b_gCa04`, `fig2b_gCa08`, read the same way (misfit
  0.16), only at -55 mV and above, where the three curves separate. Compared with `cs_iv_shifted`.
- B insets (zooms of the boxed region): left out: duplicates of the main curves at a magnified, unlabelled scale.

## Fig. 3 (p. 3)
- A Left (AP waveform and its currents over time): left out: a single trajectory.
- A Right, upper (fast DIC gf(V), red): `fig3a_gf`; x from the labels -100 and 60 (the y axis line as the
  alternative -100 agrees within 8 px); y from the dotted zero line and the label 20, label centres taken as
  uncertain by 10 px. Compared with the new model `cs_dic_fast_v`.
- A Right, lower (slow DIC gs(V), blue): `fig3a_gs`; y from the zero line and the label -25. Compared with
  `cs_dic_slow_v`.
- B Left Top (gs(V) near threshold, gA = 0, 40, 90, 150, 210): `fig3b_gs_gA0` ... `fig3b_gs_gA210`, one per
  colour; at -50 mV the value is the centre of the dot on the Vth line. x: either the y axis is -70 and the
  dashed Vth line -50 (the Methods' threshold), or the label centres are -70 and -45; y: 0 at the dotted line,
  -6 at the axis line or at its label. Intervals cover all four combinations. The label 8 reads 7.6-7.9 on
  this scale. Compared with `cs_dic_slow_v`.
- B Left Bottom (gs(V), gCa = 0-0.8): `fig3b_gs_gCa0` ... `fig3b_gs_gCa08`, the same way, only from -58 mV up
  (below that the five curves merge). Here the label 3 reads 3.7-4.0 on the 0/-6 scale, so this panel's
  scale is doubtful (q_fig3b_left_scales). Compared with `cs_dic_slow_v`.
- B Right Top and Bottom (fmin against gs(Vth), five coloured points each): `fig3b_gA_gs`, `fig3b_gA_fmin`,
  `fig3b_gCa_gs`, `fig3b_gCa_fmin`: the abscissa and the ordinate of each round point, indexed by its label.
  x fitted through the y axis (-3), the dashed 0 line and the label 5 (misfit 0.04-0.06), with the label
  centres as alternative; y from the axis or the label 0 and the label 150. Abscissae compared with
  `cs_dic_slow` (gs at Vth = -50 mV), ordinates with `cs_fi` (fmin). The small black dots between the points
  (the scan of gA in steps of 2, or gCa in steps of 0.01) are not read: they carry no label of their own gA
  or gCa, so they cannot be paired with a model input.

## Fig. 4 (p. 4)
- A (Vm traces for steps up and down): left out: single trajectories.
- B Left (steps up) and Right (steps down), five FI curves each: `fig4b_up_threshold`, `fig4b_up_fmin`,
  `fig4b_down_threshold`, `fig4b_down_fmin`, by the Fig. 2A method without the 130 line (y from the axis or
  the label 0 and the label 200). Compared with `cs_fi` from V0 = -65 and V0 = -25 mV.
- C (merge of B): left out: the same curves as B.
- D (fmin against gs(Vth), both protocols): `fig4d_up`, `fig4d_down`: the ordinate of the coloured points
  (for gA = 150 and 210 the upper point is steps up, the lower steps down). The abscissa is not read: its
  only label is 0. Compared with the fmin of run_fig4b_up and run_fig4b_down.

## Fig. 5 (p. 5)
- A Top Left and Right (colour maps of Ith and fmin over gA x gCa): `fig5a_ith_bottom`, `fig5a_ith_top`,
  `fig5a_fmin_bottom`, `fig5a_fmin_top`: the bottom (gCa = 0) and top (gCa = 0.5) rows of cells, decoded with
  the colour bars (-17 to 17 uA/cm2, 0 to 70 Hz). The column of a gA is uncertain between the labels 0/60 and
  the map edges (about 3 mS/cm2), and every pixel in that range enters the interval, as does the bar's step.
  Bottom-row points near the dots and arrows (gA 0-12, 26-30) are left out. Compared with `cs_fi` (run_fig5a_
  bottom, run_fig5a_top). Inner rows were not read in this pass.
- A Bottom (two families of four FI curves at the dots' parameter couples): not read in this pass. The
  couples are given only as dot positions on the maps; their thresholds and minimum frequencies are the
  maps' values, which are read. A later pass could read them as features with the dot positions.
- B (parameterscape of Ith and fmin as rings over gA x gCa): not read in this pass: it shows the same grid
  as the Fig. 5A maps (which are read), as ring and disc colours on two scales.
- B Bottom (three Vm traces): left out: single trajectories.

## Fig. 6 (p. 6)
- Middle (gs(Vth) sensitivity bars, four rows): `fig6_cs_IA`, `fig6_cs_ICa`, `fig6_stg_IA`, `fig6_stg_ICa`,
  `fig6_dcn_IA1`, `fig6_dcn_IA2`, `fig6_vcn_IA1`, `fig6_vcn_IA2`: the end of each bar (outline centre); 0 at
  the vertical line the bars start from, the scale from either end label (the two agree within 5%); the
  upper bar of each row is divided by the factor printed beside it (x200, x5, x10^3, x60). The Connor-Stevens
  row is compared with `cs_dic_slow`; the other three rows are models this record does not have (STG, DCN,
  VCN) and are recorded as data.
- Right (FI curves, black control and blue/orange after an increase, four rows): `fig6_<row>_fi_<colour>`,
  twelve readings, each at currents clear of the dashed jumps and of crossings with the other curves; x from
  the end labels with the y axis as alternative, y from the axis or the label 0 and the top label. The
  Connor-Stevens control is compared with `cs_f_iapp` (taken as gA = gCa = 0, q_fig6_control_is_cs); the
  other curves are recorded as data (the increased conductances are not stated, and the other neurons are
  not modelled).
- Left (current names): no values.

## Fig. 7 (p. 7)
- A Left, Middle, Right (FI curves of the reduced model, gA = 0, 25, 50): `fig7a_typeII`, `fig7a_typeI`,
  `fig7a_typeIIstar`; x from the end labels with the y axis as alternative, y from the axis or the label 0
  and the label 180. The Type II* curve is read only above the saddle node (9.2-10.8), where it is single
  valued. Compared with the new model `reduced_cs_fi`.
- B (phase planes): the green w nullclines `fig7b_wnull_left`, `fig7b_wnull_middle`, `fig7b_wnull_right`,
  at potentials clear of the blue V nullclines, the fixed points and the grey insets; x from -100 and 60, y
  from 0 and 1. Compared with `reduced_w_nullcline` (the printed fit of mKd,oo). The blue V nullclines are
  left out: they are multi-valued in V (two or three branches per potential, crossing the insets), so a
  reading per V would have to choose a branch by hand. The fixed points (circles) are left out: which circle
  is the bifurcation point is not stated for every panel.
- B insets: left out: magnified, unlabelled scales.
