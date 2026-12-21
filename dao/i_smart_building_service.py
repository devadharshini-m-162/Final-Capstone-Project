from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from entity.building import Building
from entity.zone import Zone
from entity.device import Device
from entity.reading import Reading
from entity.threshold_rule import ThresholdRule
from entity.alert import Alert
from entity.technician import Technician
from entity.work_order import WorkOrder


class ISmartBuildingService(ABC):
    """Service interface (ABC) for IoT Smart Building Energy & Occupancy Monitor."""

    # FR1: Register buildings, zones and devices
    @abstractmethod
    def register_building(self, building: Building) -> Building:
        pass

    @abstractmethod
    def register_zone(self, zone: Zone) -> Zone:
        pass

    @abstractmethod
    def register_device(self, device: Device) -> Device:
        pass

    @abstractmethod
    def list_buildings(self) -> List[Building]:
        pass

    @abstractmethod
    def list_zones_by_building(self, building_id: int) -> List[Zone]:
        pass

    @abstractmethod
    def list_devices(self) -> List[Device]:
        pass

    # FR2: Add sensor readings & simulator
    @abstractmethod
    def add_reading(self, reading: Reading) -> Tuple[Reading, Optional[Alert]]:
        pass

    @abstractmethod
    def simulate_readings(self, device_id: int, count: int = 3) -> List[Tuple[Reading, Optional[Alert]]]:
        pass

    # FR3: Define threshold rules, assign to devices, and raise alerts
    @abstractmethod
    def create_threshold_rule(self, rule: ThresholdRule) -> ThresholdRule:
        pass

    @abstractmethod
    def assign_rule_to_device(self, device_id: int, rule_id: int) -> None:
        pass

    @abstractmethod
    def list_alerts(self) -> List[Alert]:
        pass

    # BR2: Check and mark silent devices offline
    @abstractmethod
    def mark_silent_devices_offline(self, threshold_minutes: int = 30) -> List[Device]:
        pass

    # FR4: Work orders lifecycle (OPEN -> ASSIGNED -> CLOSED)
    @abstractmethod
    def create_work_order(self, work_order: WorkOrder) -> WorkOrder:
        pass

    @abstractmethod
    def assign_work_order(self, work_order_id: int, technician_id: int) -> WorkOrder:
        pass

    @abstractmethod
    def close_work_order(self, work_order_id: int, resolution_notes: str) -> WorkOrder:
        pass

    @abstractmethod
    def list_technicians(self) -> List[Technician]:
        pass

    # FR5: Energy consumption & two-slab tariff cost per zone
    @abstractmethod
    def calculate_zone_energy_cost(self, zone_id: int) -> Dict[str, Decimal]:
        pass

    # Reports R1-R3
    @abstractmethod
    def report_energy_per_zone_per_day(self) -> List[Dict]:
        pass

    @abstractmethod
    def report_offline_devices(self) -> List[Dict]:
        pass

    @abstractmethod
    def report_work_orders_by_status(self) -> List[Dict]:
        pass
