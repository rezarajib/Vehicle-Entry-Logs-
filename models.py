from sqlalchemy import Column, Integer, String, DateTime
from database import Base
import datetime

class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(50))
    location = Column(String(100))
    entry_time = Column(DateTime, default=datetime.datetime.now)
    image_path = Column(String(255))