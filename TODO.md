# GW-Cosmology - Backlog

- [ ] **COS-01 - Define stochastic spectrum contracts**: Specify frequency axes, spectral quantities, transfer conventions and cosmological parameter metadata.
- [ ] **COS-02 - Develop cosmological spectral model families**: Implement models for documented physical mechanisms, with explicit assumptions and verified reference equations.
- [ ] **COS-03 - Validate spectral conventions**: Test normalization, units, limiting cases, parameter boundaries and numerical integration.
- [ ] **COS-04 - Expose numerical model APIs**: Provide vectorized evaluation, optional compiled acceleration and reproducible parameter sweeps.
- [ ] **COS-05 - Release cosmological model packages**: Deliver independent examples, CLI, wheel and Conda qualification.

## Implementation checkpoints

Complete these checkpoints within their parent tasks; keep the parent open until its acceptance checks are satisfied.

- [ ] **COS-01.1 - Establish cosmological distances and time-redshift contracts**: Specify expansion history, Hubble parameter and distance definitions, with unit tests for inverse relations and valid domains.
- [ ] **COS-01.2 - Establish background quantity conversions**: Define Omega_GW, characteristic strain and strain PSD conventions with explicit Hubble parameter and one-sidedness; check analytical round trips.
- [ ] **COS-02.1 - Develop cosmic-string spectra**: Choose documented network models, implement parameterized spectral integration and stable interpolation, then compare computed spectra with an independently identified reference; no embedded reference tables as predictions.
- [ ] **COS-02.2 - Develop first-order phase-transition spectra**: Implement independently sourced physical and phenomenological spectral families. Check peak normalization, asymptotic slopes, admissible parameter regions and convergence.
- [ ] **COS-02.3 - Develop stellar-formation and metallicity interfaces**: Provide redshift/time-dependent rate models and metallicity distributions using cited definitions; separate astrophysical assumptions from cosmological expansion.
- [ ] **COS-03.1 - Validate smooth spectral shapes and derivatives**: Check break normalization, logarithmic stability, asymptotic slopes and finite-difference derivatives across valid parameter ranges.

## Current spectral research implementation

- A detector-independent reference evaluates the phase-transition double-break Omega spectrum in log space and converts total one-sided strain PSD to and from Omega. See [validation](docs/VALIDATION.md). Further acceptance criteria remain open.

- COS-01.2: Omega_GW, characteristic strain and one-sided total strain PSD conversions are implemented in Python, Rust and the PyO3 binding with a caller-supplied Hubble parameter. Close the checkpoint after the Linux CI jobs pass.

## Observation and spectral qualification checkpoints

- [ ] Verify the exact stochastic strain PSD convention and conversion from Omega_GW with a declared Hubble constant and polarization normalization. Test a power-law and one explicitly sourced phase-transition model separately before summing components.
- [ ] Require each detector adapter to apply its own response/CSD normalization; compare the zero-signal case, linear mixture closure and round-trip strain/Omega calculations.

## Next integrated scientific milestones (2026-12-29)

- [ ] **COS-01.3**: Publish a detector-neutral total one-sided strain/Omega provenance contract with explicit H0, cosmology and polarization content. Independently compare projection through ET-Instrument's long-wavelength isotropic covariance and future LISA sky-averaged response; no detector normalization inside physical spectra.
- [ ] **COS-02.4**: When extending cosmic-string and phase-transition families, propagate model version, parameter domain, numerical integration tolerance and spectral support to GW-Core metadata; verify derivatives and asymptotic/zero-amplitude limits before combining with astrophysical components.

## Native-first architecture correction

- [ ] **Native production gate**: Implement the positive-frequency Omega/strain conversions and double-break evaluation in Rust, without changing model equations or float-range semantics. Preserve explicit H0, cosmological parameters and publication references. Record owned native API, shared data schema, independent scientific parity, Linux build, parallel CPU and bounded-memory measurements. Qualify CUDA/ROCm and distributed execution by workload; do not close this gate on documentation or Python-only tests.
- [ ] **Constants and configuration gate**: Audit all physical literals and consume versioned GW-Constants where applicable; retain explicit configuration, reference fixtures and historical parameter sets; test unit and binary64 parity.

- [ ] **Native double-break gate**: Rust double-break Omega and total-strain kernels, positive frequency grid, independent CPU workers and PyO3 binding implemented; require CI parity with Python model and measure resource scaling before production rollout. H0 remains caller supplied.
