from sqlalchemy import Column, Integer, String, Text, Numeric, ForeignKey, Enum, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base

class BillOfLading(Base):
    """
    Main table for shipment headers. 
    Security: Includes 'username' to ensure data isolation between users.
    """
    __tablename__ = "bills_of_lading"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False) 
    # Example: 'ONEYDXBF07691600'
    bl_number = Column(String(100), unique=True, nullable=False, index=True)
    shipper_name = Column(Text)
    consignee_name = Column(Text)
    vessel_name = Column(String(255))
    port_of_loading = Column(String(100))
    port_of_discharge = Column(String(100))
    # Numeric(12, 3) captures precision for weights like 48289.920
    total_gross_weight = Column(Numeric(12, 3))
    raw_description = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.now())

    containers = relationship("Container", back_populates="owner_bl", cascade="all, delete-orphan")

class Container(Base):
    """
    Detailed container information linked to a Bill of Lading.
    """
    __tablename__ = "containers"

    id = Column(Integer, primary_key=True, index=True)
    bl_id = Column(Integer, ForeignKey("bills_of_lading.id", ondelete="CASCADE"))
    container_number = Column(String(20)) # e.g., 'TRHU4488119'
    container_type = Column(String(20))   # e.g., '40HC'
    seal_number = Column(String(50))      # e.g., 'FX38844441'
    packages_count = Column(Integer)      # e.g., 600
    container_weight = Column(Numeric(12, 3)) 

    owner_bl = relationship("BillOfLading", back_populates="containers")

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