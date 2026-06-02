"""Inconsistency detection engine for timeline alignment."""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Tuple, Optional

from src.models.event import UnifyEvent


@dataclass
class TimeOrderConflict:
    """时间序冲突数据类。

    属性：
        event1: 冲突事件1
        event2: 冲突事件2
        conflict_type: 冲突类型
        description: 冲突描述
    """

    event1: UnifyEvent
    event2: UnifyEvent
    conflict_type: str
    description: str


@dataclass
class QuantityMismatch:
    """数量不符数据类。

    属性：
        order_event: 医嘱事件
        billing_event: 计费事件
        expected_qty: 期望数量
        actual_qty: 实际数量
        description: 描述
    """

    order_event: UnifyEvent
    billing_event: UnifyEvent
    expected_qty: float
    actual_qty: float
    description: str


@dataclass
class AmountDiscrepancy:
    """金额差异数据类。

    属性：
        order_event: 医嘱事件
        billing_event: 计费事件
        expected_amount: 期望金额
        actual_amount: 实际金额
        description: 描述
    """

    order_event: UnifyEvent
    billing_event: UnifyEvent
    expected_amount: float
    actual_amount: float
    description: str


@dataclass
class InconsistencyReport:
    """矛盾检测完整报告。

    属性：
        time_order_conflicts: 时间序冲突列表
        quantity_mismatches: 数量不符列表
        amount_discrepancies: 金额差异列表
        total_events: 总事件数
        conflict_count: 矛盾总数
    """

    time_order_conflicts: List[TimeOrderConflict]
    quantity_mismatches: List[QuantityMismatch]
    amount_discrepancies: List[AmountDiscrepancy]
    total_events: int
    conflict_count: int


