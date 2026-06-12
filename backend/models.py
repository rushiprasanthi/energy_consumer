import os
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

class EnergyReading(Base):
    __tablename__ = "energy_readings"
    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey("households.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    voltage = Column(Float)
    current = Column(Float)
    power = Column(Float)
    energy_kwh = Column(Float)
    appliance_name = Column(String)
    room_name = Column(String)
    
class HouseholdProfile(Base):
    __tablename__ = "households"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    address = Column(String)
    monthly_budget = Column(Float)
    target_reduction = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey("households.id"))
    recommendation_text = Column(String)
    priority = Column(String)
    estimated_saving_kwh = Column(Float)
    estimated_saving_rupees = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_applied = Column(Boolean, default=False)

# UPDATED: Corrected password and database name
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:Bhavanarushi@localhost:5432/energy_consumer"
)
engine = create_engine(DATABASE_URL, echo=False, future=True)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)