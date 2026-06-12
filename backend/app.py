from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
from contextlib import contextmanager
import pandas as pd
import numpy as np
import sys
import os

# Ensure Python can find the analytics folder regardless of where you run the server from
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import Database Models
try:
    from .models import EnergyReading, HouseholdProfile, Recommendation, Session, engine
except (ImportError, ValueError):
    try:
        from backend.models import EnergyReading, HouseholdProfile, Recommendation, Session, engine
    except ImportError:
        from models import EnergyReading, HouseholdProfile, Recommendation, Session, engine

# Import the Advanced Analytics Engine
try:
    from analytics.analyzer import analyze_consumption
except ImportError:
    try:
        from analyzer import analyze_consumption
    except ImportError:
        print("Warning: Could not import analyzer.py. Running in basic mode.")
        analyze_consumption = None

app = FastAPI(title="Energy Consumption Analyzer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- NEW: Safe Database Connection Manager ---
@contextmanager
def get_db_session():
    db = Session()
    try:
        yield db
    finally:
        db.close() # Prevents memory leaks and connection freezing!

# --- NEW: Automatic Household Seeding ---
def init_default_household():
    with get_db_session() as db:
        if not db.query(HouseholdProfile).first():
            default_household = HouseholdProfile(
                name="Default Smart Home",
                address="123 Python Avenue",
                monthly_budget=5000.0,
                target_reduction=15.0
            )
            db.add(default_household)
            db.commit()
            print("Successfully created the default Household Profile!")

# Run the initialization
init_default_household()


@app.post("/api/readings")
def add_reading(reading: dict):
    with get_db_session() as db:
        try:
            new_reading = EnergyReading(
                household_id=reading.get("household_id", 1),
                timestamp=datetime.fromisoformat(reading.get("timestamp", datetime.now().isoformat())),
                voltage=reading["voltage"],
                current=reading["current"],
                power=reading["power"],
                energy_kwh=reading["energy_kwh"],
                appliance_name=reading.get("appliance_name", "Unknown"),
                room_name=reading.get("room_name", "Unknown")
            )
            db.add(new_reading)
            db.commit()
            return {"status": "success", "reading_id": new_reading.id}
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/readings")
def get_readings(household_id: int = 1, limit: int = 100):
    with get_db_session() as db:
        readings = db.query(EnergyReading).order_by(
            EnergyReading.timestamp.desc()
        ).limit(limit).all()
        
        return {
            "count": len(readings),
            "readings": [
                {
                    "id": r.id,
                    "timestamp": r.timestamp.isoformat(),
                    "voltage": r.voltage,
                    "current": r.current,
                    "power": r.power,
                    "energy_kwh": r.energy_kwh,
                    "appliance": r.appliance_name,
                    "room": r.room_name
                }
                for r in readings
            ]
        }

@app.get("/api/readings/summary/{household_id}")
def get_summary(household_id: int, period: str = "day"):
    with get_db_session() as db:
        if period == "day":
            start = datetime.now() - timedelta(days=1)
        elif period == "week":
            start = datetime.now() - timedelta(days=7)
        elif period == "month":
            start = datetime.now() - timedelta(days=30)
        else:
            start = datetime.now() - timedelta(days=1)
        
        readings = db.query(EnergyReading).filter(
            EnergyReading.timestamp >= start
        ).all()
        
        if not readings:
            return {
                "period": period,
                "total_energy_kwh": 0,
                "avg_power_watts": 0,
                "max_power_watts": 0,
                "estimated_cost_rupees": 0
            }
        
        df = pd.DataFrame([
            {
                "timestamp": r.timestamp,
                "power": r.power,
                "energy_kwh": r.energy_kwh,
                "appliance_name": r.appliance_name, 
                "room_name": r.room_name 
            }
            for r in readings
        ])
        
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        
        if analyze_consumption:
            insights = analyze_consumption(df)
            
            for rec in insights.get("recommendations", []):
                existing_rec = db.query(Recommendation).filter(
                    Recommendation.household_id == household_id,
                    Recommendation.recommendation_text == rec["text"]
                ).first()
                
                if not existing_rec:
                    new_rec = Recommendation(
                        household_id=household_id,
                        recommendation_text=rec["text"],
                        priority=rec["priority"],
                        estimated_saving_kwh=rec["saving_kwh"],
                        estimated_saving_rupees=rec["saving_rupees"]
                    )
                    db.add(new_rec)
            db.commit()

            return {
                "period": period,
                "total_energy_kwh": insights["summary"]["total_energy_kwh"],
                "avg_power_watts": insights["summary"]["avg_power_watts"],
                "max_power_watts": insights["summary"]["max_power_watts"],
                "estimated_cost_rupees": insights["summary"]["estimated_cost_rupees"],
                "appliance_breakdown": insights["patterns"].get("appliance_breakdown", {}),
                "room_breakdown": insights["patterns"].get("room_breakdown", {}),
                "outliers": insights.get("outliers", [])
            }
        else:
            total_energy = df["energy_kwh"].sum()
            return {
                "period": period,
                "total_energy_kwh": round(total_energy, 2),
                "avg_power_watts": round(df["power"].mean(), 2),
                "max_power_watts": round(df["power"].max(), 2),
                "estimated_cost_rupees": round(total_energy * 8.5, 2)
            }

@app.get("/api/recommendations/{household_id}")
def get_recommendations(household_id: int):
    with get_db_session() as db:
        recommendations = db.query(Recommendation).filter(
            Recommendation.household_id == household_id,
            Recommendation.is_applied == False
        ).order_by(Recommendation.created_at.desc()).all()
        
        return {
            "count": len(recommendations),
            "recommendations": [
                {
                    "id": r.id,
                    "text": r.recommendation_text,
                    "priority": r.priority,
                    "saving_kwh": r.estimated_saving_kwh,
                    "saving_rupees": r.estimated_saving_rupees
                }
                for r in recommendations
            ]
        }

@app.post("/api/recommendations/{recommendation_id}/apply")
def apply_recommendation(recommendation_id: int):
    with get_db_session() as db:
        rec = db.query(Recommendation).filter(Recommendation.id == recommendation_id).first()
        if rec:
            rec.is_applied = True
            db.commit()
            return {"status": "success", "message": "Recommendation applied"}
        raise HTTPException(status_code=404, detail="Recommendation not found")

@app.get("/api/simulate/reading")
def simulate_reading(household_id: int = 1):
    voltage = 220 + np.random.normal(0, 5)
    current = np.random.uniform(0.5, 15)
    power = voltage * current * 0.95
    energy_kwh = power / 1000 * 0.0167
    
    appliances = ["AC", "Fan", "LED Light", "TV", "Washing Machine", "Geyser", "Refrigerator"]
    rooms = ["Living Room", "Kitchen", "Bedroom", "Bathroom"]
    
    reading = {
        "timestamp": datetime.now().isoformat(),
        "voltage": round(voltage, 2),
        "current": round(current, 2),
        "power": round(power, 2),
        "energy_kwh": round(energy_kwh, 4),
        "appliance_name": appliances[np.random.randint(0, len(appliances))],
        "room_name": rooms[np.random.randint(0, len(rooms))],
        "household_id": household_id
    }
    
    add_reading(reading)
    return reading

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)