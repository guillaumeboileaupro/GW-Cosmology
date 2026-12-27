# SPDX-License-Identifier: GPL-3.0-only
import math
import unittest

from gw_cosmology.spectra import (
    phase_transition_omega, phase_transition_log_omega, omega_to_strain_psd, strain_psd_to_omega,
)


class SpectrumTests(unittest.TestCase):
    def test_peak_and_direct_equation(self):
        amplitude, peak, r, b = 1e-10, 1e-3, 0.4, 1
        self.assertAlmostEqual(phase_transition_omega(peak,peak,amplitude,r,b)/amplitude,1)
        m = (9*r**4+b)/(1+r**4)
        for f in (1e-5,3e-4,9e-4,3e-3,0.1):
            s = f/peak
            expected = amplitude*s**9*((1+r**4)/(r**4+s**4))**((9-b)/4)*(
                (b+4)/(b+4-m+m*s*s))**((b+4)/2)
            result = phase_transition_omega(f,peak,amplitude,r,b)
            self.assertAlmostEqual(result/expected,1,delta=2e-13)
            self.assertLess(result,amplitude)

    def test_peak_derivative_and_asymptotes(self):
        def log_omega(f):
            return phase_transition_log_omega(f,1,1,0.4,1)
        self.assertAlmostEqual((log_omega(math.exp(1e-5))-log_omega(math.exp(-1e-5)))/2e-5,
                               0,delta=1e-8)
        self.assertAlmostEqual((log_omega(2e-8)-log_omega(1e-8))/math.log(2),9,delta=1e-9)
        self.assertAlmostEqual((log_omega(2e8)-log_omega(1e8))/math.log(2),-4,delta=1e-9)
        self.assertTrue(math.isfinite(log_omega(1e-300)))

    def test_conversion_and_round_trip(self):
        f, h, omega = 1e-3,2.2e-18,1e-10
        result = omega_to_strain_psd(f,omega,h)
        self.assertAlmostEqual(result/(3*h*h*omega/(2*math.pi**2*f**3)),1,delta=1e-13)
        self.assertAlmostEqual(strain_psd_to_omega(f,result,h)/omega,1,delta=1e-13)
        self.assertEqual(omega_to_strain_psd(f,0,h),0)

    def test_invalid(self):
        for args in ((0,1,1,.4,1),(1,1,1,0,1),(1,1,1,2,1),(1,1,1,.1,-.2),
                     (1,1,1,1,-1),(1,1,math.nan,.4,1)):
            with self.assertRaises(ValueError):
                phase_transition_omega(*args)
        with self.assertRaises(ValueError):
            omega_to_strain_psd(1,-1,1)
