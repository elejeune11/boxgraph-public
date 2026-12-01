# Audit of barcelona2024 (second reading, 2026-11-26)

A second reading of the record against the page images (no figure renders; the figure readings are left to
the figure job). No transcription errors were found, so no datum or model was changed.

## Values checked (no change)

- `nm`, `nRGD`, `Fm`, `vu`, `dint`, `dintmax`, `kontRGD` (1x10^-4 um^2/s), `koffRGD` (0.5), `Fthreshold`
  (90 pN), `dadd`, `nHAVDI_0/75/750` ("0-75-750", Adjusted), `dcad` (300/um^2, Adjusted), `kontHAVDI`
  (3.3x10^-4 um^2/s, origin 4 = ref. S4), `koffHAVDI` (188, origin 2 = ref. S2): p. 30, Supplementary Table 1,
  checked digit by digit, exponent and unit against the page image; the origin superscripts match the SI
  reference list (p. 36). Correct.
- `mu_DOPC` (1 x 10^-6 Pa s m), `mu_DPPC` (1 x 10^-4, no unit printed), `rgd_spacing` (44 nm): p. 2, checked
  against the image. Correct.
- `mu_high_model` (10^-3 N s/m): Fig. 3 caption p. 7 (also Fig. 4 caption p. 9). Correct.
- `printed_page` of p. 30 is given as "SI 18"; the page itself shows only "18" (the SI restarts its numbering).
  Harmless and consistent with `source.yaml`'s page map; not changed.

## Models checked (no change)

- `clutch_force_balance`: p. 28, Fsub = vu / (1/(neng mu) + vu/(nm Fm)), v = vu (1 - Fsub/(nm Fm)),
  Fsub = neng v mu, as printed. Code and unit conversions checked (force per clutch at neng = 1,
  mu = 10^-3 N s/m: 71 pN).
- `clutch_competition_viscous`: kon = kont d (p. 27, Eq. 1), the corrected on-rates with the printed
  denominator "nRGD + NHAVDI" (p. 29), the reinforcement rule by the maximum force before unbinding, kept within
  [dint, dmax] (pp. 28-29), 5 ms step and 10000 s (pp. 28-29): the code follows the note.
- `clutch_competition_cumulative_koff`: a second reading of the koffHAVDI row, kept beside the literal one with
  `q_koffH_reading`. Agreed; not changed.

## Unstated inputs

- `koff_a_added` ... `koff_d_added` (p. 30, ref. S3 curve not printed): basis given; no per-coefficient
  alternatives (validator warning). The reader's reason holds: the only alternative fit in andreu2021_code is a
  joint set of four coefficients, and mixing them one at a time gives curves no one fitted. The alternative and
  its effect are recorded in `q_catch_curve`. Agreed; not changed.
- `n_engaged_one`: a probe value for `q_no_reinforcement`, not an input of a printed result. Agreed.

## Printed results not compared

- `rgd_spacing` (p. 2): its particle density n is not printed (`q_rgd_spacing`); it stays uncompared. The
  "150" and "74 nm" on p. 2 are other studies' spacings, not results of this paper; not recorded.
- No other numeric model result is printed: the main-text model claims (pp. 5, 7) are qualitative and the
  plotted ones are already compared.

## Added questions

- `q_audit_adhesion_vs_bennett` (reading, p. 27): the bennett2018 record now has a model
  (`viscous_clutch_sim`) whose adhesion output is dint alone, while this record uses dint x bound fraction;
  without reinforcement a dint-only output would be flat. Its reinforcement rule is also worded differently.
- `q_audit_va_symbol` (reading, p. 29): the undefined symbol "va" in the note, and the duplicated paragraph on
  p. 27.

## For the cross-paper job

- `relations.yaml` is empty, with a comment that bennett2018 has no model. It now has `viscous_clutch_sim`
  (reconstructed). The paper states the relation (p. 27, "we employed the same computational clutch model
  described previously1, with the same parameters"; "The only modifications were the consideration of both RGD
  and HAVDI ligands"): `clutch_competition_viscous` with nHAVDI = 0 should reduce to it. Left to the relation
  job, which also has to map the different quantity ids (`actin_retrograde_flow` here, `actin_flow_speed`
  there) and the adhesion outputs (above).
