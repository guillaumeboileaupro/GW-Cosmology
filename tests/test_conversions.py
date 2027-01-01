# SPDX-License-Identifier: GPL-3.0-only
"""Omega_GW, characteristic strain and one-sided total strain PSD conventions."""
import math
import os
import unittest

from gw_cosmology import spectra

H0 = 2.2e-18
# Relative tolerance: log-space evaluation with |log| < 200 accumulates
# at most a few hundred binary64 roundings.
TOLERANCE = 2e-13
GRID = [(f, omega, h) for f in (1e-9, 1e-4, 3e-3, 25., 1e3)
        for omega in (1e-20, 1e-10, 1.) for h in (1.5e-18, H0, 3e-18)]


def energy_density_omega(tones, duration, samples, hubble):
    """Omega from time-averaged wave energy, independent of any PSD formula.

    rho = c^2/(32 pi G) <dh_ab/dt dh_ab/dt> and rho_crit = 3 H0^2 c^2/(8 pi G),
    with h_ab h_ab = 2*(h_plus^2+h_cross^2). G and c cancel in the ratio.
    Each tone is (cycles in duration, plus amplitude, cross amplitude).
    """
    total = 0.
    for i in range(samples):
        t = duration*i/samples
        plus = cross = 0.
        for cycles, a, b in tones:
            w = 2*math.pi*cycles/duration
            plus -= a*w*math.sin(w*t)
            cross += b*w*math.cos(w*t)
        total += 2*(plus*plus+cross*cross)
    return total/samples/(12*hubble*hubble)


class ConversionTests(unittest.TestCase):
    def close(self, actual, expected):
        self.assertTrue(math.isclose(actual, expected, rel_tol=TOLERANCE), (actual, expected))

    def test_hand_evaluated_normalization(self):
        # H0=pi, Omega=2/3 makes 3*H0^2*Omega/(2*pi^2)=1 exactly.
        self.close(spectra.omega_to_characteristic_strain(1, 2/3, math.pi), 1)
        self.close(spectra.omega_to_strain_psd(1, 2/3, math.pi), 1)
        self.close(spectra.omega_to_characteristic_strain(2, 2/3, math.pi), 1/2)
        self.close(spectra.omega_to_strain_psd(2, 2/3, math.pi), 1/8)
        self.close(spectra.strain_psd_to_characteristic_strain(4, 9), 6)
        self.close(spectra.characteristic_strain_to_strain_psd(4, 6), 9)

    def test_round_trips_and_closed_triangle(self):
        for f, omega, h in GRID:
            psd = spectra.omega_to_strain_psd(f, omega, h)
            hc = spectra.omega_to_characteristic_strain(f, omega, h)
            self.close(hc*hc, f*psd)
            self.close(spectra.strain_psd_to_characteristic_strain(f, psd), hc)
            self.close(spectra.characteristic_strain_to_strain_psd(f, hc), psd)
            self.close(spectra.characteristic_strain_to_omega(f, hc, h), omega)
            self.close(spectra.strain_psd_to_omega(f, psd, h), omega)

    def test_hubble_scaling(self):
        # At fixed strain, Omega*H0^2 is invariant.
        a = spectra.characteristic_strain_to_omega(1e-3, 1e-20, H0)
        b = spectra.characteristic_strain_to_omega(1e-3, 1e-20, 2*H0)
        self.close(a/b, 4)

    def test_one_sided_total_psd_from_wave_energy(self):
        # One tone per bin of width 1/T: one-sided PSD = (A^2+B^2)*T/2,
        # summed over both polarizations. Integrate Omega over ln(f).
        duration = 1000.
        tones = ((3, 2e-21, 1e-21), (7, 0., 3e-21), (11, 1e-21, 1e-21))
        expected = energy_density_omega(tones, duration, 64, H0)
        integrated = 0.
        for cycles, a, b in tones:
            psd = (a*a+b*b)*duration/2
            integrated += spectra.strain_psd_to_omega(cycles/duration, psd, H0)/cycles
        self.assertTrue(math.isclose(integrated, expected, rel_tol=1e-12))

    def test_zero_and_invalid(self):
        for function in (spectra.omega_to_characteristic_strain,
                         spectra.characteristic_strain_to_omega,
                         spectra.omega_to_strain_psd, spectra.strain_psd_to_omega):
            self.assertEqual(function(1, 0, H0), 0)
            for args in ((0, 1, H0), (-1, 1, H0), (math.nan, 1, H0), (1, -1, H0),
                         (1, math.inf, H0), (1, 1, 0), (1, 1, -H0), (1, 1, math.nan)):
                with self.assertRaises(ValueError):
                    function(*args)
            with self.assertRaises(TypeError):
                function(1, 1)  # The Hubble parameter has no default.
        for function in (spectra.strain_psd_to_characteristic_strain,
                         spectra.characteristic_strain_to_strain_psd):
            self.assertEqual(function(1, 0), 0)
            for args in ((0, 1), (1, -1), (1, math.nan), (math.inf, 1)):
                with self.assertRaises(ValueError):
                    function(*args)

    def test_overflow_and_direct_evaluation(self):
        with self.assertRaises(ValueError):
            spectra.characteristic_strain_to_strain_psd(1, 1e200)
        # The PSD underflows here; the direct characteristic strain does not.
        self.assertEqual(spectra.omega_to_strain_psd(1e100, 1e-10, H0), 0)
        self.close(spectra.omega_to_characteristic_strain(1e100, 2/3, math.pi), 1e-100)


@unittest.skipUnless(os.environ.get("GW_COSMOLOGY_REQUIRE_NATIVE")=="1","native extension CI job")
class NativeConversionTests(unittest.TestCase):
    def test_equivalence(self):
        import gw_cosmology_native as native
        for name in ("omega_to_strain_psd", "strain_psd_to_omega",
                     "omega_to_characteristic_strain", "characteristic_strain_to_omega"):
            for f, value, h in GRID:
                expected = getattr(spectra, name)(f, value, h)
                self.assertTrue(math.isclose(getattr(native, name)(f, value, h), expected,
                                             rel_tol=TOLERANCE))
            self.assertEqual(getattr(native, name)(1., 0., H0), 0)
            for args in ((0., 1., H0), (1., -1., H0), (1., 1., 0.), (1., math.nan, H0)):
                with self.assertRaises(ValueError):
                    getattr(native, name)(*args)
        for name in ("strain_psd_to_characteristic_strain",
                     "characteristic_strain_to_strain_psd"):
            for f, value, _ in GRID:
                expected = getattr(spectra, name)(f, value)
                self.assertTrue(math.isclose(getattr(native, name)(f, value), expected,
                                             rel_tol=TOLERANCE))
            with self.assertRaises(ValueError):
                getattr(native, name)(1., -1.)


if __name__ == "__main__":
    unittest.main()
