"""HTML reporter for generating visual reports."""

from typing import Dict, Any, List, Optional
from datetime import datetime

from src.engine.inconsistency_detector import InconsistencyReport, TimeOrderConflict, QuantityMismatch, AmountDiscrepancy


class HTMLReporter:
    """HTML 可视化报告生成器。"""

    def __init__(self, title: str = "多系统时间线对齐 - 矛盾检测报告"):
        """初始化 HTML 报告器。

        Args:
            title: 报告标题
        """
        self.title = title

    def generate_timeline_chart(
        self,
        timeline_data: Dict[str, Dict[str, List[Any]]],
    ) -> str:
        """生成时间线图表 HTML。

        Args:
            timeline_data: 时间线数据

        Returns:
            时间线图表 HTML 字符串
        """
        html = '<div class="timeline-chart">'
        html += '<h2>时间线视图</h2>'

        for patient_id, admissions in list(timeline_data.items())[:5]:
            html += f'<div class="patient-section">'
            html += f'<h3>患者: {patient_id}</h3>'

            for admission_id, events in admissions.items():
                html += f'<div class="admission-section">'
                html += f'<h4>入院: {admission_id}</h4>'
                html += '<div class="timeline">'

                sorted_events = sorted(events, key=lambda e: e.event_time)
                for event in sorted_events:
                    color = self._get_event_color(event.source_system)
                    html += f'''
                    <div class="event" style="border-left: 3px solid {color};">
                        <span class="event-time">{event.event_time.strftime("%Y-%m-%d %H:%M")}</span>
                        <span class="event-system">{event.source_system}</span>
                        <span class="event-type">{event.event_type}</span>
                    </div>
                    '''

                html += '</div></div></div>'

        html += '</div>'
        return html

    def generate_conflict_distribution(
        self,
        report: InconsistencyReport,
    ) -> str:
        """生成矛盾分布图。

        Args:
            report: 矛盾检测报告

        Returns:
            矛盾分布图 HTML
        """
        total = report.conflict_count
        if total == 0:
            return '<div class="conflict-distribution"><p>无矛盾检测到</p></div>'

        time_order_pct = len(report.time_order_conflicts) / total * 100
        quantity_pct = len(report.quantity_mismatches) / total * 100
        amount_pct = len(report.amount_discrepancies) / total * 100

        time_order_count = len(report.time_order_conflicts)
        quantity_count = len(report.quantity_mismatches)
        amount_count = len(report.amount_discrepancies)

        html = '''
        <div class="conflict-distribution">
            <h2>矛盾分布</h2>
            <div class="pie-chart">
                <div class="chart-segment" style="width: {time_order_pct:.1f}%; background: #e74c3c;">
                    <span>时间序冲突 {time_order_count}</span>
                </div>
                <div class="chart-segment" style="width: {quantity_pct:.1f}%; background: #f39c12;">
                    <span>数量不符 {quantity_count}</span>
                </div>
                <div class="chart-segment" style="width: {amount_pct:.1f}%; background: #9b59b6;">
                    <span>金额差异 {amount_count}</span>
                </div>
            </div>
        </div>
        '''.format(
            time_order_pct=time_order_pct,
            quantity_pct=quantity_pct,
            amount_pct=amount_pct,
            time_order_count=time_order_count,
            quantity_count=quantity_count,
            amount_count=amount_count,
        )

        return html

    def generate_dept_bar_chart(
        self,
        timeline_data: Dict[str, Dict[str, List[Any]]],
    ) -> str:
        """生成科室统计柱状图。

        Args:
            timeline_data: 时间线数据

        Returns:
            科室统计柱状图 HTML
        """
        dept_counts: Dict[str, int] = {}

        for patient_id, admissions in timeline_data.items():
            for admission_id, events in admissions.items():
                for event in events:
                    if hasattr(event, "dept") and event.dept:
                        dept_counts[event.dept] = dept_counts.get(event.dept, 0) + 1

        if not dept_counts:
            return '<div class="dept-chart"><p>无科室数据</p></div>'

        max_count = max(dept_counts.values())

        html = '<div class="dept-chart">'
        html += '<h2>科室事件统计</h2>'

        for dept, count in sorted(dept_counts.items(), key=lambda x: x[1], reverse=True):
            width_pct = (count / max_count) * 100
            html += f'''
            <div class="dept-bar">
                <span class="dept-name">{dept}</span>
                <div class="bar-container">
                    <div class="bar" style="width: {width_pct:.1f}%;">{count}</div>
                </div>
            </div>
            '''

        html += '</div>'
        return html

    def render(
        self,
        timeline_data: Dict[str, Dict[str, List[Any]]],
        report: Optional[InconsistencyReport] = None,
    ) -> str:
        """生成完整的 HTML 报告。

        Args:
            timeline_data: 时间线数据
            report: 矛盾检测报告（可选）

        Returns:
            完整的 HTML 报告
        """
        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{self.title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: "Microsoft YaHei", Arial, sans-serif;
            background: #f5f7fa;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        h1 {{
            text-align: center;
            color: #2c3e50;
            margin-bottom: 30px;
        }}
        .section {{
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h2 {{
            color: #34495e;
            margin-bottom: 15px;
            border-bottom: 2px solid #3498db;
            padding-bottom: 5px;
        }}
        .timeline-chart .patient-section {{
            margin-bottom: 20px;
        }}
        .timeline {{
            position: relative;
            padding-left: 20px;
        }}
        .event {{
            padding: 8px 12px;
            margin: 5px 0;
            background: #ecf0f1;
            border-radius: 4px;
        }}
        .event-time {{
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        .event-system {{
            font-weight: bold;
            margin: 0 10px;
        }}
        .pie-chart {{
            display: flex;
            height: 30px;
            border-radius: 4px;
            overflow: hidden;
            margin: 20px 0;
        }}
        .chart-segment {{
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 0.9em;
        }}
        .dept-chart .dept-bar {{
            display: flex;
            align-items: center;
            margin: 10px 0;
        }}
        .dept-name {{
            width: 100px;
            font-weight: bold;
        }}
        .bar-container {{
            flex: 1;
            background: #ecf0f1;
            border-radius: 4px;
            height: 25px;
        }}
        .bar {{
            background: linear-gradient(90deg, #3498db, #2980b9);
            height: 100%;
            display: flex;
            align-items: center;
            justify-content: flex-end;
            padding-right: 10px;
            color: white;
            font-size: 0.85em;
            border-radius: 4px;
        }}
        .summary-stats {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        .stat-value {{
            font-size: 2em;
            font-weight: bold;
        }}
        .stat-label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{self.title}</h1>
        <div class="section">
            <h2>摘要统计</h2>
            <div class="summary-stats">
                <div class="stat-card">
                    <div class="stat-value">{len(list(timeline_data.keys()))}</div>
                    <div class="stat-label">患者数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{sum(len(a) for p in timeline_data.values() for a in p.values())}</div>
                    <div class="stat-label">总事件数</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{report.conflict_count if report else 0}</div>
                    <div class="stat-label">矛盾数</div>
                </div>
            </div>
        </div>
'''

        if report:
            html += f'''
        <div class="section">
            {self.generate_conflict_distribution(report)}
        </div>
'''

        html += f'''
        <div class="section">
            {self.generate_dept_bar_chart(timeline_data)}
        </div>
        <div class="section">
            {self.generate_timeline_chart(timeline_data)}
        </div>
    </div>
</body>
</html>'''

        return html

    def _get_event_color(self, source_system: str) -> str:
        """获取事件来源对应的颜色。

        Args:
            source_system: 来源系统

        Returns:
            颜色代码
        """
        colors = {
            "HIS": "#3498db",
            "护理": "#2ecc71",
            "计费": "#e74c3c",
        }
        return colors.get(source_system, "#95a5a6")

    def save_report(
        self,
        timeline_data: Dict[str, Dict[str, List[Any]]],
        output_path: str,
        report: Optional[InconsistencyReport] = None,
    ) -> None:
        """保存 HTML 报告到文件。

        Args:
            timeline_data: 时间线数据
            output_path: 输出文件路径
            report: 矛盾检测报告（可选）
        """
        html_content = self.render(timeline_data, report)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)