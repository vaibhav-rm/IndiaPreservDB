import sys
import os
from datetime import date

# Add parent directory to path so app can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db import init_db, SessionLocal
from backend.app.models import Preservative, LabResult, LiteratureEvidence

def seed_database():
    print("Initializing database...")
    init_db()
    
    db = SessionLocal()
    try:
        # Clear existing tables to ensure clean seeding
        db.query(LiteratureEvidence).delete()
        db.query(LabResult).delete()
        db.query(Preservative).delete()
        db.commit()
        print("Existing database tables cleared.")

        # 1. Define Preservatives list
        preservatives_data = [
            {
                "ins_code": "INS 211",
                "name": "Sodium Benzoate",
                "common_names": ["benzoate of soda", "sodium salt of benzenecarboxylic acid"],
                "category": "Preservative",
                "fssai_permitted_limit": 120.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Fruit juices, pulps, sauces, carbonated drinks",
                "who_adi_value": 5.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 5.00,
                "efsa_notes": "Can form benzene (a known carcinogen) in presence of ascorbic acid (Vitamin C). Linked to hyperactivity.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 202",
                "name": "Potassium Sorbate",
                "common_names": ["sorbate", "potassium salt of sorbic acid"],
                "category": "Preservative",
                "fssai_permitted_limit": 1000.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Cheese, bakery, jams, dried fruits",
                "who_adi_value": 25.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 11.00,
                "efsa_notes": "Genotoxic at very high concentrations in vitro. Generally low toxicity in vivo.",
                "overall_risk_tier": "low"
            },
            {
                "ins_code": "INS 320",
                "name": "Butylated Hydroxyanisole (BHA)",
                "common_names": ["BHA", "butylated hydroxyanisole"],
                "category": "Antioxidant / Preservative",
                "fssai_permitted_limit": 200.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Fats, oils, fat emulsions, breakfast cereals",
                "who_adi_value": 0.50,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 1.00,
                "efsa_notes": "Classified as possibly carcinogenic to humans. Suspected endocrine disruptor.",
                "overall_risk_tier": "severe"
            },
            {
                "ins_code": "INS 321",
                "name": "Butylated Hydroxytoluene (BHT)",
                "common_names": ["BHT", "butylated hydroxytoluene"],
                "category": "Antioxidant / Preservative",
                "fssai_permitted_limit": 200.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Fats, oils, chewing gum",
                "who_adi_value": 0.30,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 0.25,
                "efsa_notes": "Liver and kidney effects observed at high doses in rodents. Endocrine concerns.",
                "overall_risk_tier": "severe"
            },
            {
                "ins_code": "INS 250",
                "name": "Sodium Nitrite",
                "common_names": ["nitrite", "sodium nitrite cure"],
                "category": "Preservative / Color Retention Agent",
                "fssai_permitted_limit": 100.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Cured and pickled meats, canned meats",
                "who_adi_value": 0.07,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 0.07,
                "efsa_notes": "Forms carcinogenic nitrosamines in the stomach. High acute toxicity.",
                "overall_risk_tier": "severe"
            },
            {
                "ins_code": "INS 251",
                "name": "Sodium Nitrate",
                "common_names": ["nitrate", "chile saltpeter"],
                "category": "Preservative",
                "fssai_permitted_limit": 500.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Cheese, meat products, cured meats",
                "who_adi_value": 3.70,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 3.70,
                "efsa_notes": "Reduced to nitrite by saliva and gut bacteria, presenting secondary risks.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 220",
                "name": "Sulfur Dioxide",
                "common_names": ["SO2", "sulfite", "sulfur dioxide gas"],
                "category": "Preservative / Bleaching Agent",
                "fssai_permitted_limit": 450.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Dried fruits, fruit syrups, dehydrated vegetables",
                "who_adi_value": 0.70,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 0.70,
                "efsa_notes": "Destroys Vitamin B1. Can trigger severe asthmatic attacks in sensitive individuals.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 223",
                "name": "Sodium Metabisulfite",
                "common_names": ["metabisulfite", "disodium metabisulfite"],
                "category": "Preservative / Antioxidant",
                "fssai_permitted_limit": 350.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Dried vegetables, beer, wine, potato products",
                "who_adi_value": 0.70,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 0.70,
                "efsa_notes": "Release sulfur dioxide gas, triggering asthma. Destroys thiamine.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 218",
                "name": "Methylparaben",
                "common_names": ["methyl p-hydroxybenzoate", "methyl paraben"],
                "category": "Preservative",
                "fssai_permitted_limit": 100.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Confectionery, beverages, sauces",
                "who_adi_value": 10.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 10.00,
                "efsa_notes": "Weak estrogenic activity. Associated with skin allergenicity and gut flora disruption.",
                "overall_risk_tier": "moderate"
            },
            {
                "ins_code": "INS 216",
                "name": "Propylparaben",
                "common_names": ["propyl p-hydroxybenzoate", "propyl paraben"],
                "category": "Preservative",
                "fssai_permitted_limit": 100.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Confectionery, starch-based desserts",
                "who_adi_value": 0.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 0.00,
                "efsa_notes": "EFSA withdrew the ADI due to reproductive and endocrine concerns in male rats.",
                "overall_risk_tier": "severe"
            },
            {
                "ins_code": "INS 282",
                "name": "Calcium Propionate",
                "common_names": ["propionate", "calcium propanoate"],
                "category": "Preservative",
                "fssai_permitted_limit": 5000.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Bread, bakery products, processed cheese",
                "who_adi_value": 999.00,  # 999 representing 'Not Specified' / unlimited
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 999.00,
                "efsa_notes": "Considered highly safe. Some reports of behavioral changes in children, but unproven.",
                "overall_risk_tier": "low"
            },
            {
                "ins_code": "INS 200",
                "name": "Sorbic Acid",
                "common_names": ["sorbic acid"],
                "category": "Preservative",
                "fssai_permitted_limit": 1000.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Cheese, bakery, beverages",
                "who_adi_value": 25.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 11.00,
                "efsa_notes": "Generally low concern. Rare instances of skin irritation.",
                "overall_risk_tier": "low"
            },
            {
                "ins_code": "INS 210",
                "name": "Benzoic Acid",
                "common_names": ["benzoic acid"],
                "category": "Preservative",
                "fssai_permitted_limit": 1000.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Fruit squashes, carbonated water, pickles",
                "who_adi_value": 5.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 5.00,
                "efsa_notes": "Converted to hippuric acid in liver. Mild irritant.",
                "overall_risk_tier": "moderate"
            },
            {
                "ins_code": "INS 621",
                "name": "Monosodium Glutamate",
                "common_names": ["MSG", "ajinomoto", "sodium glutamate"],
                "category": "Flavor Enhancer",
                "fssai_permitted_limit": 10000.00,  # GMP in most, or limit in specific categories
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Seasonings, noodles, soups, snacks",
                "who_adi_value": 999.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 30.00,
                "efsa_notes": "EFSA established an ADI of 30 mg/kg bw due to headaches, elevated blood pressure at high doses.",
                "overall_risk_tier": "moderate"
            },
            {
                "ins_code": "INS 110",
                "name": "Sunset Yellow FCF",
                "common_names": ["Yellow 6", "Sunset Yellow", "Orange Yellow S"],
                "category": "Food Color",
                "fssai_permitted_limit": 100.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Confectionery, beverages, ice creams",
                "who_adi_value": 4.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 1.00,
                "efsa_notes": "Part of Southampton study linked to hyperactivity. Lowered EFSA ADI.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 102",
                "name": "Tartrazine",
                "common_names": ["Yellow 5", "Tartrazine dye", "acid yellow 23"],
                "category": "Food Color",
                "fssai_permitted_limit": 100.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Confectionery, beverages, biscuits, snacks",
                "who_adi_value": 7.50,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 7.50,
                "efsa_notes": "Strongly linked to allergic reactions, asthma, and hyperactivity in kids.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 122",
                "name": "Carmoisine",
                "common_names": ["Azorubine", "Red 3", "carmoisine dye"],
                "category": "Food Color",
                "fssai_permitted_limit": 100.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Confectionery, beverages, fruit preparations",
                "who_adi_value": 4.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 1.00,
                "efsa_notes": "Link to hyperactivity in kids. Banned in US, heavily restricted in EU.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 133",
                "name": "Brilliant Blue FCF",
                "common_names": ["Blue 1", "Brilliant Blue"],
                "category": "Food Color",
                "fssai_permitted_limit": 100.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Confectionery, beverages",
                "who_adi_value": 12.50,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 6.00,
                "efsa_notes": "Can cross the blood-brain barrier. Associated with hypersensitivity.",
                "overall_risk_tier": "moderate"
            },
            {
                "ins_code": "INS 951",
                "name": "Aspartame",
                "common_names": ["aspartame sweetener", "Equal", "NutraSweet"],
                "category": "Artificial Sweetener",
                "fssai_permitted_limit": 700.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Soft drinks, desserts, chewing gum",
                "who_adi_value": 40.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 40.00,
                "efsa_notes": "Classified by WHO IARC as Group 2B (possibly carcinogenic to humans) in 2023. Contains phenylalanine.",
                "overall_risk_tier": "high"
            },
            {
                "ins_code": "INS 955",
                "name": "Sucralose",
                "common_names": ["Splenda", "sucralose sweetener"],
                "category": "Artificial Sweetener",
                "fssai_permitted_limit": 750.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Soft drinks, baked goods, confectionery",
                "who_adi_value": 15.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 15.00,
                "efsa_notes": "May impact gut microbiome and trigger insulin response. Heat instability concerns.",
                "overall_risk_tier": "moderate"
            },
            {
                "ins_code": "INS 950",
                "name": "Acesulfame Potassium",
                "common_names": ["Ace-K", "acesulfame K"],
                "category": "Artificial Sweetener",
                "fssai_permitted_limit": 1000.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Carbonated beverages, baked goods",
                "who_adi_value": 15.00,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 9.00,
                "efsa_notes": "Potential genotoxicity concerns raised by some independent studies; disputed by EFSA.",
                "overall_risk_tier": "moderate"
            },
            {
                "ins_code": "INS 224",
                "name": "Potassium Metabisulfite",
                "common_names": ["potassium disulfite"],
                "category": "Preservative / Antioxidant",
                "fssai_permitted_limit": 350.00,
                "fssai_limit_unit": "ppm",
                "fssai_food_category": "Fruit beverages, wines, dehydrated vegetables",
                "who_adi_value": 0.70,
                "who_adi_unit": "mg/kg bw",
                "efsa_adi_value": 0.70,
                "efsa_notes": "Sulfite sensitivity risk, destroys Vitamin B1.",
                "overall_risk_tier": "high"
            }
        ]

        preservative_instances = []
        for p in preservatives_data:
            pres = Preservative(
                ins_code=p["ins_code"],
                name=p["name"],
                common_names=p["common_names"],
                category=p["category"],
                fssai_permitted_limit=p["fssai_permitted_limit"],
                fssai_limit_unit=p["fssai_limit_unit"],
                fssai_food_category=p["fssai_food_category"],
                who_adi_value=p["who_adi_value"],
                who_adi_unit=p["who_adi_unit"],
                efsa_adi_value=p["efsa_adi_value"],
                efsa_notes=p["efsa_notes"],
                overall_risk_tier=p["overall_risk_tier"]
            )
            db.add(pres)
            preservative_instances.append(pres)
        
        # Flush to get IDs
        db.flush()
        print(f"Seeded {len(preservative_instances)} preservatives.")

        # Map by ins_code to add lab and literature data
        pres_map = {p.ins_code: p for p in preservative_instances}

        # 2. Lab Results Seeding
        # We will add realistic simulated lab toxicity results representing LC50, RBC Hemolysis, Seed Germination, etc.
        lab_data = [
            # Sodium Benzoate (INS 211)
            {
                "ins_code": "INS 211",
                "assay_type": "Brine Shrimp LC50",
                "concentration": 100.00,
                "result_value": 65.00,
                "unit": "% survival",
                "interpretation_text": "Moderate toxicity. Statistically significant decrease in survival compared to control.",
                "date_tested": date(2026, 4, 12),
                "raw_data_ref": "LabBook-2026-P12"
            },
            {
                "ins_code": "INS 211",
                "assay_type": "RBC Hemolysis",
                "concentration": 200.00,
                "result_value": 12.00,
                "unit": "% hemolysis",
                "interpretation_text": "Mild hemolytic activity on human erythrocytes, indicative of membrane destabilization at high concentrations.",
                "date_tested": date(2026, 4, 15),
                "raw_data_ref": "LabBook-2026-P14"
            },
            {
                "ins_code": "INS 211",
                "assay_type": "Seed Germination",
                "concentration": 1000.00,
                "result_value": 45.00,
                "unit": "% germination",
                "interpretation_text": "Substantial germination inhibition in Vigna radiata seeds. Root elongation reduced by 30%.",
                "date_tested": date(2026, 5, 2),
                "raw_data_ref": "LabBook-2026-P19"
            },
            # Potassium Sorbate (INS 202)
            {
                "ins_code": "INS 202",
                "assay_type": "Brine Shrimp LC50",
                "concentration": 100.00,
                "result_value": 88.00,
                "unit": "% survival",
                "interpretation_text": "Negligible acute toxicity to brine shrimp. Survival matches control.",
                "date_tested": date(2026, 4, 12),
                "raw_data_ref": "LabBook-2026-P12"
            },
            {
                "ins_code": "INS 202",
                "assay_type": "RBC Hemolysis",
                "concentration": 200.00,
                "result_value": 1.50,
                "unit": "% hemolysis",
                "interpretation_text": "No significant hemolytic activity. Membrane remains stable.",
                "date_tested": date(2026, 4, 15),
                "raw_data_ref": "LabBook-2026-P14"
            },
            # BHA (INS 320)
            {
                "ins_code": "INS 320",
                "assay_type": "Brine Shrimp LC50",
                "concentration": 50.00,
                "result_value": 28.00,
                "unit": "% survival",
                "interpretation_text": "High toxicity. LC50 calculated at 38 ug/mL. Severe developmental retardation observed in larvae.",
                "date_tested": date(2026, 4, 20),
                "raw_data_ref": "LabBook-2026-P15"
            },
            {
                "ins_code": "INS 320",
                "assay_type": "RBC Hemolysis",
                "concentration": 100.00,
                "result_value": 32.00,
                "unit": "% hemolysis",
                "interpretation_text": "Moderate hemolytic activity. High membrane disruption indicating cellular risk.",
                "date_tested": date(2026, 4, 22),
                "raw_data_ref": "LabBook-2026-P17"
            },
            # BHT (INS 321)
            {
                "ins_code": "INS 321",
                "assay_type": "Brine Shrimp LC50",
                "concentration": 50.00,
                "result_value": 35.00,
                "unit": "% survival",
                "interpretation_text": "High toxicity. LC50 at 43 ug/mL. High larval mortality.",
                "date_tested": date(2026, 4, 20),
                "raw_data_ref": "LabBook-2026-P15"
            },
            {
                "ins_code": "INS 321",
                "assay_type": "RBC Hemolysis",
                "concentration": 100.00,
                "result_value": 26.00,
                "unit": "% hemolysis",
                "interpretation_text": "Moderate hemolytic activity. Significant disruption of RBC membrane integrity.",
                "date_tested": date(2026, 4, 22),
                "raw_data_ref": "LabBook-2026-P17"
            },
            # Sodium Nitrite (INS 250)
            {
                "ins_code": "INS 250",
                "assay_type": "Brine Shrimp LC50",
                "concentration": 20.00,
                "result_value": 8.00,
                "unit": "% survival",
                "interpretation_text": "Severe toxicity. LC50 calculated at 11 ug/mL. Extremely toxic to aquatic model organisms.",
                "date_tested": date(2026, 4, 28),
                "raw_data_ref": "LabBook-2026-P18"
            },
            {
                "ins_code": "INS 250",
                "assay_type": "RBC Hemolysis",
                "concentration": 100.00,
                "result_value": 52.00,
                "unit": "% hemolysis",
                "interpretation_text": "Severe hemolytic activity. Complete breakdown of cell structure observed under microscope.",
                "date_tested": date(2026, 4, 30),
                "raw_data_ref": "LabBook-2026-P20"
            },
            {
                "ins_code": "INS 250",
                "assay_type": "Seed Germination",
                "concentration": 500.00,
                "result_value": 12.00,
                "unit": "% germination",
                "interpretation_text": "Severe germination inhibition. Radical development completely stunted.",
                "date_tested": date(2026, 5, 2),
                "raw_data_ref": "LabBook-2026-P21"
            },
            # Propylparaben (INS 216)
            {
                "ins_code": "INS 216",
                "assay_type": "Brine Shrimp LC50",
                "concentration": 50.00,
                "result_value": 14.00,
                "unit": "% survival",
                "interpretation_text": "Severe toxicity. Endocrine activity links to reproductive system degradation.",
                "date_tested": date(2026, 5, 10),
                "raw_data_ref": "LabBook-2026-P25"
            },
            {
                "ins_code": "INS 216",
                "assay_type": "RBC Hemolysis",
                "concentration": 100.00,
                "result_value": 41.00,
                "unit": "% hemolysis",
                "interpretation_text": "High hemolytic activity, indicating strong detergent-like interaction with lipid bilayers.",
                "date_tested": date(2026, 5, 12),
                "raw_data_ref": "LabBook-2026-P26"
            }
        ]

        for l in lab_data:
            pres = pres_map.get(l["ins_code"])
            if pres:
                res = LabResult(
                    preservative_id=pres.id,
                    assay_type=l["assay_type"],
                    concentration=l["concentration"],
                    result_value=l["result_value"],
                    unit=l["unit"],
                    interpretation_text=l["interpretation_text"],
                    date_tested=l["date_tested"],
                    raw_data_ref=l["raw_data_ref"]
                )
                db.add(res)
        
        # 3. Literature Evidence Seeding
        lit_data = [
            {
                "ins_code": "INS 211",
                "citation_text": "Piper PW. (1999). Yeast superoxide dismutase mutants reveal benzoic acid toxicity. Letters in Applied Microbiology, 29(1), 14-17.",
                "source_url": "https://pubmed.ncbi.nlm.nih.gov/10452317/",
                "finding_summary": "Indicates that sodium benzoate causes mitochondrial dysfunction and produces oxygen free radicals in eukaryotic cells.",
                "publish_year": 1999
            },
            {
                "ins_code": "INS 211",
                "citation_text": "McCann D, et al. (2007). Food additives and hyperactive behaviour in 3-year-old and 8/9-year-old children in the community: a randomised, double-blinded, placebo-controlled trial. The Lancet, 370(9598), 1560-1567.",
                "source_url": "https://pubmed.ncbi.nlm.nih.gov/17825405/",
                "finding_summary": "Demonstrated that mixtures of artificial food colors and sodium benzoate are associated with increased hyperactive behavior in children.",
                "publish_year": 2007
            },
            {
                "ins_code": "INS 320",
                "citation_text": "IARC Working Group on the Evaluation of Carcinogenic Risks to Humans. (1986). Some Halogenated Hydrocarbons and Pesticide Exposures. IARC Monographs, 40, 123-159.",
                "source_url": "https://publications.iarc.fr/58",
                "finding_summary": "Classified BHA as Group 2B (Possibly carcinogenic to humans) based on experimental animal stomach tumors.",
                "publish_year": 1986
            },
            {
                "ins_code": "INS 321",
                "citation_text": "Lanigan RS, Yamarik TA. (2002). Final report on the safety assessment of BHT. International Journal of Toxicology, 21 Suppl 2, 19-94.",
                "source_url": "https://pubmed.ncbi.nlm.nih.gov/12396675/",
                "finding_summary": "Synthesized evidence on non-genotoxic tumor promotion, liver toxicity, and endocrine outcomes under high chronic exposure.",
                "publish_year": 2002
            },
            {
                "ins_code": "INS 250",
                "citation_text": "IARC Monographs on the Evaluation of Carcinogenic Risks to Humans. (2010). Ingested Nitrate and Nitrite, and Cyanobacterial Peptide Toxins. Vol 94.",
                "source_url": "https://publications.iarc.fr/112",
                "finding_summary": "Ingested nitrate or nitrite under acidic conditions which prompt nitrosation is classified as probably carcinogenic to humans (Group 2A).",
                "publish_year": 2010
            },
            {
                "ins_code": "INS 216",
                "citation_text": "EFSA Scientific Panel on Food Additives. (2004). Opinion on Parabens. EFSA Journal, 83, 1-26.",
                "source_url": "https://www.efsa.europa.eu/en/efsajournal/pub/83",
                "finding_summary": "Withdrew the ADI for propylparaben due to significant adverse endocrine-disrupting effects on juvenile male rat reproductive organs.",
                "publish_year": 2004
            },
            {
                "ins_code": "INS 220",
                "citation_text": "Vally H, Misso NL, Madan V. (2009). Clinical effects of sulfite additives. Clinical & Experimental Allergy, 39(11), 1643-1651.",
                "source_url": "https://pubmed.ncbi.nlm.nih.gov/19445477/",
                "finding_summary": "Comprehensive overview of respiratory sensitivity (bronchoconstriction and asthma) triggered by sulfur dioxide and sulfites in food.",
                "publish_year": 2009
            },
            {
                "ins_code": "INS 951",
                "citation_text": "IARC Working Group on Evaluation of Carcinogenic Risks. (2023). Aspartame, Methyleugenol, and Isoeugenol. IARC Monographs, 134.",
                "source_url": "https://www.iarc.who.int/news-events/aspartame-hazard-and-risk-assessment-results-released/",
                "finding_summary": "Classified aspartame as possibly carcinogenic to humans (Group 2B) citing limited evidence for hepatocellular carcinoma in humans.",
                "publish_year": 2023
            }
        ]

        for lit in lit_data:
            pres = pres_map.get(lit["ins_code"])
            if pres:
                evidence = LiteratureEvidence(
                    preservative_id=pres.id,
                    citation_text=lit["citation_text"],
                    source_url=lit["source_url"],
                    finding_summary=lit["finding_summary"],
                    publish_year=lit["publish_year"]
                )
                db.add(evidence)

        db.commit()
        print("Database seeded successfully!")

    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
