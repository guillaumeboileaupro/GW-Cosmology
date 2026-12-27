# Validation

A detector-independent reference evaluates the phase-transition double-break Omega spectrum in log space and converts total one-sided strain PSD to and from Omega.

| Qualification | Evidence |
| --- | --- |
| Contract tests | Valid and invalid inputs, units, dimensions and schema compatibility. |
| Numerical checks | Explicit reference equations or calculations, independent fixtures and tolerances. |
| Integration | Versioned dependencies and reproducible end-to-end examples. |
| Performance | Input size, CPU/GPU model, wall time, peak memory, precision and scaling. |
| Release | Linux installation, artifact integrity and documented limitations. |

## Domain-specific checks

- COS-01: Specify frequency axes, spectral quantities, transfer conventions and cosmological parameter metadata.
- COS-02: Implement models for documented physical mechanisms, with explicit assumptions and verified reference equations.
- COS-03: Test normalization, units, limiting cases, parameter boundaries and numerical integration.
- COS-04: Provide vectorized evaluation, optional compiled acceleration and reproducible parameter sweeps.
- COS-05: Deliver independent examples, CLI, wheel and Conda qualification.

Scientific results and performance targets are not established by documentation or contract tests alone.

## Spectral research reference

- COS-01.2 / COS-02.2 / COS-03.1: tests compare the double-break expression with direct evaluation, normalization at the peak, logarithmic derivative, low-frequency slope +9, high-frequency slope -4 and PSD/Omega round trips. Hubble parameter is in s^-1 and is not hardcoded.
- References: [Boileau et al., JCAP 02 (2023) 056](https://doi.org/10.1088/1475-7516/2023/02/056); [LISA France 2023 presentation](https://indico.in2p3.fr/event/30756/contributions/131474/attachments/81259/119646/06%20-%20G_Boileau_LISA_France_23.pdf#page=37); [Romano and Cornish, 2017, Eq. 2.18](https://doi.org/10.1007/s41114-017-0004-1).
- No microphysical sound-shell calculation, cosmic-string spectrum, expansion-history integration or sensitivity result has been qualified. Reference study for cosmic strings: [Phys. Rev. D 105, 023510](https://doi.org/10.1103/PhysRevD.105.023510).
