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
                    print(f"Registered: {b}")

                elif choice == "2":
                    b_id = self._read_int("Building ID: ")
                    name = self._read_non_empty("Zone name: ")
                    floor = self._read_int("Floor number: ")
                    z_type = self._read_non_empty("Zone type (e.g., OFFICE, LAB, DATA_CENTER): ")
                    z = self._service.register_zone(Zone(building_id=b_id, name=name, floor_number=floor, zone_type=z_type))
                    print(f"Registered: {z}")

                elif choice == "3":
                    z_id = self._read_int("Zone ID: ")
                    d_name = self._read_non_empty("Device name: ")
                    d_type = self._read_non_empty("Device type (TEMPERATURE / POWER_METER / OCCUPANCY): ").upper()
                    serial = self._read_non_empty("Serial number: ")
                    d = self._service.register_device(
                        Device(zone_id=z_id, device_name=d_name, device_type=d_type, serial_number=serial)
                    )
                    print(f"Registered: {d}")

                elif choice == "4":
                    print("\n--- Buildings ---")
                    print(f"  {'ID':<4} {'Name':<25} {'Floors':<7} {'Address'}")
                    print("  " + "-" * 65)
                    for b in self._service.list_buildings():
                        print(f"  {b.building_id:<4} {b.name:<25} {b.total_floors:<7} {b.address}")
                    print("\n--- Devices ---")
                    print(f"  {'ID':<4} {'Zone':<5} {'Name':<16} {'Type':<13} {'Status':<9} {'Serial'}")
                    print("  " + "-" * 65)
                    for d in self._service.list_devices():
                        print(f"  {d.device_id:<4} {d.zone_id:<5} {d.device_name:<16} {d.device_type:<13} {d.status:<9} {d.serial_number}")

                elif choice == "5":
                    d_id = self._read_int("Device ID: ")
                    val = self._read_decimal("Metric value: ")
                    unit = self._read_non_empty("Unit (C / kWh / count): ")
                    reading, alert = self._service.add_reading(Reading(device_id=d_id, metric_value=val, unit=unit))
                    print(f"Saved: {reading}")
                    if alert:
                        print(f"ALERT RAISED: {alert}")

                elif choice == "6":
                    d_id = self._read_int("Device ID to simulate: ")
                    count = self._read_int("Number of readings to generate: ")
                    results = self._service.simulate_readings(d_id, count=count)
                    for r, a in results:
                        print(f"  Simulated: {r}" + (f" -> ALERT: {a.message}" if a else ""))

                elif choice == "7":
                    r_name = self._read_non_empty("Rule name: ")
                    d_type = self._read_non_empty("Device type (TEMPERATURE / POWER_METER / OCCUPANCY): ").upper()
                    min_v = self._read_decimal("Min value: ")
                    max_v = self._read_decimal("Max value: ")
                    sev = self._read_non_empty("Severity (LOW / MEDIUM / HIGH / CRITICAL): ").upper()
                    rule = self._service.create_threshold_rule(
                        ThresholdRule(rule_name=r_name, device_type=d_type, min_value=min_v, max_value=max_v, severity=sev)
                    )
                    print(f"Created: {rule}")
                    d_id = self._read_int("Assign to Device ID: ")
                    self._service.assign_rule_to_device(d_id, rule.rule_id)
                    print(f"Assigned Rule {rule.rule_id} to Device {d_id}.")

                elif choice == "8":
                    alerts = self._service.list_alerts()
                    if not alerts:
                        print("No alerts found.")
                    else:
                        print(f"\n  {'ID':<4} {'Dev':<4} {'Severity':<9} {'Ack':<5} {'Message'}")
                        print("  " + "-" * 65)
                        for a in alerts:
                            ack = "Yes" if a.is_acknowledged else "No"
                            print(f"  {a.alert_id:<4} {a.device_id:<4} {a.severity:<9} {ack:<5} {a.message}")

                elif choice == "9":
                    marked = self._service.mark_silent_devices_offline(30)
                    print(f"Marked {len(marked)} silent device(s) OFFLINE.")
                    for d in marked:
                        print(f"  {d}")

                elif choice == "10":
                    d_id = self._read_int("Faulty Device ID: ")
                    desc = self._read_non_empty("Work order description: ")
                    wo = self._service.create_work_order(WorkOrder(device_id=d_id, description=desc))
                    print(f"Created: {wo}")

                elif choice == "11":
                    print("\n--- Technicians ---")
                    print(f"  {'ID':<4} {'Name':<20} {'Available':<10} {'Email'}")
                    print("  " + "-" * 60)
                    for t in self._service.list_technicians():
                        avail = "Yes" if t.is_available else "No"
                        print(f"  {t.technician_id:<4} {t.full_name:<20} {avail:<10} {t.email}")
                    wo_id = self._read_int("Work Order ID: ")
                    tech_id = self._read_int("Technician ID: ")
                    wo = self._service.assign_work_order(wo_id, tech_id)
                    print(f"Assigned: {wo}")

                elif choice == "12":
                    wo_id = self._read_int("Work Order ID to close: ")
                    notes = self._read_non_empty("Resolution notes: ")
                    wo = self._service.close_work_order(wo_id, notes)
                    print(f"Closed: {wo}")

                elif choice == "13":
                    z_id = self._read_int("Zone ID: ")
                    cost = self._service.calculate_zone_energy_cost(z_id)
                    print(f"\n--- Zone {z_id} Energy Cost ---")
                    print(f"  Total kWh : {cost['total_kwh']}")
                    print(f"  Slab 1    : {cost['slab1_kwh']} kWh -> Rs. {cost['slab1_cost']}")
                    print(f"  Slab 2    : {cost['slab2_kwh']} kWh -> Rs. {cost['slab2_cost']}")
                    print(f"  Total Cost: Rs. {cost['total_cost']}")

                elif choice == "14":
                    rows = self._service.report_energy_per_zone_per_day()
                    print("\n--- R1: Energy Used per Zone per Day ---")
                    for r in rows:
                        print(f"  {r['reading_date']} | {r['building_name']} - {r['zone_name']}: {r['total_kwh']} kWh")

                elif choice == "15":
                    rows = self._service.report_offline_devices()
                    print("\n--- R2: Currently Offline Devices ---")
                    for r in rows:
                        print(f"  #{r['device_id']} {r['device_name']} ({r['building_name']} / {r['zone_name']}) - Last: {r['last_reading_at']}")

                elif choice == "16":
                    rows = self._service.report_work_orders_by_status()
                    print("\n--- R3: Work Orders by Status ---")
                    for r in rows:
                        print(f"  {r['status']}: {r['total_orders']} -> {r['work_order_details']}")

                elif choice == "17":
                    print("\n--- MongoDB Activity Counts by Operation ---")
                    counts = self._mongo_dao.count_by_operation_type()
                    if not counts:
                        print("  (No MongoDB logs found or MongoDB is not running)")
                    else:
                        print(f"  {'Operation':<30} {'Count'}")
                        print("  " + "-" * 38)
                        for c in counts:
                            print(f"  {c['_id']:<30} {c['count']}")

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
                        print(f"\n  {'Timestamp':<20} {'Operation':<24} {'RecID':<6} {'Actor':<16} {'Details'}")
                        print("  " + "-" * 85)
                        for doc in docs:
                            ts = doc.get("timestamp")
                            ts_str = ts.strftime("%Y-%m-%d %H:%M:%S") if hasattr(ts, "strftime") else str(ts)
                            rec_id = str(doc.get("record_id", "-"))
                            print(f"  {ts_str:<20} {doc.get('operation_name', ''):<24} {rec_id:<6} {doc.get('performed_by', ''):<16} {doc.get('details', {})}")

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
