from datetime import datetime
from decimal import Decimal
from typing import Optional


class Reading:
    """Entity representing a sensor reading from a device."""

    def __init__(
        self,
        reading_id: Optional[int] = None,
        device_id: int = 0,
        metric_value: Decimal = Decimal("0.00"),
        unit: str = "",
        recorded_at: Optional[datetime] = None,
    ):
        self._reading_id = reading_id
        self._device_id = device_id
        self._metric_value = Decimal(str(metric_value))
        self._unit = unit
        self._recorded_at = recorded_at

    @property
    def reading_id(self) -> Optional[int]:
        return self._reading_id

    @reading_id.setter
    def reading_id(self, value: Optional[int]) -> None:
        self._reading_id = value

    @property
    def device_id(self) -> int:
        return self._device_id

    @device_id.setter
    def device_id(self, value: int) -> None:
        self._device_id = value

    @property
    def metric_value(self) -> Decimal:
        return self._metric_value

    @metric_value.setter
    def metric_value(self, value: Decimal) -> None:
        self._metric_value = Decimal(str(value))

    @property
    def unit(self) -> str:
        return self._unit

    @unit.setter
    def unit(self, value: str) -> None:
        self._unit = value

    @property
    def recorded_at(self) -> Optional[datetime]:
        return self._recorded_at

    @recorded_at.setter
    def recorded_at(self, value: Optional[datetime]) -> None:
        self._recorded_at = value

    def __repr__(self) -> str:
        return f"Reading(id={self._reading_id}, device_id={self._device_id}, value={self._metric_value} {self._unit})"
