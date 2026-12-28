# Audit of clay2005

A second reading of the paper against the record, from the page images of PDF pages 3 to 29 and the text of pages 1 and 2. Figure
readings were not checked: they belong to the next job.

## Result

- No transcription error was found. Every value printed as a number in `data.yaml` was compared with its page image, including the rates
  of Appendix A (p. 28), the constants of the node (p. 26), Eqs. 1 to 12 and the pulse amplitudes of Fig. 8 (p. 14).
- The models give the equations as printed. The departures already recorded were confirmed on the page: Eq. 1 without kT (p. 3), Eq. A.2
  without p_O and Eq. A.3 with pC2 (p. 28), -l21 in the Fig. 7 legend (p. 11), K1 for Ki (p. 7), '//' in Eq. 7 (p. 9), and mA/cm2 in the
  Fig. 16 legend (p. 23). Printed and corrected forms are kept apart.

## Added

- `vb_persistent_peak`, `run_sus_vpeak`, `cmp_sus_vpeak` (p. 17): the potential of the largest sustained current of the
  Vandenberg-Bezanilla model. `V_vb_peak` (-15 mV) was printed but never compared.
- `n_fig15B`, `run_ph_73_pulse`, `cmp_n_fig15B` (p. 22): the model at pHi 7.3 fires once to a brief pulse.
- `n_ph73_long`, `run_ph_73_long`, `cmp_n_ph73_long` (p. 22): it fires once to a sustained pulse. The run uses the long pulse added for Fig. 9.
- `I_fig15B` (added input; basis p. 20): 20 uA/cm2 from Fig. 14A, alternatives 15 and 30. In a trial the model did not fire at 15.
- `ref-adelman1969` (p. 28): `source: adelman1969`, which is now a record of the corpus.
- `len_axon` (p. 24): `from_source: ref-adelman1969`, as the text cites it for the recording arrangement.
- `fig11_true_d` (p. 17): a note that the test step is to 0 mV. It is not a condition because the datum is already indexed by
  `membrane_potential`.
- `figures.md`: the line on Fig. 15B now says its spike count is compared.

## Questions added

- `q_c95_eq3` (p. 12): the text puts p_O in Eq. (3), the record in Eq. (4). Also, g'K = 2 mS/cm2 for Fig. 7D is the first reader's
  choice and has no entry in `added.yaml`.
- `q_gating_print` (pp. 5, 6, 11): dn, dm and dh printed without /dt; a misplaced parenthesis in the Fig. 7 legend.
- `q_ik_traces_fit` (p. 5): `cmp_ik_rev_m30`, `cmp_ik_rev_m10` and `cmp_ik_rev_10` are entered as validation, but the ends of the same
  records are among the data b_n was fitted to. The purpose was left as the first reader set it.
- `q_temperature_scope` (p. 3): 6 degC is stated for all experiments reviewed, but is a condition on only some of the data.
- `q_fig11_protocol` (p. 18): holding and test potentials, external sodium, leak correction and normalization that are not printed.
- `q_ph_threshold` (pp. 17, 19, 20): the pH threshold is 7.8 in one place and 7.7 in others; g = 0.3 has no unit; g = 0 is printed for
  pHi > 7.7, not for the 8.5 entered as its condition.
- `q_fig15B_pulse` (p. 22): the two pulses at pHi 7.3 are not specified.

## Noted, not changed

- `relations.yaml` (p. 28): no relation to `vandenberg1991` is entered, although Appendix A restates its model. The first reader gives the
  reason in the file.
- `run_Io_hh`, `run_Io_rev` (p. 5): the step duration of Fig. 2 is not printed. The 20 ms used is stated only in the runs' notes.
- `no_shift`, `s_g`, `s_i`: still without alternatives, as the validator warns. They are the first reader's added values.
- `node_membrane`, `revised_membrane`: the validator warns that model.py holds -72 and 60. These are the bracket of the search for the
  resting potential and a count of bisection steps, not constants of the paper.
- `figwork/audit_try.py`, `figwork/audit_try2.py`: the auditor's trials; nothing in the record uses them.
