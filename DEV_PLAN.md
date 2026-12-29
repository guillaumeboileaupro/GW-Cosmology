# GW-Cosmology - Development plan

## 1. COS-01 - Define stochastic spectrum contracts

Specify frequency axes, spectral quantities, transfer conventions and cosmological parameter metadata.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 2. COS-02 - Develop cosmological spectral model families

Implement models for documented physical mechanisms, with explicit assumptions and verified reference equations.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 3. COS-03 - Validate spectral conventions

Test normalization, units, limiting cases, parameter boundaries and numerical integration.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 4. COS-04 - Expose numerical model APIs

Provide vectorized evaluation, optional compiled acceleration and reproducible parameter sweeps.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 5. COS-05 - Release cosmological model packages

Deliver independent examples, CLI, wheel and Conda qualification.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## Release sequence

1. Qualify the initial interface and independent synthetic fixtures.
2. Implement the domain-specific functionality and compare against documented references.
3. Integrate compatible dependency releases with contract tests.
4. Qualify Linux distribution artifacts and document limitations.

## Implementation sequence and acceptance

Own physical cosmology, background spectra and parameter conventions independent of detector response, noise and statistical inference.

Start with contracts and independently runnable synthetic fixtures. Implement model families in isolation; integrate only compatible interfaces. Run scientific reference comparisons separately from software checks.

| Checkpoint | Parent | Work | Acceptance evidence |
| --- | --- | --- | --- |
| COS-01.1 | COS-01 | Establish cosmological distances and time-redshift contracts | Specify expansion history, Hubble parameter and distance definitions, with unit tests for inverse relations and valid domains. |
| COS-01.2 | COS-01 | Establish background quantity conversions | Define Omega_GW, characteristic strain and strain PSD conventions with explicit Hubble parameter and one-sidedness; check analytical round trips. |
| COS-02.1 | COS-02 | Develop cosmic-string spectra | Choose documented network models, implement parameterized spectral integration and stable interpolation, then compare computed spectra with an independently identified reference; no embedded reference tables as predictions. |
| COS-02.2 | COS-02 | Develop first-order phase-transition spectra | Implement independently sourced physical and phenomenological spectral families. Check peak normalization, asymptotic slopes, admissible parameter regions and convergence. |
| COS-02.3 | COS-02 | Develop stellar-formation and metallicity interfaces | Provide redshift/time-dependent rate models and metallicity distributions using cited definitions; separate astrophysical assumptions from cosmological expansion. |
| COS-03.1 | COS-03 | Validate smooth spectral shapes and derivatives | Check break normalization, logarithmic stability, asymptotic slopes and finite-difference derivatives across valid parameter ranges. |

Record the exact test command, input/model versions, expected quantities and tolerance rationale in the validation documentation. Mark a checkpoint complete only when its required evidence exists.

## Native production gate

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement the positive-frequency Omega/strain conversions and double-break evaluation in Rust, without changing model equations or float-range semantics. Preserve explicit H0, cosmological parameters and publication references.

1. Inventory validated reference kernels and boundary contracts.
2. Implement independent Rust production libraries and C++ scientific/GPU kernels by demonstrated need; expose safe PyO3/pybind11 adapters.
3. Compare against Python/reference physics using versioned constants, data, seeds and tolerances.
4. Measure parallel scaling, memory, deterministic CPU behavior and supported GPU/HPC execution through GW-Compute; preserve Linux-only qualification.

Python-only implementation is not production completion.
