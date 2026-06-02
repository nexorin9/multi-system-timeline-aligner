#!/usr/bin/env python3
"""数据库初始化脚本 - 创建 SQLite 示例数据库，包含 HIS、护理、计费三张表及示例数据"""

import sqlite3
import csv
import sys
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "sample"
DB_PATH = DATA_DIR / "sample.db"


def create_tables(conn: sqlite3.Connection):
    """创建数据库表结构"""
    cursor = conn.cursor()

    # HIS 医嘱表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS his_orders (
            order_id TEXT PRIMARY KEY,
            patient_id TEXT NOT NULL,
            admission_id TEXT NOT NULL,
            order_time TEXT NOT NULL,
            order_type TEXT,
            drug_name TEXT,
            dosage TEXT,
            unit TEXT,
            doctor TEXT,
            dept TEXT
        )
    """)

    # 护理记录表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS nursing_records (
            record_id TEXT PRIMARY KEY,
            patient_id TEXT NOT NULL,
            admission_id TEXT NOT NULL,
            record_time TEXT NOT NULL,
            action_type TEXT,
            description TEXT,
            nurse TEXT,
            dept TEXT
        )
    """)

    # 计费记录表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS billing_records (
            charge_id TEXT PRIMARY KEY,
            patient_id TEXT NOT NULL,
            admission_id TEXT NOT NULL,
            charge_time TEXT NOT NULL,
            item_code TEXT,
            item_name TEXT,
            quantity REAL,
            unit_price REAL,
            amount REAL,
            operator TEXT,
            dept TEXT
        )
    """)

    # 创建索引以加速查询
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_his_patient ON his_orders(patient_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_his_admission ON his_orders(admission_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_nursing_patient ON nursing_records(patient_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_nursing_admission ON nursing_records(admission_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_billing_patient ON billing_records(patient_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_billing_admission ON billing_records(admission_id)")

    conn.commit()
    print("数据表创建完成")


def load_csv_to_table(conn: sqlite3.Connection, csv_path: Path, table_name: str):
    """从 CSV 文件加载数据到数据库表"""
    if not csv_path.exists():
        print(f"警告：CSV 文件不存在 {csv_path}")
        return

    cursor = conn.cursor()
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        # 根据表名选择字段
        if table_name == "his_orders":
            fields = ["order_id", "patient_id", "admission_id", "order_time",
                     "order_type", "drug_name", "dosage", "unit", "doctor", "dept"]
        elif table_name == "nursing_records":
            fields = ["record_id", "patient_id", "admission_id", "record_time",
                     "action_type", "description", "nurse", "dept"]
        elif table_name == "billing_records":
            fields = ["charge_id", "patient_id", "admission_id", "charge_time",
                     "item_code", "item_name", "quantity", "unit_price", "amount", "operator", "dept"]
        else:
            fields = None

        placeholders = ", ".join(["?"] * len(fields))
        sql = f"INSERT OR REPLACE INTO {table_name} ({', '.join(fields)}) VALUES ({placeholders})"

        for row in reader:
            values = [row.get(field, "") for field in fields]
            cursor.execute(sql, values)

    conn.commit()
    print(f"已从 {csv_path.name} 加载数据到 {table_name}")


def insert_sample_data(conn: sqlite3.Connection):
    """插入额外示例数据（补充 CSV 数据）"""
    cursor = conn.cursor()

    # 检查是否已有数据
    cursor.execute("SELECT COUNT(*) FROM his_orders")
    if cursor.fetchone()[0] > 0:
        print("数据已存在，跳过插入示例数据")
        return

    # 如果 CSV 数据不存在，插入一些基础示例数据
    import random
    from datetime import datetime, timedelta

    DEPTS = ["心内科", "神经内科", "呼吸内科", "消化内科"]
    DOCTORS = ["张医生", "李医生", "王医生"]
    NURSES = ["护士小林", "护士小王", "护士小李"]
    OPERATORS = ["操作员A", "操作员B"]

    base_date = datetime(2026, 6, 1, 8, 0, 0)

    # 插入 HIS 医嘱数据
    for i in range(5):
        patient_id = f"P{1001 + i:04d}"
        admission_id = f"A{20260601001 + i:06d}"
        for j in range(3):
            order_time = base_date + timedelta(days=i, hours=j * 2)
            cursor.execute("""
                INSERT INTO his_orders
                (order_id, patient_id, admission_id, order_time, order_type,
                 drug_name, dosage, unit, doctor, dept)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"ORD{admission_id}{j+1:02d}",
                patient_id,
                admission_id,
                order_time.strftime("%Y-%m-%d %H:%M:%S"),
                random.choice(["长期", "临时"]),
                random.choice(["阿司匹林", "硫酸氢氯吡格雷", "阿托伐他汀"]),
                random.choice(["100mg", "75mg", "20mg"]),
                random.choice(["片", "支"]),
                random.choice(DOCTORS),
                random.choice(DEPTS)
            ))

    # 插入护理记录
    for i in range(5):
        patient_id = f"P{1001 + i:04d}"
        admission_id = f"A{20260601001 + i:06d}"
        for j in range(4):
            record_time = base_date + timedelta(days=i, hours=j * 2 + 1)
            cursor.execute("""
                INSERT INTO nursing_records
                (record_id, patient_id, admission_id, record_time, action_type, description, nurse, dept)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"NUR{admission_id}{j+1:02d}",
                patient_id,
                admission_id,
                record_time.strftime("%Y-%m-%d %H:%M:%S"),
                random.choice(["给药", "检查", "护理操作"]),
                f"执行医嘱 ORD{admission_id}{j+1:02d}",
                random.choice(NURSES),
                random.choice(DEPTS)
            ))

    # 插入计费记录
    for i in range(5):
        patient_id = f"P{1001 + i:04d}"
        admission_id = f"A{20260601001 + i:06d}"
        for j in range(5):
            charge_time = base_date + timedelta(days=i, hours=j * 2 + 2)
            quantity = random.randint(1, 3)
            unit_price = random.choice([10.0, 20.0, 35.0, 50.0])
            cursor.execute("""
                INSERT INTO billing_records
                (charge_id, patient_id, admission_id, charge_time, item_code,
                 item_name, quantity, unit_price, amount, operator, dept)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                f"CHG{admission_id}{j+1:02d}",
                patient_id,
                admission_id,
                charge_time.strftime("%Y-%m-%d %H:%M:%S"),
                f"C{random.randint(1, 10):02d}",
                random.choice(["心电监测", "血氧饱和度监测", "静脉输液", "注射"]),
                quantity,
                unit_price,
                quantity * unit_price,
                random.choice(OPERATORS),
                random.choice(DEPTS)
            ))

    conn.commit()
    print("示例数据插入完成")


