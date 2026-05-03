from pydantic import BaseModel, ConfigDict, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from decimal import Decimal

# --- User Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str] = None

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    is_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

# --- Container Schemas ---

class ContainerBase(BaseModel):
    """
    Base properties for a container.
    """
    container_number: Optional[str] = Field(None, description="e.g., TRHU4488119")
    container_type: Optional[str] = Field(None, description="e.g., 40HC or 20 DRY VAN")
    seal_number: Optional[str] = Field(None, description="e.g., FX38844441")
    packages_count: Optional[int] = Field(None, description="e.g., 600")
    container_weight: Optional[Decimal] = Field(None, description="Weight in Kgs, e.g., 24144.960")

class ContainerCreate(ContainerBase):
    """Used for incoming data when creating a container."""
    pass

class ContainerResponse(ContainerBase):
    """Used for data leaving the API."""
    id: int
    bl_id: int

    # Allows Pydantic to read SQLAlchemy models directly
    model_config = ConfigDict(from_attributes=True)

# --- Bill of Lading (BL) Schemas ---

class BillOfLadingBase(BaseModel):
    """
    Core shipment details.
    Security: 'username' is mandatory to ensure every record is owned.
    """
    username: str = Field(..., min_length=1, description="Owner of the record")
    bl_number: str = Field(..., description="Unique BL Number, e.g., ONEYDXBF07691600")
    shipper_name: Optional[str] = None
    consignee_name: Optional[str] = None
    vessel_name: Optional[str] = None # e.g., RIO GRANDE EXPRESS
    port_of_loading: Optional[str] = None # e.g., JEBEL ALI
    port_of_discharge: Optional[str] = None # e.g., TEMA
    total_gross_weight: Optional[Decimal] = None # e.g., 48289.920
    raw_description: Optional[str] = None

class BLCreate(BillOfLadingBase):
    """Used when uploading a new shipment. Can include a list of containers."""
    containers: List[ContainerCreate] = []

class BLResponse(BillOfLadingBase):
    """The full shipment object returned to the frontend."""
    id: int
    created_at: datetime
    containers: List[ContainerResponse] = []

    model_config = ConfigDict(from_attributes=True)

# --- HS Code & Tax Schemas ---

class HSCodeBase(BaseModel):
    code: str = Field(..., max_length=10)
    description: str
    duty_rate: Optional[Decimal] = None
    vat_rate: Optional[Decimal] = Decimal("15.00")
    nhil_rate: Optional[Decimal] = Decimal("2.50")
    getfund_rate: Optional[Decimal] = Decimal("2.50")
    covid_levy: Optional[Decimal] = Decimal("1.00")

class HSCodeResponse(HSCodeBase):
    model_config = ConfigDict(from_attributes=True)

# --- Legal Note Schemas ---

class LegalNoteBase(BaseModel):
    section_number: Optional[int] = None
    chapter_number: Optional[int] = None
    note_type: str # 'SECTION' or 'CHAPTER'
    content: str

class LegalNoteResponse(LegalNoteBase):
    id: int
    model_config = ConfigDict(from_attributes=True)