from fastapi import FastAPI, Depends, HTTPException, status,Depends, File, UploadFile
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from google import genai
import json
from dotenv import load_dotenv
from backend.database import engine, get_db
from backend.models import Base, BillOfLading, Container
from backend.schemas import BLCreate, BLResponse
from backend.parser import FreightParser
from backend.services.pdf_handler import PDFHandler
from backend.routes import auth, shipments
import os

# Load environment variables
load_dotenv()

# 1. Initialize Database Tables
Base.metadata.create_all(bind=engine)

# Initialize the Gemini Client globally in main.py
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI(title="Freight HSCode Advisor API")

# 2. Security: CORS Configuration
# In production, replace "*" with your specific frontend domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"], # Standard React port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router)
app.include_router(shipments.router)

# 
@app.get("/")
def health_check():
    return {"status": "online", "security": "CORS_active", "database": "connected"}

# 3. Endpoint: Process Raw Text (The "Dry Run")
@app.post("/process-bl", response_model=BLCreate, status_code=status.HTTP_200_OK)
def process_shipment_text(raw_text: str, username: str):
    """
    Parses raw text into structured data. 
    This does NOT save to the database yet, allowing for a review phase.
    """
    try:
        parsed_data = FreightParser.extract_bl_data(raw_text, username)
        return parsed_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, 
            detail=f"Could not parse shipment data: {str(e)}"
        )

# 4. Endpoint: Save Verified Data to Database
@app.post("/save-bl", response_model=BLResponse, status_code=status.HTTP_201_CREATED)
def save_shipment(bl_data: BLCreate, db: Session = Depends(get_db)):
    """
    Commits the reviewed shipment and its containers to MySQL.
    """
    # Check if BL already exists to prevent duplicates
    existing_bl = db.query(BillOfLading).filter(BillOfLading.bl_number == bl_data.bl_number).first()
    if existing_bl:
        raise HTTPException(status_code=400, detail="Bill of Lading number already exists.")

    # Create the Header (BL)
    new_bl = BillOfLading(
        username=bl_data.username,
        bl_number=bl_data.bl_number,
        shipper_name=bl_data.shipper_name,
        consignee_name=bl_data.consignee_name,
        vessel_name=bl_data.vessel_name,
        port_of_loading=bl_data.port_of_loading,
        port_of_discharge=bl_data.port_of_discharge,
        total_gross_weight=bl_data.total_gross_weight,
        raw_description=bl_data.raw_description
    )
    
    db.add(new_bl)
    db.flush() # Gets the ID without committing yet

    # Create the Child Records (Containers)
    for cont in bl_data.containers:
        new_container = Container(
            bl_id=new_bl.id,
            container_number=cont.container_number,
            container_type=cont.container_type,
            seal_number=cont.seal_number,
            packages_count=cont.packages_count,
            container_weight=cont.container_weight
        )
        db.add(new_container)

    db.commit()
    db.refresh(new_bl)
    return new_bl

@app.post("/process-bl-file", response_model=BLCreate)
async def process_bl_file(username: str, file: UploadFile = File(...)):
    """
    The 'Process' Button Logic:
    1. Receives the PDF/Image.
    2. Extracts raw text via PDFHandler.
    3. Parses structured data via FreightParser.
    """
    # 1. Read file into memory
    file_bytes = await file.read()
    
    # 2. Extract Text
    raw_text = PDFHandler.extract_text(file_bytes)
    
    if "ERROR" in raw_text:
        raise HTTPException(status_code=400, detail=raw_text)
    
    # 3. Parse Data (Regex Engine)
    try:
        parsed_data = FreightParser.extract_bl_data(raw_text, username)
        return parsed_data
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Parsing failed: {str(e)}")

@app.post("/analyze-shipment")
async def analyze_shipment(description: str):
    """
    Takes the extracted cargo description and gets HS Code suggestions.
    """
    prompt = f"""
    Act as a professional Ghana Customs Officer. 
    Classify this cargo description: "{description}"
    
    Requirements:
    1. Provide the most accurate 8-digit HS Code.
    2. Provide the official Tariff Description.
    3. Provide a 'Justification' based on World Customs Organization rules.
    4. Estimate Ghana Tax Rates: Import Duty, VAT (15%), NHIL (2.5%), GETFund (2.5%).

    Return ONLY a valid JSON object.
    """

    try:
        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt
        )
        
        # Parse the AI response string into a Python Dictionary
        # We strip potential markdown backticks that AI sometimes adds
        clean_json = response.text.replace('```json', '').replace('```', '').strip()
        analysis = json.loads(clean_json)
        
        return analysis

    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"HS Code Advisor failed: {str(e)}"
        )
