import random
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional, Tuple

from dao.i_smart_building_service import ISmartBuildingService
from dao.mongo_activity_dao import MongoActivityDAO
from entity.alert import Alert
from entity.building import Building
from entity.device import Device
from entity.reading import Reading
from entity.technician import Technician
from entity.threshold_rule import ThresholdRule
from entity.work_order import WorkOrder
from entity.zone import Zone
from exception.custom_exceptions import (
    DeviceOfflineException,
    DuplicateAlertException,
    InvalidReadingException,
    RecordNotFoundException,
    TechnicianUnavailableException,
    ValidationException,
)
from util.db_conn_util import DBConnUtil


class SmartBuildingServiceImpl(ISmartBuildingService):
    """MySQL + MongoDB implementation of ISmartBuildingService."""

    # BR1: Physically possible sensor ranges
    PHYSICAL_RANGES: Dict[str, Tuple[Decimal, Decimal]] = {
        "TEMPERATURE": (Decimal("-50"), Decimal("100")),
        "POWER_METER": (Decimal("0"), Decimal("10000")),
        "OCCUPANCY": (Decimal("0"), Decimal("5000")),
    }

    # FR5: Two-slab tariff constants (Decimal only, never float)
    SLAB1_LIMIT_KWH = Decimal("100.00")
    SLAB1_RATE = Decimal("5.50")
    SLAB2_RATE = Decimal("8.00")

    def __init__(self, config_file: str = "config.ini", actor: str = "FacilityManager"):
        self._config_file = config_file
        self._actor = actor
        self._conn = DBConnUtil.get_connection(config_file)
        self._mongo_dao = MongoActivityDAO(config_file)

    def _get_conn(self):
        if not self._conn.is_connected():
            self._conn = DBConnUtil.get_connection(self._config_file)
        return self._conn

    # ------------------------------------------------------------------
    # FR1: Register buildings, zones and devices
    # ------------------------------------------------------------------
    def register_building(self, building: Building) -> Building:
        if not building.name or not building.name.strip():
            raise ValidationException("Building name cannot be empty.")
        if not building.address or not building.address.strip():
            raise ValidationException("Building address cannot be empty.")
        if building.total_floors <= 0:
            raise ValidationException("Total floors must be greater than 0.")

        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO buildings (name, address, total_floors) VALUES (%s, %s, %s)"
            cursor.execute(sql, (building.name.strip(), building.address.strip(), building.total_floors))
            conn.commit()
            building.building_id = cursor.lastrowid
            self._mongo_dao.log_activity(
                "REGISTER_BUILDING", building.building_id, self._actor, {"name": building.name}
            )
            return building
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def register_zone(self, zone: Zone) -> Zone:
        if not zone.name or not zone.name.strip():
            raise ValidationException("Zone name cannot be empty.")
        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT building_id FROM buildings WHERE building_id = %s", (zone.building_id,))
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Building ID {zone.building_id} not found.")

            sql = "INSERT INTO zones (building_id, name, floor_number, zone_type) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (zone.building_id, zone.name.strip(), zone.floor_number, zone.zone_type.strip()))
            conn.commit()
            zone.zone_id = cursor.lastrowid
            self._mongo_dao.log_activity(
                "REGISTER_ZONE", zone.zone_id, self._actor, {"building_id": zone.building_id, "name": zone.name}
            )
            return zone
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def register_device(self, device: Device) -> Device:
        if not device.device_name or not device.device_name.strip():
            raise ValidationException("Device name cannot be empty.")
        if not device.serial_number or not device.serial_number.strip():
            raise ValidationException("Serial number cannot be empty.")
        if device.device_type not in self.PHYSICAL_RANGES:
            raise ValidationException(f"Invalid device type: {device.device_type}")

        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT zone_id FROM zones WHERE zone_id = %s", (device.zone_id,))
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Zone ID {device.zone_id} not found.")

            sql = (
                "INSERT INTO devices (zone_id, device_name, device_type, serial_number, status) "
                "VALUES (%s, %s, %s, %s, %s)"
            )
            cursor.execute(
                sql,
                (device.zone_id, device.device_name.strip(), device.device_type, device.serial_number.strip(), device.status),
            )
            conn.commit()
            device.device_id = cursor.lastrowid
            self._mongo_dao.log_activity(
                "REGISTER_DEVICE", device.device_id, self._actor, {"serial_number": device.serial_number}
            )
            return device
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def list_buildings(self) -> List[Building]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT building_id, name, address, total_floors, created_at FROM buildings ORDER BY building_id")
            return [
                Building(
                    building_id=r["building_id"],
                    name=r["name"],
                    address=r["address"],
                    total_floors=r["total_floors"],
                    created_at=r["created_at"],
                )
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def list_zones_by_building(self, building_id: int) -> List[Zone]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT zone_id, building_id, name, floor_number, zone_type FROM zones WHERE building_id = %s ORDER BY zone_id",
                (building_id,),
            )
            return [
                Zone(
                    zone_id=r["zone_id"],
                    building_id=r["building_id"],
                    name=r["name"],
                    floor_number=r["floor_number"],
                    zone_type=r["zone_type"],
                )
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    def list_devices(self) -> List[Device]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT device_id, zone_id, device_name, device_type, serial_number, status, last_reading_at "
                "FROM devices ORDER BY device_id"
            )
            return [
                Device(
                    device_id=r["device_id"],
                    zone_id=r["zone_id"],
                    device_name=r["device_name"],
                    device_type=r["device_type"],
                    serial_number=r["serial_number"],
                    status=r["status"],
                    last_reading_at=r["last_reading_at"],
                )
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # FR2 & FR3: Add sensor readings, enforce BR1, BR2, BR3
    # ------------------------------------------------------------------
    def add_reading(self, reading: Reading) -> Tuple[Reading, Optional[Alert]]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT device_id, device_type, status FROM devices WHERE device_id = %s",
                (reading.device_id,),
            )
            dev_row = cursor.fetchone()
            if dev_row is None:
                raise RecordNotFoundException(f"Device ID {reading.device_id} not found.")

            if dev_row["status"] == "OFFLINE":
                raise DeviceOfflineException(
                    f"Device ID {reading.device_id} is OFFLINE and cannot accept readings."
                )

            # BR1: Validate physically possible range
            min_phys, max_phys = self.PHYSICAL_RANGES[dev_row["device_type"]]
            if reading.metric_value < min_phys or reading.metric_value > max_phys:
                raise InvalidReadingException(
                    f"Reading {reading.metric_value} is outside physically possible range "
                    f"[{min_phys}, {max_phys}] for {dev_row['device_type']}."
                )

            recorded_at = reading.recorded_at or datetime.now()
            conn.start_transaction()

            cursor.execute(
                "INSERT INTO readings (device_id, metric_value, unit, recorded_at) VALUES (%s, %s, %s, %s)",
                (reading.device_id, str(reading.metric_value), reading.unit, recorded_at),
            )
            reading.reading_id = cursor.lastrowid
            reading.recorded_at = recorded_at

            cursor.execute(
                "UPDATE devices SET last_reading_at = %s WHERE device_id = %s",
                (recorded_at, reading.device_id),
            )

            # Check assigned threshold rules (M:N via device_threshold_rules)
            cursor.execute(
                """
                SELECT tr.rule_id, tr.rule_name, tr.min_value, tr.max_value, tr.severity
                FROM threshold_rules tr
                JOIN device_threshold_rules dtr ON tr.rule_id = dtr.rule_id
                WHERE dtr.device_id = %s
                """,
                (reading.device_id,),
            )
            rules = cursor.fetchall()
            raised_alert: Optional[Alert] = None

            for rule in rules:
                breached = False
                if rule["min_value"] is not None and reading.metric_value < Decimal(str(rule["min_value"])):
                    breached = True
                if rule["max_value"] is not None and reading.metric_value > Decimal(str(rule["max_value"])):
                    breached = True

                if breached:
                    # BR3: Repeated breaches of the same rule within 5 minutes raise only one alert
                    five_mins_ago = recorded_at - timedelta(minutes=5)
                    cursor.execute(
                        """
                        SELECT alert_id FROM alerts
                        WHERE device_id = %s AND rule_id = %s AND raised_at >= %s
                        LIMIT 1
                        """,
                        (reading.device_id, rule["rule_id"], five_mins_ago),
                    )
                    if cursor.fetchone() is not None:
                        conn.commit()
                        raise DuplicateAlertException(
                            f"Rule '{rule['rule_name']}' already triggered an alert within the last 5 minutes."
                        )

                    msg = f"{rule['rule_name']} breached: {reading.metric_value} {reading.unit}"
                    cursor.execute(
                        """
                        INSERT INTO alerts (device_id, rule_id, reading_id, message, severity, raised_at, is_acknowledged)
                        VALUES (%s, %s, %s, %s, %s, %s, FALSE)
                        """,
                        (reading.device_id, rule["rule_id"], reading.reading_id, msg, rule["severity"], recorded_at),
                    )
                    raised_alert = Alert(
                        alert_id=cursor.lastrowid,
                        device_id=reading.device_id,
                        rule_id=rule["rule_id"],
                        reading_id=reading.reading_id,
                        message=msg,
                        severity=rule["severity"],
                        raised_at=recorded_at,
                        is_acknowledged=False,
                    )
                    break

            conn.commit()
            self._mongo_dao.log_activity(
                "ADD_READING",
                reading.reading_id,
                self._actor,
                {"device_id": reading.device_id, "value": str(reading.metric_value), "alert_raised": raised_alert is not None},
            )
            return reading, raised_alert
        except DuplicateAlertException:
            raise
        except Exception:
            if conn.in_transaction:
                conn.rollback()
            raise
        finally:
            cursor.close()

    def simulate_readings(self, device_id: int, count: int = 3) -> List[Tuple[Reading, Optional[Alert]]]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT device_type FROM devices WHERE device_id = %s", (device_id,))
            row = cursor.fetchone()
            if row is None:
                raise RecordNotFoundException(f"Device ID {device_id} not found.")
            dev_type = row["device_type"]
        finally:
            cursor.close()

        unit_map = {"TEMPERATURE": "C", "POWER_METER": "kWh", "OCCUPANCY": "count"}
        results: List[Tuple[Reading, Optional[Alert]]] = []
        for _ in range(count):
            if dev_type == "TEMPERATURE":
                val = Decimal(str(round(random.uniform(20.0, 32.0), 2)))
            elif dev_type == "POWER_METER":
                val = Decimal(str(round(random.uniform(10.0, 140.0), 2)))
            else:
                val = Decimal(str(random.randint(5, 60)))

            reading = Reading(device_id=device_id, metric_value=val, unit=unit_map[dev_type])
            try:
                results.append(self.add_reading(reading))
            except DuplicateAlertException:
                results.append((reading, None))
        return results

    # ------------------------------------------------------------------
    # FR3: Threshold rules & Alerts
    # ------------------------------------------------------------------
    def create_threshold_rule(self, rule: ThresholdRule) -> ThresholdRule:
        if not rule.rule_name or not rule.rule_name.strip():
            raise ValidationException("Rule name cannot be empty.")
        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            sql = (
                "INSERT INTO threshold_rules (rule_name, device_type, min_value, max_value, severity) "
                "VALUES (%s, %s, %s, %s, %s)"
            )
            cursor.execute(
                sql,
                (
                    rule.rule_name.strip(),
                    rule.device_type,
                    str(rule.min_value) if rule.min_value is not None else None,
                    str(rule.max_value) if rule.max_value is not None else None,
                    rule.severity,
                ),
            )
            conn.commit()
            rule.rule_id = cursor.lastrowid
            self._mongo_dao.log_activity(
                "CREATE_THRESHOLD_RULE", rule.rule_id, self._actor, {"rule_name": rule.rule_name}
            )
            return rule
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def assign_rule_to_device(self, device_id: int, rule_id: int) -> None:
        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT device_id FROM devices WHERE device_id = %s", (device_id,))
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Device ID {device_id} not found.")
            cursor.execute("SELECT rule_id FROM threshold_rules WHERE rule_id = %s", (rule_id,))
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Rule ID {rule_id} not found.")

            cursor.execute(
                "INSERT IGNORE INTO device_threshold_rules (device_id, rule_id) VALUES (%s, %s)",
                (device_id, rule_id),
            )
            conn.commit()
            self._mongo_dao.log_activity(
                "ASSIGN_RULE_TO_DEVICE", device_id, self._actor, {"rule_id": rule_id}
            )
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def list_alerts(self) -> List[Alert]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT alert_id, device_id, rule_id, reading_id, message, severity, raised_at, is_acknowledged "
                "FROM alerts ORDER BY raised_at DESC"
            )
            return [
                Alert(
                    alert_id=r["alert_id"],
                    device_id=r["device_id"],
                    rule_id=r["rule_id"],
                    reading_id=r["reading_id"],
                    message=r["message"],
                    severity=r["severity"],
                    raised_at=r["raised_at"],
                    is_acknowledged=bool(r["is_acknowledged"]),
                )
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # BR2: Mark silent devices offline
    # ------------------------------------------------------------------
    def mark_silent_devices_offline(self, threshold_minutes: int = 30) -> List[Device]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cutoff = datetime.now() - timedelta(minutes=threshold_minutes)
            cursor.execute(
                """
                SELECT device_id, zone_id, device_name, device_type, serial_number, status, last_reading_at
                FROM devices
                WHERE status = 'ONLINE' AND (last_reading_at IS NULL OR last_reading_at < %s)
                """,
                (cutoff,),
            )
            silent_rows = cursor.fetchall()
            marked: List[Device] = []
            if silent_rows:
                ids = [r["device_id"] for r in silent_rows]
                placeholders = ", ".join(["%s"] * len(ids))
                cursor.execute(
                    f"UPDATE devices SET status = 'OFFLINE' WHERE device_id IN ({placeholders})",
                    tuple(ids),
                )
                conn.commit()
                for r in silent_rows:
                    marked.append(
                        Device(
                            device_id=r["device_id"],
                            zone_id=r["zone_id"],
                            device_name=r["device_name"],
                            device_type=r["device_type"],
                            serial_number=r["serial_number"],
                            status="OFFLINE",
                            last_reading_at=r["last_reading_at"],
                        )
                    )
                self._mongo_dao.log_activity(
                    "MARK_SILENT_DEVICES_OFFLINE", None, self._actor, {"device_ids": ids}
                )
            return marked
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # FR4: Work orders lifecycle (OPEN -> ASSIGNED -> CLOSED)
    # ------------------------------------------------------------------
    def create_work_order(self, work_order: WorkOrder) -> WorkOrder:
        if not work_order.description or not work_order.description.strip():
            raise ValidationException("Work order description cannot be empty.")
        conn = self._get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT device_id FROM devices WHERE device_id = %s", (work_order.device_id,))
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Device ID {work_order.device_id} not found.")

            now = datetime.now()
            cursor.execute(
                "INSERT INTO work_orders (device_id, description, status, created_at) VALUES (%s, %s, 'OPEN', %s)",
                (work_order.device_id, work_order.description.strip(), now),
            )
            conn.commit()
            work_order.work_order_id = cursor.lastrowid
            work_order.status = "OPEN"
            work_order.created_at = now
            self._mongo_dao.log_activity(
                "CREATE_WORK_ORDER", work_order.work_order_id, self._actor, {"device_id": work_order.device_id}
            )
            return work_order
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

    def assign_work_order(self, work_order_id: int, technician_id: int) -> WorkOrder:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM work_orders WHERE work_order_id = %s", (work_order_id,))
            wo_row = cursor.fetchone()
            if wo_row is None:
                raise RecordNotFoundException(f"Work Order ID {work_order_id} not found.")
            if wo_row["status"] == "CLOSED":
                raise ValidationException(f"Work Order ID {work_order_id} is already CLOSED.")

            cursor.execute("SELECT * FROM technicians WHERE technician_id = %s", (technician_id,))
            tech_row = cursor.fetchone()
            if tech_row is None:
                raise RecordNotFoundException(f"Technician ID {technician_id} not found.")

            # BR4: A work order can only be assigned to an available technician
            if not bool(tech_row["is_available"]):
                raise TechnicianUnavailableException(
                    f"Technician '{tech_row['full_name']}' (ID {technician_id}) is currently unavailable."
                )

            now = datetime.now()
            conn.start_transaction()
            cursor.execute(
                "UPDATE work_orders SET technician_id = %s, status = 'ASSIGNED', assigned_at = %s WHERE work_order_id = %s",
                (technician_id, now, work_order_id),
            )
            cursor.execute(
                "UPDATE technicians SET is_available = FALSE WHERE technician_id = %s",
                (technician_id,),
            )
            conn.commit()

            self._mongo_dao.log_activity(
                "ASSIGN_WORK_ORDER", work_order_id, self._actor, {"technician_id": technician_id}
            )
            return WorkOrder(
                work_order_id=work_order_id,
                device_id=wo_row["device_id"],
                technician_id=technician_id,
                description=wo_row["description"],
                status="ASSIGNED",
                created_at=wo_row["created_at"],
                assigned_at=now,
            )
        except Exception:
            if conn.in_transaction:
                conn.rollback()
            raise
        finally:
            cursor.close()

    def close_work_order(self, work_order_id: int, resolution_notes: str) -> WorkOrder:
        if not resolution_notes or not resolution_notes.strip():
            raise ValidationException("Resolution notes cannot be empty.")
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM work_orders WHERE work_order_id = %s", (work_order_id,))
            wo_row = cursor.fetchone()
            if wo_row is None:
                raise RecordNotFoundException(f"Work Order ID {work_order_id} not found.")
            if wo_row["status"] == "CLOSED":
                raise ValidationException(f"Work Order ID {work_order_id} is already CLOSED.")

            now = datetime.now()
            conn.start_transaction()
            cursor.execute(
                "UPDATE work_orders SET status = 'CLOSED', closed_at = %s, resolution_notes = %s WHERE work_order_id = %s",
                (now, resolution_notes.strip(), work_order_id),
            )
            if wo_row["technician_id"] is not None:
                cursor.execute(
                    "UPDATE technicians SET is_available = TRUE WHERE technician_id = %s",
                    (wo_row["technician_id"],),
                )
            conn.commit()

            self._mongo_dao.log_activity(
                "CLOSE_WORK_ORDER", work_order_id, self._actor, {"resolution_notes": resolution_notes.strip()}
            )
            return WorkOrder(
                work_order_id=work_order_id,
                device_id=wo_row["device_id"],
                technician_id=wo_row["technician_id"],
                description=wo_row["description"],
                status="CLOSED",
                created_at=wo_row["created_at"],
                assigned_at=wo_row["assigned_at"],
                closed_at=now,
                resolution_notes=resolution_notes.strip(),
            )
        except Exception:
            if conn.in_transaction:
                conn.rollback()
            raise
        finally:
            cursor.close()

    def list_technicians(self) -> List[Technician]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT technician_id, full_name, email, phone, is_available FROM technicians ORDER BY technician_id")
            return [
                Technician(
                    technician_id=r["technician_id"],
                    full_name=r["full_name"],
                    email=r["email"],
                    phone=r["phone"],
                    is_available=bool(r["is_available"]),
                )
                for r in cursor.fetchall()
            ]
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # FR5: Energy consumption & two-slab tariff cost per zone
    # ------------------------------------------------------------------
    def calculate_zone_energy_cost(self, zone_id: int) -> Dict[str, Decimal]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT zone_id FROM zones WHERE zone_id = %s", (zone_id,))
            if cursor.fetchone() is None:
                raise RecordNotFoundException(f"Zone ID {zone_id} not found.")

            cursor.execute(
                """
                SELECT COALESCE(SUM(r.metric_value), 0) AS total_kwh
                FROM readings r
                JOIN devices d ON r.device_id = d.device_id
                WHERE d.zone_id = %s AND d.device_type = 'POWER_METER'
                """,
                (zone_id,),
            )
            row = cursor.fetchone()
            total_kwh = Decimal(str(row["total_kwh"]))

            if total_kwh <= self.SLAB1_LIMIT_KWH:
                slab1_kwh = total_kwh
                slab2_kwh = Decimal("0.00")
            else:
                slab1_kwh = self.SLAB1_LIMIT_KWH
                slab2_kwh = total_kwh - self.SLAB1_LIMIT_KWH

            slab1_cost = (slab1_kwh * self.SLAB1_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            slab2_cost = (slab2_kwh * self.SLAB2_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            total_cost = slab1_cost + slab2_cost

            self._mongo_dao.log_activity(
                "CALCULATE_ZONE_ENERGY_COST", zone_id, self._actor, {"total_kwh": str(total_kwh), "total_cost": str(total_cost)}
            )
            return {
                "total_kwh": total_kwh,
                "slab1_kwh": slab1_kwh,
                "slab2_kwh": slab2_kwh,
                "slab1_cost": slab1_cost,
                "slab2_cost": slab2_cost,
                "total_cost": total_cost,
            }
        finally:
            cursor.close()

    # ------------------------------------------------------------------
    # Reports R1-R3
    # ------------------------------------------------------------------
    def report_energy_per_zone_per_day(self) -> List[Dict]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT zone_id, building_name, zone_name, reading_date, total_kwh "
                "FROM vw_zone_daily_energy ORDER BY reading_date DESC, building_name, zone_name"
            )
            return cursor.fetchall()
        finally:
            cursor.close()

    def report_offline_devices(self) -> List[Dict]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT d.device_id, d.device_name, d.device_type, d.serial_number,
                       d.status, d.last_reading_at, z.name AS zone_name, b.name AS building_name
                FROM devices d
                JOIN zones z ON d.zone_id = z.zone_id
                JOIN buildings b ON z.building_id = b.building_id
                WHERE d.status = 'OFFLINE'
                ORDER BY d.last_reading_at ASC
                """
            )
            return cursor.fetchall()
        finally:
            cursor.close()

    def report_work_orders_by_status(self) -> List[Dict]:
        conn = self._get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                """
                SELECT wo.status, COUNT(*) AS total_orders,
                       GROUP_CONCAT(CONCAT('#', wo.work_order_id, ' (', d.device_name, ')') SEPARATOR ', ') AS work_order_details
                FROM work_orders wo
                JOIN devices d ON wo.device_id = d.device_id
                GROUP BY wo.status
                ORDER BY FIELD(wo.status, 'OPEN', 'ASSIGNED', 'CLOSED')
                """
            )
            return cursor.fetchall()
        finally:
            cursor.close()
