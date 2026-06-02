# Multi-System-Timeline-Aligner

HIS Order, Nursing Record, and Billing System Timeline Alignment Tool.

## Project Overview

Reads timeline data for the same hospitalization event from three systems: HIS Order System, Nursing Record System, and Billing System. Automatically aligns them and flags contradictions (timeline conflicts, quantity mismatches, amount discrepancies), outputting a discrepancy ledger and visualization report.

Targeted at IT Department / Medical Insurance Office / Medical Record Room daily reconciliation and quality control scenarios.

## Features

- **Three-System Timeline Alignment**: Associates HIS orders, nursing records, and billing records by PatientID + AdmissionID, sorted by timestamp
- **Contradiction Detection**:
  - Timeline conflict detection (e.g., nursing execution time before order time)
  - Quantity mismatch detection (billing quantity > nursing execution quantity)
  - Amount discrepancy detection (billing total inconsistent with order/execution record charges)
- **Multiple Output Formats**: CLI color report, HTML visualization report, CSV/Excel discrepancy ledger
- **Flexible Data Sources**: Supports CSV batch import and SQLite database queries
- **Rich Filtering Features**: Filter by department, PatientID, AdmissionID, date range

## Directory Structure

```
multi-system-timeline-aligner/
├── README.md
├── .gitignore
├── buymeacoffee.png
├── requirements.txt
├── config.yaml
├── src/
│   ├── __init__.py
│   ├── main.py              # CLI main entry
│   ├── models/              # Data models
│   │   ├── __init__.py
│   │   ├── his_order.py
│   │   ├── nursing_record.py
│   │   ├── billing_record.py
│   │   └── event.py
│   ├── loaders/            # Data loading layer
│   │   ├── __init__.py
│   │   ├── csv_loader.py
│   │   ├── db_loader.py
│   │   └── loader_factory.py
│   ├── engine/             # Core engine
│   │   ├── __init__.py
│   │   ├── timeline_builder.py
│   │   └── inconsistency_detector.py
│   ├── output/             # Output reports
│   │   ├── __init__.py
│   │   ├── cli_reporter.py
│   │   ├── html_reporter.py
│   │   └── exporter.py
│   └── utils/              # Utility functions
│       ├── __init__.py
│       ├── logger.py
│       └── validators.py
├── scripts/
│   ├── generate_sample_data.py
│   └── init_db.py
├── data/
│   └── sample/             # Sample data
└── tests/
    ├── test_models.py
    ├── test_loaders.py
    ├── test_timeline_builder.py
    ├── test_inconsistency_detector.py
    ├── test_output.py
    └── test_integration.py
```

## Installation

```bash
pip install -r requirements.txt
```

## Dependencies

- pandas
- rich
- pyyaml
- openpyxl
- jinja2
- pytest (dev dependency)

## Usage

### Basic CLI Usage

```bash
python -m src.main --his data/sample/his_orders.csv --nursing data/sample/nursing_records.csv --billing data/sample/billing_records.csv
```

### Specify Database

```bash
python -m src.main --db data/sample/sample.db --output report.html --format html
```

### Filter Parameters

```bash
python -m src.main --his his.csv --nursing nursing.csv --billing billing.csv --dept 心内科 --patient P001 --date-range 2024-01-01 2024-01-31
```

### Generate Sample Data

```bash
python scripts/generate_sample_data.py
python scripts/init_db.py
```

### CLI Arguments

| Argument | Description |
|------|------|
| `--his` | HIS order CSV file path |
| `--nursing` | Nursing record CSV file path |
| `--billing` | Billing record CSV file path |
| `--db` | SQLite database file path |
| `--output` | Output report path |
| `--format` | Output format: cli, html, csv, excel |
| `--dept` | Filter by department |
| `--patient` | Filter by PatientID |
| `--date-range` | Date range filter (format: YYYY-MM-DD YYYY-MM-DD) |
| `--time-tolerance` | Timeline conflict tolerance (minutes) |
| `--config` | Config file path |
| `--verbose` | Show detailed logs |
| `--version` | Show version info |

## Configuration File

`config.yaml` full configuration说明：

