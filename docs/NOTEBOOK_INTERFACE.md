# Notebook interface

This page lists the GW-Cosmology interfaces that scientific notebooks can use, the evidence available for them and what remains unqualified. Notebooks call these functions; they do not reimplement them.

## Installation

GW-Cosmology has no published release. Pin a full commit SHA and record it with the notebook output:

```bash
git clone https://github.com/guillaumeboileaupro/GW-Cosmology.git && cd GW-Cosmology
git checkout <commit>
python -m pip install . ./native/python
```

The Python package has no dependency (Python 3.10 or later). `./native/python` builds the Rust extension `gw_cosmology_native` and needs a Rust toolchain. There is no silent fallback between them.

## Reproducible evidence

```bash
python -m gw_cosmology.spectral_evidence results/gw-cosmology
```

The command creates a new directory, prints the evidence and exits with status 1 if a check fails. It needs no network and less than one second. Without the Rust extension, add `--backend reference`; the native comparison is then absent. Nothing is random.

| File | Content |
| --- | --- |
| `evidence.json` | Configuration, software versions, check values with limits, file digests; schema `gw-cosmology/spectral-evidence/1` |
| `spectra.json` | For three parameter sets: `frequency_hz`, `omega`, `strain_psd_per_hz`, `characteristic_strain`, from 1e-3 to 1e3 times the peak frequency |

| Check | Limit | Meaning |
| --- | --- | --- |
| Direct model | 2e-12 relative | The logarithmic evaluation equals the product form of the double-break spectrum |
| Direct strain PSD | 2e-12 relative | S_h = 3 H0^2 Omega/(2 pi^2 f^3) |
| Characteristic strain, round trip | 2e-12 relative | h_c^2 = f S_h, and every conversion has a matching inverse |
| Peak slope | 1e-6 | The logarithmic slope is zero at the declared peak |
| Asymptotic slopes | 1e-6 | The slopes are 9 below and -4 above the peak |
| Native reference | 2e-12 relative | Rust and Python agree for the model and the strain PSD |

Repeated runs in the same environment give identical files. Other library or CPU versions can change the last digits, so compare values with tolerances and digests only within one environment.

## Supported interfaces

| Interface | Input | Output |
| --- | --- | --- |
| `spectra.phase_transition_omega`, `phase_transition_log_omega` | Frequency and peak in Hz, peak Omega, break ratio, intermediate slope | Omega or its natural logarithm |
| `spectra.omega_to_strain_psd`, `strain_psd_to_omega` | Frequency in Hz, value, H0 in s^-1 | One-sided S_h in Hz^-1, or Omega |
| `spectra.omega_to_characteristic_strain`, `characteristic_strain_to_omega` | The same | Dimensionless h_c, or Omega |
| `spectra.strain_psd_to_characteristic_strain`, `characteristic_strain_to_strain_psd` | Frequency in Hz and value | h_c = sqrt(f S_h), or S_h |
| `gw_cosmology_native.phase_transition_spectrum` | Frequency list, model parameters, H0, workers | List of (Omega, S_h) |

Conventions: Omega is the dimensionless energy density per ln(f). S_h is one-sided and summed over sky and both polarizations; it is not a detector PSD. H0 is always an explicit argument in s^-1: 67.4 km/s/Mpc is about 2.18e-18 s^-1. The model accepts positive frequencies, a break ratio in (0, 1], an intermediate slope b between -4 and 9, and requires m > 0 and b + 4 - m > 0, with m = (9 r^4 + b)/(1 + r^4). Other input raises `ValueError`.

## Qualification status and blockers

The evidence level is **numerical fixture**. The double-break spectrum is a phenomenological shape. The parameter sets are illustrative, not predictions or fits. All content is generated under GPL-3.0-only; no external data are used.

| Open item | Consequence for notebooks |
| --- | --- |
| COS-02.2, phase-transition physics | Peak and amplitude do not follow from a temperature, strength or bubble size |
| COS-02.1, cosmic strings | No cosmic-string spectrum is available |
| COS-01.1, distances and times | No redshift, distance or expansion history is provided |
| COS-05, packaging | Pin commits; no wheel is published |
