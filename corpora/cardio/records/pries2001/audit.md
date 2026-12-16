# Audit of pries2001

Second, independent reading of `corpus/cardio/2001_Pries.pdf` (PDF pp. 1-11) against the record,
2026-12-02. Page images checked: p. 4 (Table 1, O2 transport, tau_e(P), S_tau, Sp, Sm), p. 5
(Sc, Jc, Stot, O2,def), p. 6 (Fig. 3 caption). Text read for pp. 1-3, 6-10.

## Values (data.yaml): no transcription errors found

- `kp_table1`, `km_table1`, `kc_table1`, `ks_table1`, `L_table1`, `J0_table1`, `tau_ref_table1`, `Q_ref_table1` (p. 4, Table 1):
  0.68, 0.70, 2.45, 1.72, 17,300 um, 27.9, 0.103 dyn/cm2, 0.198 nl/min match the image, with the column order kp, km, kc, ks.
- `po2_ref_table1` (p. 4, Table 1 footnote): 93.2 mmHg, matches.
- `o2_consumption_tissue`, `tissue_width`, `tissue_thickness`, `o2_consumption_per_length_printed` (p. 4):
  0.01 cm3 O2/(cm3 x min), 200 um, 20 um, 4 x 10^-11 cm3 O2/(um x min), matching the image (exponent -11 confirmed).
- `po2_inflow` 95 mmHg, `c0_binding` 0.5, `p50_rat` 38 mmHg, `n_hill_rat` 3 (p. 4): match.
- `n_arterioles_fig3`, `n_capillaries_fig3`, `n_venules_fig3`, `n_segments_fig3` (p. 6, Fig. 3 caption): 162, 167, 217, 546, matching.

## Models: match the equations as printed

- `tau_e_pressure` (p. 4): tau_e(P) = 100 - 86 exp{-5,000 [log(log P)]^5.4}, the same as printed, including the 5,000 and the exponent 5.4.
- `adaptation_signal` (pp. 4-5): S_tau = log(tau_w + tau_ref), Sp = -log tau_e(P), Sm = log[1 + Jm/(Q + Qref)],
  Sc = Jc/(Jc + J0), Stot = S_tau + kp Sp + km[Sm + kc Sc] - ks match the printed forms and signs.
- `network_adaptation` (pp. 3-5): Jm_down = Jm_up + Ls(1 - PO2/PO2,ref), Jc_up = (Jc_down + Sm) exp(-Ls/L), Hill saturation,
  O2 flux Q x C0 x HD x S(PO2), O2,def, Delta D = Stot . D match. Not runnable; I agree with the reason given.
- `o2_consumption_per_length` (p. 4): 0.01 x 200 um x 20 um = 4 x 10^-11 cm3/(um min), matching the words.

## Printed results not compared

- None found. The other results (Figs. 3, 6, 7 and the 55% km of Fig. 8, p. 9) come from the network simulation, which is not runnable.
  Figs. 6 and 7 are left to the figure pass (`q_figures_not_read`).

## Unstated inputs

- `added.yaml` is empty; no model that is run needs an unstated input. The unstated log base and units are recorded as `q_log_base`, and Jm's units as `q_jm_units`.

## Links

- Ref. 30 (pries1990) is cited only for the animal preparation (p. 2). No model relation is stated, so `relations.yaml` stays empty, which I agree with.
  The models it builds on (ref. 27, phase separation; ref. 31, in vivo viscosity; ref. 29, Pries 1998) are not records in this corpus.

## Changes and disagreements

- Added `q_audit_fig3_pressure_range` (reading, p. 6). `q_tau_e_low_pressure` says the venular pressures in Fig. 3 go down to
  about 10-15 mmHg. On the image the lowest plotted pressures are near 17-20 mmHg, so that network never reaches the branch of tau_e(P) below 10 mmHg.
  The first reader's question is kept as it is.
- Minor remark, with no question added: `tissue_width` and `tissue_thickness` have origin `reported`, but the paper calls them assumed
  ("It was assumed that each vessel supplies a tissue region", p. 4). Both labels are defensible. I left them unchanged.