def main():
    """主函数"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 删除已有数据库（如果存在）
    if DB_PATH.exists():
        DB_PATH.unlink()
        print(f"已删除旧数据库：{DB_PATH}")

    # 创建数据库连接
    conn = sqlite3.connect(str(DB_PATH))
    print(f"创建数据库：{DB_PATH}")

    try:
        # 创建表结构
        create_tables(conn)

        # 从 CSV 加载数据
        his_csv = DATA_DIR / "his_orders.csv"
        nursing_csv = DATA_DIR / "nursing_records.csv"
        billing_csv = DATA_DIR / "billing_records.csv"

        if his_csv.exists():
            load_csv_to_table(conn, his_csv, "his_orders")
        if nursing_csv.exists():
            load_csv_to_table(conn, nursing_csv, "nursing_records")
        if billing_csv.exists():
            load_csv_to_table(conn, billing_csv, "billing_records")

        # 插入额外示例数据（如果 CSV 也没数据）
        insert_sample_data(conn)

        # 验证数据
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM his_orders")
        his_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM nursing_records")
        nursing_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM billing_records")
        billing_count = cursor.fetchone()[0]

        print(f"\n数据库创建完成！")
        print(f"  - HIS 医嘱记录：{his_count} 条")
        print(f"  - 护理记录：{nursing_count} 条")
        print(f"  - 计费记录：{billing_count} 条")
        print(f"\n数据库路径：{DB_PATH}")
        print(f"\n使用方法：")
        print(f"  python -m src.main --db {DB_PATH} --output report.html --format html")

    finally:
        conn.close()


if __name__ == "__main__":
    main()