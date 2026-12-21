-- ============================================================================
-- IoT Smart Building Energy and Occupancy Monitor - Sample Data
-- ============================================================================

USE smart_building_db;

-- 1. Buildings (5 rows)
INSERT INTO buildings (name, address, total_floors) VALUES
('Hexaware Tech Park A', '100 SIPCOT IT Park, Siruseri', 8),
('Hexaware Tech Park B', '102 SIPCOT IT Park, Siruseri', 6),
('Green Tower', '45 OMR Road, Chennai', 12),
('Innovation Hub', '12 Tidel Park, Taramani', 5),
('Eco Plaza', '88 Guindy Industrial Estate', 4);

-- 2. Zones (6 rows)
INSERT INTO zones (building_id, name, floor_number, zone_type) VALUES
(1, 'Server Room', 1, 'DATA_CENTER'),
(1, 'North Wing Office', 2, 'OFFICE'),
(2, 'Conference Hall', 1, 'MEETING'),
(3, 'Lobby & Reception', 1, 'COMMON'),
(4, 'R&D Lab', 3, 'LAB'),
(5, 'Cafeteria', 1, 'DINING');

-- 3. Devices (7 rows)
INSERT INTO devices (zone_id, device_name, device_type, serial_number, status, last_reading_at) VALUES
(1, 'SR-Temp-01', 'TEMPERATURE', 'SN-TEMP-1001', 'ONLINE', NOW() - INTERVAL 5 MINUTE),
(1, 'SR-Power-01', 'POWER_METER', 'SN-PWR-1002', 'ONLINE', NOW() - INTERVAL 5 MINUTE),
(2, 'NW-Power-01', 'POWER_METER', 'SN-PWR-1003', 'ONLINE', NOW() - INTERVAL 10 MINUTE),
(3, 'CH-Temp-01', 'TEMPERATURE', 'SN-TEMP-1004', 'OFFLINE', NOW() - INTERVAL 45 MINUTE),
(4, 'LB-Occ-01', 'OCCUPANCY', 'SN-OCC-1005', 'ONLINE', NOW() - INTERVAL 2 MINUTE),
(5, 'RD-Power-01', 'POWER_METER', 'SN-PWR-1006', 'FAULTY', NOW() - INTERVAL 60 MINUTE),
(6, 'CF-Temp-01', 'TEMPERATURE', 'SN-TEMP-1007', 'ONLINE', NOW() - INTERVAL 8 MINUTE);

-- 4. Threshold Rules (5 rows)
INSERT INTO threshold_rules (rule_name, device_type, min_value, max_value, severity) VALUES
('High Server Temp', 'TEMPERATURE', 15.00, 28.00, 'CRITICAL'),
('Office Comfort Temp', 'TEMPERATURE', 18.00, 26.00, 'MEDIUM'),
('High Power Spike', 'POWER_METER', 0.00, 120.00, 'HIGH'),
('Lab Power Limit', 'POWER_METER', 0.00, 80.00, 'MEDIUM'),
('Lobby Overcrowding', 'OCCUPANCY', 0.00, 50.00, 'LOW');

-- 5. Device-Threshold Rules Junction (M:N)
INSERT INTO device_threshold_rules (device_id, rule_id) VALUES
(1, 1),
(2, 3),
(3, 3),
(4, 2),
(5, 5),
(6, 4),
(7, 2);

-- 6. Readings (16 rows)
INSERT INTO readings (device_id, metric_value, unit, recorded_at) VALUES
(1, 22.50, 'C', NOW() - INTERVAL 2 DAY),
(1, 23.10, 'C', NOW() - INTERVAL 1 DAY),
(1, 24.00, 'C', NOW() - INTERVAL 5 MINUTE),
(2, 45.20, 'kWh', NOW() - INTERVAL 2 DAY),
(2, 52.80, 'kWh', NOW() - INTERVAL 1 DAY),
(2, 60.50, 'kWh', NOW() - INTERVAL 5 MINUTE),
(3, 30.00, 'kWh', NOW() - INTERVAL 2 DAY),
(3, 35.50, 'kWh', NOW() - INTERVAL 1 DAY),
(3, 42.00, 'kWh', NOW() - INTERVAL 10 MINUTE),
(4, 21.00, 'C', NOW() - INTERVAL 45 MINUTE),
(5, 18.00, 'count', NOW() - INTERVAL 1 DAY),
(5, 25.00, 'count', NOW() - INTERVAL 2 MINUTE),
(6, 75.00, 'kWh', NOW() - INTERVAL 2 DAY),
(6, 85.00, 'kWh', NOW() - INTERVAL 60 MINUTE),
(7, 23.50, 'C', NOW() - INTERVAL 1 DAY),
(7, 24.20, 'C', NOW() - INTERVAL 8 MINUTE);

-- 7. Technicians (5 rows)
INSERT INTO technicians (full_name, email, phone, is_available) VALUES
('Arun Kumar', 'arun.kumar@smartbuilding.io', '9876543210', TRUE),
('Priya Sharma', 'priya.sharma@smartbuilding.io', '9876543211', TRUE),
('Vikram Patel', 'vikram.patel@smartbuilding.io', '9876543212', FALSE),
('Sneha Reddy', 'sneha.reddy@smartbuilding.io', '9876543213', TRUE),
('Karthik Nair', 'karthik.nair@smartbuilding.io', '9876543214', TRUE);

-- 8. Alerts (5 rows)
INSERT INTO alerts (device_id, rule_id, reading_id, message, severity, raised_at, is_acknowledged) VALUES
(6, 4, 14, 'Lab Power Limit breached: 85.00 kWh > 80.00', 'MEDIUM', NOW() - INTERVAL 60 MINUTE, FALSE),
(1, 1, 3, 'Temperature check normal-high', 'LOW', NOW() - INTERVAL 3 DAY, TRUE),
(2, 3, 6, 'Power usage spike noticed', 'MEDIUM', NOW() - INTERVAL 2 DAY, TRUE),
(4, 2, 10, 'Device went silent after reading', 'HIGH', NOW() - INTERVAL 45 MINUTE, FALSE),
(3, 3, 9, 'North Wing power approaching limit', 'LOW', NOW() - INTERVAL 1 DAY, TRUE);

-- 9. Work Orders (5 rows)
INSERT INTO work_orders (device_id, technician_id, description, status, created_at, assigned_at, closed_at, resolution_notes) VALUES
(6, 3, 'Power meter reporting erratic spikes', 'ASSIGNED', NOW() - INTERVAL 50 MINUTE, NOW() - INTERVAL 40 MINUTE, NULL, NULL),
(4, NULL, 'Conference Hall temp sensor offline', 'OPEN', NOW() - INTERVAL 30 MINUTE, NULL, NULL, NULL),
(1, 1, 'Routine calibration check', 'CLOSED', NOW() - INTERVAL 5 DAY, NOW() - INTERVAL 5 DAY, NOW() - INTERVAL 4 DAY, 'Calibrated successfully'),
(2, 2, 'Loose CT clamp on power meter', 'CLOSED', NOW() - INTERVAL 3 DAY, NOW() - INTERVAL 3 DAY, NOW() - INTERVAL 2 DAY, 'Tightened and verified'),
(5, NULL, 'Occupancy sensor lens cleaning', 'OPEN', NOW() - INTERVAL 1 DAY, NULL, NULL, NULL);
