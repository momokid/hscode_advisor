from sqlalchemy import Column, Integer, String, Text, Numeric, Float, ForeignKey, Enum, Boolean, DateTime, TIMESTAMP, func
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base
import enum

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)

    # This must match the 'back_populates' name used in the BillOfLading model
    bl_records = relationship("BillOfLading", back_populates="owner")

class AnalysisStatus(enum.Enum):
    PENDING = "pending"
    ANALYZED = "analyzed"
    VERIFIED = "verified"
    
class BillOfLading(Base):
    __tablename__ = "bill_of_lading"

    id = Column(Integer, primary_key=True, index=True)
    bl_number = Column(String(100), unique=True, index=True, nullable=False)
    consignee = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=False) # Path to the PDF/Image
    user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner = relationship("User", back_populates="bl_records")
    containers = relationship("Container", back_populates="bl_parent", cascade="all, delete-orphan")

class Container(Base):
    __tablename__ = "containers"

    id = Column(Integer, primary_key=True, index=True)
    bl_id = Column(Integer, ForeignKey("bill_of_lading.id"))
    container_number = Column(String(20), index=True, nullable=False)
    container_type = Column(String(50), nullable=True) # e.g., 40HC, 20FT

    # Relationships
    bl_parent = relationship("BillOfLading", back_populates="containers")
    analysis = relationship("ShipmentAnalysis", back_populates="container", uselist=False, cascade="all, delete-orphan")
    
class HSCode(Base):
    """
    Lookup table for Ghana Customs Tariff rates.
    """
    __tablename__ = "hs_codes"

    code = Column(String(10), primary_key=True) 
    description = Column(Text, nullable=False)
    duty_rate = Column(Numeric(5, 2))
    vat_rate = Column(Numeric(5, 2), default=15.00)
    nhil_rate = Column(Numeric(5, 2), default=2.50)
    getfund_rate = Column(Numeric(5, 2), default=2.50)
    covid_levy = Column(Numeric(5, 2), default=1.00)

class LegalNote(Base):

    """
    Stores Section and Chapter notes for AI-assisted legal defense.
    """
    __tablename__ = "legal_notes"

    id = Column(Integer, primary_key=True, index=True)
    section_number = Column(Integer)
    chapter_number = Column(Integer)
    note_type = Column(Enum('SECTION', 'CHAPTER'))
    content = Column(Text, nullable=False)

class ShipmentAnalysis(Base):
    __tablename__ = "shipment_analysis"

    id = Column(Integer, primary_key=True, index=True)
    container_id = Column(Integer, ForeignKey("containers.id"))
    
    # Text Data
    raw_description = Column(Text, nullable=True) # From OCR/Parser
    edited_description = Column(Text, nullable=True) # After User Review
    
    # AI Results
    suggested_hscode = Column(String(20), nullable=True)
    confidence_score = Column(Float, nullable=True)
    
    # Final Decision
    final_hscode = Column(String(20), nullable=True)
    status = Column(Enum(AnalysisStatus), default=AnalysisStatus.PENDING)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    container = relationship("Container", back_populates="analysis")