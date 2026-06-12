CREATE TABLE IF NOT EXISTS households (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    address TEXT,
    monthly_budget REAL,
    target_reduction REAL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS energy_readings (
    id SERIAL PRIMARY KEY,
    household_id INTEGER REFERENCES households(id),
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    voltage REAL,
    current REAL,
    power REAL,
    energy_kwh REAL,
    appliance_name TEXT,
    room_name TEXT
);

CREATE TABLE IF NOT EXISTS recommendations (
    id SERIAL PRIMARY KEY,
    household_id INTEGER REFERENCES households(id),
    recommendation_text TEXT NOT NULL,
    priority TEXT,
    estimated_saving_kwh REAL,
    estimated_saving_rupees REAL,
    is_applied BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);