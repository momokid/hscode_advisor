import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Ensure .env is loaded
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")

async def quick_test():
    if not api_key:
        print("❌ ERROR: GEMINI_API_KEY not found in .env file!")
        return

    print(f"Checking API Key: {api_key[:8]}...")
    
    # Initialize the client
    client = genai.Client(api_key=api_key)
    
    test_description = "600 CARTONS CAR NEW SPARE PARTS"
    
    try:
        print("Sending request to Gemini (v1.5 Flash)...")
        # Use the fully qualified model name
        response = client.models.generate_content(
            model="gemini-flash-latest", # Use the alias
            contents=f"Act as a Ghana Customs Officer. Classify this cargo description into an 8-digit HS Code: {test_description}. Return JSON format only."
        )
        
        print("-" * 30)
        print("Gemini Response:")
        # In the new SDK, the text is accessed via .text
        print(response.text)
        print("-" * 30)
        print("✅ Connection Successful!")
        
    except Exception as e:
        print(f"❌ Connection Failed: {e}")
        print("\nTip: If you still see 404, check if your API key is restricted to a specific Google Cloud project in AI Studio.")

if __name__ == "__main__":
    asyncio.run(quick_test())