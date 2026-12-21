from decimal import Decimal
from typing import Optional


class ThresholdRule:
    """Entity representing a threshold rule for device readings."""

    def __init__(
        self,
        rule_id: Optional[int] = None,
        rule_name: str = "",
        device_type: str = "TEMPERATURE",
        min_value: Optional[Decimal] = None,
        max_value: Optional[Decimal] = None,
        severity: str = "MEDIUM",
    ):
        self._rule_id = rule_id
        self._rule_name = rule_name
        self._device_type = device_type
        self._min_value = Decimal(str(min_value)) if min_value is not None else None
        self._max_value = Decimal(str(max_value)) if max_value is not None else None
        self._severity = severity

    @property
    def rule_id(self) -> Optional[int]:
        return self._rule_id

    @rule_id.setter
    def rule_id(self, value: Optional[int]) -> None:
        self._rule_id = value

    @property
    def rule_name(self) -> str:
        return self._rule_name

    @rule_name.setter
    def rule_name(self, value: str) -> None:
        self._rule_name = value

    @property
    def device_type(self) -> str:
        return self._device_type

    @device_type.setter
    def device_type(self, value: str) -> None:
        self._device_type = value

    @property
    def min_value(self) -> Optional[Decimal]:
        return self._min_value

    @min_value.setter
    def min_value(self, value: Optional[Decimal]) -> None:
        self._min_value = Decimal(str(value)) if value is not None else None

    @property
    def max_value(self) -> Optional[Decimal]:
        return self._max_value

    @max_value.setter
    def max_value(self, value: Optional[Decimal]) -> None:
        self._max_value = Decimal(str(value)) if value is not None else None

    @property
    def severity(self) -> str:
        return self._severity

    @severity.setter
    def severity(self, value: str) -> None:
        self._severity = value

    def __repr__(self) -> str:
        return f"ThresholdRule(id={self._rule_id}, name='{self._rule_name}', min={self._min_value}, max={self._max_value})"
