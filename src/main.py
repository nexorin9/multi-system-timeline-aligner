"""Multi-System-Timeline-Aligner CLI main entry point."""

import argparse
import sys
import os
from datetime import datetime
from typing import Optional

import yaml
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeRemainingColumn

# Add parent directory (project root) to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.loaders.loader_factory import DataLoaderFactory
from src.engine.timeline_builder import TimelineBuilder
from src.engine.inconsistency_detector import InconsistencyDetector
from src.output.cli_reporter import CLIReporter, FilterOptions
from src.output.html_reporter import HTMLReporter
from src.output.exporter import Exporter

__version__ = "1.0.0"


def load_config(config_path: str = "config.yaml") -> dict:
    """Load configuration from YAML file.

    Args:
        config_path: Path to config.yaml

    Returns:
        Configuration dictionary
    """
    # Try multiple paths: project root, current directory, script directory
    possible_paths = [
        config_path,
        os.path.join(os.path.dirname(__file__), "..", config_path),
        os.path.join(os.path.dirname(__file__), "..", "..", config_path),
    ]

    for path in possible_paths:
        full_path = os.path.abspath(path)
        if os.path.exists(full_path):
            try:
                with open(full_path, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f)
                return config if config else {}
            except Exception:
                pass

    # Return default config if no file found
    return {
        "time_tolerance_minutes": 5,
        "dept_mapping": {},
        "contradiction_rules": {},
        "sensitivity": {"medium": 5},
        "output": {"cli": {}, "html": {}, "export": {}},
        "logging": {"level": "INFO"},
    }


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        prog="multi-system-timeline-aligner",
        description="HIS医嘱、护理记录、计费系统三系统时间线对齐仪",
    )

    parser.add_argument(
        "--his",
        type=str,
        help="HIS医嘱数据文件路径 (CSV) 或数据库查询",
    )
    parser.add_argument(
        "--nursing",
        type=str,
        help="护理记录数据文件路径 (CSV) 或数据库查询",
    )
    parser.add_argument(
        "--billing",
        type=str,
        help="计费记录数据文件路径 (CSV) 或数据库查询",
    )
    parser.add_argument(
        "--db",
        type=str,
        help="SQLite数据库路径 (用于 db 模式)",
    )
    parser.add_argument(
        "--source-type",
        type=str,
        choices=["csv", "db"],
        default="csv",
        help="数据源类型 (默认: csv)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="output",
        help="输出目录 (默认: output)",
    )
    parser.add_argument(
        "--format",
        type=str,
        choices=["cli", "html", "csv", "excel", "all"],
        default="cli",
        help="输出格式 (默认: cli)",
    )
    parser.add_argument(
        "--dept",
        type=str,
        help="按科室过滤",
    )
    parser.add_argument(
        "--patient",
        type=str,
        help="按患者ID过滤",
    )
    parser.add_argument(
        "--admission",
        type=str,
        help="按入院ID过滤",
    )
    parser.add_argument(
        "--start-date",
        type=str,
        help="开始日期 (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--end-date",
        type=str,
        help="结束日期 (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--time-tolerance",
        type=int,
        default=None,
        help="时间序冲突容差（分钟，默认: 5，命令行优先于 config.yaml）",
    )
    parser.add_argument(
        "--dept-filter",
        type=str,
        default=None,
        action="append",
        help="科室过滤规则（可多次指定，格式：原名称:新名称，覆盖 config.yaml 的 dept_mapping）",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="详细输出模式",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    return parser.parse_args()


def validate_args(args) -> bool:
    """Validate command line arguments.

    Args:
        args: Parsed arguments

    Returns:
        True if valid, False otherwise
    """
    if args.source_type == "csv":
        if not args.his or not args.nursing or not args.billing:
            print("错误: CSV模式需要指定 --his, --nursing, --billing 参数")
            return False

        for path in [args.his, args.nursing, args.billing]:
            if not os.path.exists(path):
                print(f"错误: 文件不存在: {path}")
                return False
    elif args.source_type == "db":
        if not args.db:
            print("错误: 数据库模式需要指定 --db 参数")
            return False
        if not os.path.exists(args.db):
            print(f"错误: 数据库文件不存在: {args.db}")
            return False

    return True


def load_data(args):
    """Load data from specified sources.

    Args:
        args: Command line arguments

    Returns:
        Tuple of (his_orders, nursing_records, billing_records)
    """
    if args.source_type == "csv":
        his_orders, nursing_records, billing_records = DataLoaderFactory.load_all(
            his_source=args.his,
            nursing_source=args.nursing,
            billing_source=args.billing,
            source_type="csv",
        )
    else:
        his_orders, nursing_records, billing_records = DataLoaderFactory.load_all(
            his_source="",
            nursing_source="",
            billing_source="",
            source_type="db",
            db_path=args.db,
        )

    return his_orders, nursing_records, billing_records


def build_timeline(his_orders, nursing_records, billing_records):
    """Build timeline from loaded data.

    Args:
        his_orders: HIS orders list
        nursing_records: Nursing records list
        billing_records: Billing records list

    Returns:
        Timeline data dictionary
    """
    builder = TimelineBuilder()
    timeline_data = builder.build_timeline(his_orders, nursing_records, billing_records)
    return timeline_data


def detect_inconsistencies(timeline_data, args, config=None):
    """Detect inconsistencies in timeline data.

    Args:
        timeline_data: Timeline data dictionary
        args: Command line arguments
        config: Configuration dictionary (from config.yaml)

    Returns:
        InconsistencyReport
    """
    # Priority: command line > config.yaml > default (5)
    if args.time_tolerance is not None:
        effective_tolerance = args.time_tolerance
    elif config and "time_tolerance_minutes" in config:
        effective_tolerance = config["time_tolerance_minutes"]
    else:
        effective_tolerance = 5

    # Merge dept_mapping: config.yaml values + command line --dept-filter overrides
    # Command line values take precedence over config.yaml for the same key
    effective_dept_mapping = {}
    if config and "dept_mapping" in config:
        effective_dept_mapping.update(config["dept_mapping"])

    if args.dept_filter:
        for mapping in args.dept_filter:
            if ":" in mapping:
                old_name, new_name = mapping.split(":", 1)
                effective_dept_mapping[old_name.strip()] = new_name.strip()

    # Create effective config with merged values
    effective_config = dict(config) if config else {}
    effective_config["time_tolerance_minutes"] = effective_tolerance
    effective_config["dept_mapping"] = effective_dept_mapping

    detector = InconsistencyDetector(
        time_tolerance_minutes=effective_tolerance,
        config=effective_config,
    )
    report = detector.detect_all(timeline_data)
    return report


def output_report(args, report, timeline_data):
    """Output report in specified format.

    Args:
        args: Command line arguments
        report: InconsistencyReport
        timeline_data: Timeline data
    """
    console = Console()

    # Create output directory if needed
    output_dir = args.output
    if args.format in ["html", "csv", "excel", "all"] and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Apply filters if specified
    reporter = CLIReporter(console=console)

    if args.dept or args.patient or args.admission or args.start_date or args.end_date:
        filter_opts = FilterOptions(
            dept=args.dept,
            patient_id=args.patient,
            admission_id=args.admission,
            start_date=args.start_date,
            end_date=args.end_date,
        )
        report = reporter.apply_filters(report, filter_opts)

    # Output in specified format
    if args.format in ["cli", "all"]:
        console.print("\n[bold green]=== 时间线矛盾检测结果 ===[/bold green]\n")
        reporter.print_summary(report)

        if args.verbose:
            reporter.print_dept_stats(timeline_data)

        reporter.print_conflict_detail(report)

    if args.format in ["html", "all"]:
        html_reporter = HTMLReporter()
        html_path = os.path.join(output_dir, "timeline_report.html")
        html_reporter.render(timeline_data, report, html_path)
        console.print(f"[green]HTML报告已生成: {html_path}[/green]")

    if args.format in ["csv", "all"]:
        exporter = Exporter()
        csv_path = os.path.join(output_dir, "inconsistencies.csv")
        exporter.export_to_csv(report, csv_path)
        console.print(f"[green]CSV报告已生成: {csv_path}[/green]")

    if args.format in ["excel", "all"]:
        exporter = Exporter()
        excel_path = os.path.join(output_dir, "inconsistencies.xlsx")
        exporter.export_to_excel(report, excel_path)
        console.print(f"[green]Excel报告已生成: {excel_path}[/green]")


def main():
    """Main entry point."""
    args = parse_args()

    # Validate arguments
    if not validate_args(args):
        sys.exit(1)

    # Load configuration
    config = load_config()

    console = Console()

    try:
        # Data loading phase with progress bar
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            # Load data
            task_load = progress.add_task("[cyan]正在加载数据...", total=None)
            his_orders, nursing_records, billing_records = load_data(args)
            progress.update(task_load, completed=True, description=f"[green]数据加载完成: HIS {len(his_orders)}, 护理 {len(nursing_records)}, 计费 {len(billing_records)}")

            # Build timeline
            task_timeline = progress.add_task("[cyan]正在构建时间线...", total=None)
            timeline_data = build_timeline(his_orders, nursing_records, billing_records)
            patient_count = len(timeline_data)
            total_events = sum(
                len(events)
                for admissions in timeline_data.values()
                for events in admissions.values()
            )
            progress.update(task_timeline, completed=True, description=f"[green]时间线构建完成: {patient_count} 患者, {total_events} 事件")

            # Detect inconsistencies
            task_detect = progress.add_task("[cyan]正在检测矛盾...", total=None)
            report = detect_inconsistencies(
                timeline_data, args=args, config=config
            )
            progress.update(task_detect, completed=True, description=f"[green]矛盾检测完成: 发现 {report.conflict_count} 个矛盾")

        # Output report (outside progress context)
        output_report(args, report, timeline_data)

        # Exit with appropriate code
        sys.exit(0 if report.conflict_count == 0 else 1)

    except Exception as e:
        console.print(f"[bold red]错误: {str(e)}[/bold red]")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()