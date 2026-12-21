-- ============================================================================
-- IoT Smart Building Energy and Occupancy Monitor - Report Queries (R1-R3)
-- ============================================================================

USE smart_building_db;

-- R1: Energy used per zone per day (using the SQL View)
SELECT
    zone_id,
    building_name,
    zone_name,
    reading_date,
    total_kwh
FROM vw_zone_daily_energy
ORDER BY reading_date DESC, building_name, zone_name;

-- R2: Devices that are currently offline
SELECT
    d.device_id,
    d.device_name,
    d.device_type,
    d.serial_number,
    d.status,
    d.last_reading_at,
    z.name AS zone_name,
    b.name AS building_name
FROM devices d
JOIN zones z ON d.zone_id = z.zone_id
JOIN buildings b ON z.building_id = b.building_id
WHERE d.status = 'OFFLINE'
ORDER BY d.last_reading_at ASC;

-- R3: Work orders by status
SELECT
    wo.status,
    COUNT(*) AS total_orders,
    GROUP_CONCAT(CONCAT('#', wo.work_order_id, ' (', d.device_name, ')') SEPARATOR ', ') AS work_order_details
FROM work_orders wo
JOIN devices d ON wo.device_id = d.device_id
GROUP BY wo.status
ORDER BY FIELD(wo.status, 'OPEN', 'ASSIGNED', 'CLOSED');
