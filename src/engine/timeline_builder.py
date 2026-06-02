"""Timeline builder - merges HIS orders, nursing records and billing records into unified timelines."""

from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Tuple, Any

from src.models.his_order import HISOrder
from src.models.nursing_record import NursingRecord
from src.models.billing_record import BillingRecord
from src.models.event import UnifyEvent


class TimelineBuilder:
    """Builds unified timelines from three data sources.

    Merges HIS orders, nursing records, and billing records by PatientID + AdmissionID,
    sorts events chronologically, and returns a structured timeline dictionary.
    """

    def __init__(self):
        """Initialize the TimelineBuilder."""
        self._timelines: Dict[str, Dict[str, List[UnifyEvent]]] = defaultdict(
            lambda: defaultdict(list)
        )

    def build_timeline(
        self,
        his_orders: List[HISOrder],
        nursing_records: List[NursingRecord],
        billing_records: List[BillingRecord],
    ) -> Dict[str, Dict[str, List[UnifyEvent]]]:
        """Build unified timelines from three data sources.

        Args:
            his_orders: List of HIS order records
            nursing_records: List of nursing records
            billing_records: List of billing records

        Returns:
            Dict mapping patient_id -> admission_id -> list of UnifyEvent
        """
        timelines: Dict[str, Dict[str, List[UnifyEvent]]] = defaultdict(
            lambda: defaultdict(list)
        )

        # Convert HIS orders to UnifyEvents
        for order in his_orders:
            event = self._his_order_to_event(order)
            key = (order.patient_id, order.admission_id)
            timelines[key[0]][key[1]].append(event)

        # Convert nursing records to UnifyEvents
        for record in nursing_records:
            event = self._nursing_record_to_event(record)
            key = (record.patient_id, record.admission_id)
            timelines[key[0]][key[1]].append(event)

        # Convert billing records to UnifyEvents
        for record in billing_records:
            event = self._billing_record_to_event(record)
            key = (record.patient_id, record.admission_id)
            timelines[key[0]][key[1]].append(event)

        # Merge and sort events for each patient/admission
        for patient_id in timelines:
            for admission_id in timelines[patient_id]:
                events = timelines[patient_id][admission_id]
                timelines[patient_id][admission_id] = self._merge_and_sort_events(events)

        self._timelines = timelines
        return dict(timelines)

    def _his_order_to_event(self, order: HISOrder) -> UnifyEvent:
        """Convert HISOrder to UnifyEvent."""
        return UnifyEvent(
            event_id=f"HIS_{order.order_id}",
            source_system="HIS",
            patient_id=order.patient_id,
            admission_id=order.admission_id,
            event_time=order.order_time,
            event_type=f"ORDER_{order.order_type}",
            raw_data=order.__dict__ if hasattr(order, "__dict__") else None,
        )

    def _nursing_record_to_event(self, record: NursingRecord) -> UnifyEvent:
        """Convert NursingRecord to UnifyEvent."""
        return UnifyEvent(
            event_id=f"NUR_{record.record_id}",
            source_system="护理",
            patient_id=record.patient_id,
            admission_id=record.admission_id,
            event_time=record.record_time,
            event_type=f"NURSING_{record.action_type}",
            raw_data=record.__dict__ if hasattr(record, "__dict__") else None,
        )

    def _billing_record_to_event(self, record: BillingRecord) -> UnifyEvent:
        """Convert BillingRecord to UnifyEvent."""
        return UnifyEvent(
            event_id=f"BILL_{record.charge_id}",
            source_system="计费",
            patient_id=record.patient_id,
            admission_id=record.admission_id,
            event_time=record.charge_time,
            event_type=f"BILLING_{record.item_code}",
            raw_data=record.__dict__ if hasattr(record, "__dict__") else None,
        )

    def _merge_and_sort_events(self, events: List[UnifyEvent]) -> List[UnifyEvent]:
        """Merge events from different sources and sort by event_time.

        Args:
            events: List of UnifyEvent from various sources

        Returns:
            Sorted list of UnifyEvent
        """
        return sorted(events, key=lambda e: (e.event_time, e.event_id))