class InconsistencyDetector:
    """矛盾检测器，用于检测时间线中的各类矛盾。"""

    def __init__(self, time_tolerance_minutes: int = 5, config: dict = None):
        """初始化矛盾检测器。

        Args:
            time_tolerance_minutes: 时间序冲突容差（分钟）
            config: 配置字典（来自 config.yaml）
        """
        self.time_tolerance_minutes = time_tolerance_minutes
        self.config = config or {}

        # Load contradiction rules from config if available
        contradiction_rules = self.config.get("contradiction_rules", {})
        self.time_order_rules = contradiction_rules.get("time_order", {})
        self.quantity_rules = contradiction_rules.get("quantity_mismatch", {})
        self.amount_rules = contradiction_rules.get("amount_discrepancy", {})

    def detect_time_order_conflicts(
        self, timeline_data: Dict[str, Dict[str, List[UnifyEvent]]]
    ) -> List[TimeOrderConflict]:
        """检测时间序冲突。

        检测医嘱时间 > 护理执行时间、护理执行时间 > 计费时间等反向时间。

        Args:
            timeline_data: 时间线数据，格式为 {patient_id: {admission_id: [events]}}

        Returns:
            时间序冲突列表
        """
        conflicts = []

        for patient_id, admissions in timeline_data.items():
            for admission_id, events in admissions.items():
                # Compare every pair of events regardless of time order
                # to detect when system priority contradicts chronological order
                for i in range(len(events)):
                    for j in range(len(events)):
                        if i == j:
                            continue
                        event_a = events[i]
                        event_b = events[j]

                        # Check for reverse time relationship
                        conflict = self._check_reverse_time(event_a, event_b)
                        if conflict:
                            conflicts.append(conflict)

        return conflicts

    def _check_reverse_time(
        self, event1: UnifyEvent, event2: UnifyEvent
    ) -> Optional[TimeOrderConflict]:
        """检查两个事件是否存在反向时间关系。

        Args:
            event1: 事件1
            event2: 事件2

        Returns:
            如果存在冲突返回 TimeOrderConflict，否则返回 None
        """
        system_order = {"HIS": 0, "护理": 1, "计费": 2}

        order1 = system_order.get(event1.source_system, 0)
        order2 = system_order.get(event2.source_system, 0)

        # Detect: if event1 has higher priority (lower order) but happened later
        # chronologically than event2, it's a reverse time conflict
        if order1 < order2 and event1.event_time > event2.event_time:
            # event1 should have come before event2 based on system order
            time_diff = (event1.event_time - event2.event_time).total_seconds() / 60
            if time_diff > self.time_tolerance_minutes:
                conflict_type = "反向时间序"
                description = (
                    f"系统 {event1.source_system} 的 {event1.event_type} "
                    f"(时间: {event1.event_time}) 晚于系统 {event2.source_system} "
                    f"的 {event2.event_type} (时间: {event2.event_time})，"
                    f"差值: {time_diff:.1f} 分钟"
                )
                return TimeOrderConflict(
                    event1=event1,
                    event2=event2,
                    conflict_type=conflict_type,
                    description=description,
                )

        return None

    def _determine_conflict_type(self, event1: UnifyEvent, event2: UnifyEvent) -> str:
        """确定冲突类型。

        Args:
            event1: 事件1
            event2: 事件2

        Returns:
            冲突类型描述
        """
        system_order = {"HIS": 0, "护理": 1, "计费": 2}

        e1_order = system_order.get(event1.source_system, 0)
        e2_order = system_order.get(event2.source_system, 0)

        if e1_order < e2_order and event1.event_time > event2.event_time:
            return "反向时间序"
        elif e1_order > e2_order and event1.event_time < event2.event_time:
            return "反向时间序"

        return "时间序异常"

    def detect_quantity_mismatch(
        self, timeline_data: Dict[str, Dict[str, List[UnifyEvent]]]
    ) -> List[QuantityMismatch]:
        """检测数量不符。

        检测计费数量 > 护理记录执行量、医嘱剂量与计费剂量不一致等。

        Args:
            timeline_data: 时间线数据

        Returns:
            数量不符列表
        """
        mismatches = []

        # 提取计费事件
        billing_events: Dict[str, List[UnifyEvent]] = {}
        for patient_id, admissions in timeline_data.items():
            for admission_id, events in admissions.items():
                for event in events:
                    if event.source_system == "计费":
                        key = f"{patient_id}_{admission_id}"
                        if key not in billing_events:
                            billing_events[key] = []
                        billing_events[key].append(event)

        # 这里简化处理，实际应该关联医嘱和计费记录
        for patient_id, admissions in timeline_data.items():
            for admission_id, events in admissions.items():
                his_orders = [e for e in events if e.source_system == "HIS"]
                billing = [e for e in events if e.source_system == "计费"]

                for order in his_orders:
                    order_qty = self._extract_quantity(order)
                    if order_qty:
                        matching_billing = self._find_matching_billing(order, billing)
                        for bill in matching_billing:
                            bill_qty = self._extract_quantity(bill)
                            if bill_qty and abs(order_qty - bill_qty) > 0.01:
                                mismatches.append(
                                    QuantityMismatch(
                                        order_event=order,
                                        billing_event=bill,
                                        expected_qty=order_qty,
                                        actual_qty=bill_qty,
                                        description=f"计费数量 {bill_qty} 与医嘱剂量 {order_qty} 不符",
                                    )
                                )

        return mismatches

    def _extract_quantity(self, event: UnifyEvent) -> Optional[float]:
        """从事件中提取数量。

        Args:
            event: 事件

        Returns:
            数量值，如果无法提取返回 None
        """
        if event.raw_data:
            dosage = event.raw_data.get("dosage")
            quantity = event.raw_data.get("quantity")
            if dosage is not None:
                return float(dosage)
            if quantity is not None:
                return float(quantity)
        return None

    def _find_matching_billing(
        self, order: UnifyEvent, billing_events: List[UnifyEvent]
    ) -> List[UnifyEvent]:
        """查找匹配的计费事件。

        Args:
            order: 医嘱事件
            billing_events: 计费事件列表

        Returns:
            匹配的计费事件列表
        """
        matches = []
        order_time = order.event_time

        for bill in billing_events:
            # 在时间容差范围内匹配
            time_diff = abs((bill.event_time - order_time).total_seconds() / 60)
            if time_diff <= self.time_tolerance_minutes:
                matches.append(bill)

        return matches

    def detect_amount_discrepancy(
        self, timeline_data: Dict[str, Dict[str, List[UnifyEvent]]]
    ) -> List[AmountDiscrepancy]:
        """检测金额差异。

        检测同一项目计费总额与医嘱/执行记录应收费不一致。

        Args:
            timeline_data: 时间线数据

        Returns:
            金额差异列表
        """
        discrepancies = []

        for patient_id, admissions in timeline_data.items():
            for admission_id, events in admissions.items():
                his_orders = [e for e in events if e.source_system == "HIS"]
                billing = [e for e in events if e.source_system == "计费"]

                for order in his_orders:
                    expected_amount = self._calculate_expected_amount(order)
                    if expected_amount:
                        matching_billing = self._find_matching_billing(order, billing)
                        for bill in matching_billing:
                            actual_amount = self._extract_amount(bill)
                            if actual_amount and abs(expected_amount - actual_amount) > 0.01:
                                discrepancies.append(
                                    AmountDiscrepancy(
                                        order_event=order,
                                        billing_event=bill,
                                        expected_amount=expected_amount,
                                        actual_amount=actual_amount,
                                        description=f"计费金额 {actual_amount} 与期望金额 {expected_amount} 不符",
                                    )
                                )

        return discrepancies

    def _calculate_expected_amount(self, event: UnifyEvent) -> Optional[float]:
        """计算期望金额。

        Args:
            event: 事件

        Returns:
            期望金额，如果无法计算返回 None
        """
        if event.raw_data:
            dosage = event.raw_data.get("dosage", 0)
            unit_price = event.raw_data.get("unit_price", 0)
            if dosage and unit_price:
                return float(dosage) * float(unit_price)
        return None

    def _extract_amount(self, event: UnifyEvent) -> Optional[float]:
        """从事件中提取金额。

        Args:
            event: 事件

        Returns:
            金额值，如果无法提取返回 None
        """
        if event.raw_data:
            amount = event.raw_data.get("amount")
            if amount is not None:
                return float(amount)
        return None

    def detect_all(
        self, timeline_data: Dict[str, Dict[str, List[UnifyEvent]]]
    ) -> InconsistencyReport:
        """检测所有类型的矛盾。

        Args:
            timeline_data: 时间线数据

        Returns:
            完整的矛盾检测报告
        """
        time_order_conflicts = self.detect_time_order_conflicts(timeline_data)
        quantity_mismatches = self.detect_quantity_mismatch(timeline_data)
        amount_discrepancies = self.detect_amount_discrepancy(timeline_data)

        total_events = sum(
            len(events)
            for admissions in timeline_data.values()
            for events in admissions.values()
        )

        conflict_count = (
            len(time_order_conflicts)
            + len(quantity_mismatches)
            + len(amount_discrepancies)
        )

        return InconsistencyReport(
            time_order_conflicts=time_order_conflicts,
            quantity_mismatches=quantity_mismatches,
            amount_discrepancies=amount_discrepancies,
            total_events=total_events,
            conflict_count=conflict_count,
        )

    def generate_summary(self, report: InconsistencyReport) -> Dict[str, any]:
        """生成摘要信息。

        Args:
            report: 矛盾检测报告

        Returns:
            摘要字典
        """
        return {
            "total_events": report.total_events,
            "total_conflicts": report.conflict_count,
            "time_order_conflicts": len(report.time_order_conflicts),
            "quantity_mismatches": len(report.quantity_mismatches),
            "amount_discrepancies": len(report.amount_discrepancies),
            "conflict_rate": (
                report.conflict_count / report.total_events
                if report.total_events > 0
                else 0
            ),
        }