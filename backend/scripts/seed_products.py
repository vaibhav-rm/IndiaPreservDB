import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db import SessionLocal
from backend.app.models import Product, Preservative, RiskScore, product_preservatives
from backend.app.services.scoring_engine import calculate_product_score

def seed_sample_products():
    db = SessionLocal()
    try:
        # Clear existing products to ensure clean seed
        db.query(RiskScore).delete()
        # Clean helper tables (delete rows directly using execute)
        db.execute(product_preservatives.delete())
        db.query(Product).delete()
        db.commit()
        print("Cleared existing products from database.")

        # Load database preservatives
        all_pres = db.query(Preservative).all()
        pres_map = {p.ins_code: p for p in all_pres}

        # Define product profiles matching the simulator dropdown exactly
        products_data = [
            {
                "barcode": "8901491101836",
                "name": "Masala Munch",
                "brand": "Kurkure",
                "category": "Snacks / Chips",
                "ingredients_raw_text": "Rice meal, Corn meal, Gram meal, Edible vegetable oil (Palmolein), Seasoning (Spices, Salt, Sugar, Flavour Enhancer (INS 621), Food Colors (INS 102, INS 110), Acidity Regulator (INS 330)).",
                "detected_ins": ["INS 621", "INS 102", "INS 110"]
            },
            {
                "barcode": "8902083002014",
                "name": "Mixed Fruit Juice",
                "brand": "Real Fruit Juice",
                "category": "Beverages / Fruit Juices",
                "ingredients_raw_text": "Water, Mixed Fruit Pulp (12%) (Apple, Grape, Guava, Orange, Mango, Peach), Sugar, Acidity Regulator (INS 330), Stabilizer (INS 440), Antioxidant (INS 300), Preservative (INS 211).",
                "detected_ins": ["INS 211"]
            },
            {
                "barcode": "8901719114174",
                "name": "2-Minute Noodles",
                "brand": "Maggi",
                "category": "Noodles / Instant Food",
                "ingredients_raw_text": "Wheat flour, Palm oil, Salt, Wheat gluten, Mineral (Calcium carbonate), Thickeners (INS 508, INS 412), Acidity regulators (INS 501(i), INS 500(i)), Humectant (INS 451(i)). Tastemaker: Spices, Sugar, Monosodium Glutamate (INS 621), Noodle powder, Salt, Starch, Flavor Enhancer (INS 635), Acidity regulators (INS 330, INS 500(i)), Color (INS 150d).",
                "detected_ins": ["INS 621"]
            },
            {
                "barcode": "8901058002246",
                "name": "Marie Gold",
                "brand": "Britannia",
                "category": "Biscuits / Cookies",
                "ingredients_raw_text": "Wheat Flour (73%), Sugar, Refined Palm Oil, Invert Sugar Syrup, Raising Agents (INS 503(ii), INS 500(ii)), Whey Solids, Iodised Salt, Milk Solids, Emulsifiers (INS 322(i), INS 471), Flour Treatment Agent (INS 1101(i)), Dough Conditioner (INS 223).",
                "detected_ins": ["INS 223"]
            },
            {
                "barcode": "8901262150117",
                "name": "Bhujia Sev",
                "brand": "Haldiram's",
                "category": "Namkeen / Snacks",
                "ingredients_raw_text": "Moth pulse flour (47%), Gram flour (9%), Peanut oil, Salt, Mixed spices (Black pepper, Cardamom, Clove, Nutmeg, Mace, Ginger, Cinnamon).",
                "detected_ins": []
            }
        ]

        for p_data in products_data:
            product = Product(
                barcode=p_data["barcode"],
                name=p_data["name"],
                brand=p_data["brand"],
                category=p_data["category"],
                source="off",
                ingredients_raw_text=p_data["ingredients_raw_text"],
                last_synced_at=datetime.utcnow()
            )
            db.add(product)
            db.flush()  # Retrieve product.id

            detected_pres = []
            for ins in p_data["detected_ins"]:
                pres = pres_map.get(ins)
                if pres:
                    detected_pres.append(pres)
                    db.execute(
                        product_preservatives.insert().values(
                            product_id=product.id,
                            preservative_id=pres.id,
                            detected_via="ins_code"
                        )
                    )

            # Compute score
            score_val, score_tier, breakdown = calculate_product_score(detected_pres)
            
            risk_score = RiskScore(
                product_id=product.id,
                score_value=score_val,
                score_tier=score_tier,
                scoring_breakdown_json=breakdown,
                scoring_version="1.0.0"
            )
            db.add(risk_score)
            print(f"Seeded product: {product.brand} - {product.name} (Score: {score_val}, Tier: {score_tier})")
            
        db.commit()
        print("Sample products seeded successfully!")

    except Exception as e:
        db.rollback()
        print(f"Error seeding sample products: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_sample_products()
