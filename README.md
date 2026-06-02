# Multi-System-Timeline-Aligner

HIS 医嘱、护理记录、计费系统三系统时间线对齐仪。

## 项目简介

读取同一住院事件在 HIS 医嘱系统、护理记录系统、计费系统三个系统中的时间轴数据，自动对齐并标注矛盾点（时间序冲突、数量不符、金额差异），输出差异台账与可视化报告。

面向信息科 / 医保办 / 病案室日常对账与质控场景。

## 功能特性

- **三系统时间线对齐**：按 PatientID + AdmissionID 关联 HIS 医嘱、护理记录、计费记录，按时间排序
- **矛盾检测**：
  - 时间序冲突检测（医嘱时间 > 护理执行时间等反向时间）
  - 数量不符检测（计费数量 > 护理记录执行量）
  - 金额差异检测（计费总额与医嘱 / 执行记录应收费不一致）
- **多种输出格式**：CLI 彩色报告、HTML 可视化报告、CSV/Excel 差异台账
- **灵活的数据源**：支持 CSV 批量导入和 SQLite 数据库查询
- **丰富的过滤功能**：按科室、患者ID、入院ID、日期范围过滤

## 目录结构

```
multi-system-timeline-aligner/
├── README.md
├── .gitignore
├── buymeacoffee.png
├── requirements.txt
├── config.yaml
├── src/
│   ├── __init__.py
│   ├── main.py              # CLI 主入口
│   ├── models/              # 数据模型
│   │   ├── __init__.py
│   │   ├── his_order.py
│   │   ├── nursing_record.py
│   │   ├── billing_record.py
│   │   └── event.py
│   ├── loaders/            # 数据加载层
│   │   ├── __init__.py
│   │   ├── csv_loader.py
│   │   ├── db_loader.py
│   │   └── loader_factory.py
│   ├── engine/             # 核心引擎
│   │   ├── __init__.py
│   │   ├── timeline_builder.py
│   │   └── inconsistency_detector.py
│   ├── output/             # 输出报告
│   │   ├── __init__.py
│   │   ├── cli_reporter.py
│   │   ├── html_reporter.py
│   │   └── exporter.py
│   └── utils/              # 工具函数
│       ├── __init__.py
│       ├── logger.py
│       └── validators.py
├── scripts/
│   ├── generate_sample_data.py
│   └── init_db.py
├── data/
│   └── sample/             # 示例数据
└── tests/
    ├── test_models.py
    ├── test_loaders.py
    ├── test_timeline_builder.py
    ├── test_inconsistency_detector.py
    ├── test_output.py
    └── test_integration.py
```

## 安装

```bash
pip install -r requirements.txt
```

## 依赖

- pandas
- rich
- pyyaml
- openpyxl
- jinja2
- pytest（开发依赖）

## 使用方法

### 命令行基本用法

```bash
python -m src.main --his data/sample/his_orders.csv --nursing data/sample/nursing_records.csv --billing data/sample/billing_records.csv
```

### 指定数据库

```bash
python -m src.main --db data/sample/sample.db --output report.html --format html
```

### 过滤参数

```bash
python -m src.main --his his.csv --nursing nursing.csv --billing billing.csv --dept 心内科 --patient P001 --date-range 2024-01-01 2024-01-31
```

### 生成示例数据

```bash
python scripts/generate_sample_data.py
python scripts/init_db.py
```

### 命令行参数

| 参数 | 说明 |
|------|------|
| `--his` | HIS 医嘱 CSV 文件路径 |
| `--nursing` | 护理记录 CSV 文件路径 |
| `--billing` | 计费记录 CSV 文件路径 |
| `--db` | SQLite 数据库文件路径 |
| `--output` | 输出报告路径 |
| `--format` | 输出格式：cli、html、csv、excel |
| `--dept` | 按科室过滤 |
| `--patient` | 按患者ID过滤 |
| `--date-range` | 日期范围过滤（格式：YYYY-MM-DD YYYY-MM-DD） |
| `--time-tolerance` | 时间序冲突容差（分钟） |
| `--config` | 配置文件路径 |
| `--verbose` | 显示详细日志 |
| `--version` | 显示版本信息 |

## 配置文件

`config.yaml` 完整配置说明：

