"""Exporter for CSV and Excel output."""

from typing import Dict, Any, List
from datetime import datetime
import csv
from pathlib import Path

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill
except ImportError:
    openpyxl = None

from src.engine.inconsistency_detector import (
    InconsistencyReport,
    TimeOrderConflict,
    QuantityMismatch,
    AmountDiscrepancy,
)


class Exporter:
    """差异台账导出器。"""

    def export_to_csv(
        self,
        results: InconsistencyReport,
        output_path: str,
    ) -> None:
        """导出矛盾结果到 CSV 文件。

        Args:
            results: 矛盾检测结果
            output_path: 输出文件路径
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)

            # 写入摘要
            writer.writerow(["=== 多系统时间线对齐 - 矛盾检测报告 ==="])
            writer.writerow(["生成时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            writer.writerow(["总事件数", results.total_events])
            writer.writerow(["矛盾总数", results.conflict_count])
            writer.writerow([])

            # 写入时间序冲突
            writer.writerow(["=== 时间序冲突 ==="])
            writer.writerow(["事件1系统", "事件1时间", "事件1类型", "事件2系统", "事件2时间", "事件2类型", "冲突类型", "描述"])
            for conflict in results.time_order_conflicts:
                writer.writerow([
                    conflict.event1.source_system,
                    conflict.event1.event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    conflict.event1.event_type,
                    conflict.event2.source_system,
                    conflict.event2.event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    conflict.event2.event_type,
                    conflict.conflict_type,
                    conflict.description,
                ])
            writer.writerow([])

            # 写入数量不符
            writer.writerow(["=== 数量不符 ==="])
            writer.writerow(["医嘱系统", "医嘱时间", "医嘱类型", "计费系统", "计费时间", "期望数量", "实际数量", "描述"])
            for mismatch in results.quantity_mismatches:
                writer.writerow([
                    mismatch.order_event.source_system,
                    mismatch.order_event.event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    mismatch.order_event.event_type,
                    mismatch.billing_event.source_system,
                    mismatch.billing_event.event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    mismatch.expected_qty,
                    mismatch.actual_qty,
                    mismatch.description,
                ])
            writer.writerow([])

            # 写入金额差异
            writer.writerow(["=== 金额差异 ==="])
            writer.writerow(["医嘱系统", "医嘱时间", "医嘱类型", "计费系统", "计费时间", "期望金额", "实际金额", "描述"])
            for discrepancy in results.amount_discrepancies:
                writer.writerow([
                    discrepancy.order_event.source_system,
                    discrepancy.order_event.event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    discrepancy.order_event.event_type,
                    discrepancy.billing_event.source_system,
                    discrepancy.billing_event.event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    discrepancy.expected_amount,
                    discrepancy.actual_amount,
                    discrepancy.description,
                ])

    def export_to_excel(
        self,
        results: InconsistencyReport,
        output_path: str,
    ) -> None:
        """导出矛盾结果到 Excel 文件（含多 Sheet）。

        Args:
            results: 矛盾检测结果
            output_path: 输出文件路径

        Raises:
            ImportError: 如果 openpyxl 未安装
        """
        if not openpyxl:
            raise ImportError("openpyxl is required for Excel export. Install with: pip install openpyxl")

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        wb = openpyxl.Workbook()
        wb.remove(wb.active)

        # 创建摘要 Sheet
        self._create_summary_sheet(wb, results)

        # 创建时间序冲突 Sheet
        self._create_time_conflict_sheet(wb, results.time_order_conflicts)

        # 创建数量不符 Sheet
        self._create_quantity_sheet(wb, results.quantity_mismatches)

        # 创建金额差异 Sheet
        self._create_amount_sheet(wb, results.amount_discrepancies)

        wb.save(output_path)

    def _create_summary_sheet(
        self,
        wb: openpyxl.Workbook,
        results: InconsistencyReport,
    ) -> None:
        """创建摘要 Sheet。

        Args:
            wb: Excel 工作簿
            results: 矛盾检测结果
        """
        ws = wb.create_sheet("摘要")
        ws.column_dimensions["A"].width = 20
        ws.column_dimensions["B"].width = 40

        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)

        ws["A1"] = "指标"
        ws["B1"] = "数值"
        ws["A1"].fill = header_fill
        ws["B1"].fill = header_fill
        ws["A1"].font = header_font
        ws["B1"].font = header_font

        data = [
            ("生成时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("总事件数", results.total_events),
            ("矛盾总数", results.conflict_count),
            ("时间序冲突", len(results.time_order_conflicts)),
            ("数量不符", len(results.quantity_mismatches)),
            ("金额差异", len(results.amount_discrepancies)),
            (
                "矛盾率",
                f"{results.conflict_count / results.total_events * 100:.2f}%"
                if results.total_events > 0
                else "0%",
            ),
        ]

        for i, (label, value) in enumerate(data, 2):
            ws[f"A{i}"] = label
            ws[f"B{i}"] = value

    def _create_time_conflict_sheet(
        self,
        wb: openpyxl.Workbook,
        conflicts: List[TimeOrderConflict],
    ) -> None:
        """创建时间序冲突 Sheet。

        Args:
            wb: Excel 工作簿
            conflicts: 时间序冲突列表
        """
        ws = wb.create_sheet("时间序冲突")

        headers = ["事件1系统", "事件1时间", "事件1类型", "事件2系统", "事件2时间", "事件2类型", "冲突类型", "描述"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)

        header_fill = PatternFill(start_color="E74C3C", end_color="E74C3C", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col)
            cell.fill = header_fill
            cell.font = header_font

        for row, conflict in enumerate(conflicts, 2):
            ws.cell(row=row, column=1, value=conflict.event1.source_system)
            ws.cell(row=row, column=2, value=conflict.event1.event_time.strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=row, column=3, value=conflict.event1.event_type)
            ws.cell(row=row, column=4, value=conflict.event2.source_system)
            ws.cell(row=row, column=5, value=conflict.event2.event_time.strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=row, column=6, value=conflict.event2.event_type)
            ws.cell(row=row, column=7, value=conflict.conflict_type)
            ws.cell(row=row, column=8, value=conflict.description)

        for col in range(1, len(headers) + 1):
            ws.column_dimensions[
                openpyxl.utils.get_column_letter(col)
            ].width = 20

    def _create_quantity_sheet(
        self,
        wb: openpyxl.Workbook,
        mismatches: List[QuantityMismatch],
    ) -> None:
        """创建数量不符 Sheet。

        Args:
            wb: Excel 工作簿
            mismatches: 数量不符列表
        """
        ws = wb.create_sheet("数量不符")

        headers = ["医嘱系统", "医嘱时间", "医嘱类型", "计费系统", "计费时间", "期望数量", "实际数量", "描述"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)

        header_fill = PatternFill(start_color="F39C12", end_color="F39C12", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col)
            cell.fill = header_fill
            cell.font = header_font

        for row, mismatch in enumerate(mismatches, 2):
            ws.cell(row=row, column=1, value=mismatch.order_event.source_system)
            ws.cell(row=row, column=2, value=mismatch.order_event.event_time.strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=row, column=3, value=mismatch.order_event.event_type)
            ws.cell(row=row, column=4, value=mismatch.billing_event.source_system)
            ws.cell(row=row, column=5, value=mismatch.billing_event.event_time.strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=row, column=6, value=mismatch.expected_qty)
            ws.cell(row=row, column=7, value=mismatch.actual_qty)
            ws.cell(row=row, column=8, value=mismatch.description)

        for col in range(1, len(headers) + 1):
            ws.column_dimensions[
                openpyxl.utils.get_column_letter(col)
            ].width = 20

    def _create_amount_sheet(
        self,
        wb: openpyxl.Workbook,
        discrepancies: List[AmountDiscrepancy],
    ) -> None:
        """创建金额差异 Sheet。

        Args:
            wb: Excel 工作簿
            discrepancies: 金额差异列表
        """
        ws = wb.create_sheet("金额差异")

        headers = ["医嘱系统", "医嘱时间", "医嘱类型", "计费系统", "计费时间", "期望金额", "实际金额", "描述"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)

        header_fill = PatternFill(start_color="9B59B6", end_color="9B59B6", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col)
            cell.fill = header_fill
            cell.font = header_font

        for row, discrepancy in enumerate(discrepancies, 2):
            ws.cell(row=row, column=1, value=discrepancy.order_event.source_system)
            ws.cell(row=row, column=2, value=discrepancy.order_event.event_time.strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=row, column=3, value=discrepancy.order_event.event_type)
            ws.cell(row=row, column=4, value=discrepancy.billing_event.source_system)
            ws.cell(row=row, column=5, value=discrepancy.billing_event.event_time.strftime("%Y-%m-%d %H:%M:%S"))
            ws.cell(row=row, column=6, value=discrepancy.expected_amount)
            ws.cell(row=row, column=7, value=discrepancy.actual_amount)
            ws.cell(row=row, column=8, value=discrepancy.description)

        for col in range(1, len(headers) + 1):
            ws.column_dimensions[
                openpyxl.utils.get_column_letter(col)
            ].width = 20