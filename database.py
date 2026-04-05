import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# .env থেকে URL নিয়ে আসা
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    # নামের শেষে সেমিকোলন বা বাড়তি স্পেস থাকলে তা মুছে ফেলবে
    DATABASE_URL = DATABASE_URL.strip().replace(';', '')

# যদি কোনো কারণে URL খালি থাকে তবে ডিফল্ট সেট করা
if not DATABASE_URL:
    DATABASE_URL = "mysql+pymysql://root:@localhost/car_tracking_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()