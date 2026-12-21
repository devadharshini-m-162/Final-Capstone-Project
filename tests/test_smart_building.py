from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest

from dao.smart_building_service_impl import SmartBuildingServiceImpl
from entity.building import Building
from entity.reading import Reading
from entity.work_order import WorkOrder
from exception.custom_exceptions import (
    DeviceOfflineException,
    DuplicateAlertException,
    InvalidReadingException,
    RecordNotFoundException,
    TechnicianUnavailableException,
    ValidationException,
)
from main.main_module import MainModule


@pytest.fixture
def mock_service():
    """Creates a SmartBuildingServiceImpl with mocked MySQL connection and MongoDB DAO."""
    mock_conn = MagicMock()
    mock_conn.is_connected.return_value = True
    mock_conn.in_transaction = False
    with patch("dao.smart_building_service_impl.DBConnUtil.get_connection", return_value=mock_conn), \
         patch("dao.smart_building_service_impl.MongoActivityDAO") as mock_mongo_cls:
        svc = SmartBuildingServiceImpl(config_file="config.ini")
        svc._mongo_dao = mock_mongo_cls.return_value
        yield svc, mock_conn


# TC01: BR1 - Physically possible range (allow & reject)
def test_tc01_br1_reading_allowed(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.side_effect = [{"device_id": 1, "device_type": "TEMPERATURE", "status": "ONLINE"}]
    cursor.fetchall.return_value = []
    cursor.lastrowid = 101

    reading, alert = svc.add_reading(Reading(device_id=1, metric_value=Decimal("24.5"), unit="C"))
    assert reading.reading_id == 101
    assert alert is None


def test_tc01_br1_reading_rejected_900_degrees(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.return_value = {"device_id": 1, "device_type": "TEMPERATURE", "status": "ONLINE"}

    with pytest.raises(InvalidReadingException):
        svc.add_reading(Reading(device_id=1, metric_value=Decimal("900"), unit="C"))


# TC02: BR2 - Offline device (mark silent offline & reject reading on offline device)
def test_tc02_br2_mark_silent_devices_offline(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchall.return_value = [
        {
            "device_id": 4,
            "zone_id": 3,
            "device_name": "CH-Temp-01",
            "device_type": "TEMPERATURE",
            "serial_number": "SN-TEMP-1004",
            "status": "ONLINE",
            "last_reading_at": datetime.now() - timedelta(minutes=45),
        }
    ]

    marked = svc.mark_silent_devices_offline(30)
    assert len(marked) == 1
    assert marked[0].status == "OFFLINE"


def test_tc02_br2_reject_reading_for_offline_device(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.return_value = {"device_id": 4, "device_type": "TEMPERATURE", "status": "OFFLINE"}

    with pytest.raises(DeviceOfflineException):
        svc.add_reading(Reading(device_id=4, metric_value=Decimal("22.0"), unit="C"))


# TC03: BR3 - Repeated breaches within 5 minutes raise only one alert
def test_tc03_br3_first_breach_raises_alert(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.side_effect = [
        {"device_id": 1, "device_type": "TEMPERATURE", "status": "ONLINE"},
        None,  # No prior alert in last 5 mins
    ]
    cursor.fetchall.return_value = [
        {"rule_id": 1, "rule_name": "High Server Temp", "min_value": Decimal("15"), "max_value": Decimal("28"), "severity": "CRITICAL"}
    ]
    cursor.lastrowid = 55

    reading, alert = svc.add_reading(Reading(device_id=1, metric_value=Decimal("35.0"), unit="C"))
    assert alert is not None
    assert alert.severity == "CRITICAL"


def test_tc03_br3_duplicate_breach_within_5_mins_rejected(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.side_effect = [
        {"device_id": 1, "device_type": "TEMPERATURE", "status": "ONLINE"},
        {"alert_id": 55},  # Prior alert exists within 5 mins
    ]
    cursor.fetchall.return_value = [
        {"rule_id": 1, "rule_name": "High Server Temp", "min_value": Decimal("15"), "max_value": Decimal("28"), "severity": "CRITICAL"}
    ]

    with pytest.raises(DuplicateAlertException):
        svc.add_reading(Reading(device_id=1, metric_value=Decimal("36.0"), unit="C"))


# TC04: BR4 - Work order assignment to available vs unavailable technician
def test_tc04_br4_assign_available_technician(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.side_effect = [
        {"work_order_id": 2, "device_id": 4, "description": "Offline sensor", "status": "OPEN", "created_at": datetime.now()},
        {"technician_id": 1, "full_name": "Arun Kumar", "is_available": True},
    ]

    wo = svc.assign_work_order(2, 1)
    assert wo.status == "ASSIGNED"
    assert wo.technician_id == 1


def test_tc04_br4_assign_unavailable_technician_rejected(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.side_effect = [
        {"work_order_id": 2, "device_id": 4, "description": "Offline sensor", "status": "OPEN", "created_at": datetime.now()},
        {"technician_id": 3, "full_name": "Vikram Patel", "is_available": False},
    ]

    with pytest.raises(TechnicianUnavailableException):
        svc.assign_work_order(2, 3)


# TC05: Core logic - Work order lifecycle & two-slab tariff calculation
def test_tc05_work_order_close_lifecycle(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.return_value = {
        "work_order_id": 2,
        "device_id": 4,
        "technician_id": 1,
        "description": "Offline sensor",
        "status": "ASSIGNED",
        "created_at": datetime.now(),
        "assigned_at": datetime.now(),
    }

    wo = svc.close_work_order(2, "Replaced faulty power cable")
    assert wo.status == "CLOSED"
    assert wo.resolution_notes == "Replaced faulty power cable"


def test_tc05_two_slab_tariff_slab1_only(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.side_effect = [{"zone_id": 1}, {"total_kwh": Decimal("80.00")}]

    cost = svc.calculate_zone_energy_cost(1)
    assert cost["slab1_kwh"] == Decimal("80.00")
    assert cost["slab2_kwh"] == Decimal("0.00")
    assert cost["total_cost"] == Decimal("440.00")


def test_tc05_two_slab_tariff_both_slabs(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.side_effect = [{"zone_id": 1}, {"total_kwh": Decimal("150.00")}]

    cost = svc.calculate_zone_energy_cost(1)
    assert cost["slab1_kwh"] == Decimal("100.00")
    assert cost["slab2_kwh"] == Decimal("50.00")
    assert cost["total_cost"] == Decimal("950.00")


# TC06: Reports R1-R3
def test_tc06_reports_r1_r2_r3(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value

    cursor.fetchall.return_value = [{"zone_id": 1, "building_name": "Tech Park A", "zone_name": "Server Room", "total_kwh": Decimal("158.50")}]
    assert len(svc.report_energy_per_zone_per_day()) == 1

    cursor.fetchall.return_value = [{"device_id": 4, "device_name": "CH-Temp-01", "status": "OFFLINE"}]
    assert svc.report_offline_devices()[0]["status"] == "OFFLINE"

    cursor.fetchall.return_value = [{"status": "OPEN", "total_orders": 2}]
    assert svc.report_work_orders_by_status()[0]["total_orders"] == 2


# TC07: Exceptions - Non-existent ID raises RecordNotFoundException
def test_tc07_record_not_found_exception(mock_service):
    svc, conn = mock_service
    cursor = conn.cursor.return_value
    cursor.fetchone.return_value = None

    with pytest.raises(RecordNotFoundException):
        svc.calculate_zone_energy_cost(9999)


# TC08: Validation - Empty or invalid input rejected
def test_tc08_validation_empty_building_name(mock_service):
    svc, _ = mock_service
    with pytest.raises(ValidationException):
        svc.register_building(Building(name="   ", address="123 Main St", total_floors=3))


def test_tc08_validation_invalid_int_input():
    with patch("builtins.input", return_value="abc"):
        with pytest.raises(ValidationException):
            MainModule._read_int("Enter ID: ")
