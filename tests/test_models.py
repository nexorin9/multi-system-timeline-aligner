"""Unit tests for data models."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from datetime import datetime
from models.his_order import HISOrder
from models.nursing_record import NursingRecord
from models.billing_record import BillingRecord
from models.event import UnifyEvent


class TestHISOrder:
    """Tests for HISOrder data model."""

    def test_from_dict_basic(self):
        """Test HISOrder.from_dict() with basic data."""
        data = {
            "order_id": "ORD001",
            "patient_id": "P001",
            "admission_id": "A001",
            "order_time": "2026-06-01T08:30:00",
            "order_type": "长期",
            "drug_name": "头孢曲松",
            "dosage": 2.0,
            "unit": "g",
            "doctor": "张医生",
            "dept": "内科",
        }
        order = HISOrder.from_dict(data)
        assert order.order_id == "ORD001"
        assert order.patient_id == "P001"
        assert order.admission_id == "A001"
        assert order.order_time == datetime(2026, 6, 1, 8, 30, 0)
        assert order.order_type == "长期"
        assert order.drug_name == "头孢曲松"
        assert order.dosage == 2.0
        assert order.unit == "g"
        assert order.doctor == "张医生"
        assert order.dept == "内科"

    def test_from_dict_with_z_timezone(self):
        """Test HISOrder.from_dict() with Z timezone."""
        data = {
            "order_id": "ORD002",
            "patient_id": "P001",
            "admission_id": "A001",
            "order_time": "2026-06-01T10:00:00Z",
            "order_type": "临时",
            "drug_name": "阿司匹林",
            "dosage": 0.5,
            "unit": "g",
            "doctor": "李医生",
            "dept": "外科",
        }
        order = HISOrder.from_dict(data)
        assert order.order_time.year == 2026
        assert order.order_time.month == 6
        assert order.order_time.day == 1

    def test_from_dict_missing_fields(self):
        """Test HISOrder.from_dict() with missing fields."""
        data = {"order_id": "ORD003"}
        order = HISOrder.from_dict(data)
        assert order.order_id == "ORD003"
        assert order.patient_id == ""
        assert order.dosage == 0.0

    def test_to_dict(self):
        """Test HISOrder.to_dict()."""
        order = HISOrder(
            order_id="ORD001",
            patient_id="P001",
            admission_id="A001",
            order_time=datetime(2026, 6, 1, 8, 30, 0),
            order_type="长期",
            drug_name="头孢曲松",
            dosage=2.0,
            unit="g",
            doctor="张医生",
            dept="内科",
        )
        d = order.to_dict()
        assert d["order_id"] == "ORD001"
        assert d["drug_name"] == "头孢曲松"
        assert d["dosage"] == 2.0

    def test_repr(self):
        """Test HISOrder.__repr__()."""
        order = HISOrder(
            order_id="ORD001",
            patient_id="P001",
            admission_id="A001",
            order_time=datetime(2026, 6, 1, 8, 30, 0),
            order_type="长期",
            drug_name="头孢曲松",
            dosage=2.0,
            unit="g",
            doctor="张医生",
            dept="内科",
        )
        r = repr(order)
        assert "ORD001" in r
        assert "头孢曲松" in r


class TestNursingRecord:
    """Tests for NursingRecord data model."""

    def test_from_dict_basic(self):
        """Test NursingRecord.from_dict() with basic data."""
        data = {
            "record_id": "NR001",
            "patient_id": "P001",
            "admission_id": "A001",
            "record_time": "2026-06-01T09:00:00",
            "action_type": "给药",
            "description": "静脉注射头孢曲松",
            "nurse": "王护士",
            "dept": "内科",
        }
        record = NursingRecord.from_dict(data)
        assert record.record_id == "NR001"
        assert record.patient_id == "P001"
        assert record.admission_id == "A001"
        assert record.record_time == datetime(2026, 6, 1, 9, 0, 0)
        assert record.action_type == "给药"
        assert record.description == "静脉注射头孢曲松"
        assert record.nurse == "王护士"
        assert record.dept == "内科"

    def test_from_dict_missing_fields(self):
        """Test NursingRecord.from_dict() with missing fields."""
        data = {"record_id": "NR002"}
        record = NursingRecord.from_dict(data)
        assert record.record_id == "NR002"
        assert record.patient_id == ""
        assert record.nurse == ""

    def test_to_dict(self):
        """Test NursingRecord.to_dict()."""
        record = NursingRecord(
            record_id="NR001",
            patient_id="P001",
            admission_id="A001",
            record_time=datetime(2026, 6, 1, 9, 0, 0),
            action_type="给药",
            description="静脉注射头孢曲松",
            nurse="王护士",
            dept="内科",
        )
        d = record.to_dict()
        assert d["record_id"] == "NR001"
        assert d["action_type"] == "给药"
        assert d["nurse"] == "王护士"

    def test_repr(self):
        """Test NursingRecord.__repr__()."""
        record = NursingRecord(
            record_id="NR001",
            patient_id="P001",
            admission_id="A001",
            record_time=datetime(2026, 6, 1, 9, 0, 0),
            action_type="给药",
            description="静脉注射头孢曲松",
            nurse="王护士",
            dept="内科",
        )
        r = repr(record)
        assert "NR001" in r
        assert "给药" in r


class TestBillingRecord:
    """Tests for BillingRecord data model."""

    def test_from_dict_basic(self):
        """Test BillingRecord.from_dict() with basic data."""
        data = {
            "charge_id": "BR001",
            "patient_id": "P001",
            "admission_id": "A001",
            "charge_time": "2026-06-01T10:00:00",
            "item_code": "C001",
            "item_name": "头孢曲松",
            "quantity": 2.0,
            "unit_price": 15.5,
            "amount": 31.0,
            "operator": "收银员A",
            "dept": "内科",
        }
        record = BillingRecord.from_dict(data)
        assert record.charge_id == "BR001"
        assert record.patient_id == "P001"
        assert record.admission_id == "A001"
        assert record.charge_time == datetime(2026, 6, 1, 10, 0, 0)
        assert record.item_code == "C001"
        assert record.item_name == "头孢曲松"
        assert record.quantity == 2.0
        assert record.unit_price == 15.5
        assert record.amount == 31.0
        assert record.operator == "收银员A"
        assert record.dept == "内科"

    def test_from_dict_missing_fields(self):
        """Test BillingRecord.from_dict() with missing fields."""
        data = {"charge_id": "BR002"}
        record = BillingRecord.from_dict(data)
        assert record.charge_id == "BR002"
        assert record.patient_id == ""
        assert record.amount == 0.0

    def test_to_dict(self):
        """Test BillingRecord.to_dict()."""
        record = BillingRecord(
            charge_id="BR001",
            patient_id="P001",
            admission_id="A001",
            charge_time=datetime(2026, 6, 1, 10, 0, 0),
            item_code="C001",
            item_name="头孢曲松",
            quantity=2.0,
            unit_price=15.5,
            amount=31.0,
            operator="收银员A",
            dept="内科",
        )
        d = record.to_dict()
        assert d["charge_id"] == "BR001"
        assert d["item_name"] == "头孢曲松"
        assert d["amount"] == 31.0

    def test_repr(self):
        """Test BillingRecord.__repr__()."""
        record = BillingRecord(
            charge_id="BR001",
            patient_id="P001",
            admission_id="A001",
            charge_time=datetime(2026, 6, 1, 10, 0, 0),
            item_code="C001",
            item_name="头孢曲松",
            quantity=2.0,
            unit_price=15.5,
            amount=31.0,
            operator="收银员A",
            dept="内科",
        )
        r = repr(record)
        assert "BR001" in r
        assert "头孢曲松" in r


class TestUnifyEvent:
    """Tests for UnifyEvent data model."""

    def test_basic_creation(self):
        """Test basic UnifyEvent creation."""
        event = UnifyEvent(
            event_id="EV001",
            source_system="HIS",
            patient_id="P001",
            admission_id="A001",
            event_time=datetime(2026, 6, 1, 8, 30, 0),
            event_type="ORDER",
            raw_data={"order_id": "ORD001"},
        )
        assert event.event_id == "EV001"
        assert event.source_system == "HIS"
        assert event.patient_id == "P001"
        assert event.admission_id == "A001"
        assert event.event_time == datetime(2026, 6, 1, 8, 30, 0)
        assert event.event_type == "ORDER"
        assert event.raw_data == {"order_id": "ORD001"}

    def test_to_dict(self):
        """Test UnifyEvent.to_dict()."""
        event = UnifyEvent(
            event_id="EV001",
            source_system="HIS",
            patient_id="P001",
            admission_id="A001",
            event_time=datetime(2026, 6, 1, 8, 30, 0),
            event_type="ORDER",
            raw_data={"order_id": "ORD001"},
        )
        d = event.to_dict()
        assert d["event_id"] == "EV001"
        assert d["source_system"] == "HIS"
        assert d["event_type"] == "ORDER"

    def test_repr(self):
        """Test UnifyEvent.__repr__()."""
        event = UnifyEvent(
            event_id="EV001",
            source_system="HIS",
            patient_id="P001",
            admission_id="A001",
            event_time=datetime(2026, 6, 1, 8, 30, 0),
            event_type="ORDER",
        )
        r = repr(event)
        assert "EV001" in r
        assert "HIS" in r
        assert "ORDER" in r