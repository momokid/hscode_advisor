import os
import google.generativeai as genai
from dotenv import load_dotenv
from decimal import Decimal

load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

class HSAdvisorService:
    """
    Analyzes cargo descriptions to provide Ghana-specific HS Code 
    classifications and tax estimations.
    """

    @staticmethod
    async def get_hs_suggestion(description: str):
        prompt = f"""
        You are an expert Ghana Customs Technical Officer. 
        Analyze the following cargo description from a Bill of Lading:
        "{description}"

        Tasks:
        1. Identify the most accurate 8-digit or 10-digit HS Code.
        2. Provide a brief legal justification based on the General Interpretative Rules (GIR).
        3. Estimate the following Ghana tax rates (standard rates if specific not known):
           - Import Duty
           - VAT (Standard 15%)
           - NHIL (2.5%)
           - GETFund (2.5%)

        Return the response ONLY in this JSON format:
        {{
            "hs_code": "string",
            "description": "official tariff description",
            "justification": "string",
            "duty_rate": float,
            "vat_rate": 15.0,
            "nhil_rate": 2.5,
            "getfund_rate": 2.5,
            "confidence_score": float
        }}
        """

        try:
            response = model.generate_content(prompt)
            # Clean the response text (remove markdown backticks if present)
            raw_json = response.text.replace('```json', '').replace('```', '').strip()
            return raw_json
        except Exception as e:
            return {{"error": f"AI Classification failed: {str(e)}"}}