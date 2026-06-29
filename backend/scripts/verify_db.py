import sys
import os

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db import SessionLocal
from backend.app.models import Preservative, LabResult, LiteratureEvidence

def verify_data():
    db = SessionLocal()
    try:
        preservatives_count = db.query(Preservative).count()
        lab_count = db.query(LabResult).count()
        lit_count = db.query(LiteratureEvidence).count()

        print("=== Database Seeding Verification ===")
        print(f"Total Preservatives Seeded: {preservatives_count}")
        print(f"Total Lab Results Seeded:     {lab_count}")
        print(f"Total Literature Citations:   {lit_count}")
        print("=====================================\n")

        # Let's fetch Sodium Benzoate to see if relations are working
        benzoate = db.query(Preservative).filter_by(ins_code="INS 211").first()
        if benzoate:
            print(f"Preservative: {benzoate.name} ({benzoate.ins_code})")
            print(f"  Category: {benzoate.category}")
            print(f"  FSSAI permitted limit: {benzoate.fssai_permitted_limit} {benzoate.fssai_limit_unit}")
            print(f"  EFSA ADI: {benzoate.efsa_adi_value} {benzoate.who_adi_unit}")
            print("  Seeded Lab Assays:")
            for lr in benzoate.lab_results:
                print(f"    - {lr.assay_type}: {lr.result_value} {lr.unit} at {lr.concentration} ug/mL ({lr.interpretation_text})")
            print("  Seeded Literature Evidence:")
            for lit in benzoate.literature_evidence:
                print(f"    - [{lit.publish_year}] {lit.citation_text}: {lit.finding_summary}")
        else:
            print("Sodium Benzoate not found!")

    finally:
        db.close()

if __name__ == "__main__":
    verify_data()
