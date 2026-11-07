"""v2.2: fast CPU-side tests (no PySide6 / GPU required)."""
from __future__ import annotations
import importlib.util
from pathlib import Path
import unittest
import numpy as np

mod_path = Path(__file__).resolve().parents[1] / "golden_torus_spectrum.py"
spec = importlib.util.spec_from_file_location("torus_spectrum_v2_2", mod_path)
spectrum = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spectrum)


class Tests(unittest.TestCase):
	def test_silence_is_exactly_zero(self):
		bands = spectrum.prepare_bands(np.zeros(48))
		self.assertEqual(spectrum.ring_profile(bands).max(), 0.0)

	def test_tall_sharp_dense_peaks(self):
		values = spectrum.prepare_bands(np.ones(48) * 0.72)
		profile = spectrum.ring_profile(values)
		self.assertEqual(len(profile), 4608)
		# One peak per 16 vertices, with valleys near zero.
		self.assertEqual(spectrum.TEETH_COUNT, 144)
		self.assertGreater(float(profile.max()), 0.95)
		self.assertLess(float(profile.reshape(144,32)[:,0].max()), 0.13)
		self.assertGreater(float(profile.reshape(144,32)[:,16].min()), 0.95)

	def test_some_bands_only(self):
		arr = np.zeros(48)
		arr[10] = 0.85
		p = spectrum.ring_profile(spectrum.prepare_bands(arr))
		self.assertGreater(float(p.max()), 0.95)
		self.assertLess(float(np.percentile(p, 80)), 0.02)

	def test_seam_is_always_flat_even_when_bass_and_treble_differ(self):
		arr = np.linspace(0.1, 0.9, 48)
		p = spectrum.ring_profile(spectrum.prepare_bands(arr))
		self.assertLess(float(p[0]), 0.02)
		self.assertLess(float(p[-1]), 0.02)
		self.assertLess(float(abs(p[0]-p[-1])), 0.02)

	def test_different_fft_counts(self):
		for n in (16,32,48,96,128):
			self.assertEqual(spectrum.prepare_bands(np.linspace(0.05,0.95,n)).shape, (48,))

if __name__ == '__main__':
	unittest.main()
