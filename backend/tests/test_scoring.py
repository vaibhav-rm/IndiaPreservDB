import unittest
from unittest.mock import MagicMock
from decimal import Decimal
import sys
import os

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.models import Preservative, LabResult, LiteratureEvidence
from backend.app.services.scoring_engine import calculate_product_score, calculate_preservative_factors

class TestScoringEngine(unittest.TestCase):

    def setUp(self):
        # Setup mock preservatives with varying limits and assays
        
        # 1. High risk preservative (Sodium Benzoate mock)
        self.pres_high = MagicMock(spec=Preservative)
        self.pres_high.ins_code = "INS 211"
        self.pres_high.name = "Sodium Benzoate"
        self.pres_high.fssai_permitted_limit = Decimal("120.00")
        self.pres_high.fssai_limit_unit = "ppm"
        self.pres_high.who_adi_value = Decimal("5.0")
        self.pres_high.who_adi_unit = "mg/kg bw"
        self.pres_high.efsa_adi_value = Decimal("5.0")
        
        # Mock lab results
        lab1 = MagicMock(spec=LabResult)
        lab1.assay_type = "Brine Shrimp LC50"
        lab1.result_value = Decimal("65.0")  # survival %. Tox = 1.0 - 0.65 = 0.35
        
        lab2 = MagicMock(spec=LabResult)
        lab2.assay_type = "RBC Hemolysis"
        lab2.result_value = Decimal("12.0")  # hemolysis %. Tox = 0.12
        
        self.pres_high.lab_results = [lab1, lab2] # average tox = (0.35 + 0.12) / 2 = 0.235
        
        # Mock literature evidence
        lit1 = MagicMock(spec=LiteratureEvidence)
        lit1.finding_summary = "Demonstrated that mixtures are associated with increased hyperactive behavior in children" # Severity = 0.6
        self.pres_high.literature_evidence = [lit1]

        # 2. Low risk preservative (Potassium Sorbate mock)
        self.pres_low = MagicMock(spec=Preservative)
        self.pres_low.ins_code = "INS 202"
        self.pres_low.name = "Potassium Sorbate"
        self.pres_low.fssai_permitted_limit = Decimal("1000.00")
        self.pres_low.who_adi_value = Decimal("25.0")
        self.pres_low.efsa_adi_value = Decimal("11.0")
        self.pres_low.lab_results = []
        self.pres_low.literature_evidence = []

    def test_calculate_preservative_factors(self):
        factors = calculate_preservative_factors(self.pres_high)
        
        # FSSAI = 120, min(ADI) = 5. Gap = (120 - 5)/120 = 0.9583 -> 0.96
        self.assertAlmostEqual(factors["gap_factor"], 0.96, places=2)
        # Average Tox = (0.35 + 0.12) / 2 = 0.235 -> Banker's rounding to 0.23
        self.assertAlmostEqual(factors["lab_factor"], 0.23, places=2)
        # Lit = 0.6 (hyperactivity keyword)
        self.assertEqual(factors["lit_factor"], 0.6)
        
        # Base risk: (0.3 * Gap + 0.4 * Tox + 0.3 * Lit) * 10
        # = (0.3 * 0.9583 + 0.4 * 0.235 + 0.3 * 0.6) * 10
        # = (0.2875 + 0.094 + 0.18) * 10 = 5.615 -> rounded
        self.assertAlmostEqual(factors["base_risk"], 5.61, delta=0.02)

    def test_empty_preservatives(self):
        score, tier, breakdown = calculate_product_score([])
        self.assertEqual(score, 0.0)
        self.assertEqual(tier, "Low Concern")
        self.assertFalse(breakdown["cocktail_effect_applied"])

    def test_single_preservative(self):
        score, tier, breakdown = calculate_product_score([self.pres_high])
        
        # Base risk of high = 5.615. Multiplier = 1.0. Score = 5.615 * 10 = 56.15 -> 56.15
        self.assertAlmostEqual(score, 56.2, delta=0.5)
        self.assertEqual(tier, "Moderate Concern")
        self.assertFalse(breakdown["cocktail_effect_applied"])
        self.assertEqual(breakdown["cocktail_multiplier"], 1.0)

    def test_multiple_preservatives_cocktail_effect(self):
        score, tier, breakdown = calculate_product_score([self.pres_high, self.pres_low])
        
        # Low risk factors: Gap = (1000 - 11)/1000 = 0.989. Tox = 0. Lit = 0. Base risk = 0.3 * 0.989 * 10 = 2.967
        # Total Base sum = 5.615 + 2.967 = 8.582
        # Multiplier = 1.25. Score = 8.582 * 1.25 * 10 = 107.275 -> Clamped to 100.0
        self.assertEqual(score, 100.0)
        self.assertEqual(tier, "Avoid")
        self.assertTrue(breakdown["cocktail_effect_applied"])
        self.assertEqual(breakdown["cocktail_multiplier"], 1.25)

if __name__ == "__main__":
    unittest.main()
