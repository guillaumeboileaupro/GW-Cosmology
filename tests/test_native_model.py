import math
import os
import unittest

from gw_cosmology.spectra import phase_transition_omega, omega_to_strain_psd


@unittest.skipUnless(os.environ.get("GW_COSMOLOGY_REQUIRE_NATIVE")=="1","native extension CI job")
class NativeModelTests(unittest.TestCase):
    def test_native_reference_and_parallel_determinism(self):
        from gw_cosmology_native import phase_transition_spectrum
        f=[10**(-8+i/20) for i in range(201)]
        for r,b in ((.3,1.),(.1,2.),(.7,1.)):
            p=(.003,1e-10,r,b,2.2e-18)
            a=phase_transition_spectrum(f,*p,1)
            self.assertEqual(a,phase_transition_spectrum(f,*p,4))
            for x,(omega,sh) in zip(f,a):
                expected=phase_transition_omega(x,*p[:4])
                strain=omega_to_strain_psd(x,expected,p[4])
                self.assertTrue(math.isclose(omega,expected,rel_tol=2e-12))
                self.assertTrue(math.isclose(sh,strain,rel_tol=2e-12))
        with self.assertRaises(ValueError):
            phase_transition_spectrum([0.],.003,1e-10,.3,1.,2.2e-18,1)