```yaml
# 时间序冲突容差（分钟）
time_tolerance_minutes: 5

# 科室名称映射（用于统一不同系统中的科室名称）
dept_mapping:
  "心内科": "心血管内科"
  "ICU": "重症医学科"
  # ... 更多映射

# 矛盾检测规则
contradiction_rules:
  # 时间序冲突规则
  time_order:
    nursing_before_order:
      enabled: true
      tolerance_minutes: 5   # 护理执行时间早于医嘱时间的容差
    billing_before_nursing:
      enabled: true
      tolerance_minutes: 0    # 计费时间不能早于护理执行时间
    billing_before_order:
      enabled: true
      tolerance_minutes: 0    # 计费时间不能早于医嘱时间

  # 数量不符规则
  quantity_mismatch:
    billing_qty_gt_nursing:
      enabled: true          # 计费数量不能大于护理记录执行量
    dosage_mismatch:
      enabled: true
      tolerance_percent: 10  # 医嘱剂量与计费剂量允许10%偏差

  # 金额差异规则
  amount_discrepancy:
    charge_amount_mismatch:
      enabled: true
      tolerance_percent: 5   # 单次计费金额允许5%偏差
    total_amount_mismatch:
      enabled: true          # 累计金额与明细合计必须一致

# 异常检测敏感度
sensitivity:
  high: 3    # 高敏感度：容差减少为1/3
  medium: 5  # 中敏感度：标准容差
  low: 10    # 低敏感度：容差扩大为2倍
```

### 配置优先级

参数优先级：**命令行参数 > config.yaml > 默认值**

例：`--time-tolerance 10` 会覆盖 config.yaml 中的 `time_tolerance_minutes: 5`

### 科室过滤参数

`--dept-filter` 格式为 `原名称:新名称`（可多次指定）：

```bash
python -m src.main --his his.csv --dept-filter "心内科:心血管内科" --dept-filter "ICU:重症医学科"
```

## 示例数据说明

项目自带示例数据，位于 `data/sample/` 目录：

| 文件 | 说明 | 记录数 |
|------|------|--------|
| `his_orders.csv` | HIS 医嘱数据 | 50条（含矛盾数据） |
| `nursing_records.csv` | 护理记录数据 | 80条 |
| `billing_records.csv` | 计费记录数据 | 100条（含矛盾数据） |
| `sample.db` | SQLite 数据库（含上述三张表） | 240条记录 |

### 示例数据生成

如需重新生成示例数据：

```bash
# 生成 CSV 示例数据
python scripts/generate_sample_data.py

# 初始化 SQLite 数据库（从 CSV 导入）
python scripts/init_db.py
```

### 使用示例数据运行

```bash
# 使用 CSV 数据
python -m src.main \
  --his data/sample/his_orders.csv \
  --nursing data/sample/nursing_records.csv \
  --billing data/sample/billing_records.csv \
  --format cli

# 使用数据库
python -m src.main --db data/sample/sample.db --format html --output report.html
```

## 输出示例

CLI 输出示例：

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

## 数据格式

### HIS 医嘱 CSV

| 字段 | 类型 | 说明 |
|------|------|------|
| OrderID | string | 医嘱ID |
| PatientID | string | 患者ID |
| AdmissionID | string | 入院ID |
| OrderTime | datetime | 医嘱时间 |
| OrderType | string | 医嘱类型 |
| DrugName | string | 药品名称 |
| Dosage | float | 剂量 |
| Unit | string | 单位 |
| Doctor | string | 医生 |
| Dept | string | 科室 |

### 护理记录 CSV

| 字段 | 类型 | 说明 |
|------|------|------|
| RecordID | string | 记录ID |
| PatientID | string | 患者ID |
| AdmissionID | string | 入院ID |
| RecordTime | datetime | 记录时间 |
| ActionType | string | 操作类型 |
| Description | string | 描述 |
| Nurse | string | 护士 |
| Dept | string | 科室 |

### 计费记录 CSV

| 字段 | 类型 | 说明 |
|------|------|------|
| ChargeID | string | 计费ID |
| PatientID | string | 患者ID |
| AdmissionID | string | 入院ID |
| ChargeTime | datetime | 计费时间 |
| ItemCode | string | 项目代码 |
| ItemName | string | 项目名称 |
| Quantity | float | 数量 |
| UnitPrice | float | 单价 |
| Amount | float | 金额 |
| Operator | string | 操作员 |
| Dept | string | 科室 |

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |