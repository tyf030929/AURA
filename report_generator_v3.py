"""
AURA 报告生成模块 v3.1
完整导出所有模块数据和图表，字段对齐 data_engine + app.py
"""

import io
import re
import json
import base64
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ═══ Cytiva 品牌色 ═══
CYTIVA_COLORS = {
    'primary': '#00886F',
    'primary_light': '#E6F7EF',
    'primary_soft': '#F0FAF6',
    'white': '#FFFFFF',
    'dark': '#18181B',
    'orange': '#FF5900',
    'orange_light': '#FFF3E0',
    'yellow': '#FFF52D',
    'dark_blue': '#1B3064',
    'light_blue': '#429DFF',
    'blue': '#0068C9',
    'gray': '#666666',
    'gray_border': '#E0E0E0',
    'bg': '#F5F7FA',
}

CHART_COLORS = ['#00886F', '#FF5900', '#1B3064', '#429DFF', '#FFF52D', '#666666', '#00B86F', '#FF8546',
                '#00ACC1', '#AB47BC', '#5C6BC0', '#26A69A']

# Logo 路径
LOGO_PATH = r'E:\cytiva\Cytiva Logo-horizontal\png\cytiva_logo_hz_color_pos_rgb.png'


def _md_to_html(text: str) -> str:
    """将简易 Markdown 转换为 HTML（支持标题、列表、粗体、换行）"""
    if not text:
        return ''
    lines = text.split('\n')
    html_lines = []
    in_list = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append('<br>')
            continue
        # 标题
        if stripped.startswith('### '):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(f'<h4 style="margin:16px 0 8px;color:#18181B;">{stripped[4:]}</h4>')
            continue
        if stripped.startswith('## '):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(f'<h3 style="margin:20px 0 10px;color:#18181B;">{stripped[3:]}</h3>')
            continue
        # 列表项
        if stripped.startswith('- ') or stripped.startswith('* '):
            if not in_list:
                html_lines.append('<ul style="margin:8px 0;padding-left:24px;">')
                in_list = True
            content = stripped[2:]
            content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', content)
            html_lines.append(f'<li style="margin:4px 0;">{content}</li>')
            continue
        # 有序列表
        if re.match(r'^\d+\.\s', stripped):
            if not in_list:
                html_lines.append('<ul style="margin:8px 0;padding-left:24px;">')
                in_list = True
            content = re.sub(r'^\d+\.\s', '', stripped)
            content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', content)
            html_lines.append(f'<li style="margin:4px 0;">{content}</li>')
            continue
        # 普通段落
        if in_list:
            html_lines.append('</ul>')
            in_list = False
        content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', stripped)
        html_lines.append(f'<p style="margin:6px 0;">{content}</p>')
    if in_list:
        html_lines.append('</ul>')
    return '\n'.join(html_lines)


def fig_to_base64(fig, width=800, height=400):
    """将 Plotly 图表转为可嵌入 HTML 片段（交互式，无需 kaleido）"""
    try:
        fig.update_layout(
            font=dict(family="Arial, Helvetica, sans-serif", size=13, color="#18181B"),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=50, r=30, t=50, b=50),
            width=width, height=height,
        )
        return fig.to_html(full_html=False, include_plotlyjs="cdn")
    except Exception as e:
        print(f"Chart render failed: {e}")
        return ""


