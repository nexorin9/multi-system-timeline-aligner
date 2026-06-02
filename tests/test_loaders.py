"""Unit tests for data loaders."""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from loaders.csv_loader import CSVLoader
from loaders.loader_factory import DataLoaderFactory


# Test data paths
HIS_CSV = Path(__file__).parent.parent / "data" / "sample" / "his_orders.csv"
NURSING_CSV = Path(__file__).parent.parent / "data" / "sample" / "nursing_records.csv"
BILLING_CSV = Path(__file__).parent.parent / "data" / "sample" / "billing_records.csv"


class TestCSVLoader:
    """Test cases for CSVLoader."""

    def test_load_his_orders(self):
        """Test loading HIS orders from CSV."""
        loader = CSVLoader()
        orders = loader.load_his_orders(str(HIS_CSV))

        assert len(orders) > 0, "Should load HIS orders"
        # Check first order structure
        order = orders[0]
        assert hasattr(order, "order_id")
        assert hasattr(order, "patient_id")
        assert hasattr(order, "admission_id")
        assert hasattr(order, "order_time")
        assert hasattr(order, "order_type")
        assert hasattr(order, "drug_name")
        assert hasattr(order, "dosage")
        assert hasattr(order, "unit")
        assert hasattr(order, "doctor")
        assert hasattr(order, "dept")

    def test_load_his_orders_file_not_found(self):
        """Test loading HIS orders with non-existent file raises error."""
        loader = CSVLoader()
        try:
            loader.load_his_orders("nonexistent.csv")
            assert False, "Should raise FileNotFoundError"
        except FileNotFoundError:
            pass

    def test_load_nursing_records(self):
        """Test loading nursing records from CSV."""
        loader = CSVLoader()
        records = loader.load_nursing_records(str(NURSING_CSV))

        assert len(records) > 0, "Should load nursing records"
        record = records[0]
        assert hasattr(record, "record_id")
        assert hasattr(record, "patient_id")
        assert hasattr(record, "admission_id")
        assert hasattr(record, "record_time")
        assert hasattr(record, "action_type")
        assert hasattr(record, "description")
        assert hasattr(record, "nurse")
        assert hasattr(record, "dept")

    def test_load_nursing_records_file_not_found(self):
        """Test loading nursing records with non-existent file raises error."""
        loader = CSVLoader()
        try:
            loader.load_nursing_records("nonexistent.csv")
            assert False, "Should raise FileNotFoundError"
        except FileNotFoundError:
            pass

    def test_load_billing_records(self):
        """Test loading billing records from CSV."""
        loader = CSVLoader()
        records = loader.load_billing_records(str(BILLING_CSV))

        assert len(records) > 0, "Should load billing records"
        record = records[0]
        assert hasattr(record, "charge_id")
        assert hasattr(record, "patient_id")
        assert hasattr(record, "admission_id")
        assert hasattr(record, "charge_time")
        assert hasattr(record, "item_code")
        assert hasattr(record, "item_name")
        assert hasattr(record, "quantity")
        assert hasattr(record, "unit_price")
        assert hasattr(record, "amount")
        assert hasattr(record, "operator")
        assert hasattr(record, "dept")

    def test_load_billing_records_file_not_found(self):
        """Test loading billing records with non-existent file raises error."""
        loader = CSVLoader()
        try:
            loader.load_billing_records("nonexistent.csv")
            assert False, "Should raise FileNotFoundError"
        except FileNotFoundError:
            pass


class TestDataLoaderFactory:
    """Test cases for DataLoaderFactory."""

    def test_create_csv_loader(self):
        """Test creating a CSV loader."""
        loader = DataLoaderFactory.create_loader("csv")
        assert isinstance(loader, CSVLoader)

    def test_create_csv_loader_case_insensitive(self):
        """Test creating a CSV loader is case insensitive."""
        loader = DataLoaderFactory.create_loader("CSV")
        assert isinstance(loader, CSVLoader)
        loader = DataLoaderFactory.create_loader("Csv")
        assert isinstance(loader, CSVLoader)

    def test_create_db_loader(self):
        """Test creating a DB loader."""
        loader = DataLoaderFactory.create_loader("db")
        from loaders.db_loader import DBLoader
        assert isinstance(loader, DBLoader)

    def test_create_db_loader_case_insensitive(self):
        """Test creating a DB loader is case insensitive."""
        loader = DataLoaderFactory.create_loader("DB")
        from loaders.db_loader import DBLoader
        assert isinstance(loader, DBLoader)

    def test_create_loader_invalid_type(self):
        """Test creating loader with invalid type raises error."""
        try:
            DataLoaderFactory.create_loader("invalid")
            assert False, "Should raise ValueError"
        except ValueError as e:
            assert "Unknown source type" in str(e)

    def test_load_all_csv(self):
        """Test loading all data from CSV sources."""
        his_orders, nursing_records, billing_records = DataLoaderFactory.load_all(
            his_source=str(HIS_CSV),
            nursing_source=str(NURSING_CSV),
            billing_source=str(BILLING_CSV),
            source_type="csv"
        )

        assert len(his_orders) > 0, "Should load HIS orders"
        assert len(nursing_records) > 0, "Should load nursing records"
        assert len(billing_records) > 0, "Should load billing records"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])