"""HIS Order data model."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class HISOrder:
    """HIS 医嘱数据模型。

    属性：
        order_id: 医嘱ID
        patient_id: 患者ID
        admission_id: 入院ID
        order_time: 医嘱时间
        order_type: 医嘱类型（长期/临时）
        drug_name: 药品名称
        dosage: 剂量
        unit: 单位
        doctor: 开嘱医生
        dept: 开嘱科室
    """

    order_id: str
    patient_id: str
    admission_id: str
    order_time: datetime
    order_type: str
    drug_name: str
    dosage: float
    unit: str
    doctor: str
    dept: str

    @classmethod
    def from_dict(cls, data: dict) -> "HISOrder":
        """从字典创建 HISOrder 实例。

        Args:
            data: 包含医嘱数据的字典

        Returns:
            HISOrder 实例
        """
        order_time = data.get("order_time")
        if isinstance(order_time, str):
            order_time = datetime.fromisoformat(order_time.replace("Z", "+00:00"))

        # Handle dosage that may contain unit suffix like "100mg", "0.5mg", "0.2g"
        dosage_value = data.get("dosage", 0)
        if isinstance(dosage_value, str):
            # Extract numeric value from string like "100mg", "0.5mg"
            import re
            match = re.match(r"([0-9.]+)", dosage_value)
            if match:
                dosage_value = float(match.group(1))
            else:
                dosage_value = 0.0

        return cls(
            order_id=str(data.get("order_id", "")),
            patient_id=str(data.get("patient_id", "")),
            admission_id=str(data.get("admission_id", "")),
            order_time=order_time,
            order_type=str(data.get("order_type", "")),
            drug_name=str(data.get("drug_name", "")),
            dosage=float(dosage_value),
            unit=str(data.get("unit", "")),
            doctor=str(data.get("doctor", "")),
            dept=str(data.get("dept", "")),
        )

    def to_dict(self) -> dict:
        """转换为字典格式。

        Returns:
            字典格式的医嘱数据
        """
        return {
            "order_id": self.order_id,
            "patient_id": self.patient_id,
            "admission_id": self.admission_id,
            "order_time": self.order_time.isoformat() if self.order_time else None,
            "order_type": self.order_type,
            "drug_name": self.drug_name,
            "dosage": self.dosage,
            "unit": self.unit,
            "doctor": self.doctor,
            "dept": self.dept,
        }

    def __repr__(self) -> str:
        """返回字符串表示。"""
        return (
            f"HISOrder(order_id={self.order_id!r}, patient_id={self.patient_id!r}, "
            f"admission_id={self.admission_id!r}, order_time={self.order_time}, "
            f"order_type={self.order_type!r}, drug_name={self.drug_name!r}, "
            f"dosage={self.dosage}, unit={self.unit!r}, doctor={self.doctor!r}, dept={self.dept!r})"
        )