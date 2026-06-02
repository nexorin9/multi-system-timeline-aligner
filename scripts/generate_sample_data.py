#!/usr/bin/env python3
"""示例数据生成器 - 生成包含正常数据和矛盾数据的 HIS、护理、计费 CSV"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "sample"

# 科室列表
DEPTS = ["心内科", "神经内科", "呼吸内科", "消化内科", "肾内科", "内分泌科", "肿瘤科"]
# 医生列表
DOCTORS = ["张医生", "李医生", "王医生", "赵医生", "刘医生", "陈医生", "周医生"]
# 护士列表
NURSES = ["护士长小林", "护士小王", "护士小李", "护士小赵", "护士小刘", "护士小张"]
# 操作员列表
OPERATORS = ["操作员A", "操作员B", "操作员C", "操作员D"]

# 药品列表
DRUGS = [
    ("阿司匹林肠溶片", "100mg", "片"),
    ("硫酸氢氯吡格雷片", "75mg", "片"),
    ("阿托伐他汀钙片", "20mg", "片"),
    ("酒石酸美托洛尔片", "25mg", "片"),
    ("培哚普利叔丁胺片", "4mg", "片"),
    ("盐酸胺碘酮片", "0.2g", "片"),
    ("呋塞米注射液", "20mg", "支"),
    ("螺内酯片", "20mg", "片"),
    ("硝酸甘油片", "0.5mg", "片"),
    ("地高辛片", "0.25mg", "片"),
]

# 计费项目列表
CHARGE_ITEMS = [
    ("C01", "心电监测", 1, 35.0),
    ("C02", "血氧饱和度监测", 1, 15.0),
    ("C03", "静脉输液", 1, 10.0),
    ("C04", "注射", 1, 5.0),
    ("C05", "留置针穿刺", 1, 20.0),
    ("C06", "护理费（一级）", 1, 50.0),
    ("C07", "护理费（二级）", 1, 30.0),
    ("C08", "床位费（普通）", 1, 40.0),
    ("C09", "住院诊查费", 1, 15.0),
    ("C10", "常规心电图", 1, 28.0),
    ("C11", "血常规检验", 1, 25.0),
    ("C12", "肝功能检验", 1, 45.0),
    ("C13", "肾功能检验", 1, 40.0),
    ("C14", "血脂检验", 1, 35.0),
    ("C15", "凝血功能检验", 1, 55.0),
]


def random_datetime(base_date: datetime, days_range: int = 7, hours_range: int = 24) -> datetime:
    """生成随机时间"""
    delta_days = random.randint(0, days_range)
    delta_hours = random.randint(0, hours_range)
    delta_minutes = random.randint(0, 59)
    return base_date + timedelta(days=delta_days, hours=delta_hours, minutes=delta_minutes)


def generate_patients(n: int = 10):
    """生成患者列表"""
    patients = []
    base_date = datetime(2026, 6, 1, 8, 0, 0)
    for i in range(n):
        patient_id = f"P{1001 + i:04d}"
        admission_id = f"A{20260601001 + i:06d}"
        patients.append({
            "patient_id": patient_id,
            "admission_id": admission_id,
            "base_date": base_date + timedelta(days=i*2),
        })
    return patients


def generate_his_orders(patient: dict, normal_count: int = 5, conflict_count: int = 2) -> list:
    """生成 HIS 医嘱数据"""
    orders = []
    base_date = patient["base_date"]

    for i in range(normal_count):
        drug = random.choice(DRUGS)
        order_time = base_date + timedelta(hours=random.randint(0, 2))
        orders.append({
            "order_id": f"ORD{patient['admission_id']}{i+1:02d}",
            "patient_id": patient["patient_id"],
            "admission_id": patient["admission_id"],
            "order_time": order_time.strftime("%Y-%m-%d %H:%M:%S"),
            "order_type": random.choice(["长期", "临时"]),
            "drug_name": drug[0],
            "dosage": drug[1],
            "unit": drug[2],
            "doctor": random.choice(DOCTORS),
            "dept": random.choice(DEPTS),
        })

    # 添加矛盾数据：时间倒置（医嘱时间晚于护理执行时间）
    for i in range(conflict_count):
        drug = random.choice(DRUGS)
        # 故意设置为后面的时间，导致时间序冲突
        nursing_time = base_date + timedelta(hours=3)
        # 医嘱时间比护理执行时间晚（不应该发生）
        order_time = nursing_time + timedelta(hours=1)
        orders.append({
            "order_id": f"ORD{patient['admission_id']}{normal_count+i+1:02d}",
            "patient_id": patient["patient_id"],
            "admission_id": patient["admission_id"],
            "order_time": order_time.strftime("%Y-%m-%d %H:%M:%S"),
            "order_type": "长期",
            "drug_name": drug[0],
            "dosage": drug[1],
            "unit": drug[2],
            "doctor": random.choice(DOCTORS),
            "dept": patient["dept"] if "dept" in patient else random.choice(DEPTS),
        })

    return orders


def generate_nursing_records(patient: dict, orders: list, normal_count: int = 8, conflict_count: int = 2) -> list:
    """生成护理记录数据"""
    records = []
    base_date = patient["base_date"]

    # 基于医嘱生成护理记录
    for i, order in enumerate(orders[:normal_count]):
        order_time = datetime.strptime(order["order_time"], "%Y-%m-%d %H:%M:%S")
        # 护理执行时间通常在医嘱之后
        record_time = order_time + timedelta(minutes=random.randint(15, 60))
        records.append({
            "record_id": f"NUR{patient['admission_id']}{i+1:02d}",
            "patient_id": patient["patient_id"],
            "admission_id": patient["admission_id"],
            "record_time": record_time.strftime("%Y-%m-%d %H:%M:%S"),
            "action_type": random.choice(["给药", "检查", "护理操作", "生命体征监测"]),
            "description": f"执行医嘱 {order['order_id']}：{order['drug_name']} {order['dosage']}{order['unit']}",
            "nurse": random.choice(NURSES),
            "dept": order["dept"],
        })

    # 添加矛盾数据：护理执行时间早于医嘱时间（不应该发生）
    for i in range(conflict_count):
        order = orders[normal_count + i] if normal_count + i < len(orders) else orders[0]
        order_time = datetime.strptime(order["order_time"], "%Y-%m-%d %H:%M:%S")
        # 护理执行时间比医嘱时间早（逻辑错误）
        record_time = order_time - timedelta(minutes=random.randint(10, 30))
        records.append({
            "record_id": f"NUR{patient['admission_id']}{normal_count+i+1:02d}",
            "patient_id": patient["patient_id"],
            "admission_id": patient["admission_id"],
            "record_time": record_time.strftime("%Y-%m-%d %H:%M:%S"),
            "action_type": "给药",
            "description": f"执行医嘱 {order['order_id']}：{order['drug_name']} {order['dosage']}{order['unit']}",
            "nurse": random.choice(NURSES),
            "dept": order["dept"],
        })

    return records


def generate_billing_records(patient: dict, orders: list, normal_count: int = 10, conflict_count: int = 3) -> list:
    """生成计费记录数据"""
    records = []
    base_date = patient["base_date"]

    # 正常计费记录
    for i in range(normal_count):
        item = random.choice(CHARGE_ITEMS)
        # 计费时间在护理执行之后
        record_time = base_date + timedelta(hours=random.randint(1, 4))
        quantity = item[2]
        unit_price = item[3]
        records.append({
            "charge_id": f"CHG{patient['admission_id']}{i+1:02d}",
            "patient_id": patient["patient_id"],
            "admission_id": patient["admission_id"],
            "charge_time": record_time.strftime("%Y-%m-%d %H:%M:%S"),
            "item_code": item[0],
            "item_name": item[1],
            "quantity": quantity,
            "unit_price": unit_price,
            "amount": quantity * unit_price,
            "operator": random.choice(OPERATORS),
            "dept": random.choice(DEPTS),
        })

    # 添加矛盾数据 1：计费数量大于护理执行记录量
    order = orders[0] if orders else {"drug_name": "阿司匹林", "dosage": "100", "unit": "片"}
    for i in range(min(conflict_count, 2)):
        item = random.choice(CHARGE_ITEMS[:5])  # 用药品类项目
        record_time = base_date + timedelta(hours=random.randint(2, 5))
        # 故意设置比实际执行量更大的计费数量（多计费）
        quantity = item[2] * random.randint(2, 5)
        unit_price = item[3]
        records.append({
            "charge_id": f"CHG{patient['admission_id']}{normal_count+i+1:02d}",
            "patient_id": patient["patient_id"],
            "admission_id": patient["admission_id"],
            "charge_time": record_time.strftime("%Y-%m-%d %H:%M:%S"),
            "item_code": item[0],
            "item_name": item[1],
            "quantity": quantity,
            "unit_price": unit_price,
            "amount": quantity * unit_price,
            "operator": random.choice(OPERATORS),
            "dept": random.choice(DEPTS),
        })

    # 添加矛盾数据 2：金额与数量*单价不一致
    if len(orders) > 1:
        item = random.choice(CHARGE_ITEMS)
        record_time = base_date + timedelta(hours=random.randint(1, 3))
        quantity = item[2]
        unit_price = item[3]
        correct_amount = quantity * unit_price
        # 故意让金额与 数量*单价 不一致
        wrong_amount = correct_amount + random.uniform(10, 50)
        records.append({
            "charge_id": f"CHG{patient['admission_id']}{normal_count+2:02d}",
            "patient_id": patient["patient_id"],
            "admission_id": patient["admission_id"],
            "charge_time": record_time.strftime("%Y-%m-%d %H:%M:%S"),
            "item_code": item[0],
            "item_name": item[1],
            "quantity": quantity,
            "unit_price": unit_price,
            "amount": round(wrong_amount, 2),  # 错误的金额
            "operator": random.choice(OPERATORS),
            "dept": random.choice(DEPTS),
        })

    return records


def save_csv(filename: str, fieldnames: list, data: list):
    """保存 CSV 文件"""
    filepath = DATA_DIR / filename
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"已生成：{filepath}")


def main():
    """主函数"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    patients = generate_patients(n=10)

    all_his_orders = []
    all_nursing_records = []
    all_billing_records = []

    for patient in patients:
        patient["dept"] = random.choice(DEPTS)

        # 生成数据
        orders = generate_his_orders(patient, normal_count=5, conflict_count=2)
        nursing = generate_nursing_records(patient, orders, normal_count=8, conflict_count=2)
        billing = generate_billing_records(patient, orders, normal_count=10, conflict_count=3)

        all_his_orders.extend(orders)
        all_nursing_records.extend(nursing)
        all_billing_records.extend(billing)

    # 保存 CSV
    his_fields = ["order_id", "patient_id", "admission_id", "order_time", "order_type",
                  "drug_name", "dosage", "unit", "doctor", "dept"]
    nursing_fields = ["record_id", "patient_id", "admission_id", "record_time", "action_type",
                     "description", "nurse", "dept"]
    billing_fields = ["charge_id", "patient_id", "admission_id", "charge_time", "item_code",
                     "item_name", "quantity", "unit_price", "amount", "operator", "dept"]

    save_csv("his_orders.csv", his_fields, all_his_orders)
    save_csv("nursing_records.csv", nursing_fields, all_nursing_records)
    save_csv("billing_records.csv", billing_fields, all_billing_records)

    print(f"\n汇总统计：")
    print(f"  - HIS 医嘱记录：{len(all_his_orders)} 条")
    print(f"  - 护理记录：{len(all_nursing_records)} 条")
    print(f"  - 计费记录：{len(all_billing_records)} 条")
    print(f"  - 患者数：{len(patients)}")


if __name__ == "__main__":
    main()