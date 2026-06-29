import sys
import os
import json

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db import SessionLocal
from backend.app.models import Preservative
from backend.app.services.scoring_engine import calculate_product_score

def evaluate_real_products():
    db = SessionLocal()
    try:
        # Fetch actual additives from seeded database
        benzoate = db.query(Preservative).filter_by(ins_code="INS 211").first()
        msg = db.query(Preservative).filter_by(ins_code="INS 621").first()
        tartrazine = db.query(Preservative).filter_by(ins_code="INS 102").first()
        sunset_yellow = db.query(Preservative).filter_by(ins_code="INS 110").first()

        print("=== Scoring Engine Product Evaluations ===\n")

        # 1. Product: Haldiram's Bhujia Sev
        # Ingredients: Moth pulse flour, gram flour, peanut oil, salt, mix spices.
        # Additives: None
        score1, tier1, breakdown1 = calculate_product_score([])
        print("Product 1: Haldiram's Bhujia Sev")
        print(f"  Flagged Additives: None")
        print(f"  Calculated Harm Score: {score1} / 100")
        print(f"  Concern Tier:          {tier1}")
        print(f"  Scoring Detail:        {json.dumps(breakdown1, indent=2)}")
        print("-" * 50 + "\n")

        # 2. Product: Real Mixed Fruit Juice
        # Ingredients: Water, mixed fruit pulp, sugar, acidity regulator (INS 330), stabilizer (INS 440), Sodium Benzoate (INS 211)
        # Flagged: Sodium Benzoate (INS 211)
        score2, tier2, breakdown2 = calculate_product_score([benzoate])
        print("Product 2: Real Mixed Fruit Juice")
        print(f"  Flagged Additives: {benzoate.name} ({benzoate.ins_code})")
        print(f"  Calculated Harm Score: {score2} / 100")
        print(f"  Concern Tier:          {tier2}")
        print(f"  Scoring Detail:        {json.dumps(breakdown2, indent=2)}")
        print("-" * 50 + "\n")

        # 3. Product: Kurkure Masala Munch / Indian Snack
        # Ingredients: Rice meal, corn meal, gram meal, spice powder, Monosodium Glutamate (INS 621), Tartrazine (INS 102), Sunset Yellow FCF (INS 110)
        # Flagged: MSG, Tartrazine, Sunset Yellow
        score3, tier3, breakdown3 = calculate_product_score([msg, tartrazine, sunset_yellow])
        print("Product 3: Spicy Indian Potato Chips / Kurkure Profile")
        print(f"  Flagged Additives: {[p.name for p in [msg, tartrazine, sunset_yellow]]}")
        print(f"  Calculated Harm Score: {score3} / 100")
        print(f"  Concern Tier:          {tier3}")
        print(f"  Scoring Detail:        {json.dumps(breakdown3, indent=2)}")
        print("=" * 50)

    finally:
        db.close()

if __name__ == "__main__":
    evaluate_real_products()
