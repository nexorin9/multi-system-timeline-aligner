"""Data loader factory for multi-system-timeline-aligner."""

from typing import Optional, Tuple

from src.loaders.csv_loader import CSVLoader
from src.loaders.db_loader import DBLoader


class DataLoaderFactory:
    """Factory for creating data loaders based on source type."""

    @staticmethod
    def create_loader(source_type: str):
        """Create a data loader based on source type.

        Args:
            source_type: Type of data source ('csv' or 'db')

        Returns:
            CSVLoader or DBLoader instance
        """
        if source_type.lower() == "csv":
            return CSVLoader()
        elif source_type.lower() == "db":
            return DBLoader()
        else:
            raise ValueError(f"Unknown source type: {source_type}")

    @staticmethod
    def load_all(
        his_source: str,
        nursing_source: str,
        billing_source: str,
        source_type: str = "csv",
        db_path: Optional[str] = None
    ) -> Tuple:
        """Load all data from specified sources.

        Args:
            his_source: Path to HIS orders source (file path or db table)
            nursing_source: Path to nursing records source
            billing_source: Path to billing records source
            source_type: Type of source ('csv' or 'db')
            db_path: Database path (required for db source_type)

        Returns:
            Tuple of (his_orders, nursing_records, billing_records)
        """
        loader = DataLoaderFactory.create_loader(source_type)

        if source_type.lower() == "csv":
            his_orders = loader.load_his_orders(his_source)
            nursing_records = loader.load_nursing_records(nursing_source)
            billing_records = loader.load_billing_records(billing_source)
        else:
            if db_path:
                loader.db_path = db_path
            his_orders = loader.load_his_orders()
            nursing_records = loader.load_nursing_records()
            billing_records = loader.load_billing_records()

        return his_orders, nursing_records, billing_records