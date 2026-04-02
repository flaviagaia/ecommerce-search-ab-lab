from __future__ import annotations

import unittest
from pathlib import Path

from src.modeling import run_pipeline


class EcommerceSearchABLabTestCase(unittest.TestCase):
    def test_pipeline_contract(self) -> None:
        result = run_pipeline(Path(__file__).resolve().parents[1])

        self.assertEqual(result["dataset_source"], "ecommerce_search_ab_sample")
        self.assertEqual(result["product_count"], 8)
        self.assertEqual(result["query_count"], 4)
        self.assertIn(result["best_variant"], {"A", "B"})
        self.assertGreaterEqual(result["variant_a"]["hit_rate_at_1"], 0.5)
        self.assertGreaterEqual(result["variant_b"]["hit_rate_at_1"], 0.5)


if __name__ == "__main__":
    unittest.main()
