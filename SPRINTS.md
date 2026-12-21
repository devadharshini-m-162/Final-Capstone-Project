# Sprint Summary — IoT Smart Building Energy and Occupancy Monitor

This document records the work completed for the Final Capstone project, following the three-sprint plan in the assignment brief.

## Sprint 1 — Database and Domain Model

**Goal:** Design the database and create the basic project structure and domain model.

### Work completed

- Created a layered Python project structure with `entity`, `dao`, `exception`, `util`, `main`, `sql`, and `tests` packages.
- Designed a normalized relational database schema for buildings, zones, devices, readings, threshold rules, alerts, technicians, and work orders.
- Created the `device_threshold_rules` junction table to implement the required many-to-many relationship between devices and threshold rules.
- Added primary keys, foreign keys, `UNIQUE`, `NOT NULL`, `CHECK`, and enum constraints where required.
- Created the `vw_zone_daily_energy` SQL view to support the daily energy report.
- Added sample data for the master tables and sensor readings.
- Created SQL report queries for energy used per zone per day, currently offline devices, and work orders by status.
- Created entity classes using private-style attributes, default values, parameterized constructors, and property getters/setters.
- Created and saved the ER diagram in PNG and SVG formats.

### Evidence

- [Schema script](sql/01_schema.sql)
- [Sample-data script](sql/02_sample_data.sql)
- [Report-query script](sql/03_reports.sql)
- [ER diagram](er_diagram.png)
- [Entity classes](entity/)

## Sprint 2 — Data Access and Business Logic

**Goal:** Build database connectivity, service operations, business rules, exceptions, and MongoDB activity logging.

### Work completed

- Added `config.ini`-based database configuration and a safe `config.example.ini` template for GitHub.
- Implemented the MySQL connection utility and MongoDB helper utility.
- Created the abstract base class `ISmartBuildingService` as the service contract.
- Implemented parameterized SQL queries for all main operations.
- Implemented FR1: register buildings, zones, and devices.
- Implemented FR2: add readings and simulate readings.
- Implemented FR3: create threshold rules, assign rules to devices, and create alerts for breaches.
- Implemented FR4: create, assign, and close work orders.
- Implemented FR5: calculate zone energy cost using the required two-slab tariff with `decimal.Decimal`.
- Implemented BR1: reject readings outside physical sensor ranges.
- Implemented BR2: mark devices with no reading for 30 minutes as offline.
- Implemented BR3: prevent a duplicate alert for the same device/rule breach within five minutes.
- Implemented BR4: allow work-order assignment only when the selected technician is available.
- Added user-defined exceptions for invalid readings, offline devices, duplicate alerts, unavailable technicians, missing records, and invalid values.
- Added MongoDB `activity_log` support. Successful operations log an operation name, related record ID, actor, timestamp, and details object.
- Added MongoDB queries for record ID, date range, and operation counts using aggregation.
- Used transactions for multi-table changes, including adding readings, assigning work orders, and closing work orders.

### Evidence

- [Service contract](dao/i_smart_building_service.py)
- [Service implementation](dao/smart_building_service_impl.py)
- [MongoDB activity DAO](dao/mongo_activity_dao.py)
- [Database connection utility](util/db_conn_util.py)
- [MongoDB utility](util/mongo_util.py)
- [Custom exceptions](exception/custom_exceptions.py)

## Sprint 3 — Console Application, Testing, and Delivery

**Goal:** Provide a usable menu-driven application, tests, documentation, and a GitHub-ready submission.

### Work completed

- Created a loop-driven console application with menu options for FR1-FR5, BR2, reports R1-R3, MongoDB activity logs, and Exit.
- Added input validation for empty text, integers, and decimal values.
- Added friendly handling of custom exceptions so invalid actions do not stop the menu.
- Added the MongoDB menu option to show counts by operation, find logs by record ID, and show recent logs.
- Added 15 pytest unit tests covering business rules, lifecycle updates, tariff calculation, reports, missing-record handling, and input validation.
- Verified the test suite: **15 tests passed**.
- Created README setup, database, MongoDB, run, and test instructions.
- Added `.gitignore` to prevent credentials, virtual environments, cache files, and IDE files from being committed.
- Added `config.example.ini` so the project can be set up safely after cloning.
- Initialized the Git repository and pushed the project to GitHub.

### Evidence

- [Console main module](main/main_module.py)
- [Test suite](tests/test_smart_building.py)
- [README](README.md)
- [.gitignore](.gitignore)
- [GitHub repository](https://github.com/devadharshini-m-162/Final-Capstone-Project)

## Final Deliverables

- SQL schema, sample data, and report-query scripts
- ER diagram
- Entity classes and layered application structure
- Service interface and implementation
- MySQL and MongoDB utilities
- MongoDB activity logging
- Custom exceptions and validation
- Menu-driven console application
- Fifteen passing unit tests
- README, configuration template, and GitHub repository
