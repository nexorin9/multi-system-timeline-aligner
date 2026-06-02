"""Unit tests for data validators."""

import pytest
from datetime import datetime

from src.utils.validators import (
    ValidationError,
    ValidationResult,
    validate_required,
    validate_datetime,
    validate_positive_number,
    validate_his_order,
    validate_nursing_record,
    validate_billing_record,
    validate_record_with_details,
)


class TestValidationError:
    """Tests for ValidationError class."""

    def test_validation_error_basic(self):
        """Test ValidationError with basic fields."""
        error = ValidationError("Test error", field="test_field", value="test_value")
        assert error.message == "Test error"
        assert error.field == "test_field"
        assert error.value == "test_value"

    def test_validation_error_repr(self):
        """Test ValidationError __repr__."""
        error = ValidationError("Error message", field="field", value=123)
        assert "ValidationError" in repr(error)
        assert "Error message" in repr(error)


class TestValidationResult:
    """Tests for ValidationResult class."""

    def test_success_result(self):
        """Test successful validation result."""
        result = ValidationResult.success()
        assert result.is_valid is True
        assert result.errors == []

    def test_failure_result(self):
        """Test failed validation result."""
        errors = [ValidationError("Error 1"), ValidationError("Error 2")]
        result = ValidationResult.failure(errors)
        assert result.is_valid is False
        assert len(result.errors) == 2

    def test_add_error(self):
        """Test adding error to result."""
        result = ValidationResult.success()
        error = ValidationError("New error")
        result.add_error(error)
        assert result.is_valid is False
        assert len(result.errors) == 1


class TestValidateRequired:
    """Tests for validate_required function."""

    def test_valid_string(self):
        """Test with valid non-empty string."""
        error = validate_required("test", "field")
        assert error is None

    def test_empty_string(self):
        """Test with empty string."""
        error = validate_required("", "field")
        assert error is not None
        assert error.field == "field"

    def test_none_value(self):
        """Test with None value."""
        error = validate_required(None, "field")
        assert error is not None

    def test_whitespace_string(self):
        """Test with whitespace-only string."""
        error = validate_required("   ", "field")
        assert error is not None


class TestValidatePositiveNumber:
    """Tests for validate_positive_number function."""

    def test_valid_positive_number(self):
        """Test with valid positive number."""
        error = validate_positive_number(10, "field")
        assert error is None

    def test_valid_zero(self):
        """Test with zero."""
        error = validate_positive_number(0, "field")
        assert error is None

    def test_negative_number(self):
        """Test with negative number."""
        error = validate_positive_number(-5, "field")
        assert error is not None

    def test_invalid_string(self):
        """Test with invalid string."""
        error = validate_positive_number("abc", "field")
        assert error is not None


class TestValidateHisOrder:
    """Tests for validate_his_order function."""

    def test_valid_his_order(self):
        """Test with valid HIS order data."""
        data = {
            "order_id": "ORD001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
            "order_time": "2024-01-15T10:30:00",
            "order_type": "长期",
            "drug_name": "阿司匹林",
            "dosage": "100",
            "unit": "mg",
            "doctor": "张三",
            "dept": "内科",
        }
        result = validate_his_order(data)
        assert result.is_valid is True
        assert len(result.errors) == 0

    def test_missing_required_field(self):
        """Test with missing required field."""
        data = {
            "order_id": "ORD001",
            # Missing patient_id
            "admission_id": "ADM001",
            "order_time": "2024-01-15T10:30:00",
        }
        result = validate_his_order(data)
        assert result.is_valid is False

    def test_invalid_dosage(self):
        """Test with invalid dosage."""
        data = {
            "order_id": "ORD001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
            "order_time": "2024-01-15T10:30:00",
            "dosage": "negative",
        }
        result = validate_his_order(data)
        assert result.is_valid is False

    def test_negative_dosage(self):
        """Test with negative dosage."""
        data = {
            "order_id": "ORD001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
            "order_time": "2024-01-15T10:30:00",
            "dosage": -10,
        }
        result = validate_his_order(data)
        assert result.is_valid is False


class TestValidateNursingRecord:
    """Tests for validate_nursing_record function."""

    def test_valid_nursing_record(self):
        """Test with valid nursing record data."""
        data = {
            "record_id": "REC001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
            "record_time": "2024-01-15T10:30:00",
            "action_type": "给药",
            "description": "静脉注射",
            "nurse": "李四",
            "dept": "内科",
        }
        result = validate_nursing_record(data)
        assert result.is_valid is True

    def test_missing_required_field(self):
        """Test with missing required field."""
        data = {
            "record_id": "REC001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
        }
        result = validate_nursing_record(data)
        assert result.is_valid is False


class TestValidateBillingRecord:
    """Tests for validate_billing_record function."""

    def test_valid_billing_record(self):
        """Test with valid billing record data."""
        data = {
            "charge_id": "CHG001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
            "charge_time": "2024-01-15T10:30:00",
            "item_code": "ITEM001",
            "item_name": "检查费",
            "quantity": 1,
            "unit_price": 100.0,
            "amount": 100.0,
            "operator": "王五",
            "dept": "内科",
        }
        result = validate_billing_record(data)
        assert result.is_valid is True

    def test_negative_amount(self):
        """Test with negative amount."""
        data = {
            "charge_id": "CHG001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
            "charge_time": "2024-01-15T10:30:00",
            "quantity": 1,
            "unit_price": 100.0,
            "amount": -50.0,
        }
        result = validate_billing_record(data)
        assert result.is_valid is False


class TestValidateRecordWithDetails:
    """Tests for validate_record_with_details function."""

    def test_his_order_validation(self):
        """Test HIS order validation with details."""
        data = {
            "order_id": "ORD001",
            "patient_id": "PAT001",
            "admission_id": "ADM001",
            "order_time": "2024-01-15T10:30:00",
        }
        is_valid, errors = validate_record_with_details(data, "his_order")
        assert is_valid is True
        assert errors == []

    def test_unknown_record_type(self):
        """Test with unknown record type."""
        data = {"order_id": "ORD001"}
        is_valid, errors = validate_record_with_details(data, "unknown_type")
        assert is_valid is False
        assert len(errors) > 0