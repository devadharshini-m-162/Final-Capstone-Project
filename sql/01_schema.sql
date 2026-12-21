-- ============================================================================
-- IoT Smart Building Energy and Occupancy Monitor - MySQL Schema (3NF)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS smart_building_db;
USE smart_building_db;

-- Drop tables in reverse dependency order for clean re-runs
DROP VIEW IF EXISTS vw_zone_daily_energy;
DROP TABLE IF EXISTS work_orders;
DROP TABLE IF EXISTS alerts;
DROP TABLE IF EXISTS device_threshold_rules;
DROP TABLE IF EXISTS readings;
DROP TABLE IF EXISTS devices;
DROP TABLE IF EXISTS threshold_rules;
DROP TABLE IF EXISTS technicians;
DROP TABLE IF EXISTS zones;
DROP TABLE IF EXISTS buildings;

-- 1. Buildings
CREATE TABLE buildings (
    building_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    address VARCHAR(255) NOT NULL,
    total_floors INT NOT NULL CHECK (total_floors > 0),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. Zones (1:N with Buildings)
CREATE TABLE zones (
    zone_id INT AUTO_INCREMENT PRIMARY KEY,
    building_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    floor_number INT NOT NULL,
    zone_type VARCHAR(50) NOT NULL,
    UNIQUE KEY uq_building_zone (building_id, name),
    CONSTRAINT fk_zone_building FOREIGN KEY (building_id)
        REFERENCES buildings(building_id) ON DELETE CASCADE
);

-- 3. Devices (1:N with Zones)
CREATE TABLE devices (
    device_id INT AUTO_INCREMENT PRIMARY KEY,
    zone_id INT NOT NULL,
    device_name VARCHAR(100) NOT NULL,
    device_type ENUM('TEMPERATURE', 'POWER_METER', 'OCCUPANCY') NOT NULL,
    serial_number VARCHAR(100) NOT NULL UNIQUE,
    status ENUM('ONLINE', 'OFFLINE', 'FAULTY') NOT NULL DEFAULT 'ONLINE',
    last_reading_at DATETIME NULL,
    CONSTRAINT fk_device_zone FOREIGN KEY (zone_id)
        REFERENCES zones(zone_id) ON DELETE CASCADE
);

-- 4. Readings (1:N with Devices)
CREATE TABLE readings (
    reading_id INT AUTO_INCREMENT PRIMARY KEY,
    device_id INT NOT NULL,
    metric_value DECIMAL(12, 4) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    recorded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reading_device FOREIGN KEY (device_id)
        REFERENCES devices(device_id) ON DELETE CASCADE
);

-- 5. Threshold Rules
CREATE TABLE threshold_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    rule_name VARCHAR(100) NOT NULL UNIQUE,
    device_type ENUM('TEMPERATURE', 'POWER_METER', 'OCCUPANCY') NOT NULL,
    min_value DECIMAL(12, 4) NULL,
    max_value DECIMAL(12, 4) NULL,
    severity ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') NOT NULL DEFAULT 'MEDIUM'
);

-- 6. Device-Threshold Rules Junction Table (M:N between Devices and Threshold Rules)
CREATE TABLE device_threshold_rules (
    device_id INT NOT NULL,
    rule_id INT NOT NULL,
    assigned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (device_id, rule_id),
    CONSTRAINT fk_dtr_device FOREIGN KEY (device_id)
        REFERENCES devices(device_id) ON DELETE CASCADE,
    CONSTRAINT fk_dtr_rule FOREIGN KEY (rule_id)
        REFERENCES threshold_rules(rule_id) ON DELETE CASCADE
);

-- 7. Alerts (1:N with Devices and Threshold Rules)
CREATE TABLE alerts (
    alert_id INT AUTO_INCREMENT PRIMARY KEY,
    device_id INT NOT NULL,
    rule_id INT NOT NULL,
    reading_id INT NOT NULL,
    message VARCHAR(255) NOT NULL,
    severity ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') NOT NULL,
    raised_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_acknowledged BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT fk_alert_device FOREIGN KEY (device_id)
        REFERENCES devices(device_id) ON DELETE CASCADE,
    CONSTRAINT fk_alert_rule FOREIGN KEY (rule_id)
        REFERENCES threshold_rules(rule_id) ON DELETE CASCADE,
    CONSTRAINT fk_alert_reading FOREIGN KEY (reading_id)
        REFERENCES readings(reading_id) ON DELETE CASCADE
);

-- 8. Technicians
CREATE TABLE technicians (
    technician_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    is_available BOOLEAN NOT NULL DEFAULT TRUE
);

-- 9. Work Orders (1:N with Devices and Technicians)
CREATE TABLE work_orders (
    work_order_id INT AUTO_INCREMENT PRIMARY KEY,
    device_id INT NOT NULL,
    technician_id INT NULL,
    description VARCHAR(255) NOT NULL,
    status ENUM('OPEN', 'ASSIGNED', 'CLOSED') NOT NULL DEFAULT 'OPEN',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    assigned_at DATETIME NULL,
    closed_at DATETIME NULL,
    resolution_notes VARCHAR(255) NULL,
    CONSTRAINT fk_wo_device FOREIGN KEY (device_id)
        REFERENCES devices(device_id) ON DELETE CASCADE,
    CONSTRAINT fk_wo_technician FOREIGN KEY (technician_id)
        REFERENCES technicians(technician_id) ON DELETE SET NULL
);

-- View supporting Report R1: Energy used per zone per day
CREATE VIEW vw_zone_daily_energy AS
SELECT
    z.zone_id,
    b.name AS building_name,
    z.name AS zone_name,
    DATE(r.recorded_at) AS reading_date,
    SUM(r.metric_value) AS total_kwh
FROM readings r
JOIN devices d ON r.device_id = d.device_id
JOIN zones z ON d.zone_id = z.zone_id
JOIN buildings b ON z.building_id = b.building_id
WHERE d.device_type = 'POWER_METER'
GROUP BY z.zone_id, b.name, z.name, DATE(r.recorded_at);
