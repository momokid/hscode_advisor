import os
import shutil
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

# Internal imports
from backend import models, database
from backend.routes.auth import get_current_user
from ..utils.parser import extract_text_from_file
from ..utils.ai_structurer import analyze_document_structure

router = APIRouter(prefix="/shipments", tags=["Shipments"])

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png", "tiff"}

@router.post("/upload")
async def upload_bl_file(
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # 1. Validate File
    file_ext = file.filename.split(".")[-1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Invalid file format.")

    # 2. Save File Physically
    unique_filename = f"{uuid4()}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Save failed: {str(e)}")

    # 3. Create initial DB record with placeholder BL number
    new_bl = models.BillOfLading(
        bl_number=f"PROC_{uuid4().hex[:6]}",
        file_path=file_path,
        user_id=current_user.id
    )
    db.add(new_bl)
    db.commit()
    db.refresh(new_bl)

    try:
        # 4. Extract Text (OCR/PDF Parser)
        raw_text = extract_text_from_file(file_path)

        # 5. AI Structuring (Gemini)
        structured_data = await analyze_document_structure(raw_text)
        
        # 6. Update BL with Real Data
        new_bl.bl_number = structured_data.get("bl_number", new_bl.bl_number)
        new_bl.consignee = structured_data.get("consignee", "Unknown Consignee")
        
        # 7. Create Container Cards and Shipment Analysis Entries
        for cont in structured_data.get("containers", []):
            container_entry = models.Container(
                bl_id=new_bl.id,
                container_number=cont.get("container_number"),
                container_type=cont.get("container_type")
            )
            db.add(container_entry)
            db.flush() # Secure the container ID

            analysis_entry = models.ShipmentAnalysis(
                container_id=container_entry.id,
                raw_description=cont.get("cargo_description"),
                status=models.AnalysisStatus.PENDING
            )
            db.add(analysis_entry)

        db.commit()

    except Exception as e:
        db.rollback()
        # Keep the file but log the error
        raise HTTPException(status_code=500, detail=f"AI Parsing failed: {str(e)}")

    return {
        "status": "success",
        "bl_id": new_bl.id,
        "bl_number": new_bl.bl_number,
        "consignee": new_bl.consignee,
        "containers_count": len(structured_data.get("containers", []))
    }