"""Tests for output modules (CLI reporter, HTML reporter, Exporter)."""

import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch
from io import StringIO

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from models.event import UnifyEvent
from output.cli_reporter import CLIReporter, FilterOptions
from output.html_reporter import HTMLReporter
from output.exporter import Exporter
from engine.inconsistency_detector import (
    InconsistencyReport,
    TimeOrderConflict,
    QuantityMismatch,
    AmountDiscrepancy,
)


def create_mock_event(source_system, event_type, patient_id="P001", admission_id="A001"):
    """Create a mock UnifyEvent for testing."""
    event = Mock(spec=UnifyEvent)
    event.source_system = source_system
    event.event_type = event_type
    event.event_time = datetime(2026, 6, 1, 10, 0, 0)
    event.patient_id = patient_id
    event.admission_id = admission_id
    event.raw_data = {"dosage": 100, "quantity": 100, "amount": 50.0}
    return event


def create_mock_report():
    """Create a mock InconsistencyReport for testing."""
    event1 = create_mock_event("HIS", "静脉输液")
    event2 = create_mock_event("护理", "执行输液")

    time_conflict = TimeOrderConflict(
        event1=event1,
        event2=event2,
        conflict_type="反向时间序",
        description="HIS医嘱时间晚于护理执行时间"
    )

    event3 = create_mock_event("HIS", "给药")
    event4 = create_mock_event("计费", "计费")
    quantity_mismatch = QuantityMismatch(
        order_event=event3,
        billing_event=event4,
        expected_qty=100.0,
        actual_qty=150.0,
        description="计费数量与医嘱剂量不符"
    )

    event5 = create_mock_event("HIS", "检查")
    event6 = create_mock_event("计费", "计费")
    amount_discrepancy = AmountDiscrepancy(
        order_event=event5,
        billing_event=event6,
        expected_amount=100.0,
        actual_amount=80.0,
        description="计费金额与期望金额不符"
    )

    return InconsistencyReport(
        time_order_conflicts=[time_conflict],
        quantity_mismatches=[quantity_mismatch],
        amount_discrepancies=[amount_discrepancy],
        total_events=100,
        conflict_count=3
    )


class TestCLIReporter:
    """Test CLIReporter class."""

    def test_init(self):
        """Test CLIReporter initialization."""
        reporter = CLIReporter()
        assert reporter is not None
        assert reporter.console is not None

    def test_print_summary(self):
        """Test print_summary method."""
        reporter = CLIReporter()
        report = create_mock_report()

        # Should not raise exception
        reporter.print_summary(report)

    def test_print_dept_stats(self):
        """Test print_dept_stats method."""
        reporter = CLIReporter()
        timeline_data = {
            "P001": {
                "A001": [create_mock_event("HIS", "给药")]
            }
        }

        # Should not raise exception
        reporter.print_dept_stats(timeline_data)

    def test_print_conflict_detail(self):
        """Test print_conflict_detail method."""
        reporter = CLIReporter()
        report = create_mock_report()

        # Should not raise exception
        reporter.print_conflict_detail(report, collapse=True)

    def test_apply_filters(self):
        """Test apply_filters method."""
        reporter = CLIReporter()
        report = create_mock_report()
        options = FilterOptions(patient_id="P001")

        filtered = reporter.apply_filters(report, options)
        assert filtered is not None
        assert isinstance(filtered, InconsistencyReport)

    def test_filter_by_dept(self):
        """Test filter_by_dept method."""
        reporter = CLIReporter()
        report = create_mock_report()

        # Should not raise exception
        result = reporter.filter_by_dept(report, "内科")
        assert result is not None

    def test_filter_by_patient(self):
        """Test filter_by_patient method."""
        reporter = CLIReporter()
        report = create_mock_report()

        result = reporter.filter_by_patient(report, "P001")
        assert result is not None

    def test_filter_by_date_range(self):
        """Test filter_by_date_range method."""
        reporter = CLIReporter()
        report = create_mock_report()

        result = reporter.filter_by_date_range(report, "2026-01-01", "2026-12-31")
        assert result is not None


