"""Data validation utilities for multi-system-timeline-aligner."""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Tuple


class ValidationError(Exception):
    """Validation error with details about what failed."""

    def __init__(self, message: str, field: Optional[str] = None, value=None):
        self.message = message
        self.field = field
        self.value = value
        super().__init__(self.message)

    def __repr__(self) -> str:
        return f"ValidationError(message={self.message!r}, field={self.field!r}, value={self.value!r})"


@dataclass
class ValidationResult:
    """Result of a validation operation."""

    is_valid: bool
    errors: List[ValidationError]

    @classmethod
    def success(cls) -> "ValidationResult":
        """Create a successful validation result."""
        return cls(is_valid=True, errors=[])

    @classmethod
    def failure(cls, errors: List[ValidationError]) -> "ValidationResult":
        """Create a failed validation result."""
        return cls(is_valid=False, errors=errors)

    def add_error(self, error: ValidationError) -> None:
        """Add an error to the result."""
        self.is_valid = False
        self.errors.append(error)


def validate_required(value, field_name: str) -> Optional[ValidationError]:
    """Validate that a required field is not empty."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return ValidationError(f"Required field '{field_name}' is missing or empty", field=field_name, value=value)
    return None


def validate_datetime(value, field_name: str) -> Optional[ValidationError]:
    """Validate that a field is a valid datetime."""
    if value is None:
        return None  # Let required validation handle None
    if not isinstance(value, datetime):
        return ValidationError(f"Field '{field_name}' must be a datetime", field=field_name, value=value)
    return None


def validate_positive_number(value, field_name: str) -> Optional[ValidationError]:
    """Validate that a field is a positive number."""
    if value is None:
        return None
    try:
        num_value = float(value)
        if num_value < 0:
            return ValidationError(f"Field '{field_name}' must be non-negative", field=field_name, value=value)
    except (ValueError, TypeError):
        return ValidationError(f"Field '{field_name}' must be a number", field=field_name, value=value)
    return None


def validate_his_order(data: dict) -> ValidationResult:
    """Validate HIS order data dictionary.

    Args:
        data: Dictionary containing HIS order data

    Returns:
        ValidationResult with any errors found
    """
    result = ValidationResult.success()

    # Required fields
    for field in ["order_id", "patient_id", "admission_id", "order_time"]:
        error = validate_required(data.get(field), field)
        if error:
            result.add_error(error)

    # Validate datetime
    order_time = data.get("order_time")
    if order_time:
        try:
            if isinstance(order_time, str):
                datetime.fromisoformat(order_time.replace("Z", "+00:00"))
        except ValueError:
            result.add_error(ValidationError(
                f"Invalid datetime format for 'order_time': {order_time}",
                field="order_time",
                value=order_time
            ))

    # Validate dosage is numeric and non-negative
    dosage = data.get("dosage")
    if dosage is not None:
        try:
            dosage_val = float(dosage) if not isinstance(dosage, (int, float)) else dosage
            if dosage_val < 0:
                result.add_error(ValidationError(
                    "Dosage must be non-negative",
                    field="dosage",
                    value=dosage
                ))
        except (ValueError, TypeError):
            result.add_error(ValidationError(
                f"Dosage must be a number: {dosage}",
                field="dosage",
                value=dosage
            ))

    # Validate unit_price and amount in related billing if present
    for field in ["unit_price", "amount"]:
        value = data.get(field)
        if value is not None:
            error = validate_positive_number(value, field)
            if error:
                result.add_error(error)

    return result


def validate_nursing_record(data: dict) -> ValidationResult:
    """Validate nursing record data dictionary.

    Args:
        data: Dictionary containing nursing record data

    Returns:
        ValidationResult with any errors found
    """
    result = ValidationResult.success()

    # Required fields
    for field in ["record_id", "patient_id", "admission_id", "record_time"]:
        error = validate_required(data.get(field), field)
        if error:
            result.add_error(error)

    # Validate datetime
    record_time = data.get("record_time")
    if record_time:
        try:
            if isinstance(record_time, str):
                datetime.fromisoformat(record_time.replace("Z", "+00:00"))
        except ValueError:
            result.add_error(ValidationError(
                f"Invalid datetime format for 'record_time': {record_time}",
                field="record_time",
                value=record_time
            ))

    return result


def validate_billing_record(data: dict) -> ValidationResult:
    """Validate billing record data dictionary.

    Args:
        data: Dictionary containing billing record data

    Returns:
        ValidationResult with any errors found
    """
    result = ValidationResult.success()

    # Required fields
    for field in ["charge_id", "patient_id", "admission_id", "charge_time"]:
        error = validate_required(data.get(field), field)
        if error:
            result.add_error(error)

    # Validate datetime
    charge_time = data.get("charge_time")
    if charge_time:
        try:
            if isinstance(charge_time, str):
                datetime.fromisoformat(charge_time.replace("Z", "+00:00"))
        except ValueError:
            result.add_error(ValidationError(
                f"Invalid datetime format for 'charge_time': {charge_time}",
                field="charge_time",
                value=charge_time
            ))

    # Validate numeric fields
    for field in ["quantity", "unit_price", "amount"]:
        value = data.get(field)
        if value is not None:
            error = validate_positive_number(value, field)
            if error:
                result.add_error(error)

    return result


def validate_record_with_details(data: dict, record_type: str) -> Tuple[bool, List[str]]:
    """Validate a record and return detailed error messages.

    Args:
        data: Dictionary containing record data
        record_type: Type of record ('his_order', 'nursing_record', 'billing_record')

    Returns:
        Tuple of (is_valid, list of error messages)
    """
    if record_type == "his_order":
        result = validate_his_order(data)
    elif record_type == "nursing_record":
        result = validate_nursing_record(data)
    elif record_type == "billing_record":
        result = validate_billing_record(data)
    else:
        return False, [f"Unknown record type: {record_type}"]

    if result.is_valid:
        return True, []
    return False, [err.message for err in result.errors]