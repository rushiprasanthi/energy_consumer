# energy_consumer
The Household Energy Consumption Analyzer is an affordable, full-stack software system that monitors domestic electricity usage through real-time data simulation and intelligent analytics. By leveraging a FastAPI backend and PostgreSQL database, it provides actionable insights and automated recommendations to help users reduce energy wastage 
⚡ Household Energy Consumption Analyzer
A full-stack, software-based IoT simulation and analytics system designed to monitor, analyze, and optimize domestic electricity usage. This project provides an affordable, hardware-independent solution for tracking energy telemetry and generating actionable energy-saving recommendations.

🚀 Key Features
Real-time Simulation: Simulates appliance-wise energy readings (voltage, current, power) via an interactive dashboard.

Intelligent Analytics: Uses a Pandas/NumPy-driven pipeline to identify peak usage hours, room-wise consumption, and appliance-level breakdown.

Outlier Detection: Automatically flags power anomalies using statistical thresholds.

Actionable Insights: Generates dynamic, prioritized recommendations to reduce electricity costs.

Relational Data Management: Stores all telemetry, profiles, and recommendations in a robust PostgreSQL database.

🛠️ Tech Stack
Frontend: React, Tailwind CSS

Backend: FastAPI, Uvicorn

Database & ORM: PostgreSQL, SQLAlchemy

Data Processing: Pandas, NumPy

⚙️ Setup & Execution
1. Database Configuration
Create a PostgreSQL database (e.g., energy_consumer).

Run the schema.sql file in your database tool to initialize the tables.

Update your connection string in backend/models.py:

Python
DATABASE_URL = "postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/YOUR_DATABASE_NAME"
2. Backend Setup
Bash
cd backend
python -m venv venv
# Activate: .\venv\Scripts\activate (Windows)
pip install -r requirements.txt
uvicorn app:app --reload
3. Frontend Setup
Bash
# In a new terminal
python -m http.server 3000
Open your browser to http://localhost:3000 to interact with the dashboard.

📂 Repository Structure
/analytics: Pandas logic for consumption insights.

/backend: FastAPI routes and SQLAlchemy models.

/frontend: React dashboard and UI components.

🤝 Contribution
Contributions are welcome! Please feel free to submit a Pull Request.

*This project was developed to provide an accessible, software-only alternative to expensive smart-meter hardware
