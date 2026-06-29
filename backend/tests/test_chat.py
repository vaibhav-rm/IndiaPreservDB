import unittest
from unittest.mock import MagicMock, patch
from decimal import Decimal
import sys
import os

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.models import Product, Preservative, RiskScore
from backend.app.services.chat_service import extract_entities, get_alternatives

class TestChatService(unittest.TestCase):

    def setUp(self):
        # Set up mock preservatives
        self.pres1 = MagicMock(spec=Preservative)
        self.pres1.id = 1
        self.pres1.ins_code = "INS 211"
        self.pres1.name = "Sodium Benzoate"
        self.pres1.common_names = ["Benzoic Acid Sodium Salt", "Sodium Benzoate"]
        self.pres1.category = "Preservative"
        self.pres1.overall_risk_tier = "Moderate"

        self.pres2 = MagicMock(spec=Preservative)
        self.pres2.id = 2
        self.pres2.ins_code = "INS 621"
        self.pres2.name = "Monosodium Glutamate"
        self.pres2.common_names = ["MSG", "Ajinomoto"]
        self.pres2.category = "Flavour Enhancer"
        self.pres2.overall_risk_tier = "Low"

        # Set up mock products
        self.prod1 = MagicMock(spec=Product)
        self.prod1.id = 101
        self.prod1.name = "Classic Masala Munch"
        self.prod1.brand = "Kurkure"
        self.prod1.barcode = "8901491101836"
        self.prod1.category = "Snacks"
        self.prod1.ingredients_raw_text = "Corn meal, edible vegetable oil, spices and condiments, INS 621"
        self.prod1.preservatives = [self.pres2]
        
        self.risk_score1 = MagicMock(spec=RiskScore)
        self.risk_score1.score_value = Decimal("45.0")
        self.risk_score1.score_tier = "Moderate Concern"
        self.prod1.risk_score = self.risk_score1

        self.prod2 = MagicMock(spec=Product)
        self.prod2.id = 102
        self.prod2.name = "Baked Diet Chips"
        self.prod2.brand = "Organic India"
        self.prod2.barcode = "8901491101900"
        self.prod2.category = "Snacks"
        self.prod2.ingredients_raw_text = "Whole wheat, low oil, natural herbs"
        self.prod2.preservatives = []
        
        self.risk_score2 = MagicMock(spec=RiskScore)
        self.risk_score2.score_value = Decimal("15.0")
        self.risk_score2.score_tier = "Low Concern"
        self.prod2.risk_score = self.risk_score2

    def test_extract_entities_preservative_name(self):
        mock_db = MagicMock()
        mock_db.query.return_value.all.side_effect = [
            [self.pres1, self.pres2], # For Preservative query
            [self.prod1, self.prod2]  # For Product query
        ]

        # Query matches preservative name "Sodium Benzoate"
        matched_prods, matched_pres = extract_entities("Is Sodium Benzoate safe?", mock_db)
        self.assertEqual(len(matched_pres), 1)
        self.assertEqual(matched_pres[0].name, "Sodium Benzoate")

    def test_extract_entities_ins_code(self):
        mock_db = MagicMock()
        mock_db.query.return_value.all.side_effect = [
            [self.pres1, self.pres2],
            [self.prod1, self.prod2]
        ]

        # Query matches INS code
        matched_prods, matched_pres = extract_entities("What does INS 621 do?", mock_db)
        self.assertEqual(len(matched_pres), 1)
        self.assertEqual(matched_pres[0].ins_code, "INS 621")

    def test_extract_entities_product(self):
        mock_db = MagicMock()
        mock_db.query.return_value.all.side_effect = [
            [self.pres1, self.pres2],
            [self.prod1, self.prod2]
        ]

        # Query matches product brand or name
        matched_prods, matched_pres = extract_entities("Should I eat Kurkure snacks?", mock_db)
        self.assertEqual(len(matched_prods), 1)
        self.assertEqual(matched_prods[0].brand, "Kurkure")

    def test_get_alternatives(self):
        mock_db = MagicMock()
        
        # Configure join/filter query chain mock for alternatives
        mock_query = mock_db.query.return_value
        mock_join = mock_query.join.return_value
        mock_filter = mock_join.filter.return_value
        mock_order = mock_filter.order_by.return_value
        mock_limit = mock_order.limit.return_value
        
        # When query runs, return the mock low risk product
        mock_limit.all.return_value = [self.prod2]

        alts = get_alternatives(self.prod1, mock_db)
        self.assertEqual(len(alts), 1)
        self.assertEqual(alts[0].id, 102)
        self.assertEqual(alts[0].category, "Snacks")

if __name__ == "__main__":
    unittest.main()
