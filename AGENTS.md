# GW-Cosmology - Development guide

## Scope

Detector-independent cosmological stochastic gravitational-wave background models.

## Ownership and interface boundaries

Own physical cosmology, background spectra and parameter conventions independent of detector response, noise and statistical inference.

## Working on this repository

- Keep domain responsibilities and interface contracts explicit.
- Maintain documented units, parameter conventions, error handling and validation fixtures.
- Add tests for changed behavior and boundary conditions.
- For numerical changes, record reference comparisons and tolerances.
- For optimization changes, compare elapsed time, peak memory and numerical agreement.
- Keep dependency releases and contracts compatible with their documented versions.

## Development sequence

1. Select a task and checkpoint in [TODO.md](TODO.md); read its acceptance criteria in [DEV_PLAN.md](DEV_PLAN.md).
2. Define input/output contracts, units, supported domain, failure states and the smallest independent fixture before implementing behavior.
3. Keep optional backends independently installable. Compare scientifically meaningful outputs using an independently justified tolerance; record runtime and peak memory for performance changes.
4. Extend tests for normal, boundary and invalid cases. Distinguish contract fixtures from physical reference results. Update the matching task only when evidence exists.

## Domain priorities

- COS-01.1: Establish cosmological distances and time-redshift contracts.
- COS-01.2: Establish background quantity conversions.
- COS-02.1: Develop cosmic-string spectra.
- COS-02.2: Develop first-order phase-transition spectra.
- COS-02.3: Develop stellar-formation and metallicity interfaces.
- COS-03.1: Validate smooth spectral shapes and derivatives.

## Checks

```bash
python3 scripts/check_specification.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

See [requirements](SPECIFICATIONS.md), [architecture](ARCHITECTURE.md) and [validation](docs/VALIDATION.md).

## Native production and shared constants (architecture decision 2026-12-27)

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement the positive-frequency Omega/strain conversions and double-break evaluation in Rust, without changing model equations or float-range semantics. Preserve explicit H0, cosmological parameters and publication references.

Use a pinned GW-Constants catalog for production physical literals; do not replace independent reference tests, versioned historical inputs or adjustable model parameters. New numerical production work must include a native path and independent equivalence, resource and deployment checks. Existing Python implementations remain references until corresponding native gates pass.
