"""Unit tests for seismic-risk-analytics."""

from __future__ import annotations

import unittest
from pathlib import Path

from src.analytics import (
    compute_depth_profile,
    compute_regional_summary,
    fit_gutenberg_richter,
    load_earthquakes,
)

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "earthquakes.csv"


class TestSeismicAnalytics(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = load_earthquakes(DATA_PATH)

    def test_load_earthquakes(self) -> None:
        self.assertGreater(len(self.rows), 100)
        self.assertGreaterEqual(self.rows[0]["magnitude"], 5.0)

    def test_gutenberg_richter_fit(self) -> None:
        gr = fit_gutenberg_richter(self.rows)
        self.assertGreater(gr["b_value"], 0.4)
        self.assertGreater(gr["r_squared"], 0.7)

    def test_depth_profile_totals(self) -> None:
        prof = compute_depth_profile(self.rows)
        total = sum(v["count"] for v in prof.values())
        self.assertEqual(total, len(self.rows))

    def test_regional_summary(self) -> None:
        summary = compute_regional_summary(self.rows)
        self.assertGreaterEqual(len(summary), 2)
        self.assertTrue(all(s["total_energy_joules"] > 0 for s in summary))


if __name__ == "__main__":
    unittest.main()
