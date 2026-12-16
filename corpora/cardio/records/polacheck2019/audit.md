# Audit of polacheck2019

Second reading against the page images (pp. 4, 7, 8, 9, 10, 20, 22, 23, 26, 27, 35) and the page text.

## Checked, no change

- All data in `data.yaml` match the page images in digits, sign, exponent, unit and page:
  `tau_flow_5dyne` (p. 27), `tau_dermal_range` (p. 4), `tau_physiologic_min` (p. 26),
  `needle_diameter_160` (p. 13), `vessel_diameter_hmvec` (p. 9), `vessel_diameter_range` (p. 4),
  `needle_buffer_height_100` and `needle_buffer_width_30` (p. 8), `gel_layer3_200` (p. 8, Fig. 5b),
  `ecm_volume_40` (p. 7), `working_distance_250` (p. 10), `Pd_hemv_70kDa_5dyne` and
  `Pd_invivo_evans_blue` (p. 4; exponent 10^-6 confirmed on the image), `imaging_interval_10s` and
  `imaging_duration_1to5` (p. 22), `imaging_duration_70kDa` (p. 23), `culture_time_14to72` and
  `seeding_time_4to8` (p. 20). No transcription error found.
- `flow_rate_eq1`: Q = (pi r^3 / 4 mu) tau0 matches Eq. 1 on p. 9; the unit conversion in model.py is right.
- `rocker_shear_eq2`: tau0 = (r/2) rho g sin(alpha) matches Eq. 2 on p. 9.
- `permeability_eqS7`: P_D = (2 r_vessel / I_vessel)(dI_ECM/dt) matches Eq. S7 on p. 35 and the
  form printed in Fig. 8(iii) on p. 23.
- `added.yaml`: every added input has a basis; all but `g_standard` have alternatives, and standard
  gravity cannot change a verdict. No disagreement.
- Existing questions agree with my reading (`q_eqS7_prefactor`, `q_fig_numbering_SI`, `q_rocker_shear_bound`, ...).

## Added

- `needle_buffer_width_130` (datum, p. 8, Fig. 5a/5b): the drawn needle-buffer width of 130 um,
  not yet recorded.
- Quantity `needle_buffer_width`.
- Model `needle_buffer_width_words` (from_words, p. 8: the buffer "has a width that is 30 µm less
  than the needle diameter"), run `run_needle_buffer_width` (160 um needle, 30 um), and comparison
  `cmp_needle_buffer_width` (consistency) against the 130 um of Fig. 5. This is the only printed
  number in the protocol that follows from other printed numbers by a rule the paper states.
- `culture_time_24to72` (datum, p. 9): the text says devices "can be cultured and assayed for
  24–72 h", which differs from the 14–72 h of Steps 77A/B (p. 20); question
  `q_culture_time_14_vs_24` (possible_error).
- `q_rocker_reservoir_height` (reading, p. 27): Fig. 9a draws and its legend defines a fluid-column
  height h between media ports for the rocker, which Eq. 2 does not contain; bears on
  `q_rocker_shear_bound`. No change to the model.

## Not changed

- Fig. 9e, 11b and 11d bar charts are left to the figure job, as `figures.md` and
  `q_figures_not_read` say. Fig. 9e legend (p. 27) states n = 3, mean ± s.e.m.; Fig. 11b (p. 28)
  n ≥ 3, mean ± s.e.m.; Fig. 11d n = 5, mean ± s.e.m.