def _get_logo_base64() -> str:
    """读取 Cytiva Logo 并转为 base64"""
    try:
        with open(LOGO_PATH, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')
    except Exception:
        return ''


def create_all_charts(data: dict, manual_data: dict) -> dict:
    """从 data 和 manual_data 生成所有 Plotly 图表，返回 {key: base64_str} 字典"""
    charts = {}

    eq = data.get('module2_equipment', {})
    srv = data.get('module3_service_overview', {})
    fault = data.get('module4_fault_analysis', {})
    maint = data.get('module5_maintenance', {})
    roi = data.get('module6_roi', {})

    # ═══ 模块2: 设备图表 ═══

    # 设备型号分布饼图
    type_dist = eq.get('type_distribution', {})
    if type_dist:
        labels = list(type_dist.keys())
        values = list(type_dist.values())
        fig = go.Figure(data=[go.Pie(
            labels=labels, values=values, hole=0.4,
            marker=dict(colors=CHART_COLORS[:len(labels)]),
            textinfo='label+value+percent', textposition='inside',
            textfont=dict(size=11)
        )])
        fig.update_layout(
            font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
            margin=dict(t=60, b=60, l=40, r=40),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        charts['device_type_pie'] = fig_to_base64(fig, 700, 420)

    # 设备年限分布饼图（来自手动数据）
    age_data = manual_data.get('age_distribution', {})
    if age_data:
        age_items = []
        age_labels = [('new', '新设备(<1年)'), ('1_3', '1-3年'), ('3_5', '3-5年'), ('5_plus', '5年+')]
        for key, label in age_labels:
            val = age_data.get(key, 0)
            if val > 0:
                age_items.append((label, val))
        if age_items:
            labels, values = zip(*age_items)
            fig = go.Figure(data=[go.Pie(
                labels=labels, values=values, hole=0.4,
                marker=dict(colors=CHART_COLORS[:len(labels)]),
                textinfo='label+percent', textposition='inside',
                textfont=dict(size=11)
            )])
            fig.update_layout(
                font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
                margin=dict(t=60, b=60, l=40, r=40),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
            )
            charts['device_age_pie'] = fig_to_base64(fig, 700, 420)

    # ═══ 模块3: 服务总览图表 ═══

    # 工单类型分布饼图
    type_stats = srv.get('type_stats', [])
    if type_stats:
        type_df = pd.DataFrame(type_stats)
        if not type_df.empty and 'type' in type_df.columns and 'count' in type_df.columns:
            fig = go.Figure(data=[go.Pie(
                labels=type_df['type'], values=type_df['count'], hole=0.4,
                marker=dict(colors=CHART_COLORS[:len(type_df)]),
                textinfo='label+value+percent', textposition='inside',
                textfont=dict(size=11)
            )])
            fig.update_layout(
                font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
                margin=dict(t=60, b=60, l=40, r=40),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
            )
            charts['workorder_type'] = fig_to_base64(fig, 700, 420)

    # 年度工单趋势柱状图
    year_trend = srv.get('year_trend', [])
    if year_trend:
        trend_df = pd.DataFrame(year_trend)
        if not trend_df.empty and 'year' in trend_df.columns:
            trend_cols = [c for c in trend_df.columns if c in ['PM', 'Repair', 'total']]
            colors = {'PM': '#00886F', 'Repair': '#FF5900', 'total': '#1B3064'}
            fig = go.Figure()
            for col in trend_cols:
                fig.add_trace(go.Bar(
                    x=trend_df['year'], y=trend_df[col], name=col,
                    marker_color=colors.get(col, '#429DFF'),
                    text=trend_df[col], textposition='auto',
                    textfont=dict(size=11)
                ))
            fig.update_layout(
                barmode='group',
                font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
                xaxis_title='年份', yaxis_title='工单数',
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
                margin=dict(t=80, b=60, l=60, r=40),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
            )
            charts['year_trend'] = fig_to_base64(fig, 800, 420)

    # ═══ 模块4: 故障分析图表 ═══

    # 故障分布柱状图（按设备）
    fault_by_device = fault.get('fault_by_device', {})
    if fault_by_device:
        sorted_faults = sorted(fault_by_device.items(), key=lambda x: x[1], reverse=True)
        device_names = [d[0] for d in sorted_faults]
        fault_counts = [d[1] for d in sorted_faults]
        fig = go.Figure(data=[go.Bar(
            x=device_names, y=fault_counts,
            marker_color='#FF5900',
            text=fault_counts, textposition='auto',
            textfont=dict(size=11)
        )])
        fig.update_layout(
            font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
            xaxis_title='设备序列号', yaxis_title='故障次数',
            xaxis=dict(tickangle=-45),
            margin=dict(t=60, b=120, l=60, r=40),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        charts['fault_by_device'] = fig_to_base64(fig, 800, 450)

    # 故障年度趋势折线图
    fault_by_year = fault.get('fault_by_year', {})
    if fault_by_year:
        sorted_years = sorted(fault_by_year.items())
        years = [y[0] for y in sorted_years]
        counts = [y[1] for y in sorted_years]
        fig = go.Figure(data=[go.Scatter(
            x=years, y=counts,
            mode='lines+markers+text',
            line=dict(color='#FF5900', width=3),
            marker=dict(size=10, color='#FF5900'),
            text=counts, textposition='top center',
            textfont=dict(size=12)
        )])
        fig.update_layout(
            font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
            xaxis_title='年份', yaxis_title='故障次数',
            margin=dict(t=60, b=60, l=60, r=40),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        charts['fault_year_trend'] = fig_to_base64(fig, 700, 400)

    # 故障类型分布饼图
    fault_type_dist = fault.get('fault_type_distribution', {})
    if fault_type_dist:
        labels = list(fault_type_dist.keys())
        values = list(fault_type_dist.values())
        fig = go.Figure(data=[go.Pie(
            labels=labels, values=values, hole=0.3,
            marker=dict(colors=CHART_COLORS[:len(labels)]),
            textinfo='label+value+percent', textposition='inside',
            textfont=dict(size=10)
        )])
        fig.update_layout(
            font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
            margin=dict(t=60, b=80, l=40, r=40),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        charts['fault_type_pie'] = fig_to_base64(fig, 700, 420)

    # ═══ 模块5: 维护保养图表 ═══

    # PM 年度趋势柱状图
    pm_by_year = maint.get('pm_by_year', {})
    if pm_by_year:
        sorted_pm = sorted(pm_by_year.items())
        years = [y[0] for y in sorted_pm]
        counts = [y[1] for y in sorted_pm]
        fig = go.Figure(data=[go.Bar(
            x=years, y=counts,
            marker_color='#00886F',
            text=counts, textposition='auto',
            textfont=dict(size=11)
        )])
        fig.update_layout(
            font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
            xaxis_title='年份', yaxis_title='PM工单数',
            margin=dict(t=60, b=60, l=60, r=40),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
        )
        charts['pm_year_trend'] = fig_to_base64(fig, 700, 400)

    # ═══ 模块6: ROI 图表 ═══

    # 配件成本饼图（PM vs Repair）
    parts_summary = roi.get('parts_summary', {})
    if parts_summary:
        cost_items = []
        pm_parts = parts_summary.get('pm_parts', 0)
        repair_parts = parts_summary.get('repair_parts', 0)
        if pm_parts > 0:
            cost_items.append(('保养配件(PM)', pm_parts))
        if repair_parts > 0:
            cost_items.append(('维修配件(Repair)', repair_parts))
        if cost_items:
            labels, values = zip(*cost_items)
            fig = go.Figure(data=[go.Pie(
                labels=labels, values=values, hole=0.4,
                marker=dict(colors=['#00886F', '#FF5900']),
                textinfo='label+value+percent', textposition='inside',
                textfont=dict(size=11)
            )])
            fig.update_layout(
                font=dict(family="Arial, Microsoft YaHei, sans-serif", size=12),
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5),
                margin=dict(t=60, b=60, l=40, r=40),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
            )
            charts['cost_pie'] = fig_to_base64(fig, 700, 420)

    # 配件类型分布（按工单类型汇总，来自 parts sheet）
    # 这个需要 engine.get_parts_summary()，但报告生成时 engine 可能已关闭
    # 所以从 roi.parts_summary 中获取

    return charts


def generate_html_report(data: dict, modules: list, manual_data: dict = None) -> str:
    """生成完整 HTML 报告，包含所有模块数据、图表、表格、KPI、AI内容、人工填写内容"""

    if manual_data is None:
        manual_data = {}

    meta = data.get('meta', {})
    eq = data.get('module2_equipment', {})
    srv = data.get('module3_service_overview', {})
    fault = data.get('module4_fault_analysis', {})
    maint = data.get('module5_maintenance', {})
    roi = data.get('module6_roi', {})
    manual_fields = data.get('manual_fields', [])

    # 生成所有图表
    charts = create_all_charts(data, manual_data)

    # 读取 Logo
    logo_base64 = _get_logo_base64()

    # ═══ 品牌色 ═══
    PRIMARY = '#00886F'
    PRIMARY_LIGHT = '#E6F7EF'
    PRIMARY_SOFT = '#F0FAF6'
    ORANGE = '#FF5900'
    ORANGE_LIGHT = '#FFF3E0'
    DARK = '#18181B'
    GRAY = '#666666'
    WHITE = '#FFFFFF'
    BG = '#F5F7FA'

    customer_name = meta.get('customer_name', '未知客户')
    date_start = meta.get('date_range', {}).get('start', '')
    date_end = meta.get('date_range', {}).get('end', '')

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AURA 服务报告 — {customer_name}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Microsoft YaHei', sans-serif;
            background: {BG}; color: {DARK}; line-height: 1.6; font-size: 14px;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }}
        .container {{ max-width: 1000px; margin: 0 auto; padding: 32px 24px; }}

        /* ═══ 头部 ═══ */
        .header {{
            background: linear-gradient(135deg, {PRIMARY} 0%, #1B3064 100%);
            color: {WHITE}; padding: 48px 40px; border-radius: 16px;
            margin-bottom: 32px; display: flex; align-items: center; gap: 24px;
            box-shadow: 0 4px 24px rgba(0,136,111,0.2);
        }}
        .header-logo {{ max-height: 50px; filter: brightness(0) invert(1); }}
        .header-text {{ flex: 1; }}
        .header h1 {{ font-size: 28px; margin-bottom: 6px; color: {WHITE}; font-weight: 700; letter-spacing: -0.02em; }}
        .header .subtitle {{ font-size: 16px; opacity: 0.9; }}
        .header .meta {{ margin-top: 20px; font-size: 13px; opacity: 0.85; line-height: 1.8; }}

        /* ═══ 模块卡片 ═══ */
        .section {{
            background: {WHITE}; border-radius: 12px; padding: 28px 32px; margin-bottom: 24px;
            box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        }}
        .section-title {{
            color: {DARK}; font-size: 20px; font-weight: 700; margin-bottom: 20px;
            padding-bottom: 12px; border-bottom: 2px solid {PRIMARY_LIGHT};
            display: flex; align-items: center; gap: 12px;
        }}
        .section-title::before {{
            content: ''; display: inline-block; width: 4px; height: 22px;
            background: {PRIMARY}; border-radius: 2px;
        }}

        /* ═══ 指标卡片 ═══ */
        .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 14px; margin: 20px 0; }}
        .metric {{
            background: {BG}; padding: 18px; border-radius: 10px; text-align: center;
            border: 1px solid #f0f0f0;
        }}
        .metric .value {{ font-size: 26px; font-weight: 700; color: {PRIMARY}; }}
        .metric .label {{ font-size: 12px; color: {GRAY}; margin-top: 4px; font-weight: 500; }}

        /* ═══ 表格 ═══ */
        table {{ width: 100%; border-collapse: separate; border-spacing: 0; margin: 16px 0; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 8px rgba(0,0,0,0.06); }}
        th {{ background: {PRIMARY}; color: {WHITE}; padding: 12px 14px; text-align: left; font-size: 12px; font-weight: 600; letter-spacing: 0.02em; }}
        td {{ padding: 10px 14px; border-bottom: 1px solid #f0f0f0; font-size: 13px; background: {WHITE}; }}
        tr:last-child td {{ border-bottom: none; }}
        tr:hover td {{ background: {PRIMARY_SOFT}; }}

        /* ═══ 图表 ═══ */
        .chart-container {{
            text-align: center; margin: 20px 0 32px 0; padding: 16px; background: {BG}; border-radius: 10px;
        }}
        .chart-container img {{ max-width: 100%; height: auto; border-radius: 8px; }}
        .chart-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 16px 0; }}
        .chart-row .chart-container {{ margin: 0; }}

        /* ═══ 高亮块 ═══ */
        .highlight {{
            background: {PRIMARY_SOFT}; padding: 16px 20px; border-radius: 10px;
            border-left: 4px solid {PRIMARY}; margin: 16px 0; line-height: 1.8;
        }}
        .highlight-orange {{
            background: {ORANGE_LIGHT}; padding: 16px 20px; border-radius: 10px;
            border-left: 4px solid {ORANGE}; margin: 16px 0; line-height: 1.8;
        }}

        /* ═══ 标签 ═══ */
        .badge {{ display: inline-block; padding: 3px 10px; border-radius: 16px; font-size: 11px; font-weight: 600; }}
        .badge-auto {{ background: #c8e6c9; color: #2e7d32; }}
        .badge-manual {{ background: #ffcdd2; color: #c62828; }}

        /* ═══ KPI 网格 ═══ */
        .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin: 16px 0; }}
        .kpi-item {{ background: {BG}; padding: 14px 16px; border-radius: 8px; border: 1px solid #f0f0f0; }}
        .kpi-item .kpi-label {{ font-size: 11px; color: {GRAY}; font-weight: 500; text-transform: uppercase; letter-spacing: 0.03em; }}
        .kpi-item .kpi-value {{ font-size: 16px; font-weight: 700; color: {DARK}; margin-top: 4px; }}

        /* ═══ AI 内容块 ═══ */
        .ai-content {{
            background: #FFF8E1; padding: 16px 20px; border-radius: 10px;
            border-left: 4px solid #FFC107; margin: 16px 0; line-height: 1.8;
        }}
        .ai-content p {{ margin: 4px 0; }}

        /* ═══ 团队信息 ═══ */
        .team-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin: 16px 0; }}
        .team-card {{ background: {BG}; padding: 16px 20px; border-radius: 10px; border: 1px solid #f0f0f0; }}
        .team-card h4 {{ color: {PRIMARY}; font-size: 14px; margin-bottom: 8px; }}

        /* ═══ 总结 ═══ */
        .summary-content {{ line-height: 1.9; color: {DARK}; }}
        .summary-content h2 {{ font-size: 18px; margin: 24px 0 12px; color: {PRIMARY}; }}
        .summary-content h3 {{ font-size: 16px; margin: 18px 0 8px; color: {DARK}; }}
        .summary-content h4 {{ font-size: 14px; margin: 14px 0 6px; color: {DARK}; }}
        .summary-content ul {{ padding-left: 24px; margin: 8px 0; }}
        .summary-content li {{ margin: 4px 0; }}

        /* ═══ 页脚 ═══ */
        .footer {{
            text-align: center; padding: 24px; color: {GRAY}; font-size: 11px;
            border-top: 1px solid #e0e0e0; margin-top: 40px;
        }}

        /* ═══ 打印优化 ═══ */
        @media print {{
            * {{
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
                color-adjust: exact !important;
            }}
            body {{ background: {BG} !important; font-size: 12px; }}
            .container {{ max-width: 100%; padding: 16px; }}
            .section {{ break-inside: avoid; box-shadow: none; border: 1px solid #eee; page-break-inside: avoid; }}
            .chart-container {{ break-inside: avoid; }}
            .header {{ box-shadow: none; }}
            .metric {{ box-shadow: none; border: 1px solid #ddd; }}
        }}
    

        
               </style>
</head>
<body>
    <div class="container">
        <!-- ═══ 头部 ═══ -->
        <div class="header">
            {'<img src="data:image/png;base64,' + logo_base64 + '" alt="Cytiva" class="header-logo">' if logo_base64 else ''}
            <div class="header-text">
                <h1>Cytiva 服务报告</h1>
                <div class="subtitle">AURA 智能客户服务档案 — AI-powered Service Report</div>
                <div class="meta">
                    <div>客户：{customer_name}</div>
                    <div>数据范围：{date_start} 至 {date_end}</div>
                    <div>设备总数：{eq.get('total_devices', 0)} 台 &nbsp;|&nbsp; 工单总数：{srv.get('total_work_orders', 0)} 单</div>
                    <div>报告生成：{datetime.now().strftime('%Y-%m-%d %H:%M')}</div>
                </div>
            </div>
        </div>
"""

    # ═══════════════════════════════════════════════
    # 模块1: 服务介绍
    # ═══════════════════════════════════════════════
    if '服务介绍' in modules:
        team_data = manual_data.get('team_data', {})
        service_intro = manual_data.get('service_intro', '')

        html += f"""
        <div class="section">
            <h2 class="section-title">服务介绍</h2>
"""
        # 服务介绍内容
        if service_intro:
            html += f'<div class="summary-content">{_md_to_html(service_intro)}</div>'
        else:
            html += """
            <p>本报告基于 Cytiva OptiRun™ 360° 服务解决方案生成，涵盖设备全生命周期服务数据。</p>
            <div class="highlight">
                <strong>服务框架：</strong>OptiRun™ EssentialCare / ExtendedCare / ExpertCare / FullCare<br>
                <strong>服务网络：</strong>全球 1300+ 服务专家，40,000+ 在保设备，4,000+ 服务客户<br>
                <strong>客户满意度：</strong>&gt;95%（中国区）
            </div>
"""

        # Service Offering
        html += """
            <h3 style="margin:24px 0 12px;">Service Offering Portfolio</h3>
            <div class="team-grid">
                <div class="team-card">
                    <h4>esscare</h4>
                    <ul style="padding-left:18px;margin:8px 0;">
                        <li>基础维保服务</li><li>定期巡检</li><li>远程技术支持</li><li>标准响应时间</li>
                    </ul>
                </div>
                <div class="team-card">
                    <h4>fullcare</h4>
                    <ul style="padding-left:18px;margin:8px 0;">
                        <li>全面维保服务</li><li>预防性维护保养</li><li>现场应急响应</li><li>原厂配件保障</li>
                    </ul>
                </div>
                <div class="team-card">
                    <h4>sitecare</h4>
                    <ul style="padding-left:18px;margin:8px 0;">
                        <li>驻场服务</li><li>专属工程师团队</li><li>定制化服务方案</li><li>最快响应保障</li>
                    </ul>
                </div>
            </div>
"""

        # 团队信息
        if team_data and any(v for v in team_data.values() if v and '待填写' not in str(v)):
            html += """
            <h3 style="margin:24px 0 12px;">服务团队与资质介绍</h3>
            <div class="team-grid">
"""
            for label, content in team_data.items():
                if content and '待填写' not in str(content):
                    html += f"""
                <div class="team-card">
                    <h4>{label}</h4>
                    <p>{content}</p>
                </div>
"""
            html += "            </div>"

        html += "\n        </div>"

    # ═══════════════════════════════════════════════
    # 模块2: 设备清单
    # ═══════════════════════════════════════════════
    if '设备清单' in modules:
        equipment_list = eq.get('equipment_list', [])
        total_devices = eq.get('total_devices', len(equipment_list))
        type_distribution = eq.get('type_distribution', {})
        coverage = eq.get('contract_coverage', {})

        html += f"""
        <div class="section">
            <h2 class="section-title">设备清单</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{total_devices}</div>
                    <div class="label">设备总数</div>
                </div>
                <div class="metric">
                    <div class="value">{len(type_distribution)}</div>
                    <div class="label">设备型号数</div>
                </div>
                <div class="metric">
                    <div class="value">{coverage.get('covered', 0)}</div>
                    <div class="label">合同覆盖设备</div>
                </div>
                <div class="metric">
                    <div class="value">{coverage.get('coverage_rate', 'N/A')}</div>
                    <div class="label">合同覆盖率</div>
                </div>
            </div>
"""
        # 设备型号分布 + 年限分布 双列图表
        chart_html = ''
        if charts.get('device_type_pie'):
            chart_html += '<div class="chart-container">' + charts["device_type_pie"] + '</div>'
        if charts.get('device_age_pie'):
            chart_html += '<div class="chart-container">' + charts["device_age_pie"] + '</div>'

        if chart_html:
            html += '            <div class="chart-row">\n' + chart_html + '\n            </div>'

        # 设备年限老龄化分析
        age_data = manual_data.get('age_distribution', {})
        if age_data:
            total_age = sum(age_data.get(k, 0) for k in ['new', '1_3', '3_5', '5_plus'])
            if total_age > 0:
                aging_ratio = (age_data.get('3_5', 0) + age_data.get('5_plus', 0)) / total_age * 100
                html += f"""
            <div class="highlight-orange">
                <strong>设备老龄化分析：</strong>3年以上设备占比 <strong>{aging_ratio:.1f}%</strong>
                （3-5年: {age_data.get('3_5', 0)}台，5年+: {age_data.get('5_plus', 0)}台）
                {' — ⚠️ 建议关注设备升级计划' if aging_ratio > 50 else ''}
            </div>
"""

        # 设备清单明细表
        if equipment_list:
            html += """
            <h3 style="margin:24px 0 12px;">设备清单明细</h3>
            <table>
                <tr>
                    <th>序号</th><th>设备序列号</th><th>设备型号</th><th>合同号</th>
                    <th>工单数</th><th>装机日期</th><th>产线</th><th>部门</th>
                </tr>
"""
            for i, item in enumerate(equipment_list, 1):
                html += f"""                <tr>
                    <td>{i}</td>
                    <td>{item.get('installed_product', '')}</td>
                    <td>{item.get('ip_description', '')}</td>
                    <td>{item.get('contract', '')}</td>
                    <td>{item.get('wo_count', 0)}</td>
                    <td>{item.get('install_date', '') or '—'}</td>
                    <td>{item.get('production_line', '') or '—'}</td>
                    <td>{item.get('department', '') or '—'}</td>
                </tr>
"""
            html += "            </table>"

        # 型号分布表
        if type_distribution:
            html += """
            <h3 style="margin:24px 0 12px;">设备型号分布统计</h3>
            <table>
                <tr><th>设备型号</th><th>数量</th><th>占比</th></tr>
"""
            for model_name, count in sorted(type_distribution.items(), key=lambda x: x[1], reverse=True):
                pct = f"{count/total_devices*100:.1f}%" if total_devices > 0 else 'N/A'
                html += f"                <tr><td>{model_name}</td><td>{count}</td><td>{pct}</td></tr>\n"
            html += "            </table>"

        # 合同覆盖详情
        contract_detail = manual_data.get('contract_detail', {})
        if contract_detail and any(v for v in contract_detail.values() if v):
            html += """
            <h3 style="margin:24px 0 12px;">合同覆盖详情</h3>
            <div class="kpi-grid">
"""
            if contract_detail.get('type'):
                html += f'<div class="kpi-item"><div class="kpi-label">合同类型</div><div class="kpi-value">{contract_detail["type"]}</div></div>'
            if contract_detail.get('start'):
                html += f'<div class="kpi-item"><div class="kpi-label">合同开始</div><div class="kpi-value">{contract_detail["start"]}</div></div>'
            if contract_detail.get('end'):
                html += f'<div class="kpi-item"><div class="kpi-label">合同结束</div><div class="kpi-value">{contract_detail["end"]}</div></div>'
            if contract_detail.get('alert_days'):
                html += f'<div class="kpi-item"><div class="kpi-label">到期预警</div><div class="kpi-value">{contract_detail["alert_days"]}天</div></div>'
            html += "\n            </div>"
            if contract_detail.get('pos_devices'):
                html += f'\n            <div class="highlight"><strong>POS设备清单：</strong>{contract_detail["pos_devices"]}</div>'

        html += "\n        </div>"

    # ═══════════════════════════════════════════════
    # 模块3: 服务总览
    # ═══════════════════════════════════════════════
    if '服务总览' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">服务总览</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{srv.get('total_work_orders', 0)}</div>
                    <div class="label">总工单数</div>
                </div>
                <div class="metric">
                    <div class="value">{srv.get('total_time_hours', 0):.1f}h</div>
                    <div class="label">总工时</div>
                </div>
                <div class="metric">
                    <div class="value">{len(srv.get('type_stats', []))}</div>
                    <div class="label">工单类型数</div>
                </div>
                <div class="metric">
                    <div class="value">{len(srv.get('year_trend', []))}</div>
                    <div class="label">覆盖年份数</div>
                </div>
            </div>
"""
        # 工单类型分布图 + 表格
        if charts.get('workorder_type'):
            html += '<h3 style="margin:24px 0 12px;">工单分类统计</h3><div class="chart-container">' + charts["workorder_type"] + '</div>'
        type_stats = srv.get('type_stats', [])
        if type_stats:
            html += """
            <table>
                <tr><th>工单类型</th><th>数量</th><th>占比</th></tr>
"""
            total_wo = sum(t.get('count', 0) for t in type_stats)
            for t in type_stats:
                html += f"                <tr><td>{t.get('type', '')}</td><td>{t.get('count', 0)}</td><td>{t.get('percentage', '')}</td></tr>\n"
            html += "            </table>"

        # 工时统计
        time_by_type = srv.get('time_by_type', {})
        if time_by_type:
            html += """
            <h3 style="margin:24px 0 12px;">工时分类统计</h3>
            <table>
                <tr><th>工单类型</th><th>工时(h)</th></tr>
"""
            for wo_type, hours in sorted(time_by_type.items()):
                html += f"                <tr><td>{wo_type}</td><td>{hours:.1f}</td></tr>\n"
            html += "            </table>"

        # 年度趋势图 + 表格
        if charts.get('year_trend'):
            html += '<h3 style="margin:24px 0 12px;">年度工单趋势</h3>' + '<div class="chart-container">' + charts["year_trend"] + '</div>'
        year_trend = srv.get('year_trend', [])
        if year_trend:
            trend_cols = [c for c in year_trend[0].keys() if c != 'year']
            html += '            <table>\n                <tr><th>年份</th>'
            for col in trend_cols:
                html += f'<th>{col}</th>'
            html += '</tr>\n'
            for row in year_trend:
                html += f'                <tr><td>{row.get("year", "")}</td>'
                for col in trend_cols:
                    html += f'<td>{row.get(col, 0)}</td>'
                html += '</tr>\n'
            html += "            </table>"

        # KPI 数据
        kpi = srv.get('kpi', {})
        if kpi and any(v for v in kpi.values() if v):
            html += """
            <h3 style="margin:24px 0 12px;">客户 KPI 与全国对比</h3>
            <div class="kpi-grid">
"""
            kpi_labels = [
                ('ftf', 'FTF (首次修复率)'),
                ('customer_downtime', 'Customer Downtime'),
                ('onsite_response_time', 'Onsite Response Time'),
                ('customer_satisfaction', '客户满意度'),
                ('within_sla', 'within SLA'),
                ('national_avg', '全国平均值'),
            ]
            for key, label in kpi_labels:
                val = kpi.get(key, '')
                if val:
                    html += f'                <div class="kpi-item"><div class="kpi-label">{label}</div><div class="kpi-value">{val}</div></div>\n'
            html += "            </div>"

        html += "\n        </div>"

    # ═══════════════════════════════════════════════
    # 模块4: 故障分析
    # ═══════════════════════════════════════════════
    if '故障分析' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">故障分析</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{fault.get('total_faults', 0)}</div>
                    <div class="label">故障工单数</div>
                </div>
                <div class="metric">
                    <div class="value">{fault.get('fault_devices', 0)}台</div>
                    <div class="label">故障设备数</div>
                </div>
                <div class="metric">
                    <div class="value">{fault.get('fault_device_ratio', 'N/A')}</div>
                    <div class="label">故障设备占比</div>
                </div>
            </div>
"""
        # 故障分布图 + 年度趋势图
        if charts.get('fault_by_device'):
            html += '<h3 style="margin:24px 0 12px;">历史故障分析</h3>' + '<div class="chart-container">' + charts["fault_by_device"] + '</div>'
        # 故障分布表格
        fault_by_device = fault.get('fault_by_device', {})
        if fault_by_device:
            sorted_faults = sorted(fault_by_device.items(), key=lambda x: x[1], reverse=True)
            html += """
            <table>
                <tr><th>设备序列号</th><th>故障次数</th></tr>
"""
            for device, count in sorted_faults:
                html += f"                <tr><td>{device}</td><td>{count}</td></tr>\n"
            html += "            </table>"

        # 故障年度趋势
        if charts.get('fault_year_trend'):
            html += '<h3 style="margin:24px 0 12px;">故障年度趋势</h3>' + '<div class="chart-container">' + charts["fault_year_trend"] + '</div>'
        fault_by_year = fault.get('fault_by_year', {})
        if fault_by_year:
            sorted_years = sorted(fault_by_year.items())
            html += """
            <table>
                <tr><th>年份</th><th>故障次数</th></tr>
"""
            for year, count in sorted_years:
                html += f"                <tr><td>{year}</td><td>{count}</td></tr>\n"
            html += "            </table>"

        # 故障类型分布图
        if charts.get('fault_type_pie'):
            html += '<h3 style="margin:24px 0 12px;">故障类型分布</h3>' + '<div class="chart-container">' + charts["fault_type_pie"] + '</div>'
        # 故障类型表格
        fault_type_dist = fault.get('fault_type_distribution', {})
        if fault_type_dist:
            sorted_types = sorted(fault_type_dist.items(), key=lambda x: x[1], reverse=True)
            html += """
            <table>
                <tr><th>故障类型</th><th>次数</th></tr>
"""
            for ftype, count in sorted_types:
                html += f"                <tr><td>{ftype}</td><td>{count}</td></tr>\n"
            html += "            </table>"

        # 根因分析（人工填写）
        root_cause = manual_data.get('root_cause', [])
        if root_cause and any(r.get('故障类型') or r.get('根因') for r in root_cause):
            html += """
            <h3 style="margin:24px 0 12px;">故障根因分析 <span class="badge badge-manual">人工填写</span></h3>
            <table>
                <tr><th>故障类型</th><th>根因</th><th>现象</th><th>处理方式</th><th>频次</th><th>严重程度</th></tr>
"""
            for row in root_cause:
                html += f"""                <tr>
                    <td>{row.get('故障类型', '')}</td><td>{row.get('根因', '')}</td>
                    <td>{row.get('现象', '')}</td><td>{row.get('处理方式', '')}</td>
                    <td>{row.get('频次', '')}</td><td>{row.get('严重程度', '')}</td>
                </tr>\n"""
            html += "            </table>"

        # Highlight Cases（人工填写）
        highlight_cases = manual_data.get('highlight_cases', [])
        if highlight_cases and any(h.get('事件') or h.get('描述') for h in highlight_cases):
            html += """
            <h3 style="margin:24px 0 12px;">紧急和 Highlight Case <span class="badge badge-manual">人工填写</span></h3>
            <table>
                <tr><th>事件</th><th>日期</th><th>设备</th><th>描述</th><th>处理结果</th><th>影响</th></tr>
"""
            for row in highlight_cases:
                html += f"""                <tr>
                    <td>{row.get('事件', '')}</td><td>{row.get('日期', '')}</td>
                    <td>{row.get('设备', '')}</td><td>{row.get('描述', '')}</td>
                    <td>{row.get('处理结果', '')}</td><td>{row.get('影响', '')}</td>
                </tr>\n"""
            html += "            </table>"

        # AI 故障分析
        ai_fault = manual_data.get('ai_fault_analysis', '')
        if ai_fault:
            html += f"""
            <h3 style="margin:24px 0 12px;">🤖 AI 故障分析</h3>
            <div class="ai-content">
                {_md_to_html(ai_fault)}
            </div>
"""

        html += "\n        </div>"

    # ═══════════════════════════════════════════════
    # 模块5: 维护保养
    # ═══════════════════════════════════════════════
    if '维护保养' in modules:
        completion_rate = maint.get('completion_rate', 'N/A')
        not_executed = maint.get('not_executed', '')

        html += f"""
        <div class="section">
            <h2 class="section-title">维护保养</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{maint.get('total_pm_plans', 0)}</div>
                    <div class="label">PM工单数</div>
                </div>
                <div class="metric">
                    <div class="value">¥{maint.get('parts_cost', 0):,.0f}</div>
                    <div class="label">配件费用</div>
                </div>
                <div class="metric">
                    <div class="value">{maint.get('labor_hours', 0):.1f}h</div>
                    <div class="label">人工工时</div>
                </div>
                <div class="metric">
                    <div class="value">{completion_rate if completion_rate else 'N/A'}</div>
                    <div class="label">完成率</div>
                </div>
            </div>
"""
        # PM 年度趋势图 + 表格
        if charts.get('pm_year_trend'):
            html += '<h3 style="margin:24px 0 12px;">PM工单年度趋势</h3>' + '<div class="chart-container">' + charts["pm_year_trend"] + '</div>'
        pm_by_year = maint.get('pm_by_year', {})
        if pm_by_year:
            sorted_pm = sorted(pm_by_year.items())
            html += """
            <table>
                <tr><th>年份</th><th>PM工单数</th></tr>
"""
            for year, count in sorted_pm:
                html += f"                <tr><td>{year}</td><td>{count}</td></tr>\n"
            html += "            </table>"

        # 保养执行情况表
        if completion_rate and completion_rate != 'N/A':
            html += f"""
            <h3 style="margin:24px 0 12px;">保养计划执行情况</h3>
            <table>
                <tr><th>项目</th><th>数值</th></tr>
                <tr><td>计划总数</td><td>{maint.get('total_pm_plans', 0)}</td></tr>
                <tr><td>已执行</td><td>{maint.get('executed', 0)}</td></tr>
                <tr><td>未执行</td><td>{not_executed if not_executed else '0'}</td></tr>
                <tr><td>完成率</td><td>{completion_rate}</td></tr>
            </table>
"""

        # 保养问题（人工填写）
        pm_issues = manual_data.get('pm_issues', [])
        if pm_issues and any(p.get('设备') or p.get('问题描述') for p in pm_issues):
            html += """
            <h3 style="margin:24px 0 12px;">维护保养过程中发现的问题 <span class="badge badge-manual">人工填写</span></h3>
            <table>
                <tr><th>设备</th><th>问题类型</th><th>问题描述</th><th>严重程度</th><th>处理建议</th></tr>
"""
            for row in pm_issues:
                html += f"""                <tr>
                    <td>{row.get('设备', '')}</td><td>{row.get('问题类型', '')}</td>
                    <td>{row.get('问题描述', '')}</td><td>{row.get('严重程度', '')}</td>
                    <td>{row.get('处理建议', '')}</td>
                </tr>\n"""
            html += "            </table>"

        # 风险分析
        risk_analysis = manual_data.get('risk_analysis', '')
        if risk_analysis:
            html += f"""
            <h3 style="margin:24px 0 12px;">不做保养风险分析</h3>
            <div class="highlight-orange">
                {_md_to_html(risk_analysis)}
            </div>
"""

        # AI 维保建议
        ai_maintenance = manual_data.get('ai_maintenance_advice', '')
        if ai_maintenance:
            html += f"""
            <h3 style="margin:24px 0 12px;">🤖 AI 维保建议</h3>
            <div class="ai-content">
                {_md_to_html(ai_maintenance)}
            </div>
"""

        # 日常维护建议 + 下一年计划
        daily_maintenance = manual_data.get('daily_maintenance', '')
        next_year_plan = manual_data.get('next_year_plan', '')
        if daily_maintenance or next_year_plan:
            html += """
            <h3 style="margin:24px 0 12px;">设备维护保养建议与优化方案</h3>
"""
            if daily_maintenance:
                html += f"""
            <div class="highlight">
                <strong>日常维护建议：</strong><br>
                {_md_to_html(daily_maintenance)}
            </div>
"""
            if next_year_plan:
                html += f"""
            <div class="highlight">
                <strong>下一年度专项保养计划：</strong><br>
                {_md_to_html(next_year_plan)}
            </div>
"""

        html += "\n        </div>"

    # ═══════════════════════════════════════════════
    # 模块6: ROI
    # ═══════════════════════════════════════════════
    if '投资回报分析' in modules:
        parts_summary = roi.get('parts_summary', {})
        total_inv = roi.get('total_investment', {}).get('total', 0)
        ooc = roi.get('out_of_contract', {}).get('total', 0)

        html += f"""
        <div class="section">
            <h2 class="section-title">投资回报分析 (ROI)</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">¥{parts_summary.get('total_parts_cost', 0):,.0f}</div>
                    <div class="label">配件总金额</div>
                </div>
                <div class="metric">
                    <div class="value">¥{parts_summary.get('pm_parts', 0):,.0f}</div>
                    <div class="label">PM配件</div>
                </div>
                <div class="metric">
                    <div class="value">¥{parts_summary.get('repair_parts', 0):,.0f}</div>
                    <div class="label">Repair配件</div>
                </div>
                <div class="metric">
                    <div class="value">¥{total_inv:,.0f}</div>
                    <div class="label">总投入</div>
                </div>
            </div>
"""
        # 配件成本饼图
        if charts.get('cost_pie'):
            html += '<h3 style="margin:24px 0 12px;">配件成本构成</h3>' + '<div class="chart-container">' + charts["cost_pie"] + '</div>'

        # 服务投入统计表
        html += """
            <h3 style="margin:24px 0 12px;">服务投入总成本统计</h3>
            <table>
                <tr><th>类别</th><th>金额</th></tr>
"""
        html += f"                <tr><td>保养(PM)</td><td>¥{parts_summary.get('pm_parts', 0):,.0f}</td></tr>\n"
        html += f"                <tr><td>维修(Repair)</td><td>¥{parts_summary.get('repair_parts', 0):,.0f}</td></tr>\n"
        html += f"                <tr><td><strong>总计</strong></td><td><strong>¥{total_inv:,.0f}</strong></td></tr>\n"
        html += "            </table>"

        # 配件明细数
        parts_count = parts_summary.get('parts_count', 0)
        if parts_count > 0:
            html += f"""
            <div class="highlight">
                <strong>配件统计：</strong>共消耗 <strong>{parts_count}</strong> 个配件，总金额 <strong>¥{parts_summary.get('total_parts_cost', 0):,.0f}</strong>
            </div>
"""

        # ROI 参数（人工填写）
        roi_params = manual_data.get('roi_params', {})
        if roi_params and any(float(v) > 0 for v in roi_params.values() if v):
            html += """
            <h3 style="margin:24px 0 12px;">ROI 计算参数 <span class="badge badge-manual">人工填写</span></h3>
            <div class="kpi-grid">
"""
            roi_labels = [
                ('failure_rate_diff', '有保养/无保养故障率差值', '%'),
                ('avg_repair_cost', '单次维修平均金额', '¥'),
                ('downtime_hours', 'Customer Downtime', '小时/次'),
                ('unit_output', '单位产值', '¥/小时'),
                ('life_ext_years', '设备寿命延长年限', '年'),
                ('device_annual_value', '设备年度价值', '¥/台'),
            ]
            for key, label, unit in roi_labels:
                val = roi_params.get(key, 0)
                if val and float(val) > 0:
                    if unit == '¥':
                        display = f"¥{float(val):,.0f}"
                    elif unit == '¥/小时':
                        display = f"¥{float(val):,.0f}/小时"
                    elif unit == '¥/台':
                        display = f"¥{float(val):,.0f}/台"
                    else:
                        display = f"{val}{unit}"
                    html += f'                <div class="kpi-item"><div class="kpi-label">{label}</div><div class="kpi-value">{display}</div></div>\n'
            html += "            </div>"

            # ROI 计算结果
            frd = float(roi_params.get('failure_rate_diff', 0))
            if frd > 0:
                arc = float(roi_params.get('avg_repair_cost', 0))
                dh = float(roi_params.get('downtime_hours', 8))
                uo = float(roi_params.get('unit_output', 0))
                ley = float(roi_params.get('life_ext_years', 0))
                dav = float(roi_params.get('device_annual_value', 0))

                dr_ret = (frd / 100) * dh * uo
                rep_ret = (frd / 100) * arc
                life_ret = ley * dav
                total_ret = dr_ret + rep_ret + life_ret
                roi_val = (total_ret / total_inv * 100) if total_inv > 0 else 0

                html += f"""
            <h3 style="margin:24px 0 12px;">服务 ROI 整体计算</h3>
            <div class="metrics">
                <div class="metric"><div class="value">¥{dr_ret:,.0f}/次</div><div class="label">减少停机回报</div></div>
                <div class="metric"><div class="value">¥{rep_ret:,.0f}/次</div><div class="label">降低维修成本回报</div></div>
                <div class="metric"><div class="value">¥{life_ret:,.0f}</div><div class="label">延长设备寿命价值</div></div>
                <div class="metric"><div class="value">{roi_val:.1f}%</div><div class="label">ROI</div></div>
            </div>
"""

        # 保外维修
        if ooc > 0:
            html += f"""
            <h3 style="margin:24px 0 12px;">保外维修金额统计</h3>
            <div class="metrics">
                <div class="metric"><div class="value">¥{ooc:,.0f}</div><div class="label">保外维修总金额</div></div>
            </div>
"""

        # 降本增效分析
        cost_saving = manual_data.get('cost_saving', '')
        if cost_saving:
            html += f"""
            <h3 style="margin:24px 0 12px;">降本增效分析 <span class="badge badge-manual">人工填写</span></h3>
            <div class="highlight">
                {_md_to_html(cost_saving)}
            </div>
"""

        html += "\n        </div>"

    # ═══════════════════════════════════════════════
    # 模块7: 总结
    # ═══════════════════════════════════════════════
    if '服务亮点总结' in modules:
        summary_text = manual_data.get('summary', '')
        ai_summary = manual_data.get('ai_summary', {})

        html += """
        <div class="section">
            <h2 class="section-title">服务亮点总结</h2>
"""
        if summary_text:
            html += f'            <div class="summary-content">\n{_md_to_html(summary_text)}\n            </div>'
        elif ai_summary:
            # 如果没有手动总结但有 AI 生成的，使用 AI 内容
            if ai_summary.get('highlights'):
                html += f"""
            <h3>一、服务亮点</h3>
            <div class="ai-content">{_md_to_html(ai_summary['highlights'])}</div>
"""
            if ai_summary.get('findings'):
                html += f"""
            <h3>二、关键发现</h3>
            <div class="ai-content">{_md_to_html(ai_summary['findings'])}</div>
"""
            if ai_summary.get('suggestions'):
                html += f"""
            <h3>三、改进建议</h3>
            <div class="ai-content">{_md_to_html(ai_summary['suggestions'])}</div>
"""
            if ai_summary.get('outlook'):
                html += f"""
            <h3>四、下一年展望</h3>
            <div class="ai-content">{_md_to_html(ai_summary['outlook'])}</div>
"""
        else:
            html += """
            <div class="highlight-orange">
                <strong>注意：</strong>总结内容尚未填写。请在 Web 应用中编辑后重新生成报告。
            </div>
"""
        html += "\n        </div>"

    # ═══ 页脚 ═══
    html += f"""
        <div class="footer">
            AURA — 智能客户服务档案生成系统 &nbsp;|&nbsp; Cytiva Service Report &nbsp;|&nbsp;
            生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')} &nbsp;|&nbsp;
            Powered by AURA v3.1
        </div>
    </div>
</body>
</html>"""

    return html
