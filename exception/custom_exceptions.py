class SmartBuildingException(Exception):
    """Base exception for the IoT Smart Building Energy and Occupancy Monitor."""

    def __init__(self, message: str = "An error occurred in the Smart Building system."):
        super().__init__(message)


class InvalidReadingException(SmartBuildingException):
    """Raised when a sensor reading is outside the physically possible range (BR1)."""


class DeviceOfflineException(SmartBuildingException):
    """Raised when an operation is attempted on an offline device or a device is marked offline (BR2)."""


class DuplicateAlertException(SmartBuildingException):
    """Raised when a threshold rule is breached repeatedly within 5 minutes (BR3)."""


class TechnicianUnavailableException(SmartBuildingException):
    """Raised when assigning a work order to an unavailable technician (BR4)."""


class RecordNotFoundException(SmartBuildingException):
    """Raised when a requested entity ID does not exist in the database."""


class ValidationException(SmartBuildingException):
    """Raised when user input fails validation (empty, negative, or invalid format)."""
