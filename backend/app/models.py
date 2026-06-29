import json
from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    Text,
    Date,
    DateTime,
    ForeignKey,
    Table,
    JSON,
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

# Many-to-many relationship helper table for product and preservative mapping
product_preservatives = Table(
    "product_preservatives",
    Base.metadata,
    Column("product_id", Integer, ForeignKey("products.id", ondelete="CASCADE"), primary_key=True),
    Column("preservative_id", Integer, ForeignKey("preservatives.id", ondelete="CASCADE"), primary_key=True),
    Column("detected_via", String(30), nullable=False),  # 'ins_code' | 'ingredient_text_match'
)

class Preservative(Base):
    __tablename__ = "preservatives"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ins_code = Column(String(20), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    # Storing array as JSON list for SQLite compatibility
    common_names = Column(JSON, default=list, nullable=False)
    category = Column(String(100), nullable=False)
    
    # FSSAI permitted limits
    fssai_permitted_limit = Column(Numeric(10, 2), nullable=True)
    fssai_limit_unit = Column(String(50), nullable=True)
    fssai_food_category = Column(Text, nullable=True)
    
    # International benchmarks
    who_adi_value = Column(Numeric(10, 2), nullable=True)
    who_adi_unit = Column(String(50), nullable=True)
    efsa_adi_value = Column(Numeric(10, 2), nullable=True)
    efsa_notes = Column(Text, nullable=True)
    
    overall_risk_tier = Column(String(20), nullable=False)  # 'low' | 'moderate' | 'high' | 'severe'

    # Relationships
    lab_results = relationship("LabResult", back_populates="preservative", cascade="all, delete-orphan")
    literature_evidence = relationship("LiteratureEvidence", back_populates="preservative", cascade="all, delete-orphan")
    products = relationship("Product", secondary=product_preservatives, back_populates="preservatives")

class LabResult(Base):
    __tablename__ = "lab_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    preservative_id = Column(Integer, ForeignKey("preservatives.id", ondelete="CASCADE"), nullable=False)
    assay_type = Column(String(100), nullable=False)  # 'Brine Shrimp LC50' | 'Seed Germination' | 'Antimicrobial' | 'RBC Hemolysis'
    concentration = Column(Numeric(10, 2), nullable=False)
    result_value = Column(Numeric(10, 2), nullable=False)
    unit = Column(String(50), nullable=False)
    interpretation_text = Column(Text, nullable=False)
    date_tested = Column(Date, nullable=False)
    raw_data_ref = Column(Text, nullable=True)

    preservative = relationship("Preservative", back_populates="lab_results")

class LiteratureEvidence(Base):
    __tablename__ = "literature_evidence"

    id = Column(Integer, primary_key=True, autoincrement=True)
    preservative_id = Column(Integer, ForeignKey("preservatives.id", ondelete="CASCADE"), nullable=False)
    citation_text = Column(Text, nullable=False)
    source_url = Column(Text, nullable=True)
    finding_summary = Column(Text, nullable=False)
    publish_year = Column(Integer, nullable=True)

    preservative = relationship("Preservative", back_populates="literature_evidence")

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    barcode = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    brand = Column(String(255), nullable=True)
    category = Column(String(255), nullable=True)
    source = Column(String(20), default="off", nullable=False)  # 'off' | 'manual'
    ingredients_raw_text = Column(Text, nullable=False)
    last_synced_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    preservatives = relationship("Preservative", secondary=product_preservatives, back_populates="products")
    risk_score = relationship("RiskScore", uselist=False, back_populates="product", cascade="all, delete-orphan")

class RiskScore(Base):
    __tablename__ = "risk_scores"

    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), primary_key=True)
    score_value = Column(Numeric(5, 2), nullable=False)  # 0 to 100
    score_tier = Column(String(30), nullable=False)  # 'Low Concern' | 'Moderate Concern' | 'High Concern' | 'Avoid'
    scoring_breakdown_json = Column(JSON, nullable=False)
    computed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    scoring_version = Column(String(20), nullable=False)

    product = relationship("Product", back_populates="risk_score")
