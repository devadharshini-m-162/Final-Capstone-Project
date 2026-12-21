from typing import Optional


class Zone:
    """Entity representing a zone within a building."""

    def __init__(
        self,
        zone_id: Optional[int] = None,
        building_id: int = 0,
        name: str = "",
        floor_number: int = 1,
        zone_type: str = "",
    ):
        self._zone_id = zone_id
        self._building_id = building_id
        self._name = name
        self._floor_number = floor_number
        self._zone_type = zone_type

    @property
    def zone_id(self) -> Optional[int]:
        return self._zone_id

    @zone_id.setter
    def zone_id(self, value: Optional[int]) -> None:
        self._zone_id = value

    @property
    def building_id(self) -> int:
        return self._building_id

    @building_id.setter
    def building_id(self, value: int) -> None:
        self._building_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def floor_number(self) -> int:
        return self._floor_number

    @floor_number.setter
    def floor_number(self, value: int) -> None:
        self._floor_number = value

    @property
    def zone_type(self) -> str:
        return self._zone_type

    @zone_type.setter
    def zone_type(self, value: str) -> None:
        self._zone_type = value

    def __repr__(self) -> str:
        return f"Zone(id={self._zone_id}, building_id={self._building_id}, name='{self._name}')"
