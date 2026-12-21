from datetime import datetime
from typing import Optional


class Alert:
    """Entity representing an alert raised when a threshold rule is breached."""

    def __init__(
        self,
        alert_id: Optional[int] = None,
        device_id: int = 0,
        rule_id: int = 0,
        reading_id: int = 0,
        message: str = "",
        severity: str = "MEDIUM",
        raised_at: Optional[datetime] = None,
        is_acknowledged: bool = False,
    ):
        self._alert_id = alert_id
        self._device_id = device_id
        self._rule_id = rule_id
        self._reading_id = reading_id
        self._message = message
        self._severity = severity
        self._raised_at = raised_at
        self._is_acknowledged = is_acknowledged

    @property
    def alert_id(self) -> Optional[int]:
        return self._alert_id

    @alert_id.setter
    def alert_id(self, value: Optional[int]) -> None:
        self._alert_id = value

    @property
    def device_id(self) -> int:
        return self._device_id

    @device_id.setter
    def device_id(self, value: int) -> None:
        self._device_id = value

    @property
    def rule_id(self) -> int:
        return self._rule_id

    @rule_id.setter
    def rule_id(self, value: int) -> None:
        self._rule_id = value

    @property
    def reading_id(self) -> int:
        return self._reading_id

    @reading_id.setter
    def reading_id(self, value: int) -> None:
        self._reading_id = value

    @property
    def message(self) -> str:
        return self._message

    @message.setter
    def message(self, value: str) -> None:
        self._message = value

    @property
    def severity(self) -> str:
        return self._severity

    @severity.setter
    def severity(self, value: str) -> None:
        self._severity = value

    @property
    def raised_at(self) -> Optional[datetime]:
        return self._raised_at

    @raised_at.setter
    def raised_at(self, value: Optional[datetime]) -> None:
        self._raised_at = value

    @property
    def is_acknowledged(self) -> bool:
        return self._is_acknowledged

    @is_acknowledged.setter
    def is_acknowledged(self, value: bool) -> None:
        self._is_acknowledged = value

    def __repr__(self) -> str:
        return f"Alert(id={self._alert_id}, device_id={self._device_id}, severity='{self._severity}', msg='{self._message}')"
