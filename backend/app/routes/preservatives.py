from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.db import get_db
from backend.app.models import Preservative
from pydantic import BaseModel

router = APIRouter()

# Pydantic Schemas for Response Serialization
class LabResultSchema(BaseModel):
    id: int
    assay_type: str
    concentration: float
    result_value: float
    unit: str
    interpretation_text: str
    date_tested: str
    raw_data_ref: Optional[str] = None

    class Config:
        orm_mode = True

class LiteratureEvidenceSchema(BaseModel):
    id: int
    citation_text: str
    source_url: Optional[str] = None
    finding_summary: str
    publish_year: Optional[int] = None

    class Config:
        orm_mode = True

class PreservativeBaseSchema(BaseModel):
    id: int
    ins_code: str
    name: str
    common_names: List[str]
    category: str
    overall_risk_tier: str

    class Config:
        orm_mode = True

class PreservativeDetailSchema(PreservativeBaseSchema):
    fssai_permitted_limit: Optional[float] = None
    fssai_limit_unit: Optional[str] = None
    fssai_food_category: Optional[str] = None
    who_adi_value: Optional[float] = None
    who_adi_unit: Optional[str] = None
    efsa_adi_value: Optional[float] = None
    efsa_notes: Optional[str] = None
    lab_results: List[LabResultSchema] = []
    literature_evidence: List[LiteratureEvidenceSchema] = []

    class Config:
        orm_mode = True

@router.get("/preservatives", response_model=List[PreservativeBaseSchema])
def list_preservatives(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Preservative)
    if category:
        query = query.filter(Preservative.category.ilike(category))
    return query.all()

@router.get("/preservatives/{id_or_ins}", response_model=PreservativeDetailSchema)
def get_preservative(id_or_ins: str, db: Session = Depends(get_db)):
    # Check if id_or_ins is an integer ID or a string INS code
    preservative = None
    if id_or_ins.isdigit():
        preservative = db.query(Preservative).filter(Preservative.id == int(id_or_ins)).first()
    
    if not preservative:
        # Match case-insensitive on INS code, e.g. "ins 211" or "INS 211"
        preservative = db.query(Preservative).filter(Preservative.ins_code.ilike(id_or_ins.strip())).first()
        
    if not preservative:
        # Match name if still not found
        preservative = db.query(Preservative).filter(Preservative.name.ilike(id_or_ins.strip())).first()

    if not preservative:
        raise HTTPException(status_code=404, detail=f"Preservative '{id_or_ins}' not found")

    # Serialize date objects from lab results
    serialized_results = []
    for lr in preservative.lab_results:
        serialized_results.append({
            "id": lr.id,
            "assay_type": lr.assay_type,
            "concentration": float(lr.concentration),
            "result_value": float(lr.result_value),
            "unit": lr.unit,
            "interpretation_text": lr.interpretation_text,
            "date_tested": lr.date_tested.isoformat(),
            "raw_data_ref": lr.raw_data_ref
        })

    # Return constructed detail
    return {
        "id": preservative.id,
        "ins_code": preservative.ins_code,
        "name": preservative.name,
        "common_names": preservative.common_names,
        "category": preservative.category,
        "fssai_permitted_limit": float(preservative.fssai_permitted_limit) if preservative.fssai_permitted_limit is not None else None,
        "fssai_limit_unit": preservative.fssai_limit_unit,
        "fssai_food_category": preservative.fssai_food_category,
        "who_adi_value": float(preservative.who_adi_value) if preservative.who_adi_value is not None else None,
        "who_adi_unit": preservative.who_adi_unit,
        "efsa_adi_value": float(preservative.efsa_adi_value) if preservative.efsa_adi_value is not None else None,
        "efsa_notes": preservative.efsa_notes,
        "overall_risk_tier": preservative.overall_risk_tier,
        "lab_results": serialized_results,
        "literature_evidence": preservative.literature_evidence
    }
