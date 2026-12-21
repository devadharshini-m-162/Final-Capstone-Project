from datetime import datetime
from typing import Optional


class Device:
    """Entity representing an IoT sensor/meter device in a zone."""

    def __init__(
        self,
        device_id: Optional[int] = None,
        zone_id: int = 0,
        device_name: str = "",
        device_type: str = "TEMPERATURE",
        serial_number: str = "",
        status: str = "ONLINE",
        last_reading_at: Optional[datetime] = None,
    ):
        self._device_id = device_id
        self._zone_id = zone_id
        self._device_name = device_name
        self._device_type = device_type
        self._serial_number = serial_number
        self._status = status
        self._last_reading_at = last_reading_at

    @property
    def device_id(self) -> Optional[int]:
        return self._device_id

    @device_id.setter
    def device_id(self, value: Optional[int]) -> None:
        self._device_id = value

    @property
    def zone_id(self) -> int:
        return self._zone_id

    @zone_id.setter
    def zone_id(self, value: int) -> None:
        self._zone_id = value

    @property
    def device_name(self) -> str:
        return self._device_name

    @device_name.setter
    def device_name(self, value: str) -> None:
        self._device_name = value

    @property
    def device_type(self) -> str:
        return self._device_type

    @device_type.setter
    def device_type(self, value: str) -> None:
        self._device_type = value

    @property
    def serial_number(self) -> str:
        return self._serial_number

    @serial_number.setter
    def serial_number(self, value: str) -> None:
        self._serial_number = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value

    @property
    def last_reading_at(self) -> Optional[datetime]:
        return self._last_reading_at

    @last_reading_at.setter
    def last_reading_at(self, value: Optional[datetime]) -> None:
        self._last_reading_at = value

    def __repr__(self) -> str:
        return f"Device(id={self._device_id}, name='{self._device_name}', type='{self._device_type}', status='{self._status}')"
