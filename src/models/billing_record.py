"""Billing Record data model."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class BillingRecord:
    """计费记录数据模型。

    属性：
        charge_id: 计费ID
        patient_id: 患者ID
        admission_id: 入院ID
        charge_time: 计费时间
        item_code: 项目代码
        item_name: 项目名称
        quantity: 数量
        unit_price: 单价
        amount: 金额
        operator: 操作员
        dept: 执行科室
    """

    charge_id: str
    patient_id: str
    admission_id: str
    charge_time: datetime
    item_code: str
    item_name: str
    quantity: float
    unit_price: float
    amount: float
    operator: str
    dept: str

    @classmethod
    def from_dict(cls, data: dict) -> "BillingRecord":
        """从字典创建 BillingRecord 实例。

        Args:
            data: 包含计费记录数据的字典

        Returns:
            BillingRecord 实例
        """
        charge_time = data.get("charge_time")
        if isinstance(charge_time, str):
            charge_time = datetime.fromisoformat(charge_time.replace("Z", "+00:00"))

        return cls(
            charge_id=str(data.get("charge_id", "")),
            patient_id=str(data.get("patient_id", "")),
            admission_id=str(data.get("admission_id", "")),
            charge_time=charge_time,
            item_code=str(data.get("item_code", "")),
            item_name=str(data.get("item_name", "")),
            quantity=float(data.get("quantity", 0)),
            unit_price=float(data.get("unit_price", 0)),
            amount=float(data.get("amount", 0)),
            operator=str(data.get("operator", "")),
            dept=str(data.get("dept", "")),
        )

    def to_dict(self) -> dict:
        """转换为字典格式。

        Returns:
            字典格式的计费记录数据
        """
        return {
            "charge_id": self.charge_id,
            "patient_id": self.patient_id,
            "admission_id": self.admission_id,
            "charge_time": self.charge_time.isoformat() if self.charge_time else None,
            "item_code": self.item_code,
            "item_name": self.item_name,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "amount": self.amount,
            "operator": self.operator,
            "dept": self.dept,
        }

    def __repr__(self) -> str:
        """返回字符串表示。"""
        return (
            f"BillingRecord(charge_id={self.charge_id!r}, patient_id={self.patient_id!r}, "
            f"admission_id={self.admission_id!r}, charge_time={self.charge_time}, "
            f"item_code={self.item_code!r}, item_name={self.item_name!r}, "
            f"quantity={self.quantity}, unit_price={self.unit_price}, amount={self.amount}, "
            f"operator={self.operator!r}, dept={self.dept!r})"
        )