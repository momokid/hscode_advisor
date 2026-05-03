import os
from dotenv import load_dotenv
from sqlalchemy import inspect
from database import engine, SessionLocal
from models import Base

# Load environment variables
load_dotenv()

def verify_database_structure():
    print("--- Starting Database Structural Verification ---")
    
    try:
        # 1. Test Connection
        with engine.connect() as connection:
            print("✅ Connection Successful: Python can talk to MySQL.")
            
        # 2. Check for Table Existence
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        # These are the tables we defined in models.py
        expected_tables = ["bills_of_lading", "containers", "hs_codes", "legal_notes"]
        
        print(f"Detected Tables in DB: {existing_tables}")
        
        missing_tables = [table for table in expected_tables if table not in existing_tables]
        
        if not missing_tables:
            print("✅ Integrity Check: All expected tables are present in the database.")
        else:
            print(f"⚠️ Warning: Missing tables found: {missing_tables}")
            print("Attempting to sync models with the database...")
            # create_all will create tables that don't exist yet
            Base.metadata.create_all(bind=engine)
            print("✅ Sync Complete: Missing tables have been created.")

        # 3. Test Session Logic
        db = SessionLocal()
        print("✅ Session Logic: Successfully created a database session.")
        db.close()
        
        print("--- Verification Complete: Your database is ready for the Parser! ---")

    except Exception as e:
        print(f"❌ Verification Failed: {str(e)}")
        print("\nPossible Issues:")
        print("- Is your MySQL service running?")
        print("- Are the credentials in your .env file correct?")
        print("- Did you create the 'freight_hscode_advisor' database in MySQL?")

if __name__ == "__main__":
    verify_database_structure()