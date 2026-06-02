"""Unified Event data model."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional


@dataclass
class UnifyEvent:
    """统一事件模型，用于三方时间线对齐后的事件记录。

    属性：
        event_id: 事件ID
        source_system: 来源系统（HIS/护理/计费）
        patient_id: 患者ID
        admission_id: 入院ID
        event_time: 事件时间
        event_type: 事件类型
        raw_data: 原始数据
    """

    event_id: str
    source_system: str
    patient_id: str
    admission_id: str
    event_time: datetime
    event_type: str
    raw_data: Optional[dict] = None

    def to_dict(self) -> dict:
        """转换为字典格式。

        Returns:
            字典格式的事件数据
        """
        return {
            "event_id": self.event_id,
            "source_system": self.source_system,
            "patient_id": self.patient_id,
            "admission_id": self.admission_id,
            "event_time": self.event_time.isoformat() if self.event_time else None,
            "event_type": self.event_type,
            "raw_data": self.raw_data,
        }

    def __repr__(self) -> str:
        """返回字符串表示。"""
        return (
            f"UnifyEvent(event_id={self.event_id!r}, source_system={self.source_system!r}, "
            f"patient_id={self.patient_id!r}, admission_id={self.admission_id!r}, "
            f"event_time={self.event_time}, event_type={self.event_type!r})"
        )