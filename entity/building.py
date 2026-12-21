from datetime import datetime
from typing import Optional


class Building:
    """Entity representing a smart building."""

    def __init__(
        self,
        building_id: Optional[int] = None,
        name: str = "",
        address: str = "",
        total_floors: int = 1,
        created_at: Optional[datetime] = None,
    ):
        self._building_id = building_id
        self._name = name
        self._address = address
        self._total_floors = total_floors
        self._created_at = created_at

    @property
    def building_id(self) -> Optional[int]:
        return self._building_id

    @building_id.setter
    def building_id(self, value: Optional[int]) -> None:
        self._building_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str) -> None:
        self._address = value

    @property
    def total_floors(self) -> int:
        return self._total_floors

    @total_floors.setter
    def total_floors(self, value: int) -> None:
        self._total_floors = value

    @property
    def created_at(self) -> Optional[datetime]:
        return self._created_at

    @created_at.setter
    def created_at(self, value: Optional[datetime]) -> None:
        self._created_at = value

    def __repr__(self) -> str:
        return f"Building(id={self._building_id}, name='{self._name}', floors={self._total_floors})"
