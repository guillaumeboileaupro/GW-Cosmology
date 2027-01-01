# SPDX-License-Identifier: GPL-3.0-only
"""Dimensionless stochastic background spectra and strain conventions."""
from math import exp, isfinite, log, log1p, pi


def _positive(value: float, name: str) -> float:
    if not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be positive and finite")
    return value


def _log_sum(a: float, b: float) -> float:
    larger, smaller = max(a,b), min(a,b)
    return larger + log1p(exp(smaller-larger))


def _exp_finite(value: float) -> float:
    try:
        result = exp(value)
    except OverflowError as exc:
        raise ValueError("spectrum exceeds floating-point range") from exc
    if not isfinite(result):
        raise ValueError("spectrum outside floating-point range")
    return result


def phase_transition_log_omega(frequency_hz: float, peak_hz: float, omega_peak: float,
                               break_ratio: float, intermediate_slope: float) -> float:
    """Natural log of the sound-shell double-break phenomenological spectrum.

    Restrict to 0 < break_ratio <= 1, -4 < intermediate_slope < 9,
    and strictly positive m and b+4-m. The peak and both asymptotic slopes
    are then well defined. This is not a microphysical sound-shell solver.
    """
    x = log(_positive(frequency_hz,"frequency")) - log(_positive(peak_hz,"peak frequency"))
    log_peak = log(_positive(omega_peak,"peak Omega"))
    r = _positive(break_ratio,"break ratio")
    b = intermediate_slope
    if r > 1 or not isfinite(b) or not -4 < b < 9:
        raise ValueError("unsupported break ratio or intermediate slope")
    r4 = r**4
    m = (9*r4+b)/(1+r4)
    remaining = b+4-m
    if m <= 0 or remaining <= 0:
        raise ValueError("double-break spectrum requires positive m and b+4-m")
    if x == 0:
        return log_peak
    log_r4 = 4*log(r)
    first = log1p(r4)-_log_sum(log_r4,4*x)
    second = log(b+4)-_log_sum(log(remaining),log(m)+2*x)
    return log_peak+9*x+(9-b)/4*first+(b+4)/2*second


def phase_transition_omega(frequency_hz: float, peak_hz: float, omega_peak: float,
                           break_ratio: float, intermediate_slope: float) -> float:
    """Evaluate the model; extremely small positive spectra may underflow to zero."""
    return _exp_finite(phase_transition_log_omega(
        frequency_hz,peak_hz,omega_peak,break_ratio,intermediate_slope))


def omega_to_strain_psd(frequency_hz: float, omega: float, hubble_s_inv: float) -> float:
    """One-sided total strain PSD, h_c^2=f*S_h; not a detector PSD."""
    f = _positive(frequency_hz,"frequency")
    h = _positive(hubble_s_inv,"Hubble parameter")
    if not isfinite(omega) or omega < 0:
        raise ValueError("Omega must be nonnegative and finite")
    if omega == 0:
        return 0.0
    return _exp_finite(log(3/(2*pi*pi))+2*log(h)+log(omega)-3*log(f))


def strain_psd_to_omega(frequency_hz: float, strain_psd: float, hubble_s_inv: float) -> float:
    """Inverse in the same one-sided total strain convention."""
    f = _positive(frequency_hz,"frequency")
    h = _positive(hubble_s_inv,"Hubble parameter")
    if not isfinite(strain_psd) or strain_psd < 0:
        raise ValueError("PSD must be nonnegative and finite")
    if strain_psd == 0:
        return 0.0
    return _exp_finite(log(2*pi*pi/3)+3*log(f)+log(strain_psd)-2*log(h))


def strain_psd_to_characteristic_strain(frequency_hz: float, strain_psd: float) -> float:
    """Dimensionless h_c=sqrt(f*S_h) from the one-sided total strain PSD (1/Hz)."""
    f = _positive(frequency_hz,"frequency")
    if not isfinite(strain_psd) or strain_psd < 0:
        raise ValueError("PSD must be nonnegative and finite")
    if strain_psd == 0:
        return 0.0
    return _exp_finite((log(f)+log(strain_psd))/2)


def characteristic_strain_to_strain_psd(frequency_hz: float,
                                        characteristic_strain: float) -> float:
    """Inverse one-sided total strain PSD, S_h=h_c^2/f in 1/Hz."""
    f = _positive(frequency_hz,"frequency")
    if not isfinite(characteristic_strain) or characteristic_strain < 0:
        raise ValueError("characteristic strain must be nonnegative and finite")
    if characteristic_strain == 0:
        return 0.0
    return _exp_finite(2*log(characteristic_strain)-log(f))


def omega_to_characteristic_strain(frequency_hz: float, omega: float,
                                   hubble_s_inv: float) -> float:
    """h_c=sqrt(3*Omega/(2*pi^2))*H0/f, evaluated without an intermediate PSD."""
    f = _positive(frequency_hz,"frequency")
    h = _positive(hubble_s_inv,"Hubble parameter")
    if not isfinite(omega) or omega < 0:
        raise ValueError("Omega must be nonnegative and finite")
    if omega == 0:
        return 0.0
    return _exp_finite((log(3/(2*pi*pi))+log(omega))/2+log(h)-log(f))


def characteristic_strain_to_omega(frequency_hz: float, characteristic_strain: float,
                                   hubble_s_inv: float) -> float:
    """Inverse Omega=2*pi^2*f^2*h_c^2/(3*H0^2)."""
    f = _positive(frequency_hz,"frequency")
    h = _positive(hubble_s_inv,"Hubble parameter")
    if not isfinite(characteristic_strain) or characteristic_strain < 0:
        raise ValueError("characteristic strain must be nonnegative and finite")
    if characteristic_strain == 0:
        return 0.0
    return _exp_finite(log(2*pi*pi/3)+2*(log(f)+log(characteristic_strain)-log(h)))
