# Audit of li2010 (second reading)

Auditor: boxgraph-auditor (agent), 2026-11-29. I checked the record against the page images of PDF pp. 3-10 and
the text of pp. 2-11. I did not render or read any figure.

## Values checked, no change

- I checked every printed value in `data.yaml` against the page images: the Fig. 2 caption bond parameters
  (p. 6, including `ku2_twopath` "4 x 10^-7" and `k2_twostate` "1.8 x 10^-3", exponents confirmed), the
  section 2.6 parameters (p. 7), sections 2.1-2.3 (pp. 3-5), and the Fig. 3-6 and Fig. 8 captions and text
  values (pp. 7-10). Digits, signs, exponents, units and pages all match. No transcription error found.
- The `pages` map (PDF page -> printed page label) matches the page footers.

## Models checked, no change

- `ku_twostate_eq1`, `ku_twopath_eq2`, `ku_slip_eq3` (p. 5): match Eqs. 1-3 as printed, including
  ku1 = k1 Phi/(1+Phi) and ku2 = k2/(1+Phi) in the stated reduction (relations.yaml).
- `dissociation_constant_bell` (p. 5, Eq. 4 and text): K = (ru/rb)/(pi Rrl^2 rho_l) as printed.
- `traction_*`, `pb_twopath` (pp. 3-6, Eqs. 5-9): f(x), v1 = v0 kl/(kl+kr), v2 = f/lambda, kb(x) =
  kb0 exp(-(x/x0)^2), Eq. 9 and Eq. 7 are implemented as printed. The projection of v2 is the first reader's
  choice and is already recorded (q_v2_projection).
- `traction_engaged_eq10` (p. 8): Pe = 1/(1 + kuA/(kbA A)) as printed.
- `critical_force_eq2`, `binding_rate_estimate`, `breaking_force_estimate`, `ligand_stiffness_estimate`,
  `receptor_stiffness_estimate`: correct translations of the words on pp. 3-5 and 7.

## Additions

- Added model `critical_force_eq1`, run `run_fc_twostate` and comparison `cmp_fc_twostate` (p. 7). The paper says
  "For catch bonds, the critical force is set to about 50 pN", which covers both catch bonds. The record
  compared only the one-bound-state bond (Eq. 2). Eq. 1 with the Fig. 2 values has its lifetime maximum near
  38 pN. Because the printed value is approximate ("≈ 50"), the comparison gets no verdict. New question
  `q_fc_twostate`.
- Added question `q_lifetime_range_scope` (kind `reading`, p. 7; also p. 5). This disagrees with the first
  reader's decision to leave out "average lifetimes of bonds between 10 and 100 s". The Fig. 2 values give
  zero-force lifetimes of 1.7-6.7 s and maxima of about 15-16 s. Section 2.2's "about 0.01 s-1" and K = 1
  with kb = 0.1 s-1 also differ from the caption's rates. No data were added: the scope stays the first
  reader's.
- Added question `q_peak_scaling_table1` (kind `reading`, p. 7, Table 1). Table 1 states that the peak position
  scales with v_tilde = (gamma2 ke/ku2) v0, which predicts Fig. 4(A) peak speeds in the ratio 1.83 : 1 : 0.58.
  The record does not compare this. The comparison is independent of the lambda problem. It is left for the
  figure job, which can read the peak positions.

## Disagreements not acted on

- None beyond the two `reading` questions above. The existing questions (q_lambda_units, q_kb_fig2,
  q_kl_estimate, q_kr_estimate, q_fbreak_range, q_gillespie_not_runnable, q_multilayer_pe,
  q_fig6_critical_speed) match my reading of pp. 3-10.
