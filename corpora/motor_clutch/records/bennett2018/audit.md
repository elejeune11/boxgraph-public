# Audit of bennett2018 (second reading)

Checked against the page images of PDF pp. 2, 4, 5, 7, 8 and 14 and the text of the remaining pages.

## Values (data.yaml)

- D_DOPC, D_DPPC, R_lipid, lambda_lipid (p. 2): 3.6 and 0.1 um^2/s, 0.5 nm, 0.5 nm as printed. No change.
- eta_DOPC_eq1, eta_DPPC_eq1 (p. 2): 8.4 x 10^-11 and 3.0 x 10^-9 Pa s m, exponents checked on the image. No change.
- lambda_cell_DOPC, lambda_cell_DPPC, eta_DOPC_cell, eta_DPPC_cell, mu_reinforcement_onset (p. 4): 10 um, 20 um,
  1 x 10^-6, 1 x 10^-4 (no unit printed), 10^-4 N s/m as printed. No change.
- Table S1 (p. 14): nm 100, nl 75, Fm 2 pN, vu 110 nm/s, dint 300, dintmax 1,000 per um^2, Kont 1 x 10^-4 um^2/s,
  Koff scaling 0.5, Fthreshold 90 pN, dadd 6 per um^2, and the 'Adjusted' marks all as printed. No change.

## Models

- eq1_membrane_viscosity (p. 2, Eq. 1): D(r) = kB T lambda / (4 pi (eta_m h) R), solved for eta_m h; code and units
  agree with the printed equation. My own evaluation gives 9.5e-11 and 3.4e-9 Pa s m at 310 K, as in
  q_eq1_temperature. No change.
- viscous_clutch_sim (p. 8): the printed Fsub = vu / (1/(neng mu) + vu/(nm Fm)), v = vu (1 - Fsub/(nm Fm)) and
  Fsub = neng v mu are implemented exactly (force per clutch vu mu / (1 + neng vu mu/(nm Fm)), speed
  vu / (1 + neng vu mu/(nm Fm)), vu mu converted nm/s x N s/m -> 1e3 pN). The rest is the first reader's
  reconstruction, correctly marked `reconstructed`. No change.

## Added inputs

- T_eq1_added: basis and alternatives (298.15, 273.15 K) are adequate. No change.
- koff_a..d_added: basis and alternatives (the second fit) present. No change.

## Printed results not yet compared

- None that can be compared: the remaining model results (Figs. 5D, 5G) need an adhesion-size definition the
  paper does not give (q_adhesion_size). The '10^-4 N s/m' onset is a bare order of magnitude, run in
  run_sim_onset and discussed in q_onset.

## Questions added

- q_fig5g_inputs (p. 5, Fig. 5 caption): the Fig. 5G lines are labelled only 'e.g., DPPC' / 'e.g., DOPC', with no
  model viscosity, and the panel varies the number of ligands over 10-50, below Table S1's nl = 75; the
  parameters used for the panel are not stated.

## Disagreements with the first reading

- None of substance. q_adhesion_size says the viscosities of the Fig. 5G lines are 'not stated'; the caption does
  name DPPC and DOPC as examples (p. 5), which q_fig5g_inputs records without changing the first reader's question.
