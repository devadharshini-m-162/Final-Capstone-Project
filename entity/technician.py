from typing import Optional


class Technician:
    """Entity representing a maintenance technician."""

    def __init__(
        self,
        technician_id: Optional[int] = None,
        full_name: str = "",
        email: str = "",
        phone: str = "",
        is_available: bool = True,
    ):
        self._technician_id = technician_id
        self._full_name = full_name
        self._email = email
        self._phone = phone
        self._is_available = is_available

    @property
    def technician_id(self) -> Optional[int]:
        return self._technician_id

    @technician_id.setter
    def technician_id(self, value: Optional[int]) -> None:
        self._technician_id = value

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        self._full_name = value

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        self._email = value

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        self._phone = value

    @property
    def is_available(self) -> bool:
        return self._is_available

    @is_available.setter
    def is_available(self, value: bool) -> None:
        self._is_available = value

    def __repr__(self) -> str:
        return f"Technician(id={self._technician_id}, name='{self._full_name}', available={self._is_available})"
