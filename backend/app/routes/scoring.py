from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.db import get_db
from backend.app.models import RiskScore, Product

router = APIRouter()

@router.get("/products/{id}/score")
def get_product_score(id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
        
    score = db.query(RiskScore).filter(RiskScore.product_id == id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Risk score not computed for this product")

    return {
        "product_id": score.product_id,
        "score_value": float(score.score_value),
        "score_tier": score.score_tier,
        "scoring_breakdown_json": score.scoring_breakdown_json,
        "computed_at": score.computed_at.isoformat(),
        "scoring_version": score.scoring_version
    }
