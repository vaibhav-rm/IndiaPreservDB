from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from backend.app.db import get_db
from backend.app.models import Product, Preservative, RiskScore
from backend.app.services.off_client import fetch_and_cache_product, search_and_cache_off_products
from backend.app.services.scoring_engine import calculate_product_score
from pydantic import BaseModel
from datetime import datetime

router = APIRouter()

# Pydantic Schemas for Serialization
class RiskScoreSchema(BaseModel):
    score_value: float
    score_tier: str
    scoring_breakdown_json: Dict[str, Any]
    scoring_version: str

    class Config:
        orm_mode = True

class PreservativeBriefSchema(BaseModel):
    id: int
    ins_code: str
    name: str
    category: str
    overall_risk_tier: str

    class Config:
        orm_mode = True

class ProductBaseSchema(BaseModel):
    id: int
    barcode: str
    name: str
    brand: Optional[str] = None
    category: Optional[str] = None
    source: str
    
    class Config:
        orm_mode = True

class ProductBriefWithScoreSchema(ProductBaseSchema):
    risk_score: Optional[RiskScoreSchema] = None

class ProductDetailSchema(ProductBaseSchema):
    ingredients_raw_text: str
    last_synced_at: datetime
    risk_score: Optional[RiskScoreSchema] = None
    preservatives: List[PreservativeBriefSchema] = []
    suggested_alternatives: List[ProductBriefWithScoreSchema] = []

    class Config:
        orm_mode = True

class MissingProductSubmission(BaseModel):
    barcode: str
    product_name: str
    brand: Optional[str] = None
    ingredients_raw_text: Optional[str] = ""

def serialize_product_detail(product: Product, db: Session) -> dict:
    """Builds a full product detail dict, including dynamically resolved suggested_alternatives."""
    from backend.app.services.chat_service import get_alternatives
    alternatives = get_alternatives(product, db)

    def _rs(rs):
        if not rs:
            return None
        return {
            "score_value": float(rs.score_value),
            "score_tier": rs.score_tier,
            "scoring_breakdown_json": rs.scoring_breakdown_json,
            "scoring_version": rs.scoring_version,
        }

    return {
        "id": product.id,
        "barcode": product.barcode,
        "name": product.name,
        "brand": product.brand,
        "category": product.category,
        "source": product.source,
        "ingredients_raw_text": product.ingredients_raw_text or "",
        "last_synced_at": product.last_synced_at,
        "risk_score": _rs(product.risk_score),
        "preservatives": [
            {
                "id": p.id,
                "ins_code": p.ins_code,
                "name": p.name,
                "category": p.category,
                "overall_risk_tier": p.overall_risk_tier,
            }
            for p in product.preservatives
        ],
        "suggested_alternatives": [
            {
                "id": a.id,
                "barcode": a.barcode,
                "name": a.name,
                "brand": a.brand,
                "category": a.category,
                "source": a.source,
                "risk_score": _rs(a.risk_score),
            }
            for a in alternatives
        ],
    }

@router.get("/products", response_model=List[ProductDetailSchema])
def list_products(query: Optional[str] = Query(None), db: Session = Depends(get_db)):
    if query and len(query.strip()) >= 3:
        search_and_cache_off_products(query, db)
    
    products_query = db.query(Product)
    if query:
        products_query = products_query.filter(
            (Product.name.ilike(f"%{query}%")) | 
            (Product.brand.ilike(f"%{query}%")) |
            (Product.barcode == query)
        )
    return products_query.limit(20).all()

@router.get("/products/{id}")
def get_product(id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_product_detail(product, db)

@router.get("/barcode/{code}")
def get_product_by_barcode(code: str, db: Session = Depends(get_db)):
    cleaned_code = code.strip()
    product = fetch_and_cache_product(cleaned_code, db)
    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"Product with barcode '{cleaned_code}' was not found in local cache or Open Food Facts database."
        )
    return serialize_product_detail(product, db)

@router.post("/products/submit-missing")
def submit_missing_product(payload: MissingProductSubmission, db: Session = Depends(get_db)):
    # Verify if already exists
    existing = db.query(Product).filter(Product.barcode == payload.barcode).first()
    if existing:
        return {"success": False, "message": "Product barcode already exists in database.", "product_id": existing.id}

    # Save manual submission
    new_product = Product(
        barcode=payload.barcode,
        name=payload.product_name,
        brand=payload.brand or "Unknown",
        category="User Submitted",
        source="manual",
        ingredients_raw_text=payload.ingredients_raw_text or "",
        last_synced_at=datetime.utcnow()
    )
    db.add(new_product)
    db.flush()

    # If ingredients are provided, parse and score immediately
    detected_preservatives = []
    if payload.ingredients_raw_text:
        all_pres = db.query(Preservative).all()
        from backend.app.services.scoring_engine import detect_preservatives_in_text
        detected = detect_preservatives_in_text(payload.ingredients_raw_text, all_pres)
        
        # Helper to map
        from backend.app.models import product_preservatives
        
        for pres_id, method in detected.items():
            pres = db.query(Preservative).filter(Preservative.id == pres_id).first()
            if pres:
                detected_preservatives.append(pres)
                db.execute(
                    product_preservatives.insert().values(
                        product_id=new_product.id,
                        preservative_id=pres.id,
                        detected_via=method
                    )
                )
                
    # Calculate score
    score_val, score_tier, breakdown = calculate_product_score(detected_preservatives)
    
    risk_score = RiskScore(
        product_id=new_product.id,
        score_value=score_val,
        score_tier=score_tier,
        scoring_breakdown_json=breakdown,
        scoring_version="1.0.0"
    )
    db.add(risk_score)
    db.commit()

    return {
        "success": True, 
        "message": "Product submitted successfully. Toxicological evaluation completed.",
        "product_id": new_product.id
    }
