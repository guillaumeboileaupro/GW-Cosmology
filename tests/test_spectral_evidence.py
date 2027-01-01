# SPDX-License-Identifier: GPL-3.0-only
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from gw_cosmology import spectral_evidence

BACKEND = "rust" if os.environ.get("GW_COSMOLOGY_REQUIRE_NATIVE") == "1" else "reference"


class EvidenceTests(unittest.TestCase):
    def test_command_and_files(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root)/"evidence"
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                self.assertEqual(spectral_evidence.main([str(out), "--backend", BACKEND]), 0)
            evidence = json.loads((out/"evidence.json").read_text())
            self.assertEqual(json.loads(stdout.getvalue()), evidence)
            self.assertEqual(evidence["qualification"], "numerical fixture")
            self.assertEqual(set(evidence["files_sha256"]), {"spectra.json"})
            self.assertEqual({p.name for p in out.iterdir()},
                             set(evidence["files_sha256"]) | {"evidence.json"})
            for name, digest in evidence["files_sha256"].items():
                self.assertEqual(hashlib.sha256((out/name).read_bytes()).hexdigest(), digest)
            first = {p.name: p.read_bytes() for p in out.iterdir()}
            spectral_evidence.write(Path(root)/"again", BACKEND)
            self.assertEqual(first, {p.name: p.read_bytes()
                                     for p in (Path(root)/"again").iterdir()})
            with self.assertRaises(FileExistsError):
                spectral_evidence.write(out, BACKEND)

    def test_backend_is_explicit(self):
        evidence = spectral_evidence.build(BACKEND)[1]
        self.assertEqual("native_reference_error" in evidence["checks"], BACKEND == "rust")
        with self.assertRaises(ValueError):
            spectral_evidence.build("other")

    def test_wrong_convention_is_reported(self):
        real = spectral_evidence.omega_to_strain_psd
        # A factor of two is the classic one- or two-sided PSD mistake.
        with mock.patch.object(spectral_evidence, "omega_to_strain_psd",
                               lambda f, o, h: 2*real(f, o, h)):
            evidence = spectral_evidence.build("reference")[1]
        self.assertFalse(evidence["passed"])
        self.assertFalse(evidence["checks"]["direct_strain_psd_error"]["passed"])
        self.assertTrue(evidence["checks"]["direct_model_error"]["passed"])


if __name__ == "__main__":
    unittest.main()
