# Audit of secomb2004 (second reading, 2026-12-02)

Checked against the page images (pages 1-10); figures not read (left to the figure job).

## Values (data.yaml)

- Table 1, all 30 entries (`dom_*`, `nseg_*`, `lves_*`, `nsub_*`, `qtot_*`, `pin_*`, `h_*`, `npts_*`, `m0_tumor`, `m0_brain`, `da_*`), p. 8: digits, exponents (1.4 x 10^-6, 1.8 x 10^-7, 1.25 x 10^-6; 4.2, 6, 9.4 x 10^-10) and units agree with the page image. No change.
- `m0_crem_mild`, `m0_crem_moderate` (p. 8, text and Table 1 "4, 10"): agree. No change.
- `crem_domain_fraction` (p. 7 text and Table 1 footnote p. 8, "25%"): agrees. No change.
- `c0` (0.5), `alpha_eff` (3.1 x 10^-5), `hill_n` (3), `p50_rat` (38 mmHg), p. 7: agree. No change.
- `k_4um` (3 x 10^8, OCR "108" correctly read as 10^8) and `k_33um` (9.3 x 10^7), p. 8: agree. No change.
- Table 2, all 15 `hf_*` entries, p. 10: agree, including trailing zeros ("25.0", "10.0"). No change.
- `hf_tumor_pw_3_text`, `hf_tumor_inf_3_text` ("about 18%", "about 10%"), p. 8: agree. No change.

## Models

- `kernel_flux_fractions` (p. 3, Eqs. 12-14 and the centerline form in the text): F = 1/2 r0^2 (s^2 + r0^2)^(-3/2) and (4 pi r0)^(-1) k[K(k) - E(k)] with k^2 = (1 + s^2/4r0^2)^(-1) are coded as printed, in x = s/r0; scipy's ellipk/ellipe take m = k^2, which the code passes correctly. No change.
- `tissue_point_count` (p. 4, from words): n = Lx Ly Lz / h^3; a first-reader choice, not changed.
- `greens_network` (pp. 2-5, Eqs. 1-21): equation summary matches Eqs. 1-5, 7, 15-19 as printed (M = M0 P/(P0 + P), f = Q(HD C0 S + alpha_eff Pb), Hill form, Pv = Pb - K qv). Not runnable for the reasons given; agreed. No change.

## Printed results not compared

- Table 2 hypoxic fractions (p. 10): they come only from the network simulations, which need geometries not printed in the paper; they cannot be compared here. Agreed with the first reading; no addition.
- The "half" of the ring source's flux (p. 3, Eq. 13; Fig. 1 caption p. 4) is printed only as the fraction 1/2 and in words; the printed-value format takes no fractions, so it remains uncompared (existing `q_kernel_half`). No addition.
- Fig. 1 (p. 4) curves, e.g. the centerline peak r0 F(0) = 0.5: left to the figure job (`q_fig1_not_read`).
- Not recorded and feeding no model (no change): L = 0 for the cremaster domain (p. 6), the Fig. 3 slice heights 125, 50, 120 um (p. 9), the computing times (2 min, 15 min, p. 8), the fluorocrit of about 1% and the 50-cell minimum count (p. 6).

## Unstated inputs

- `added.yaml` is empty; the two runnable models need no unstated input. The unstated inputs of the network model (P0, K(d), hematocrits, geometries) are recorded in `q_network_not_runnable`. Agreed.

## Questions

- Added `q_hypoxic_threshold_inequality` (kind `reading`, pp. 6 and 10): the text defines hypoxia as PO2 "less than" the threshold, Table 2 prints "≤".
- Checked the arithmetic in `q_npts_tumor` (2436 cubes; 18 x 17 x 9 = 2754) and `q_npts_cremaster` (about 9778): correct.

## References and relations

- None of the 36 references is a record in the cardio corpus, so `relations.yaml` stays empty. Agreed.
