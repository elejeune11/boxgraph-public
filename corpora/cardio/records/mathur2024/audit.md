# Audit of mathur2024 (second reading)

Checked against the page images: Table 1 (p. 3), the segmentation levels (p. 3), Eqs 1-7 (pp. 5-6),
Eq 8 and the RMS edge length (p. 6), Eq 9 (p. 10), the r values (p. 9 caption, p. 10 text).

## Changes

- `D_tissue` (p. 3): added `from_source: ref-15`; Table 1 cites [15,16] for it and the first reading
  gave no source. Note says both references.
- `KM` (p. 3): added `from_source: ref-14`; Table 1 cites [14,16]. Note says both references.

## Confirmed, no change

- `D_vessel` 3 x 10^-9 m2/s, `D_tissue` 2 x 10^-9 m2/s, `P_vessel` 2.75 x 10^-14 mol/(m2 s), `Rmax`
  0.06 x 10^-12 mol/(m3 s), `KM` 1 x 10^-3 mol/m3 (p. 3): digits, signs and exponents match the image.
- `gray_levels_N3` [0, 0.5, 1], `gray_levels_N4` [0, 0.33, 0.66, 1] (p. 3): as printed.
- `element_quality_eq8` (p. 6): factor 4 sqrt(3)/3, A over ||Edge_RMS||^2, RMS = sqrt((a2+b2+c2)/3): as printed.
- `angiomt_fem` equation text (pp. 5-6, 10): Eqs 2-7 and 9 as printed, including the positive R in Eq 9
  (already q_eq9_sign).
- `r_constant` 0.359 (p. 10, also p. 9), `r_nonlinear` 0.597 (p. 9): as printed.

## Added questions

- `q_islet_rate_unstated` (p. 12): Fig 5C uses an islet-specific rate not printed.
- `q_inlet_edges` (p. 11): Connectivity uses a single left inlet, unlike the left+right inlets of p. 6.
- `q_fig_printed_stats` (pp. 4, 6, 9, 10): numbers printed inside Fig 1G and Fig 3D are not in the
  record; left to the figure job, with the claims they could check.

## Disagreements / remarks (no change)

- The batch asks to name relations to pandian2025 and secomb2004. The paper cites neither, so an empty
  `relations.yaml` follows the rule (stated relations only); the first reader's notes already name the
  links (no convection vs pandian2025; Michaelis-Menten consumption as in secomb2004). Agreed.
- The source notes say the code is not attached; the paper's Data Availability (p. 1) points to a
  GitHub repository with code and a minimal dataset. Not attached here, so the judgement stands.
