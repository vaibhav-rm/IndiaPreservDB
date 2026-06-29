from typing import List, Dict, Any, Tuple
from decimal import Decimal
from sqlalchemy.orm import Session
from backend.app.models import Preservative, LabResult, LiteratureEvidence

SCANSafe_ALGORITHM_VERSION = "1.0.0"

def calculate_preservative_factors(pres: Preservative) -> Dict[str, Any]:
    """
    Calculate regulatory gap, lab toxicity, and literature severity factors for a single preservative.
    Returns values normalized between 0 and 1.
    """
    # 1. Regulatory Gap Factor (0 to 1)
    gap = 0.0
    fssai_limit = float(pres.fssai_permitted_limit) if pres.fssai_permitted_limit is not None else None
    
    # Collect ADIs (treat 999.0 as not specified)
    adis = []
    if pres.who_adi_value is not None and float(pres.who_adi_value) != 999.0:
        adis.append(float(pres.who_adi_value))
    if pres.efsa_adi_value is not None and float(pres.efsa_adi_value) != 999.0:
        adis.append(float(pres.efsa_adi_value))
        
    # If EFSA has withdrawn the ADI (set to 0.0 in seed data)
    # or if ADI is explicitly set to 0.0, we treat it as highly restricted/withdrawn
    if pres.efsa_adi_value is not None and float(pres.efsa_adi_value) == 0.0:
        adis.append(0.0)

    if fssai_limit is not None and adis:
        min_adi = min(adis)
        # Check gap between FSSAI permitted limit and the stricter international limit
        # Normalization: FSSAI is in ppm (mg/kg in food), ADI is in mg/kg body weight.
        # A higher FSSAI limit relative to ADI poses higher risk.
        # We calculate the gap factor as: (Limit - min_adi) / Limit if Limit > min_adi else 0
        if fssai_limit > min_adi:
            gap = (fssai_limit - min_adi) / fssai_limit
        else:
            gap = 0.0
    
    # 2. Lab Toxicity Factor (0 to 1)
    # Average of normalized results from active assays
    lab_scores = []
    for lr in pres.lab_results:
        val = float(lr.result_value)
        assay = lr.assay_type.lower()
        if "brine shrimp" in assay:
            # result_value is % survival. Lower survival = higher toxicity.
            lab_scores.append(max(0.0, 1.0 - (val / 100.0)))
        elif "hemolysis" in assay:
            # result_value is % hemolysis. Higher hemolysis = higher toxicity.
            lab_scores.append(min(1.0, val / 100.0))
        elif "seed germination" in assay:
            # result_value is % germination. Lower germination = higher toxicity.
            lab_scores.append(max(0.0, 1.0 - (val / 100.0)))

    lab_tox = sum(lab_scores) / len(lab_scores) if lab_scores else 0.0

    # 3. Literature Severity Factor (0 to 1)
    lit_severity = 0.0
    for lit in pres.literature_evidence:
        summary = lit.finding_summary.lower()
        # Evaluate severity of findings based on established risk terms
        if any(w in summary for w in ["carcinogenic", "cancer", "tumor", "tumorigenic", "iarc 2a", "iarc 2b"]):
            current_sev = 1.0
        elif any(w in summary for w in ["endocrine", "reproductive", "estrogenic", "hormone", "sperm", "testis"]):
            current_sev = 0.8
        elif any(w in summary for w in ["hyperactive", "hyperactivity", "adhd", "asthma", "allergy", "allergic", "bronchoconstriction"]):
            current_sev = 0.6
        elif any(w in summary for w in ["mitochondrial", "free radicals", "genotoxic", "dna damage"]):
            current_sev = 0.4
        else:
            current_sev = 0.2
        lit_severity = max(lit_severity, current_sev)

    # Base Risk calculation (Weights: 0.3 Regulatory, 0.4 Lab, 0.3 Literature)
    base_risk = (0.3 * gap + 0.4 * lab_tox + 0.3 * lit_severity) * 10.0

    return {
        "ins_code": pres.ins_code,
        "name": pres.name,
        "gap_factor": round(gap, 2),
        "lab_factor": round(lab_tox, 2),
        "lit_factor": round(lit_severity, 2),
        "base_risk": round(base_risk, 2)
    }

