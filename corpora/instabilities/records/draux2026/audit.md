# Audit of draux2026 (second reading, 2026-12-16)

Pages 1-6 of the preprint were read against the record from the page images.

## Values (data.yaml)
- Every printed value matches its page image; no transcription error was found:
  E_PDMS ≃ 1 MPa, E_PET ≃ 5 GPa (p. 1); rho_oil 970 kg/m^3, h_PET_fig1e 3 um, R_PET_fig1e 63 mm,
  h_PDMS_fig1e 50 um, L_PDMS_fig1e 39 mm, h_PDMS_fig1f 50 um, mu_fig1f 30 Pa s, lamS_fig1f ≃ 7 mm (p. 2);
  Fbar_2..Fbar_5 (p. 3); nu_fig3b 0.5 (p. 4); E_lava 100 GPa, nu_lava 0.3, rho_lava 3000 kg/m^3,
  L_lava 10 m, H_lava 1 m, theta_lava 5 deg, lam0_lava 0.1 m, h_lava ≃ 1.4 mm, lamS_lava "close to 1 m",
  VVc_lava ≃ 2500, lam0bar_lava ≃ 0.1 (p. 5). No changes.

## Models
- growth_rate_fig2 (p. 3): matches the Fig. 2 caption form, and it follows from Eq. 5 with kS^4 = rho g/B. No change.
- initial_wavelength_eq9, initial_wavelength_rect (p. 3): match Eq. 9, including Vc = rho g L h^2/(mu lambda_S); its equality with (3/pi) B kS^3 Delta_c/mu checks with the printed Delta_c. No change.
- initial_wavelength_eq10 (p. 3): matches Eq. 10. No change.
- initial_wavelength_circ (p. 3): matches the right-hand form of Eq. 11 (sqrt(3)/(2^(4/3) pi^(5/3)), exponent 1/12). No change.
- coarsening_eq14, coarsening_eq14_dim (p. 4): match Eq. 14. It follows from k = (3Bt/mu)^(-1/3) and B = E h^3/12(1 - nu^2). No change.
- lava_crust_eq15 (p. 5): matches Eq. 15. It follows from Eq. 10 with V = H^2 rho g sin(theta)/(2 mu). No change.
- static_wavelength (p. 1): matches lambda_S = 2 pi (B/rho g)^(1/4). No change.

## Coverage, added inputs, questions
- Every numeric result the paper prints from its models is compared: Fig. 2, Fig. 3(a,b) curves, lambda_S of Fig. 1(f), and the four lava numbers.
- added.yaml (g, nu_PDMS_added, nu_PET_added): each has a basis and real alternatives. No disagreement.
- Added question q_fig2_k0_sigma0_marks (p. 3, reading): the k-bar_0 and sigma-bar_0 marks for F-bar = 3 in Fig. 2 come from Eqs. 6-7 but are only plotted, so they are not compared yet.
