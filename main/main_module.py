from datetime import datetime
from decimal import Decimal, InvalidOperation

from dao.mongo_activity_dao import MongoActivityDAO
from dao.smart_building_service_impl import SmartBuildingServiceImpl
from entity.building import Building
from entity.device import Device
from entity.reading import Reading
from entity.threshold_rule import ThresholdRule
from entity.work_order import WorkOrder
from entity.zone import Zone
from exception.custom_exceptions import SmartBuildingException, ValidationException
from util.db_conn_util import DBConnUtil


class MainModule:
    """Menu-driven console application for IoT Smart Building Energy & Occupancy Monitor."""

    def __init__(self, config_file: str = "config.ini"):
        self._service = SmartBuildingServiceImpl(config_file=config_file)
        self._mongo_dao = MongoActivityDAO(config_file=config_file)

    @staticmethod
    def _read_int(prompt: str) -> int:
        val = input(prompt).strip()
        if not val:
            raise ValidationException("Input cannot be empty.")
        try:
            return int(val)
        except ValueError:
            raise ValidationException(f"Invalid integer: '{val}'")

    @staticmethod
    def _read_decimal(prompt: str) -> Decimal:
        val = input(prompt).strip()
        if not val:
            raise ValidationException("Input cannot be empty.")
        try:
            return Decimal(val)
        except InvalidOperation:
            raise ValidationException(f"Invalid decimal number: '{val}'")

    @staticmethod
    def _read_non_empty(prompt: str) -> str:
        val = input(prompt).strip()
        if not val:
            raise ValidationException("Input cannot be empty.")
        return val

    @staticmethod
    def _print_section(title: str) -> None:
        """Print a consistent heading for every console result."""
        print(f"\n{'=' * 72}\n  {title}\n{'=' * 72}")

    @staticmethod
    def _print_table(headers, rows) -> None:
        """Print rows as a readable ASCII table without external packages."""
        values = [[str(value) if value is not None else "-" for value in row] for row in rows]
        if not values:
            print("  No records found.")
            return
        widths = [len(header) for header in headers]
        for row in values:
            for index, value in enumerate(row):
                widths[index] = max(widths[index], len(value))
        border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"
        print(border)
        print("|" + "|".join(f" {header:<{widths[index]}} " for index, header in enumerate(headers)) + "|")
        print(border)
        for row in values:
            print("|" + "|".join(f" {value:<{widths[index]}} " for index, value in enumerate(row)) + "|")
        print(border)

    @staticmethod
    def _print_success(title: str, fields) -> None:
        print(f"\n  [SUCCESS] {title}")
        for label, value in fields:
            print(f"  {label:<18}: {value}")

    def _print_menu(self) -> None:
        print("\n" + "=" * 60)
        print("  IoT Smart Building Energy & Occupancy Monitor")
        print("=" * 60)
        print("  1. [FR1] Register Building")
        print("  2. [FR1] Register Zone")
        print("  3. [FR1] Register Device")
        print("  4. [FR1] List Buildings & Devices")
        print("  5. [FR2] Add Sensor Reading")
        print("  6. [FR2] Simulate Sensor Readings")
        print("  7. [FR3] Create Threshold Rule & Assign to Device")
        print("  8. [FR3] View Alerts")
        print("  9. [BR2] Check & Mark Silent Devices Offline")
        print(" 10. [FR4] Create Work Order")
        print(" 11. [FR4] Assign Work Order to Technician")
        print(" 12. [FR4] Close Work Order")
        print(" 13. [FR5] Calculate Zone Energy Cost (Two-Slab Tariff)")
        print(" 14. [R1]  Report: Energy Used per Zone per Day")
        print(" 15. [R2]  Report: Currently Offline Devices")
        print(" 16. [R3]  Report: Work Orders by Status")
        print(" 17. [LOG] View MongoDB Activity Log & Operation Counts")
        print("  0. Exit")
        print("=" * 60)

    def run(self) -> None:
        while True:
            self._print_menu()
            choice = input("Enter your choice: ").strip()
            if choice == "0":
                DBConnUtil.close_connection()
                print("Goodbye!")
                break

            try:
                if choice == "1":
                    name = self._read_non_empty("Building name: ")
                    address = self._read_non_empty("Address: ")
                    floors = self._read_int("Total floors: ")
                    b = self._service.register_building(Building(name=name, address=address, total_floors=floors))
                    self._print_success("Building registered", [("Building ID", b.building_id), ("Name", b.name), ("Address", b.address), ("Total floors", b.total_floors)])

                elif choice == "2":
                    b_id = self._read_int("Building ID: ")
                    name = self._read_non_empty("Zone name: ")
                    floor = self._read_int("Floor number: ")
                    z_type = self._read_non_empty("Zone type (e.g., OFFICE, LAB, DATA_CENTER): ")
                    z = self._service.register_zone(Zone(building_id=b_id, name=name, floor_number=floor, zone_type=z_type))
                    self._print_success("Zone registered", [("Zone ID", z.zone_id), ("Building ID", z.building_id), ("Name", z.name), ("Floor", z.floor_number), ("Type", z.zone_type)])

                elif choice == "3":
                    z_id = self._read_int("Zone ID: ")
                    d_name = self._read_non_empty("Device name: ")
                    d_type = self._read_non_empty("Device type (TEMPERATURE / POWER_METER / OCCUPANCY): ").upper()
                    serial = self._read_non_empty("Serial number: ")
                    d = self._service.register_device(
                        Device(zone_id=z_id, device_name=d_name, device_type=d_type, serial_number=serial)
                    )
                    self._print_success("Device registered", [("Device ID", d.device_id), ("Zone ID", d.zone_id), ("Name", d.device_name), ("Type", d.device_type), ("Serial no.", d.serial_number), ("Status", d.status)])

                elif choice == "4":
                    self._print_section("Registered Buildings")
                    buildings = self._service.list_buildings()
                    self._print_table(["ID", "Name", "Floors", "Address"], [(b.building_id, b.name, b.total_floors, b.address) for b in buildings])
                    self._print_section("Registered Devices")
                    devices = self._service.list_devices()
                    self._print_table(["ID", "Zone", "Name", "Type", "Status", "Serial number"], [(d.device_id, d.zone_id, d.device_name, d.device_type, d.status, d.serial_number) for d in devices])

                elif choice == "5":
                    d_id = self._read_int("Device ID: ")
                    val = self._read_decimal("Metric value: ")
                    unit = self._read_non_empty("Unit (C / kWh / count): ")
                    reading, alert = self._service.add_reading(Reading(device_id=d_id, metric_value=val, unit=unit))
                    self._print_success("Sensor reading saved", [("Reading ID", reading.reading_id), ("Device ID", reading.device_id), ("Value", f"{reading.metric_value} {reading.unit}"), ("Recorded at", reading.recorded_at)])
                    if alert:
                        self._print_success("Threshold alert raised", [("Alert ID", alert.alert_id), ("Severity", alert.severity), ("Message", alert.message)])

                elif choice == "6":
                    d_id = self._read_int("Device ID to simulate: ")
                    count = self._read_int("Number of readings to generate: ")
                    results = self._service.simulate_readings(d_id, count=count)
                    self._print_section(f"Simulated Readings — Device {d_id}")
                    self._print_table(["Reading ID", "Value", "Unit", "Alert"], [(r.reading_id, r.metric_value, r.unit, a.message if a else "No alert") for r, a in results])

                elif choice == "7":
                    r_name = self._read_non_empty("Rule name: ")
                    d_type = self._read_non_empty("Device type (TEMPERATURE / POWER_METER / OCCUPANCY): ").upper()
                    min_v = self._read_decimal("Min value: ")
                    max_v = self._read_decimal("Max value: ")
                    sev = self._read_non_empty("Severity (LOW / MEDIUM / HIGH / CRITICAL): ").upper()
                    rule = self._service.create_threshold_rule(
                        ThresholdRule(rule_name=r_name, device_type=d_type, min_value=min_v, max_value=max_v, severity=sev)
                    )
                    self._print_success("Threshold rule created", [("Rule ID", rule.rule_id), ("Name", rule.rule_name), ("Device type", rule.device_type), ("Allowed range", f"{rule.min_value} to {rule.max_value}"), ("Severity", rule.severity)])
                    d_id = self._read_int("Assign to Device ID: ")
                    self._service.assign_rule_to_device(d_id, rule.rule_id)
                    self._print_success("Rule assigned to device", [("Rule ID", rule.rule_id), ("Device ID", d_id)])

                elif choice == "8":
                    alerts = self._service.list_alerts()
                    self._print_section("Threshold Alerts")
                    self._print_table(["Alert ID", "Device ID", "Rule ID", "Severity", "Acknowledged", "Message", "Raised at"], [(a.alert_id, a.device_id, a.rule_id, a.severity, "Yes" if a.is_acknowledged else "No", a.message, a.raised_at) for a in alerts])

                elif choice == "9":
                    marked = self._service.mark_silent_devices_offline(30)
                    self._print_section("Silent Device Check")
                    print(f"  Devices marked OFFLINE: {len(marked)}")
                    self._print_table(["Device ID", "Name", "Type", "Last reading"], [(d.device_id, d.device_name, d.device_type, d.last_reading_at) for d in marked])

                elif choice == "10":
                    d_id = self._read_int("Faulty Device ID: ")
                    desc = self._read_non_empty("Work order description: ")
                    wo = self._service.create_work_order(WorkOrder(device_id=d_id, description=desc))
                    self._print_success("Work order created", [("Work Order ID", wo.work_order_id), ("Device ID", wo.device_id), ("Description", wo.description), ("Status", wo.status), ("Created at", wo.created_at)])

                elif choice == "11":
                    self._print_section("Technician Availability")
                    technicians = self._service.list_technicians()
                    self._print_table(["ID", "Name", "Available", "Email", "Phone"], [(t.technician_id, t.full_name, "Yes" if t.is_available else "No", t.email, t.phone) for t in technicians])
                    wo_id = self._read_int("Work Order ID: ")
                    tech_id = self._read_int("Technician ID: ")
                    wo = self._service.assign_work_order(wo_id, tech_id)
                    self._print_success("Work order assigned", [("Work Order ID", wo.work_order_id), ("Technician ID", wo.technician_id), ("Status", wo.status), ("Assigned at", wo.assigned_at)])

                elif choice == "12":
                    wo_id = self._read_int("Work Order ID to close: ")
                    notes = self._read_non_empty("Resolution notes: ")
                    wo = self._service.close_work_order(wo_id, notes)
                    self._print_success("Work order closed", [("Work Order ID", wo.work_order_id), ("Status", wo.status), ("Resolution", wo.resolution_notes), ("Closed at", wo.closed_at)])

                elif choice == "13":
                    z_id = self._read_int("Zone ID: ")
                    cost = self._service.calculate_zone_energy_cost(z_id)
                    self._print_section(f"Zone {z_id} — Energy Cost")
                    self._print_table(["Tariff slab", "Usage", "Rate", "Cost"], [("Slab 1 (first 100 kWh)", f"{cost['slab1_kwh']} kWh", "Rs. 5.50/kWh", f"Rs. {cost['slab1_cost']}"), ("Slab 2 (above 100 kWh)", f"{cost['slab2_kwh']} kWh", "Rs. 8.00/kWh", f"Rs. {cost['slab2_cost']}")])
                    print(f"\n  Total energy used : {cost['total_kwh']} kWh")
                    print(f"  Total energy cost : Rs. {cost['total_cost']}")

                elif choice == "14":
                    rows = self._service.report_energy_per_zone_per_day()
                    self._print_section("R1 — Energy Used per Zone per Day")
                    self._print_table(["Date", "Building", "Zone", "Energy used (kWh)"], [(r["reading_date"], r["building_name"], r["zone_name"], r["total_kwh"]) for r in rows])

                elif choice == "15":
                    rows = self._service.report_offline_devices()
                    self._print_section("R2 — Currently Offline Devices")
                    self._print_table(["Device ID", "Device", "Type", "Building", "Zone", "Last reading"], [(r["device_id"], r["device_name"], r["device_type"], r["building_name"], r["zone_name"], r["last_reading_at"]) for r in rows])

                elif choice == "16":
                    rows = self._service.report_work_orders_by_status()
                    self._print_section("R3 — Work Orders by Status")
                    self._print_table(["Status", "Total orders", "Work-order details"], [(r["status"], r["total_orders"], r["work_order_details"]) for r in rows])

                elif choice == "17":
                    self._print_section("MongoDB Activity Log")
                    print("\n  Activity Counts by Operation")
                    counts = self._mongo_dao.count_by_operation_type()
                    if not counts:
                        print("  (No MongoDB logs found or MongoDB is not running)")
                    else:
                        self._print_table(["Operation", "Count"], [(c["_id"], c["count"]) for c in counts])

                    rec_str = input("\nFilter by Record ID (or press Enter to view recent logs): ").strip()
                    if rec_str:
                        docs = self._mongo_dao.find_by_record_id(int(rec_str))
                        if not docs:
                            print(f"  (No activity logs found for Record ID {rec_str})")
                    else:
                        docs = self._mongo_dao.find_by_date_range(
                            datetime.min, datetime.max
                        )[:10]
                        if not docs:
                            print("  (No recent activity logs found)")

                    if docs:
                        formatted_docs = []
                        for doc in docs:
                            ts = doc.get("timestamp")
                            ts_str = ts.strftime("%Y-%m-%d %H:%M:%S") if hasattr(ts, "strftime") else str(ts)
                            formatted_docs.append((ts_str, doc.get("operation_name", ""), doc.get("record_id", "-"), doc.get("performed_by", ""), doc.get("details", {})))
                        self._print_table(["Timestamp", "Operation", "Record ID", "Actor", "Details"], formatted_docs)

                else:
                    print("Invalid choice. Please select a valid option.")

            except SmartBuildingException as ex:
                print(f"[ERROR] {ex}")
            except Exception as ex:
                print(f"[UNEXPECTED ERROR] {ex}")


def main() -> None:
    MainModule().run()


if __name__ == "__main__":
    main()
