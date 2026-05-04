import re
from decimal import Decimal
from typing import Dict, Any, List
from backend.schemas import BLCreate, ContainerCreate

class FreightParser:
    """
    Logic to extract structured logistics data from raw text.
    Targeting patterns found in global carriers like Maersk and MSC.
    """
    
    @staticmethod
    def extract_bl_data(text: str, username: str) -> BLCreate:
        # 1. Extract BL Number (e.g., ONEYDXBF07691600 or MEDU...)
        bl_match = re.search(r'(?:B/L|Bill of Lading|No\.)\s*:?\s*([A-Z0-9]{10,20})', text, re.I)
        bl_number = bl_match.group(1) if bl_match else "UNKNOWN_BL"

        # 2. Extract Total Gross Weight (e.g., 48289.920 Kgs)
        weight_match = re.search(r'Gross\s*Weight\s*:?\s*([\d,]+\.?\d*)', text, re.I)
        total_weight = None
        if weight_match:
            # Remove commas and convert to Decimal for precision
            clean_weight = weight_match.group(1).replace(',', '')
            total_weight = Decimal(clean_weight)

        # 3. Extract Port of Discharge (e.g., TEMA)
        pod_match = re.search(r'(?:Port of Discharge|Final Destination)\s*:?\s*([A-Z\s]+)', text, re.I)
        port_of_discharge = pod_match.group(1).strip() if pod_match else None

        # 4. Extract Cargo Description (e.g., 600 CARTONS CAR NEW SPARE PARTS)
        desc_match = re.search(r'(?:Description of Goods|Kind of Packages)\s*:?\s*(.*?)(?=\n\n|\Z)', text, re.S | re.I)
        raw_description = desc_match.group(1).strip() if desc_match else None

        # 5. Extract Container Details (Number and Type)
        # Looking for patterns like TRHU4488119 40HC
        container_list: List[ContainerCreate] = []
        container_matches = re.finditer(r'([A-Z]{4}\d{7})\s+(\d{2}[A-Z]{2,4})', text)
        
        for match in container_matches:
            container_list.append(ContainerCreate(
                container_number=match.group(1),
                container_type=match.group(2)
            ))

        return BLCreate(
            username=username,
            bl_number=bl_number,
            total_gross_weight=total_weight,
            port_of_discharge=port_of_discharge,
            raw_description=raw_description,
            containers=container_list
        )