from pathlib import Path
env_path = Path(__file__).parent / ".env"

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# 1. Load the .env file immediately
load_dotenv(dotenv_path=env_path)

# 2. Now fetch the variables
user = os.getenv("MYSQL_USER")
password = os.getenv("MYSQL_PASSWORD")
host = os.getenv("MYSQL_HOST")

port = os.getenv("MYSQL_PORT")
if port is None or port == "None":
    port = "3306"

db_name = os.getenv("MYSQL_DB")

# 3. Construct the URL
# mysql+mysqlconnector is often more stable with modern Python 3.13 
# but stick to pymysql if you have it installed.
SQLALCHEMY_DATABASE_URL = f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{db_name}"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()