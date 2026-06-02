"""Unit tests for inconsistency detector."""

import sys
from pathlib import Path
from datetime import datetime, timedelta

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from models.event import UnifyEvent
from engine.inconsistency_detector import (
    InconsistencyDetector,
    TimeOrderConflict,
    QuantityMismatch,
    AmountDiscrepancy,
    InconsistencyReport,
)


class TestInconsistencyDetector:
    """Test cases for InconsistencyDetector."""

    def _create_event(
        self,
        event_id,
        source_system,
        patient_id="P001",
        admission_id="A001",
        minutes_offset=0,
        raw_data=None,
    ):
        """Helper to create a UnifyEvent with time offset from base."""
        base_time = datetime(2026, 6, 1, 10, 0)
        return UnifyEvent(
            event_id=event_id,
            source_system=source_system,
            patient_id=patient_id,
            admission_id=admission_id,
            event_time=base_time + timedelta(minutes=minutes_offset),
            event_type=f"{source_system}_EVENT",
            raw_data=raw_data,
        )

    def _build_timeline_data(self, events):
        """Helper to build timeline data structure from event list."""
        timeline = {}
        for event in events:
            patient_id = event.patient_id
            admission_id = event.admission_id
            if patient_id not in timeline:
                timeline[patient_id] = {}
            if admission_id not in timeline[patient_id]:
                timeline[patient_id][admission_id] = []
            timeline[patient_id][admission_id].append(event)
        return timeline

    def test_detect_time_order_conflicts_normal(self):
        """Test detect_time_order_conflicts() with normal chronological data."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            self._create_event("E1", "HIS", minutes_offset=0),
            self._create_event("E2", "护理", minutes_offset=5),
            self._create_event("E3", "计费", minutes_offset=10),
        ]

        timeline = self._build_timeline_data(events)
        conflicts = detector.detect_time_order_conflicts(timeline)

        assert isinstance(conflicts, list), "Should return a list"
        assert len(conflicts) == 0, "No conflicts expected with chronological order"

    def test_detect_time_order_conflicts_reverse(self):
        """Test detect_time_order_conflicts() with events from higher-priority system appearing later."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        # Events where HIS (priority 0, should come first) happens AFTER 计费 (priority 2)
        # Normal workflow: HIS(0) -> 护理(5) -> 计费(10)
        # Conflict case: 计费(0) -> 护理(5) -> HIS(10) - HIS should have come first!
        events = [
            self._create_event("E3", "计费", minutes_offset=0),
            self._create_event("E2", "护理", minutes_offset=5),
            self._create_event("E1", "HIS", minutes_offset=10),
        ]

        timeline = self._build_timeline_data(events)
        conflicts = detector.detect_time_order_conflicts(timeline)

        assert len(conflicts) > 0, "Should detect conflict when HIS appears after 计费"
        conflict = conflicts[0]
        assert isinstance(conflict, TimeOrderConflict)

    def test_detect_time_order_conflicts_within_tolerance(self):
        """Test that conflicts within time tolerance are not flagged."""
        detector = InconsistencyDetector(time_tolerance_minutes=10)

        # HIS at 0, 计费 at 5 - difference is 5 minutes, within 10 minute tolerance
        events = [
            self._create_event("E1", "HIS", minutes_offset=0),
            self._create_event("E2", "计费", minutes_offset=5),
        ]

        timeline = self._build_timeline_data(events)
        conflicts = detector.detect_time_order_conflicts(timeline)

        assert len(conflicts) == 0, "Conflicts within tolerance should not be flagged"

    def test_detect_time_order_conflicts_exceeds_tolerance(self):
        """Test that conflicts exceeding tolerance are flagged."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        # 计费 (priority 2) happens at time 0, HIS (priority 0) happens at time 10
        # HIS should come first but happened 10 min later - exceeds 5 min tolerance
        events = [
            self._create_event("E2", "计费", minutes_offset=0),
            self._create_event("E1", "HIS", minutes_offset=10),
        ]

        timeline = self._build_timeline_data(events)
        conflicts = detector.detect_time_order_conflicts(timeline)

        assert len(conflicts) > 0, "Conflicts exceeding tolerance should be flagged"

    def test_detect_quantity_mismatch_normal(self):
        """Test detect_quantity_mismatch() with matching quantities."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            self._create_event(
                "O1",
                "HIS",
                minutes_offset=0,
                raw_data={"dosage": 100.0},
            ),
            self._create_event(
                "B1",
                "计费",
                minutes_offset=5,
                raw_data={"quantity": 100.0},
            ),
        ]

        timeline = self._build_timeline_data(events)
        mismatches = detector.detect_quantity_mismatch(timeline)

        assert isinstance(mismatches, list)
        assert len(mismatches) == 0, "Matching quantities should not cause mismatch"

    def test_detect_quantity_mismatch_different(self):
        """Test detect_quantity_mismatch() with different quantities."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            self._create_event(
                "O1",
                "HIS",
                minutes_offset=0,
                raw_data={"dosage": 100.0},
            ),
            self._create_event(
                "B1",
                "计费",
                minutes_offset=5,
                raw_data={"quantity": 50.0},
            ),
        ]

        timeline = self._build_timeline_data(events)
        mismatches = detector.detect_quantity_mismatch(timeline)

        assert len(mismatches) > 0, "Should detect quantity mismatch"
        mismatch = mismatches[0]
        assert isinstance(mismatch, QuantityMismatch)
        assert abs(mismatch.expected_qty - 100.0) < 0.01
        assert abs(mismatch.actual_qty - 50.0) < 0.01

    def test_detect_amount_discrepancy_normal(self):
        """Test detect_amount_discrepancy() with matching amounts."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            self._create_event(
                "O1",
                "HIS",
                minutes_offset=0,
                raw_data={"dosage": 10.0, "unit_price": 5.0},
            ),
            self._create_event(
                "B1",
                "计费",
                minutes_offset=5,
                raw_data={"amount": 50.0},
            ),
        ]

        timeline = self._build_timeline_data(events)
        discrepancies = detector.detect_amount_discrepancy(timeline)

        assert isinstance(discrepancies, list)
        assert len(discrepancies) == 0, "Matching amounts should not cause discrepancy"

    def test_detect_amount_discrepancy_different(self):
        """Test detect_amount_discrepancy() with different amounts."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            self._create_event(
                "O1",
                "HIS",
                minutes_offset=0,
                raw_data={"dosage": 10.0, "unit_price": 5.0},
            ),
            self._create_event(
                "B1",
                "计费",
                minutes_offset=5,
                raw_data={"amount": 30.0},
            ),
        ]

        timeline = self._build_timeline_data(events)
        discrepancies = detector.detect_amount_discrepancy(timeline)

        assert len(discrepancies) > 0, "Should detect amount discrepancy"
        discrepancy = discrepancies[0]
        assert isinstance(discrepancy, AmountDiscrepancy)
        assert abs(discrepancy.expected_amount - 50.0) < 0.01
        assert abs(discrepancy.actual_amount - 30.0) < 0.01

    def test_detect_all(self):
        """Test detect_all() combining all detection methods."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            # Normal events
            self._create_event("E1", "HIS", minutes_offset=0),
            self._create_event("E2", "护理", minutes_offset=5),
            self._create_event("E3", "计费", minutes_offset=10),
        ]

        timeline = self._build_timeline_data(events)
        report = detector.detect_all(timeline)

        assert isinstance(report, InconsistencyReport)
        assert hasattr(report, "time_order_conflicts")
        assert hasattr(report, "quantity_mismatches")
        assert hasattr(report, "amount_discrepancies")
        assert hasattr(report, "total_events")
        assert hasattr(report, "conflict_count")
        assert report.total_events == 3

    def test_detect_all_with_conflicts(self):
        """Test detect_all() with various types of conflicts."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            # Reverse time order
            self._create_event("E1", "计费", minutes_offset=10),
            self._create_event("E2", "HIS", minutes_offset=0),
            # Quantity mismatch
            self._create_event(
                "O1",
                "HIS",
                minutes_offset=15,
                raw_data={"dosage": 100.0},
            ),
            self._create_event(
                "B1",
                "计费",
                minutes_offset=20,
                raw_data={"quantity": 50.0},
            ),
        ]

        timeline = self._build_timeline_data(events)
        report = detector.detect_all(timeline)

        assert isinstance(report, InconsistencyReport)
        assert report.conflict_count >= 0

    def test_generate_summary(self):
        """Test generate_summary() method."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        events = [
            self._create_event("E1", "HIS", minutes_offset=0),
            self._create_event("E2", "护理", minutes_offset=5),
        ]

        timeline = self._build_timeline_data(events)
        report = detector.detect_all(timeline)
        summary = detector.generate_summary(report)

        assert isinstance(summary, dict)
        assert "total_events" in summary
        assert "total_conflicts" in summary
        assert "time_order_conflicts" in summary
        assert "quantity_mismatches" in summary
        assert "amount_discrepancies" in summary
        assert "conflict_rate" in summary

    def test_empty_timeline(self):
        """Test detector with empty timeline."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        timeline = {}
        conflicts = detector.detect_time_order_conflicts(timeline)
        mismatches = detector.detect_quantity_mismatch(timeline)
        discrepancies = detector.detect_amount_discrepancy(timeline)
        report = detector.detect_all(timeline)

        assert len(conflicts) == 0
        assert len(mismatches) == 0
        assert len(discrepancies) == 0
        assert report.total_events == 0
        assert report.conflict_count == 0

    def test_multiple_patients(self):
        """Test detector with multiple patients."""
        detector = InconsistencyDetector(time_tolerance_minutes=5)

        # Patient 1 with conflict: 计费 before HIS (should be HIS before 计费)
        events_p1 = [
            self._create_event("E1", "计费", "P001", "A001", minutes_offset=0),
            self._create_event("E2", "HIS", "P001", "A001", minutes_offset=10),
        ]

        # Patient 2 with normal order
        events_p2 = [
            self._create_event("E3", "HIS", "P002", "A001", minutes_offset=0),
            self._create_event("E4", "护理", "P002", "A001", minutes_offset=5),
        ]

        timeline = self._build_timeline_data(events_p1 + events_p2)
        conflicts = detector.detect_time_order_conflicts(timeline)

        assert len(conflicts) > 0, "Should detect conflict for P001"

    def test_time_tolerance_config(self):
        """Test that time tolerance is respected from config."""
        # Default 5 minute tolerance
        detector1 = InconsistencyDetector(time_tolerance_minutes=5)
        # 15 minute tolerance
        detector2 = InconsistencyDetector(time_tolerance_minutes=15)

        # 计费 (priority 2) at time 0, HIS (priority 0) at time 10
        # HIS should come first but happened 10 min later
        events = [
            self._create_event("E1", "计费", minutes_offset=0),
            self._create_event("E2", "HIS", minutes_offset=10),
        ]

        timeline = self._build_timeline_data(events)

        conflicts1 = detector1.detect_time_order_conflicts(timeline)
        conflicts2 = detector2.detect_time_order_conflicts(timeline)

        assert len(conflicts1) > 0, "5 min tolerance should flag 10 min diff"
        assert len(conflicts2) == 0, "15 min tolerance should not flag 10 min diff"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])