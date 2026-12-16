# Audit of javili2019

Second, independent reading against the page images (pp. 5, 8-11, 13-18, 23).

## Checked, no change needed

- `data.yaml`: `nu3d_incompressible` (p. 11, "0.5"), `Ef_Es_validity` (p. 14, "Ef/Es > 10"), `K_strain_incompressible_printed` (p. 10, Eq. 41, "2 mu_s k"), `nu2d_incompressible_printed` (p. 11, "1"), `deficit_incompressible_printed` (p. 11, "20%"), `dg_rel_printed` (p. 15, "less than 2%"): digits, units and pages match the images; no exponents in the paper's numbers.
- Models checked against the printed equations: `allen_fields_eq9_11` (Eqs. 8-11, p. 5, including the factor -2 of the printed shear stress), `allen_stiffness_eq12` (p. 5), `current_fields_table1` (Table 1 and the Fig. 3 stress, p. 8; the sign conversion Cc = -iC holds for every field of Table 1, including the strains and sigma_xixi not output), `keff_plane_strain_eq38`, `keff_plane_stress_eq39`, `keff_compressible_limit_eq40`, `keff_incompressible_strain_eq41`, `keff_incompressible_stress_eq41` (p. 10), `keff_E_nu_eq42` and `keff_table2_3d` (Table 2, p. 11), `film_stress_min_eq45`, `wrinkling_eq46_47`, `wrinkling_table3_conditions` (Table 3 and Eqs. 45-47, pp. 13-14). All are as printed. The Table 2 mappings in `rel_strain_same_as_eq42` and `rel_stress_same_as_eq42` match p. 11.
- `allen_fields_shear_corrected`: the evidence for the factor-2 correction checks out (2 mu_s eps_xieta from Eq. 11 is half the printed Eq. 9 shear stress).
- `added.yaml`: `nu_f3d_added` and `Ef_Es_high_added` have a basis and alternatives that could change the verdict.
- No printed numerical result produced by a model is left uncompared: the only other numbers in the text are Fig. 3's parameters (mu_s = 10, lambda_s = 100, C = 0.15, p. 8, used only for a colour map whose k is unstated) and the Fig. 9 panel labels, already explained in `source.yaml` notes and `q_fe_not_rerun`.

## Changes

- Added relation `rel_note1_plane_stress_eq39` (p. 18, Note 1): the paper states that the plane-stress results follow from the plane-strain ones by replacing lambda_s with mu_s lambda_s/[2 mu_s + lambda_s]; tested between `keff_plane_strain_eq38` and `keff_plane_stress_eq39` with the substitution as printed.
- Added question `q_note1_plane_stress_substitution` (possible_error, p. 18): the printed substitution gives a 3/2 limit, not Eq. 39's 8/5; the usual 2 mu_s lambda_s/[2 mu_s + lambda_s] gives Eq. 39 exactly, so Note 1 seems to have lost a factor 2.
- Added question `q_eq58_shear_strain_sign` (possible_error, p. 23): Eq. 58's surface shear strain has the opposite sign of Eq. 54/57's surface shear stress divided by 2 mu_s.

## Disagreements (no change made)

- `Ef_Es_validity` (p. 14) is printed as a bound ("Ef/Es > 10") but entered as "10" so it can feed `run_table3_Ef10`; the note says so. A judgement of the first reader, left as is.