```yaml
# Timeline conflict tolerance (minutes)
time_tolerance_minutes: 5

# Department name mapping (for unifying department names across different systems)
dept_mapping:
  "心内科": "心血管内科"
  "ICU": "重症医学科"
  # ... more mappings

# Contradiction detection rules
contradiction_rules:
  # Timeline conflict rules
  time_order:
    nursing_before_order:
      enabled: true
      tolerance_minutes: 5   # Tolerance for nursing execution time before order time
    billing_before_nursing:
      enabled: true
      tolerance_minutes: 0    # Billing time cannot be before nursing execution time
    billing_before_order:
      enabled: true
      tolerance_minutes: 0    # Billing time cannot be before order time

  # Quantity mismatch rules
  quantity_mismatch:
    billing_qty_gt_nursing:
      enabled: true          # Billing quantity cannot exceed nursing execution quantity
    dosage_mismatch:
      enabled: true
      tolerance_percent: 10  # Allow 10% deviation between order dosage and billing dosage

  # Amount discrepancy rules
  amount_discrepancy:
    charge_amount_mismatch:
      enabled: true
      tolerance_percent: 5   # Single billing amount allows 5% deviation
    total_amount_mismatch:
      enabled: true          # Cumulative amount must match detail total

# Anomaly detection sensitivity
sensitivity:
  high: 3    # High sensitivity: tolerance reduced to 1/3
  medium: 5  # Medium sensitivity: standard tolerance
  low: 10    # Low sensitivity: tolerance doubled to 2x
```

### Configuration Priority

Argument priority: **CLI arguments > config.yaml > default values**

Example: `--time-tolerance 10` overrides `time_tolerance_minutes: 5` in config.yaml

### Department Filter Parameter

`--dept-filter` format is `original_name:new_name` (can be specified multiple times):

```bash
python -m src.main --his his.csv --dept-filter "心内科:心血管内科" --dept-filter "ICU:重症医学科"
```

## Sample Data Description

The project includes sample data in the `data/sample/` directory:

| File | Description | Records |
|------|------|--------|
| `his_orders.csv` | HIS order data | 50 records (with contradictions) |
| `nursing_records.csv` | Nursing record data | 80 records |
| `billing_records.csv` | Billing record data | 100 records (with contradictions) |
| `sample.db` | SQLite database (with three tables above) | 240 records total |

### Sample Data Generation

To regenerate sample data:

```bash
# Generate CSV sample data
python scripts/generate_sample_data.py

# Initialize SQLite database (imported from CSV)
python scripts/init_db.py
```

### Running with Sample Data

```bash
# Use CSV data
python -m src.main \
  --his data/sample/his_orders.csv \
  --nursing data/sample/nursing_records.csv \
  --billing data/sample/billing_records.csv \
  --format cli

# Use database
python -m src.main --db data/sample/sample.db --format html --output report.html
```

## Output Example

CLI output example:

```
总事件数：230 | 矛盾总数：15
├─ 时间序冲突：5
├─ 数量不符：6
└─ 金额差异：4

科室统计：
├─ 心内科：8
├─ 呼吸科：4
└─ 消化科：3
```

## Data Format

### HIS Order CSV

| Field | Type | Description |
|------|------|------|
| OrderID | string | Order ID |
| PatientID | string | Patient ID |
| AdmissionID | string | Admission ID |
| OrderTime | datetime | Order time |
| OrderType | string | Order type |
| DrugName | string | Drug name |
| Dosage | float | Dosage |
| Unit | string | Unit |
| Doctor | string | Doctor |
| Dept | string | Department |

### Nursing Record CSV

| Field | Type | Description |
|------|------|------|
| RecordID | string | Record ID |
| PatientID | string | Patient ID |
| AdmissionID | string | Admission ID |
| RecordTime | datetime | Record time |
| ActionType | string | Action type |
| Description | string | Description |
| Nurse | string | Nurse |
| Dept | string | Department |

### Billing Record CSV

| Field | Type | Description |
|------|------|------|
| ChargeID | string | Charge ID |
| PatientID | string | Patient ID |
| AdmissionID | string | Admission ID |
| ChargeTime | datetime | Charge time |
| ItemCode | string | Item code |
| ItemName | string | Item name |
| Quantity | float | Quantity |
| UnitPrice | float | Unit price |
| Amount | float | Amount |
| Operator | string | Operator |
| Dept | string | Department |
