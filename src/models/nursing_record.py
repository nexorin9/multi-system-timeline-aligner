"""Nursing Record data model."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class NursingRecord:
    """护理记录数据模型。

    属性：
        record_id: 记录ID
        patient_id: 患者ID
        admission_id: 入院ID
        record_time: 记录时间
        action_type: 行动类型（如给药、检查、护理操作等）
        description: 描述
        nurse: 护士
        dept: 科室
    """

    record_id: str
    patient_id: str
    admission_id: str
    record_time: datetime
    action_type: str
    description: str
    nurse: str
    dept: str

    @classmethod
    def from_dict(cls, data: dict) -> "NursingRecord":
        """从字典创建 NursingRecord 实例。

        Args:
            data: 包含护理记录数据的字典

        Returns:
            NursingRecord 实例
        """
        record_time = data.get("record_time")
        if isinstance(record_time, str):
            record_time = datetime.fromisoformat(record_time.replace("Z", "+00:00"))

        return cls(
            record_id=str(data.get("record_id", "")),
            patient_id=str(data.get("patient_id", "")),
            admission_id=str(data.get("admission_id", "")),
            record_time=record_time,
            action_type=str(data.get("action_type", "")),
            description=str(data.get("description", "")),
            nurse=str(data.get("nurse", "")),
            dept=str(data.get("dept", "")),
        )

    def to_dict(self) -> dict:
        """转换为字典格式。

        Returns:
            字典格式的护理记录数据
        """
        return {
            "record_id": self.record_id,
            "patient_id": self.patient_id,
            "admission_id": self.admission_id,
            "record_time": self.record_time.isoformat() if self.record_time else None,
            "action_type": self.action_type,
            "description": self.description,
            "nurse": self.nurse,
            "dept": self.dept,
        }

    def __repr__(self) -> str:
        """返回字符串表示。"""
        return (
            f"NursingRecord(record_id={self.record_id!r}, patient_id={self.patient_id!r}, "
            f"admission_id={self.admission_id!r}, record_time={self.record_time}, "
            f"action_type={self.action_type!r}, description={self.description!r}, "
            f"nurse={self.nurse!r}, dept={self.dept!r})"
        )