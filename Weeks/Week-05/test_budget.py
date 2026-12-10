
import unittest

from budget import load_config, calculate_budget


class TestTokenEconomics(unittest.TestCase):

    def setUp(self):
        self.config = load_config()
        self.results = calculate_budget(self.config)

    def test_daily_input_tokens(self):
        self.assertEqual(
            self.results["daily_input_tokens"], 2400000
        )

    def test_daily_output_tokens(self):
        self.assertEqual(
            self.results["daily_output_tokens"], 600000
        )

    def test_total_daily_tokens(self):
        self.assertEqual(
            self.results["total_daily_tokens"], 3000000
        )

    def test_daily_cost(self):
        self.assertAlmostEqual(
            self.results["daily_cost"], 1.44
        )

    def test_monthly_cost(self):
        self.assertAlmostEqual(
            self.results["monthly_cost"], 43.20
        )

    def test_daily_budget_pass(self):
        self.assertTrue(self.results["daily_budget_ok"])

    def test_monthly_budget_review(self):
        self.assertFalse(self.results["monthly_budget_ok"])

    def test_rpm_pass(self):
        self.assertTrue(self.results["rpm_ok"])

    def test_tpm_pass(self):
        self.assertTrue(self.results["tpm_ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
