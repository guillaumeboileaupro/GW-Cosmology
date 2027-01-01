# SPDX-License-Identifier: GPL-3.0-only
"""Deterministic cosmological background spectra with machine-readable evidence.

    python -m gw_cosmology.spectral_evidence OUTPUT_DIRECTORY [--backend reference]

A synthetic numerical fixture for notebooks. The model parameters are
illustrative; they are not a prediction, a fit or a measured background.
"""
import argparse
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from math import log, pi
from pathlib import Path
import platform

from .spectra import (characteristic_strain_to_omega, omega_to_characteristic_strain,
                      omega_to_strain_psd, phase_transition_log_omega, phase_transition_omega,
                      strain_psd_to_characteristic_strain, strain_psd_to_omega)

SCHEMA = "gw-cosmology/spectral-evidence/1"
HUBBLE_S_INV = 2.2e-18
# (name, peak in Hz, peak Omega, break ratio, intermediate slope)
MODELS = (("millihertz", 3e-3, 1e-10, .3, 1.), ("millihertz_wide", 2e-3, 3e-11, .1, 2.),
          ("decahertz", 30., 1e-9, .7, 1.))
POINTS_PER_DECADE, DECADES = 20, 3  # on each side of the peak
# Acceptance limits, chosen before evaluation: binary64 evaluation through
# logarithms, and truncation of finite differences and asymptotic limits.
ROUNDOFF, SLOPE = 2e-12, 1e-6


def _direct_omega(x, peak, r, b):
    """Product form of the double-break model, without logarithms."""
    r4 = r**4
    m = (9*r4+b)/(1+r4)
    return (peak*x**9*((1+r4)/(r4+x**4))**((9-b)/4)
            * ((b+4)/(b+4-m+m*x*x))**((b+4)/2))


def _slope(model, x):
    """Central difference of ln(Omega) with respect to ln(f)."""
    _, peak, omega, r, b = model
    h = 1e-4
    upper, lower = (phase_transition_log_omega(peak*x*2.718281828459045**s, peak, omega, r, b)
                    for s in (h, -h))
    return (upper-lower)/(2*h)


def build(backend: str = "rust"):
    """Return (content by file name, evidence dictionary)."""
    if backend not in ("rust", "reference"):
        raise ValueError("backend must be rust or reference")
    if backend == "rust":
        from gw_cosmology_native import phase_transition_spectrum
    errors = {name: 0. for name in (
        "direct_model", "direct_strain_psd", "characteristic_strain", "round_trip")}
    native = peak_slope = tail_slope = 0.
    spectra = {}
    for model in MODELS:
        name, peak, omega_peak, r, b = model
        x = [10**(i/POINTS_PER_DECADE) for i in range(-DECADES*POINTS_PER_DECADE,
                                                     DECADES*POINTS_PER_DECADE+1)]
        f = [peak*v for v in x]
        omega = [phase_transition_omega(v, peak, omega_peak, r, b) for v in f]
        psd = [omega_to_strain_psd(v, o, HUBBLE_S_INV) for v, o in zip(f, omega)]
        if backend == "rust":
            rows = phase_transition_spectrum(f, peak, omega_peak, r, b, HUBBLE_S_INV, 1)
            for (o, s), o_ref, s_ref in zip(rows, omega, psd):
                native = max(native, abs(o/o_ref-1), abs(s/s_ref-1))
            omega, psd = ([row[i] for row in rows] for i in (0, 1))
        strain = [omega_to_characteristic_strain(v, o, HUBBLE_S_INV) for v, o in zip(f, omega)]
        for v, o, s, h in zip(f, omega, psd, strain):
            expected = {
                "direct_model": o/_direct_omega(v/peak, omega_peak, r, b),
                "direct_strain_psd": s/(3*HUBBLE_S_INV**2*o/(2*pi**2*v**3)),
                "characteristic_strain": h*h/(v*s)}
            for key, ratio in expected.items():
                errors[key] = max(errors[key], abs(ratio-1))
            errors["round_trip"] = max(
                errors["round_trip"], abs(strain_psd_to_omega(v, s, HUBBLE_S_INV)/o-1),
                abs(characteristic_strain_to_omega(v, h, HUBBLE_S_INV)/o-1),
                abs(strain_psd_to_characteristic_strain(v, s)/h-1))
        peak_slope = max(peak_slope, abs(_slope(model, 1.)))
        tail_slope = max(tail_slope, abs(_slope(model, 1e-5)-9), abs(_slope(model, 1e5)+4))
        spectra[name] = {"frequency_hz": f, "omega": omega, "strain_psd_per_hz": psd,
                         "characteristic_strain": strain}
    checks = {f"{key}_error": (value, ROUNDOFF) for key, value in errors.items()}
    checks["peak_slope_error"] = (peak_slope, SLOPE)
    checks["asymptotic_slope_error"] = (tail_slope, SLOPE)
    if backend == "rust":
        checks["native_reference_error"] = (native, ROUNDOFF)
    config = {"backend": backend, "hubble_s_inv": HUBBLE_S_INV,
              "points_per_decade": POINTS_PER_DECADE, "decades_each_side": DECADES,
              "models": [dict(zip(("name", "peak_hz", "omega_peak", "break_ratio",
                                   "intermediate_slope"), m)) for m in MODELS]}
    measurements = {"log10_omega_range": {
        name: [log(min(s["omega"]))/log(10), log(max(s["omega"]))/log(10)]
        for name, s in spectra.items()}}
    return {"spectra.json": spectra}, _evidence(config, checks, measurements)


def _version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return "not installed"


def _evidence(config, checks, measurements):
    evidence = {
        "schema": SCHEMA, "qualification": "numerical fixture", "configuration": config,
        "configuration_sha256": hashlib.sha256(
            json.dumps(config, sort_keys=True).encode()).hexdigest(),
        "environment": {**{name: _version(name) for name in ("gw-cosmology", "gw-cosmology-native")},
                        "python": platform.python_version(), "machine": platform.machine()},
        "checks": {name: {"value": value, "limit": limit, "passed": bool(value <= limit)}
                   for name, (value, limit) in checks.items()},
        "measurements": measurements,
    }
    evidence["passed"] = all(c["passed"] for c in evidence["checks"].values())
    return evidence


def write(directory: Path, backend: str = "rust") -> dict:
    """Write into a new directory; an existing one is never modified."""
    files, evidence = build(backend)
    directory = Path(directory)
    directory.mkdir(parents=True)
    evidence["files_sha256"] = {}
    for name, content in files.items():
        (directory/name).write_text(
            json.dumps(content, indent=1, allow_nan=False)+"\n", encoding="ascii")
        evidence["files_sha256"][name] = hashlib.sha256((directory/name).read_bytes()).hexdigest()
    (directory/"evidence.json").write_text(
        json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False)+"\n", encoding="ascii")
    return evidence


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--backend", choices=("rust", "reference"), default="rust")
    args = parser.parse_args(argv)
    evidence = write(args.directory, args.backend)
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
