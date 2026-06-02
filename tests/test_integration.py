"""End-to-end integration tests for multi-system-timeline-aligner."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from loaders.csv_loader import CSVLoader
from engine.timeline_builder import TimelineBuilder
from engine.inconsistency_detector import InconsistencyDetector
from output.cli_reporter import CLIReporter
from output.html_reporter import HTMLReporter
from output.exporter import Exporter


# Get sample data paths
SAMPLE_DIR = Path(__file__).parent.parent / "data" / "sample"
HIS_CSV = str(SAMPLE_DIR / "his_orders.csv")
NURSING_CSV = str(SAMPLE_DIR / "nursing_records.csv")
BILLING_CSV = str(SAMPLE_DIR / "billing_records.csv")


class TestIntegrationCSVMode:
    """Integration tests using CSV data sources."""

    def test_full_pipeline_csv(self):
        """Test complete pipeline: load CSV -> build timeline -> detect inconsistencies."""
        # Load data
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        assert len(his_orders) > 0, "HIS orders should be loaded"
        assert len(nursing_records) > 0, "Nursing records should be loaded"
        assert len(billing_records) > 0, "Billing records should be loaded"

        # Build timeline
        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        assert len(timeline_data) > 0, "Timeline should have patient data"
        total_events = sum(
            len(events)
            for admissions in timeline_data.values()
            for events in admissions.values()
        )
        assert total_events > 0, "Timeline should have events"

        # Detect inconsistencies
        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        assert report is not None
        assert hasattr(report, "total_events")
        assert hasattr(report, "conflict_count")
        assert report.total_events == total_events

    def test_output_cli_format(self):
        """Test output in CLI format."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        # Test CLI reporter doesn't raise
        reporter = CLIReporter()
        reporter.print_summary(report)
        reporter.print_conflict_detail(report, collapse=True)

    def test_output_html_format(self):
        """Test output in HTML format."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        with tempfile.TemporaryDirectory() as tmpdir:
            html_path = os.path.join(tmpdir, "test_report.html")
            html_reporter = HTMLReporter()
            html_reporter.save_report(timeline_data, html_path, report)

            assert os.path.exists(html_path)
            with open(html_path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "多系统时间线对齐" in content

    def test_output_csv_format(self):
        """Test output in CSV format."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "test_output.csv")
            exporter = Exporter()
            exporter.export_to_csv(report, csv_path)

            assert os.path.exists(csv_path)
            with open(csv_path, "r", encoding="utf-8-sig") as f:
                content = f.read()
            assert "多系统时间线对齐" in content
            assert "总事件数" in content

    def test_output_excel_format(self):
        """Test output in Excel format."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        try:
            import openpyxl
        except ImportError:
            pytest.skip("openpyxl not installed")

        with tempfile.TemporaryDirectory() as tmpdir:
            excel_path = os.path.join(tmpdir, "test_output.xlsx")
            exporter = Exporter()
            exporter.export_to_excel(report, excel_path)

            assert os.path.exists(excel_path)


class TestIntegrationFilters:
    """Integration tests with filters."""

    def test_filter_by_patient(self):
        """Test filtering by patient ID."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        # Filter by patient P1001
        reporter = CLIReporter()
        filter_opts = reporter.filter_by_patient(report, "P1001")
        assert filter_opts is not None

    def test_filter_by_date_range(self):
        """Test filtering by date range."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        reporter = CLIReporter()
        result = reporter.filter_by_date_range(report, "2026-01-01", "2026-12-31")
        assert result is not None


class TestIntegrationEdgeCases:
    """Integration tests for edge cases."""

    def test_empty_data(self):
        """Test with empty data sets."""
        builder = TimelineBuilder()
        timeline_data = builder.build_timeline([], [], [])

        assert len(timeline_data) == 0

        detector = InconsistencyDetector(time_tolerance_minutes=5)
        report = detector.detect_all(timeline_data)

        assert report.total_events == 0
        assert report.conflict_count == 0
        assert len(report.time_order_conflicts) == 0
        assert len(report.quantity_mismatches) == 0
        assert len(report.amount_discrepancies) == 0

    def test_single_system_data(self):
        """Test with only HIS data (no nursing/billing)."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, [], [])

        # Should still build timeline with only HIS events
        assert len(timeline_data) > 0

    def test_timeline_events_sorted(self):
        """Test that timeline events are sorted by time."""
        loader = CSVLoader()
        his_orders = loader.load_his_orders(HIS_CSV)
        nursing_records = loader.load_nursing_records(NURSING_CSV)
        billing_records = loader.load_billing_records(BILLING_CSV)

        builder = TimelineBuilder()
        timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)

        # Check that events within each admission are sorted
        for patient_id, admissions in timeline_data.items():
            for admission_id, events in admissions.items():
                event_times = [e.event_time for e in events]
                assert event_times == sorted(event_times), f"Events for {patient_id}/{admission_id} should be sorted"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])