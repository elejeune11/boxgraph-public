# Audit of li2000

Second reading against the page images (PDF pages 1-8). No figure was rendered or read.

## Checked, no change

- `f_table1`, `tau_ratio_table1`, `p_ratio_table1` (p. 6, Table 1): all 30 values match the page image (digits, trailing zeros, column order beta = 2 to 20 deg).
- `f_table2`, `tau_ratio_table2`, `p_ratio_table2` (p. 6, Table 2): all 30 values match the page image (m = 0.2 to 2.0).
- `tau_cr_ss` = 9.8696 and `tau_cr_cl` = 39.478 (p. 6): match the image.
- `lambda_ss` = 120 and `lambda_cl` = 160 (p. 5, also in the table captions on p. 6): match.
- `postbuckling_ss`, `postbuckling_clamped` (p. 3, Eqs. 8-12; p. 4, Eq. 16; p. 5, Eqs. 23-24): the code's right-hand side, R, the boundary conditions, f = W(1/2) and delta = 2S(1/2) - 1 are as printed, signs included.
- `critical_linear` (p. 5, Section 3): pi^2 and 4 pi^2 are consistent with the printed "≈ pi^2" and "≈ 4 pi^2" (p. 6).
- Every printed result the paper produces with its models (Tables 1 and 2, both critical values) is already compared. The only other numbers are the tau labels of Fig. 2 and the curves of Figs. 2-6, left to the figure job (see `figures.md`).
- `added.yaml` is empty; the only unstated numerical choice (solver tolerance) is recorded as the question `q_rtol` and in the run notes. Agreed.
- `q_f_offset`, `q_f_units`: agreed with the first reader's reading of the "f x 10^-2" header.

## Added

- `q_fig2b_tau_labels` (p. 6, Fig. 2(b)), kind `possible_error`: the clamped-rod labels tau = 80.02 and 417.2 do not match Table 2 (65.39 at m = 0.4, 471.6 at m = 1.6); 80.02/39.478 = 2.027 equals the Table 2 f value at m = 0.4, and 417.2 looks like a transposition of 471.6. Only 203.7 (m = 1.0) matches. `figures.md` says only that 203.7 matches the table, without flagging the other two.

## Corrections

- None: no transcription error was found.
