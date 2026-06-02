"""CSV data loader for multi-system-timeline-aligner."""

import csv
from pathlib import Path
from typing import List, Tuple

from src.models import HISOrder, NursingRecord, BillingRecord


class CSVLoader:
    """CSV data loader supporting HIS orders, nursing records, and billing records."""

    def load_his_orders(self, path: str) -> List[HISOrder]:
        """Load HIS orders from CSV file.

        Args:
            path: Path to HIS orders CSV file

        Returns:
            List of HISOrder instances
        """
        orders = []
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    order = HISOrder.from_dict(row)
                    orders.append(order)
                except Exception as e:
                    # Skip invalid rows, log if needed
                    pass
        return orders

    def load_nursing_records(self, path: str) -> List[NursingRecord]:
        """Load nursing records from CSV file.

        Args:
            path: Path to nursing records CSV file

        Returns:
            List of NursingRecord instances
        """
        records = []
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    record = NursingRecord.from_dict(row)
                    records.append(record)
                except Exception as e:
                    # Skip invalid rows
                    pass
        return records

    def load_billing_records(self, path: str) -> List[BillingRecord]:
        """Load billing records from CSV file.

        Args:
            path: Path to billing records CSV file

        Returns:
            List of BillingRecord instances
        """
        records = []
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    record = BillingRecord.from_dict(row)
                    records.append(record)
                except Exception as e:
                    # Skip invalid rows
                    pass
        return records

    def load_his_orders_with_validation(self, path: str) -> Tuple[List[HISOrder], List[dict]]:
        """Load HIS orders from CSV file with validation results.

        Args:
            path: Path to HIS orders CSV file

        Returns:
            Tuple of (valid orders list, error records list)
        """
        from src.utils.validators import validate_his_order

        orders = []
        errors = []
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                validation_result = validate_his_order(row)
                if validation_result.is_valid:
                    try:
                        order = HISOrder.from_dict(row)
                        orders.append(order)
                    except Exception:
                        errors.append({"row": row, "error": "Failed to parse HIS order"})
                else:
                    errors.append({"row": row, "errors": [e.message for e in validation_result.errors]})
        return orders, errors

    def load_nursing_records_with_validation(self, path: str) -> Tuple[List[NursingRecord], List[dict]]:
        """Load nursing records from CSV file with validation results.

        Args:
            path: Path to nursing records CSV file

        Returns:
            Tuple of (valid records list, error records list)
        """
        from src.utils.validators import validate_nursing_record

        records = []
        errors = []
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                validation_result = validate_nursing_record(row)
                if validation_result.is_valid:
                    try:
                        record = NursingRecord.from_dict(row)
                        records.append(record)
                    except Exception:
                        errors.append({"row": row, "error": "Failed to parse nursing record"})
                else:
                    errors.append({"row": row, "errors": [e.message for e in validation_result.errors]})
        return records, errors

    def load_billing_records_with_validation(self, path: str) -> Tuple[List[BillingRecord], List[dict]]:
        """Load billing records from CSV file with validation results.

        Args:
            path: Path to billing records CSV file

        Returns:
            Tuple of (valid records list, error records list)
        """
        from src.utils.validators import validate_billing_record

        records = []
        errors = []
        csv_path = Path(path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                validation_result = validate_billing_record(row)
                if validation_result.is_valid:
                    try:
                        record = BillingRecord.from_dict(row)
                        records.append(record)
                    except Exception:
                        errors.append({"row": row, "error": "Failed to parse billing record"})
                else:
                    errors.append({"row": row, "errors": [e.message for e in validation_result.errors]})
        return records, errors