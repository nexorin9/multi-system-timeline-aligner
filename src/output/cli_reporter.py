"""CLI reporter using Rich library."""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from src.engine.inconsistency_detector import (
    InconsistencyReport,
    TimeOrderConflict,
    QuantityMismatch,
    AmountDiscrepancy,
)


@dataclass
class FilterOptions:
    """过滤器选项。

    属性：
        dept: 科室过滤
        patient_id: 患者ID过滤
        admission_id: 入院ID过滤
        start_date: 开始日期
        end_date: 结束日期
        event_type: 事件类型过滤
    """

    dept: Optional[str] = None
    patient_id: Optional[str] = None
    admission_id: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    event_type: Optional[str] = None


class CLIReporter:
    """CLI 彩色输出报告器。"""

    def __init__(self, console: Optional[Console] = None):
        """初始化 CLI 报告器。

        Args:
            console: Rich Console 实例
        """
        self.console = console or Console()

    def print_summary(self, report: InconsistencyReport) -> None:
        """打印摘要报告。

        Args:
            report: 矛盾检测报告
        """
        self.console.print("\n[bold cyan]=== 多系统时间线对齐 - 矛盾检测报告 ===[/bold cyan]\n")

        # 总体统计表
        summary_table = Table(title="总体统计", show_header=True, header_style="bold magenta")
        summary_table.add_column("指标", style="cyan")
        summary_table.add_column("数值", style="yellow")

        summary_table.add_row("总事件数", str(report.total_events))
        summary_table.add_row("矛盾总数", str(report.conflict_count))
        summary_table.add_row(
            "矛盾率",
            f"{report.conflict_count / report.total_events * 100:.2f}%"
            if report.total_events > 0
            else "0%",
        )

        self.console.print(summary_table)
        self.console.print()

        # 矛盾分类统计
        conflict_table = Table(title="矛盾分类统计", show_header=True, header_style="bold magenta")
        conflict_table.add_column("类型", style="cyan")
        conflict_table.add_column("数量", style="yellow")

        conflict_table.add_row("时间序冲突", str(len(report.time_order_conflicts)))
        conflict_table.add_row("数量不符", str(len(report.quantity_mismatches)))
        conflict_table.add_row("金额差异", str(len(report.amount_discrepancies)))

        self.console.print(conflict_table)

    def print_dept_stats(self, timeline_data: Dict[str, Any]) -> None:
        """打印科室统计。

        Args:
            timeline_data: 时间线数据
        """
        self.console.print("\n[bold cyan]=== 科室统计 ===[/bold cyan]\n")

        dept_counts: Dict[str, int] = {}

        for patient_id, admissions in timeline_data.items():
            for admission_id, events in admissions.items():
                for event in events:
                    if hasattr(event, "dept") and event.dept:
                        dept_counts[event.dept] = dept_counts.get(event.dept, 0) + 1

        dept_table = Table(title="科室事件统计", show_header=True, header_style="bold magenta")
        dept_table.add_column("科室", style="cyan")
        dept_table.add_column("事件数", style="yellow")

        for dept, count in sorted(dept_counts.items(), key=lambda x: x[1], reverse=True):
            dept_table.add_row(dept, str(count))

        self.console.print(dept_table)

    def print_conflict_detail(
        self,
        report: InconsistencyReport,
        collapse: bool = True,
    ) -> None:
        """打印矛盾详情。

        Args:
            report: 矛盾检测报告
            collapse: 是否折叠详情
        """
        self.console.print("\n[bold cyan]=== 矛盾详情 ===[/bold cyan]\n")

        # 时间序冲突
        if report.time_order_conflicts:
            self.console.print("[bold red]时间序冲突:[/bold red]")
            for i, conflict in enumerate(report.time_order_conflicts, 1):
                panel = Panel(
                    conflict.description,
                    title=f"冲突 #{i}",
                    border_style="red",
                )
                self.console.print(panel)
                self.console.print(
                    f"  系统1: {conflict.event1.source_system} | "
                    f"系统2: {conflict.event2.source_system}"
                )
            self.console.print()

        # 数量不符
        if report.quantity_mismatches:
            self.console.print("[bold red]数量不符:[/bold red]")
            for i, mismatch in enumerate(report.quantity_mismatches, 1):
                panel = Panel(
                    mismatch.description,
                    title=f"不符 #{i}",
                    border_style="yellow",
                )
                self.console.print(panel)
                self.console.print(
                    f"  期望数量: {mismatch.expected_qty} | "
                    f"实际数量: {mismatch.actual_qty}"
                )
            self.console.print()

        # 金额差异
        if report.amount_discrepancies:
            self.console.print("[bold red]金额差异:[/bold red]")
            for i, discrepancy in enumerate(report.amount_discrepancies, 1):
                panel = Panel(
                    discrepancy.description,
                    title=f"差异 #{i}",
                    border_style="magenta",
                )
                self.console.print(panel)
                self.console.print(
                    f"  期望金额: {discrepancy.expected_amount} | "
                    f"实际金额: {discrepancy.actual_amount}"
                )
            self.console.print()

    def apply_filters(
        self,
        results: InconsistencyReport,
        options: FilterOptions,
    ) -> InconsistencyReport:
        """应用过滤器。

        Args:
            results: 原始检测结果
            options: 过滤器选项

        Returns:
            过滤后的结果
        """
        filtered_conflicts = []

        for conflict in results.time_order_conflicts:
            if self._filter_event(conflict.event1, options) and self._filter_event(
                conflict.event2, options
            ):
                filtered_conflicts.append(conflict)

        # 对于数量不符和金额差异，同样应用过滤
        filtered_mismatches = [
            m
            for m in results.quantity_mismatches
            if self._filter_event(m.order_event, options)
            and self._filter_event(m.billing_event, options)
        ]

        filtered_discrepancies = [
            d
            for d in results.amount_discrepancies
            if self._filter_event(d.order_event, options)
            and self._filter_event(d.billing_event, options)
        ]

        return InconsistencyReport(
            time_order_conflicts=filtered_conflicts,
            quantity_mismatches=filtered_mismatches,
            amount_discrepancies=filtered_discrepancies,
            total_events=results.total_events,
            conflict_count=len(filtered_conflicts)
            + len(filtered_mismatches)
            + len(filtered_discrepancies),
        )

    def _filter_event(self, event, options: FilterOptions) -> bool:
        """检查事件是否满足过滤条件。

        Args:
            event: 事件
            options: 过滤器选项

        Returns:
            是否满足条件
        """
        if options.patient_id and event.patient_id != options.patient_id:
            return False

        if options.admission_id and event.admission_id != options.admission_id:
            return False

        if options.event_type and event.event_type != options.event_type:
            return False

        return True

    def filter_by_dept(
        self,
        results: InconsistencyReport,
        dept: str,
    ) -> InconsistencyReport:
        """按科室过滤。

        Args:
            results: 原始结果
            dept: 科室名称

        Returns:
            过滤后的结果
        """
        options = FilterOptions(dept=dept)
        return self.apply_filters(results, options)

    def filter_by_patient(
        self,
        results: InconsistencyReport,
        patient_id: str,
    ) -> InconsistencyReport:
        """按患者ID过滤。

        Args:
            results: 原始结果
            patient_id: 患者ID

        Returns:
            过滤后的结果
        """
        options = FilterOptions(patient_id=patient_id)
        return self.apply_filters(results, options)

    def filter_by_date_range(
        self,
        results: InconsistencyReport,
        start_date: str,
        end_date: str,
    ) -> InconsistencyReport:
        """按日期范围过滤。

        Args:
            results: 原始结果
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            过滤后的结果
        """
        options = FilterOptions(start_date=start_date, end_date=end_date)
        return self.apply_filters(results, options)