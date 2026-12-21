from datetime import datetime
from typing import Optional


class WorkOrder:
    """Entity representing a maintenance work order for a faulty device."""

    def __init__(
        self,
        work_order_id: Optional[int] = None,
        device_id: int = 0,
        technician_id: Optional[int] = None,
        description: str = "",
        status: str = "OPEN",
        created_at: Optional[datetime] = None,
        assigned_at: Optional[datetime] = None,
        closed_at: Optional[datetime] = None,
        resolution_notes: Optional[str] = None,
    ):
        self._work_order_id = work_order_id
        self._device_id = device_id
        self._technician_id = technician_id
        self._description = description
        self._status = status
        self._created_at = created_at
        self._assigned_at = assigned_at
        self._closed_at = closed_at
        self._resolution_notes = resolution_notes

    @property
    def work_order_id(self) -> Optional[int]:
        return self._work_order_id

    @work_order_id.setter
    def work_order_id(self, value: Optional[int]) -> None:
        self._work_order_id = value

    @property
    def device_id(self) -> int:
        return self._device_id

    @device_id.setter
    def device_id(self, value: int) -> None:
        self._device_id = value

    @property
    def technician_id(self) -> Optional[int]:
        return self._technician_id

    @technician_id.setter
    def technician_id(self, value: Optional[int]) -> None:
        self._technician_id = value

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value

    @property
    def created_at(self) -> Optional[datetime]:
        return self._created_at

    @created_at.setter
    def created_at(self, value: Optional[datetime]) -> None:
        self._created_at = value

    @property
    def assigned_at(self) -> Optional[datetime]:
        return self._assigned_at

    @assigned_at.setter
    def assigned_at(self, value: Optional[datetime]) -> None:
        self._assigned_at = value

    @property
    def closed_at(self) -> Optional[datetime]:
        return self._closed_at

    @closed_at.setter
    def closed_at(self, value: Optional[datetime]) -> None:
        self._closed_at = value

    @property
    def resolution_notes(self) -> Optional[str]:
        return self._resolution_notes

    @resolution_notes.setter
    def resolution_notes(self, value: Optional[str]) -> None:
        self._resolution_notes = value

    def __repr__(self) -> str:
        return f"WorkOrder(id={self._work_order_id}, device_id={self._device_id}, status='{self._status}')"
