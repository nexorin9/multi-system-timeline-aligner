"""Unit tests for timeline builder."""

import sys
from pathlib import Path
from datetime import datetime

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from models.his_order import HISOrder
from models.nursing_record import NursingRecord
from models.billing_record import BillingRecord
from engine.timeline_builder import TimelineBuilder


class TestTimelineBuilder:
    """Test cases for TimelineBuilder."""

    def _create_his_order(self, order_id, patient_id, admission_id, minutes_offset=0):
        """Helper to create a HISOrder with a time offset from base."""
        return HISOrder(
            order_id=order_id,
            patient_id=patient_id,
            admission_id=admission_id,
            order_time=datetime(2026, 6, 1, 10, 0) + __import__('datetime').timedelta(minutes=minutes_offset),
            order_type="长期",
            drug_name="阿司匹林",
            dosage=100.0,
            unit="mg",
            doctor="张医生",
            dept="心内科"
        )

    def _create_nursing_record(self, record_id, patient_id, admission_id, minutes_offset=0):
        """Helper to create a NursingRecord."""
        return NursingRecord(
            record_id=record_id,
            patient_id=patient_id,
            admission_id=admission_id,
            record_time=datetime(2026, 6, 1, 10, 5) + __import__('datetime').timedelta(minutes=minutes_offset),
            action_type="给药",
            description="执行医嘱",
            nurse="李护士",
            dept="心内科"
        )

    def _create_billing_record(self, charge_id, patient_id, admission_id, minutes_offset=0):
        """Helper to create a BillingRecord."""
        return BillingRecord(
            charge_id=charge_id,
            patient_id=patient_id,
            admission_id=admission_id,
            charge_time=datetime(2026, 6, 1, 10, 10) + __import__('datetime').timedelta(minutes=minutes_offset),
            item_code="001",
            item_name="药品费",
            quantity=1.0,
            unit_price=10.0,
            amount=10.0,
            operator="收费员",
            dept="心内科"
        )

    def test_build_timeline_normal(self):
        """Test build_timeline() with normal data."""
        builder = TimelineBuilder()

        his_orders = [
            self._create_his_order("O001", "P001", "A001", 0),
            self._create_his_order("O002", "P001", "A001", 30),
        ]
        nursing_records = [
            self._create_nursing_record("N001", "P001", "A001", 5),
            self._create_nursing_record("N002", "P001", "A001", 35),
        ]
        billing_records = [
            self._create_billing_record("B001", "P001", "A001", 10),
        ]

        timeline = builder.build_timeline(his_orders, nursing_records, billing_records)

        assert "P001" in timeline, "Patient P001 should be in timeline"
        assert "A001" in timeline["P001"], "Admission A001 should be in timeline"
        events = timeline["P001"]["A001"]
        assert len(events) == 5, "Should have 5 events total"

        # Verify sorting - events should be sorted by time
        times = [e.event_time for e in events]
        assert times == sorted(times), "Events should be sorted by time"

    def test_build_timeline_empty(self):
        """Test build_timeline() with empty data."""
        builder = TimelineBuilder()

        timeline = builder.build_timeline([], [], [])

        assert timeline == {}, "Empty data should return empty timeline"

    def test_build_timeline_empty_lists(self):
        """Test build_timeline() with empty lists (not None)."""
        builder = TimelineBuilder()

        timeline = builder.build_timeline([], [], [])

        assert isinstance(timeline, dict), "Should return a dict"
        assert len(timeline) == 0, "Should have no patients"

    def test_merge_and_sort_events(self):
        """Test _merge_and_sort_events() sorting correctness."""
        builder = TimelineBuilder()

        # Create events with deliberately out-of-order times
        from models.event import UnifyEvent

        events = [
            UnifyEvent(
                event_id="E3",
                source_system="BILLING",
                patient_id="P001",
                admission_id="A001",
                event_time=datetime(2026, 6, 1, 12, 0),
                event_type="BILLING"
            ),
            UnifyEvent(
                event_id="E1",
                source_system="HIS",
                patient_id="P001",
                admission_id="A001",
                event_time=datetime(2026, 6, 1, 10, 0),
                event_type="ORDER"
            ),
            UnifyEvent(
                event_id="E2",
                source_system="护理",
                patient_id="P001",
                admission_id="A001",
                event_time=datetime(2026, 6, 1, 11, 0),
                event_type="NURSING"
            ),
        ]

        sorted_events = builder._merge_and_sort_events(events)

        # Verify events are sorted by time
        times = [e.event_time for e in sorted_events]
        assert times == sorted(times), "Events should be sorted by time"

        # Verify event IDs are in correct order
        assert sorted_events[0].event_id == "E1"
        assert sorted_events[1].event_id == "E2"
        assert sorted_events[2].event_id == "E3"

    def test_merge_and_sort_events_same_time(self):
        """Test _merge_and_sort_events() with same timestamps."""
        builder = TimelineBuilder()

        from models.event import UnifyEvent

        base_time = datetime(2026, 6, 1, 10, 0)
        events = [
            UnifyEvent(
                event_id="E2",
                source_system="护理",
                patient_id="P001",
                admission_id="A001",
                event_time=base_time,
                event_type="NURSING"
            ),
            UnifyEvent(
                event_id="E1",
                source_system="HIS",
                patient_id="P001",
                admission_id="A001",
                event_time=base_time,
                event_type="ORDER"
            ),
        ]

        sorted_events = builder._merge_and_sort_events(events)

        # When times are equal, sort by event_id
        assert sorted_events[0].event_time == sorted_events[1].event_time
        assert sorted_events[0].event_id < sorted_events[1].event_id

    def test_build_timeline_multiple_patients(self):
        """Test build_timeline() with multiple patients."""
        builder = TimelineBuilder()

        # Patient 1
        his_orders_p1 = [self._create_his_order("O001", "P001", "A001", 0)]
        nursing_p1 = [self._create_nursing_record("N001", "P001", "A001", 5)]
        billing_p1 = [self._create_billing_record("B001", "P001", "A001", 10)]

        # Patient 2
        his_orders_p2 = [self._create_his_order("O002", "P002", "A001", 0)]
        nursing_p2 = [self._create_nursing_record("N002", "P002", "A001", 5)]
        billing_p2 = [self._create_billing_record("B002", "P002", "A001", 10)]

        his_orders = his_orders_p1 + his_orders_p2
        nursing_records = nursing_p1 + nursing_p2
        billing_records = billing_p1 + billing_p2

        timeline = builder.build_timeline(his_orders, nursing_records, billing_records)

        assert len(timeline) == 2, "Should have 2 patients"
        assert "P001" in timeline
        assert "P002" in timeline
        assert len(timeline["P001"]["A001"]) == 3
        assert len(timeline["P002"]["A001"]) == 3

    def test_build_timeline_multiple_admissions(self):
        """Test build_timeline() with multiple admissions for same patient."""
        builder = TimelineBuilder()

        # Admission 1
        his_a1 = [self._create_his_order("O001", "P001", "A001", 0)]
        nursing_a1 = [self._create_nursing_record("N001", "P001", "A001", 5)]
        billing_a1 = [self._create_billing_record("B001", "P001", "A001", 10)]

        # Admission 2
        his_a2 = [self._create_his_order("O002", "P001", "A002", 0)]
        nursing_a2 = [self._create_nursing_record("N002", "P001", "A002", 5)]
        billing_a2 = [self._create_billing_record("B002", "P001", "A002", 10)]

        timeline = builder.build_timeline(his_a1 + his_a2, nursing_a1 + nursing_a2, billing_a1 + billing_a2)

        assert "P001" in timeline
        assert "A001" in timeline["P001"]
        assert "A002" in timeline["P001"]
        assert len(timeline["P001"]["A001"]) == 3
        assert len(timeline["P001"]["A002"]) == 3

    def test_event_source_systems(self):
        """Test that events have correct source system labels."""
        builder = TimelineBuilder()

        his_orders = [self._create_his_order("O001", "P001", "A001", 0)]
        nursing_records = [self._create_nursing_record("N001", "P001", "A001", 5)]
        billing_records = [self._create_billing_record("B001", "P001", "A001", 10)]

        timeline = builder.build_timeline(his_orders, nursing_records, billing_records)

        events = timeline["P001"]["A001"]
        source_systems = {e.source_system for e in events}
        assert "HIS" in source_systems
        assert "护理" in source_systems
        assert "计费" in source_systems

    def test_event_types(self):
        """Test that events have correct event types."""
        builder = TimelineBuilder()

        his_orders = [self._create_his_order("O001", "P001", "A001", 0)]
        nursing_records = [self._create_nursing_record("N001", "P001", "A001", 5)]
        billing_records = [self._create_billing_record("B001", "P001", "A001", 10)]

        timeline = builder.build_timeline(his_orders, nursing_records, billing_records)

        events = timeline["P001"]["A001"]
        event_types = {e.event_type for e in events}
        assert any("ORDER" in t for t in event_types), "Should have ORDER event type"
        assert any("NURSING" in t for t in event_types), "Should have NURSING event type"
        assert any("BILLING" in t for t in event_types), "Should have BILLING event type"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])