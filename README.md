# GW-Cosmology

Detector-independent cosmological stochastic gravitational-wave background models.

## Scope

Documented spectral models with physical parameters, units, admissible ranges and reference spectra.

## Development status

A detector-independent reference evaluates the phase-transition double-break Omega spectrum in log space and converts total one-sided strain PSD to and from Omega.

## Technology

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Implement the positive-frequency Omega/strain conversions and double-break evaluation in Rust, without changing model equations or float-range semantics. Preserve explicit H0, cosmological parameters and publication references.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |

## Development

```bash
python3 scripts/check_specification.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

- [Requirements](SPECIFICATIONS.md)
- [Architecture](ARCHITECTURE.md)
- [Development plan](DEV_PLAN.md)
- [Tasks](TODO.md)
- [Validation](docs/VALIDATION.md)
- [User workflows](docs/USER_EXPERIENCE.md)
- [Notebook interface](docs/NOTEBOOK_INTERFACE.md)

## Licence

GPL-3.0-only. See [LICENSE](LICENSE).

### Native Rust cosmological spectrum

`cargo test --manifest-path native/rust/Cargo.toml` builds an independent Rust model. Install `python -m pip install ./native/python` to call `gw_cosmology_native.phase_transition_spectrum(frequencies, peak_hz, omega_peak, break_ratio, intermediate_slope, hubble_s_inv, workers)`. Returned pairs retain Omega and total one-sided strain; the independent Python scalar expressions remain scientific references. No new microphysical model is implied.
