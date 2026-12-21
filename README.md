# IoT Smart Building Energy and Occupancy Monitor

A database-backed, layered Python console application for monitoring smart building energy consumption, occupancy, sensor thresholds, alerts, and technician work orders.

## Project Structure

```
.
├── config.ini                  # MySQL and MongoDB connection settings
├── entity/                     # Entity classes (private _attributes, @property getters/setters, no business logic)
├── dao/                        # Service ABC, MySQL implementation, and MongoDB Activity Log DAO
├── exception/                  # Custom exception hierarchy (SmartBuildingException + 6 specific exceptions)
├── util/                       # PropertyUtil, DBConnUtil, MongoUtil
├── main/                       # MainModule (loop-driven console menu)
├── sql/
│   ├── 01_schema.sql           # 3NF MySQL schema (9 tables + vw_zone_daily_energy view)
│   ├── 02_sample_data.sql      # Sample data (>=5 rows per master table, 16 readings)
│   └── 03_reports.sql          # Report queries R1-R3
└── tests/
    └── test_smart_building.py  # 15 pytest unit tests covering TC01-TC08
```

## ER Diagram

```mermaid
erDiagram
    BUILDINGS ||--o{ ZONES : contains
    ZONES ||--o{ DEVICES : hosts
    DEVICES ||--o{ READINGS : produces
    DEVICES ||--o{ DEVICE_THRESHOLD_RULES : has
    THRESHOLD_RULES ||--o{ DEVICE_THRESHOLD_RULES : applies_to
    DEVICES ||--o{ ALERTS : triggers
    THRESHOLD_RULES ||--o{ ALERTS : causes
    READINGS ||--o{ ALERTS : linked_to
    DEVICES ||--o{ WORK_ORDERS : requires
    TECHNICIANS ||--o{ WORK_ORDERS : assigned_to
```

## Setup Instructions

### 1. MySQL Database Setup
Run the following commands to initialize the MySQL database and load sample data:
```bash
mysql -u root -p < sql/01_schema.sql
mysql -u root -p < sql/02_sample_data.sql
```
Create your local settings file from the included template, then update it with your MySQL `user` and `password`:
```bash
cp config.example.ini config.ini
```
`config.ini` is intentionally excluded from Git because it contains local credentials.

### 2. MongoDB Setup (Optional / Python Track)
If MongoDB is not installed on Manjaro Linux, you can install and start it (or run it via Docker):
```bash
# Using Docker (quickest):
docker run -d --name smart-building-mongo -p 27017:27017 mongo:latest
```
*(Note: If MongoDB is not running, the application still runs normally and skips MongoDB logging gracefully.)*

### 3. Running the Application
```bash
.venv/bin/python -m main.main_module
```

### 4. Running Unit Tests
```bash
.venv/bin/pytest -v
```

## Assumptions
- **MySQL Dialect**: Adapted from T-SQL to MySQL per user preference.
- **Physical Ranges (BR1)**: Temperature `[-50, 100] °C`, Power Meter `[0, 10000] kWh`, Occupancy `[0, 5000] count`.
- **Two-Slab Tariff (FR5)**: First `100.00 kWh` at `Rs. 5.50/kWh`; usage above `100.00 kWh` at `Rs. 8.00/kWh` (calculated using `decimal.Decimal`).

## AI Assistant Acknowledgment
This project was developed with assistance from an AI coding assistant.
