import google.generativeai as genai
import json
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Retrieve the key from your .env file
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

async def analyze_document_structure(raw_text: str):
    """
    Uses Gemini to extract structured logistics data from raw OCR text.
    """
    # Using the flash model for speed and cost-efficiency
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    You are an expert logistics document parser. Analyze the following Bill of Lading text 
    and extract the key details.
    
    TEXT:
    {raw_text}
    
    OUTPUT REQUIREMENTS:
    - Return ONLY a JSON object.
    - bl_number: The unique Bill of Lading identifier.
    - consignee: The company name receiving the goods.
    - containers: A list of objects, each containing:
        - container_number: The 11-character ISO code (e.g., MSKU1234567).
        - container_type: (e.g., 20FT, 40HC).
        - cargo_description: The specific description of goods for THIS container.
    
    JSON STRUCTURE:
    {{
        "bl_number": "string",
        "consignee": "string",
        "containers": [
            {{
                "container_number": "string",
                "container_type": "string",
                "cargo_description": "string"
            }}
        ]
    }}
    """

    response = await model.generate_content_async(prompt)
    
    # Clean the response to ensure it's valid JSON
    cleaned_json = response.text.replace("```json", "").replace("```", "").strip()
    return json.loads(cleaned_json)