def calculate_product_score(preservatives: List[Preservative]) -> Tuple[float, str, Dict[str, Any]]:
    """
    Computes the cumulative product risk score, tier, and JSON breakdown.
    Returns: (score_value, score_tier, scoring_breakdown_dict)
    """
    if not preservatives:
        return (
            0.0,
            "Low Concern",
            {
                "version": SCANSafe_ALGORITHM_VERSION,
                "additives_detected": [],
                "cocktail_effect_applied": False,
                "cocktail_multiplier": 1.0,
                "message": "No flagged preservatives detected."
            }
        )

    breakdowns = []
    total_base_risk = 0.0

    for pres in preservatives:
        factor_details = calculate_preservative_factors(pres)
        breakdowns.append(factor_details)
        total_base_risk += factor_details["base_risk"]

    n = len(preservatives)
    cocktail_applied = n >= 2
    multiplier = 1.25 if cocktail_applied else 1.0

    # Apply multiplier and project to 0-100 scale (each base_risk is max 10.0)
    score_value = total_base_risk * multiplier * 10.0
    score_value = min(100.0, max(0.0, score_value))
    score_value = round(score_value, 2)

    # Determine Concern Tier
    if score_value < 30.0:
        tier = "Low Concern"
    elif score_value < 60.0:
        tier = "Moderate Concern"
    elif score_value < 85.0:
        tier = "High Concern"
    else:
        tier = "Avoid"

    breakdown_json = {
        "version": SCANSafe_ALGORITHM_VERSION,
        "additives_detected": breakdowns,
        "cocktail_effect_applied": cocktail_applied,
        "cocktail_multiplier": multiplier,
        "base_sum_risk": round(total_base_risk, 2),
        "message": f"Estimated cocktail effect applied ({multiplier}x) for {n} additives." if cocktail_applied else "Single additive score basis."
    }

    return score_value, tier, breakdown_json


import re

def detect_preservatives_in_text(ingredients_text: str, all_preservatives: List[Any]) -> Dict[int, str]:
    """
    Scans ingredients text for preservative names, common names, and INS/E-number variations.
    Returns a dictionary of {preservative_id: matching_method}.
    """
    detected = {}
    if not ingredients_text:
        return detected

    ingredients_lower = ingredients_text.lower()
    
    for pres in all_preservatives:
        matched = False
        method = "ingredient_text_match"

        # 1. Match full name (case-insensitive substring)
        if pres.name.lower() in ingredients_lower:
            matched = True

        # 2. Match common names
        if not matched:
            for common in pres.common_names:
                cn_lower = common.lower()
                if len(cn_lower) <= 3:
                    # Enforce word boundary for short abbreviations like MSG, BHA, BHT
                    if re.search(r'\b' + re.escape(cn_lower) + r'\b', ingredients_lower):
                        matched = True
                        break
                else:
                    if cn_lower in ingredients_lower:
                        matched = True
                        break

        # 3. Match INS/E-number variations (e.g. INS 211, E-211, e211, 211)
        if not matched:
            ins_num = pres.ins_code.split(" ")[-1]
            # Match formats:
            # - ins 211, ins-211, ins211, ins_211
            # - e 211, e-211, e211, e_211
            # - standalone 211 (often inside parentheses, e.g. "(211)" or "preservative 211")
            patterns = [
                r'\bins[-_\s]?' + re.escape(ins_num) + r'\b',
                r'\be[-_\s]?' + re.escape(ins_num) + r'\b',
                r'\b' + re.escape(ins_num) + r'\b'
            ]
            for pattern in patterns:
                if re.search(pattern, ingredients_lower):
                    matched = True
                    break

        if matched:
            detected[pres.id] = method

    return detected

