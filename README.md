# GW-Cosmology

Detector-independent cosmological stochastic gravitational-wave background models.

## Scope

Documented spectral models with physical parameters, units, admissible ranges and reference spectra.

## Development status

A detector-independent reference evaluates the phase-transition double-break Omega spectrum in log space and converts total one-sided strain PSD to and from Omega.

## Technology

Python; optional native kernels. Linux is the target platform. Software releases are distributed through GitHub Releases and applicable Python and Conda package channels.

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

## Licence

GPL-3.0-only. See [LICENSE](LICENSE).
