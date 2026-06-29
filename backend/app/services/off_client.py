import urllib.request
import json
import re
from datetime import datetime
from sqlalchemy.orm import Session
from backend.app.models import Product, Preservative, product_preservatives, RiskScore
from backend.app.services.scoring_engine import calculate_product_score, detect_preservatives_in_text

OFF_API_URL = "https://world.openfoodfacts.org/api/v2/product/{barcode}.json"

def clean_ins_code(tag: str) -> str:
    """
    Converts OFF additive tags like 'en:e211' or 'en:e621' to standard FSSAI format 'INS 211' or 'INS 621'.
    """
    tag = tag.lower().strip()
    match = re.search(r'e(\d{3,4}[a-z]?)', tag)
    if match:
        num = match.group(1)
        return f"INS {num}"
    return ""

def cache_off_product_data(off_product: dict, db: Session) -> Product:
    """
    Takes an Open Food Facts product dictionary, parses details, detects preservatives,
    computes risk scores, saves/caches to the local database, and returns the Product object.
    """
    barcode = off_product.get("code") or off_product.get("_id")
    if not barcode:
        return None

    # Check local cache first
    product = db.query(Product).filter_by(barcode=str(barcode)).first()
    if product:
        return product

    name = off_product.get("product_name") or off_product.get("product_name_en") or "Unknown Product"
    brand = off_product.get("brands") or "Generic"
    category = off_product.get("categories") or "Uncategorized"
    
    # Clean multiple categories if returned as a long string
    if "," in category:
        category = category.split(",")[0].strip()

    ingredients_raw = off_product.get("ingredients_text") or off_product.get("ingredients_text_en") or ""

    # Create new product entry
    product = Product(
        barcode=str(barcode),
        name=name,
        brand=brand,
        category=category,
        source="off",
        ingredients_raw_text=ingredients_raw,
        last_synced_at=datetime.utcnow()
    )
    db.add(product)
    db.flush()  # Populates product.id

    # Detect Preservatives
    detected_preservatives = {}  # ID -> method

    # Method A: Match using OFF Additive Tags (E-numbers)
    additives_tags = off_product.get("additives_tags", [])
    all_ins_in_db = db.query(Preservative).all()
    ins_map = {p.ins_code: p for p in all_ins_in_db}

    for tag in additives_tags:
        ins = clean_ins_code(tag)
        if ins in ins_map:
            detected_preservatives[ins_map[ins].id] = "ins_code"

    # Method B: Match using ingredients text search
    if ingredients_raw:
        detected_text = detect_preservatives_in_text(ingredients_raw, all_ins_in_db)
        for pres_id, method in detected_text.items():
            if pres_id not in detected_preservatives:
                detected_preservatives[pres_id] = method

    # Save associations
    for pres_id, method in detected_preservatives.items():
        db.execute(
            product_preservatives.insert().values(
                product_id=product.id,
                preservative_id=pres_id,
                detected_via=method
            )
        )

    # Compute Risk Score & Save
    pres_objects = db.query(Preservative).filter(Preservative.id.in_(list(detected_preservatives.keys()))).all()
    score_val, score_tier, breakdown = calculate_product_score(pres_objects)

    risk_score = RiskScore(
        product_id=product.id,
        score_value=score_val,
        score_tier=score_tier,
        scoring_breakdown_json=breakdown,
        scoring_version="1.0.0"
    )
    db.add(risk_score)
    db.commit()

    return product

def fetch_and_cache_product(barcode: str, db: Session) -> Product:
    """
    Checks if a product is in the local cache. If not, fetches from the Open Food Facts API,
    cahces the parsed details and risk score, and returns the Product object.
    """
    # 1. Check local cache
    product = db.query(Product).filter_by(barcode=barcode).first()
    if product:
        return product

    # 2. Query Open Food Facts API
    url = OFF_API_URL.format(barcode=barcode)
    headers = {"User-Agent": "ScanSafe - India - Public Awareness Tool - Version 1.0.0"}
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as response:
            res_data = json.loads(response.read().decode())
            
        if res_data.get("status") != 1 or "product" not in res_data:
            return None
            
        off_product = res_data["product"]
        off_product["code"] = barcode
        return cache_off_product_data(off_product, db)
    except Exception as e:
        print(f"Error calling OFF API for {barcode}: {e}")
        return None

def search_and_cache_off_products(query: str, db: Session) -> list:
    """
    Queries Open Food Facts search API with the given keyword, imports the products,
    detects their food additives/preservatives, computes safety scores, and caches them in the local DB.
    """
    if not query or len(query.strip()) < 3:
        return []

    import urllib.parse
    escaped_query = urllib.parse.quote(query.strip())
    url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={escaped_query}&search_simple=1&action=process&json=1&page_size=10"
    headers = {"User-Agent": "ScanSafe - India - Public Awareness Tool - Version 1.0.0"}
    
    products = []
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=5) as response:
            res_data = json.loads(response.read().decode())
            
        off_products = res_data.get("products", [])
        for off_prod in off_products:
            code = off_prod.get("code") or off_prod.get("_id")
            if code and (off_prod.get("product_name") or off_prod.get("product_name_en")):
                cached = cache_off_product_data(off_prod, db)
                if cached:
                    products.append(cached)
    except Exception as e:
        print(f"Error calling OFF Search API for {query}: {e}")
        
    return products