class TestHTMLReporter:
    """Test HTMLReporter class."""

    def test_init(self):
        """Test HTMLReporter initialization."""
        reporter = HTMLReporter()
        assert reporter is not None
        assert reporter.title == "多系统时间线对齐 - 矛盾检测报告"

    def test_init_with_custom_title(self):
        """Test HTMLReporter with custom title."""
        reporter = HTMLReporter(title="Custom Title")
        assert reporter.title == "Custom Title"

    def test_generate_timeline_chart(self):
        """Test generate_timeline_chart method."""
        reporter = HTMLReporter()
        timeline_data = {
            "P001": {
                "A001": [create_mock_event("HIS", "给药")]
            }
        }

        html = reporter.generate_timeline_chart(timeline_data)
        assert html is not None
        assert "timeline-chart" in html
        assert "P001" in html

    def test_generate_conflict_distribution(self):
        """Test generate_conflict_distribution method."""
        reporter = HTMLReporter()
        report = create_mock_report()

        html = reporter.generate_conflict_distribution(report)
        assert html is not None
        assert "conflict-distribution" in html

    def test_generate_dept_bar_chart(self):
        """Test generate_dept_bar_chart method."""
        reporter = HTMLReporter()
        timeline_data = {
            "P001": {
                "A001": [
                    create_mock_event("HIS", "给药"),
                    create_mock_event("护理", "执行")
                ]
            }
        }

        html = reporter.generate_dept_bar_chart(timeline_data)
        assert html is not None

    def test_render(self):
        """Test render method."""
        reporter = HTMLReporter()
        timeline_data = {
            "P001": {
                "A001": [create_mock_event("HIS", "给药")]
            }
        }
        report = create_mock_report()

        html = reporter.render(timeline_data, report)
        assert html is not None
        assert "<!DOCTYPE html>" in html
        assert "多系统时间线对齐" in html

    def test_render_without_report(self):
        """Test render method without report."""
        reporter = HTMLReporter()
        timeline_data = {
            "P001": {
                "A001": [create_mock_event("HIS", "给药")]
            }
        }

        html = reporter.render(timeline_data, report=None)
        assert html is not None
        assert "<!DOCTYPE html>" in html

    def test_save_report(self, tmp_path):
        """Test save_report method."""
        reporter = HTMLReporter()
        timeline_data = {
            "P001": {
                "A001": [create_mock_event("HIS", "给药")]
            }
        }
        report = create_mock_report()

        output_path = tmp_path / "test_report.html"
        reporter.save_report(timeline_data, str(output_path), report)

        assert output_path.exists()
        content = output_path.read_text(encoding="utf-8")
        assert "<!DOCTYPE html>" in content

    def test_get_event_color(self):
        """Test _get_event_color method."""
        reporter = HTMLReporter()

        assert reporter._get_event_color("HIS") == "#3498db"
        assert reporter._get_event_color("护理") == "#2ecc71"
        assert reporter._get_event_color("计费") == "#e74c3c"
        assert reporter._get_event_color("Unknown") == "#95a5a6"


class TestExporter:
    """Test Exporter class."""

    def test_init(self):
        """Test Exporter initialization."""
        exporter = Exporter()
        assert exporter is not None

    def test_export_to_csv(self, tmp_path):
        """Test export_to_csv method."""
        exporter = Exporter()
        report = create_mock_report()

        output_path = tmp_path / "test_output.csv"
        exporter.export_to_csv(report, str(output_path))

        assert output_path.exists()
        content = output_path.read_text(encoding="utf-8-sig")
        assert "多系统时间线对齐" in content
        assert "总事件数" in content

    def test_export_to_excel(self, tmp_path):
        """Test export_to_excel method."""
        exporter = Exporter()
        report = create_mock_report()

        output_path = tmp_path / "test_output.xlsx"

        # Check if openpyxl is available
        try:
            import openpyxl
            exporter.export_to_excel(report, str(output_path))
            assert output_path.exists()
        except ImportError:
            pytest.skip("openpyxl not installed")

    def test_export_to_csv_empty_report(self, tmp_path):
        """Test export_to_csv with empty report."""
        from engine.inconsistency_detector import InconsistencyReport

        empty_report = InconsistencyReport(
            time_order_conflicts=[],
            quantity_mismatches=[],
            amount_discrepancies=[],
            total_events=0,
            conflict_count=0
        )

        exporter = Exporter()
        output_path = tmp_path / "test_empty.csv"
        exporter.export_to_csv(empty_report, str(output_path))

        assert output_path.exists()

    def test_export_to_excel_with_empty_report(self, tmp_path):
        """Test export_to_excel with empty report."""
        from engine.inconsistency_detector import InconsistencyReport

        empty_report = InconsistencyReport(
            time_order_conflicts=[],
            quantity_mismatches=[],
            amount_discrepancies=[],
            total_events=0,
            conflict_count=0
        )

        exporter = Exporter()
        output_path = tmp_path / "test_empty.xlsx"

        try:
            import openpyxl
            exporter.export_to_excel(empty_report, str(output_path))
            assert output_path.exists()
        except ImportError:
            pytest.skip("openpyxl not installed")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])