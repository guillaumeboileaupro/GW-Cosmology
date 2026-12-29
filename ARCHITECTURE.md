# GW-Cosmology - Architecture

## Responsibilities

Detector-independent cosmological stochastic gravitational-wave background models.

Documented spectral models with physical parameters, units, admissible ranges and reference spectra.

## Component boundary

Own physical cosmology, background spectra and parameter conventions independent of detector response, noise and statistical inference.

The scientific or technical implementation owns its domain contracts and exposes tested interfaces. Data formats may vary by workload but shared schema versions, units, axes and provenance remain explicit. Native implementations use stable data interfaces and are independently validated. Release dependencies are versioned only when compatible artifacts exist; the initial integration contracts do not imply that dependencies have already been released.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |

```mermaid
flowchart TD
  USER[User workflow] --> API[Public or local interface]
  API --> IMPL[GW-Cosmology implementation]
  IMPL --> OUT[GW-Cosmology results and diagnostics]
  IMPL --> DEP0[GW-Core]

```

## Execution

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement the positive-frequency Omega/strain conversions and double-break evaluation in Rust, without changing model equations or float-range semantics. Preserve explicit H0, cosmological parameters and publication references.

## Versioning

- Independent semantic-versioned releases.
- Version constraints and schema compatibility tests before adding runtime dependencies.
- Native bindings are optional until their platform builds and numerical checks pass.
- No circular dependency between implementation packages.


## Shared physical constants

Consume [GW-Constants](https://github.com/guillaumeboileaupro/GW-Constants) at a pinned compatible catalog version when physical or detector reference values are needed. Do not introduce local duplicates. Keep explicit model parameters, actual orbits, and historical reproduction fixtures distinct from the universal catalog.

The independent `native/rust` crate evaluates the detector-independent double-break model and strain conversions, with frequency-parallel CPU execution. `native/python` exposes the explicit PyO3 interface; no silent Python fallback. The Hubble parameter and model parameters remain caller inputs.
