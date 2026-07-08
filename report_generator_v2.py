"""
AURA 报告生成模块 v2.0
支持 HTML 格式导出，包含完整图表
更新：集成 Cytiva 品牌色、Plotly 图表
"""

import io
import json
import base64
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Cytiva 品牌色（基于 Cytiva 官方网站）
CYTIVA_COLORS = {
    'primary': '#00886F',      # Cytiva Green (0, 136, 111)
    'white': '#FFFFFF',        # White (255, 255, 255)
    'dark': '#18181B',         # Cytiva Gray (24, 24, 27)
    'orange': '#FF5900',       # Cytiva Orange (255, 89, 0)
    'yellow': '#FFF52D',       # Cytiva Yellow
    'dark_blue': '#1B3064',    # Cytiva Dark Blue
    'light_blue': '#429DFF',   # Cytiva Light Blue
    'light': '#F8F9FA',        # 浅色背景
    'gray': '#666666',         # 灰色文字
    'border': '#E0E0E0',      # 边框色
}

# 图表配色方案
CHART_COLORS = ['#00886F', '#FF5900', '#1B3064', '#429DFF', '#FFF52D', '#666666']


def fig_to_base64(fig, width=800, height=400):
    """将 Plotly 图表转换为 base64 字符串"""
    try:
        img_bytes = fig.to_image(format="png", width=width, height=height, scale=2)
        return base64.b64encode(img_bytes).decode('utf-8')
    except Exception as e:
        print(f"图表生成失败: {e}")
        return ''


def create_equipment_chart(equipment_list):
    """创建设备分布图表"""
    if not equipment_list:
        return ''
    
    df = pd.DataFrame(equipment_list)
    
    # 按产品线统计
    if 'product_line' in df.columns:
        product_counts = df['product_line'].value_counts()
        
        fig = go.Figure(data=[go.Pie(
            labels=product_counts.index.tolist(),
            values=product_counts.values.tolist(),
            hole=0.4,
            marker=dict(colors=CHART_COLORS),
            textinfo='label+percent',
            textposition='inside'
        )])
        
        fig.update_layout(
            title='设备数量分布 - 按产品线',
            font=dict(family="Arial, Microsoft YaHei", size=12),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(t=60, b=40, l=40, r=40),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        
        return fig_to_base64(fig, 700, 400)
    
    return ''


def create_fault_chart(fault_data):
    """创建故障分析图表"""
    if not fault_data:
        return ''
    
    # 故障类型分布
    fault_types = fault_data.get('fault_type_distribution', {})
    if not fault_types:
        return ''
    
    labels = list(fault_types.keys())
    values = list(fault_types.values())
    
    fig = go.Figure(data=[go.Bar(
        x=labels,
        y=values,
        marker_color=CYTIVA_COLORS['primary'],
        text=values,
        textposition='auto'
    )])
    
    fig.update_layout(
        title='故障类型分布',
        xaxis_title='故障类型',
        yaxis_title='次数',
        font=dict(family="Arial, Microsoft YaHei", size=12),
        margin=dict(t=60, b=80, l=60, r=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(tickangle=-45)
    )
    
    return fig_to_base64(fig, 700, 400)


def create_maintenance_chart(maint_data):
    """创建维护保养图表"""
    if not maint_data:
        return ''
    
    # 按月保养次数
    monthly_data = maint_data.get('monthly_pm_count', {})
    if not monthly_data:
        return ''
    
    months = sorted(monthly_data.keys())
    counts = [monthly_data[m] for m in months]
    
    fig = go.Figure(data=[go.Scatter(
        x=months,
        y=counts,
        mode='lines+markers+text',
        line=dict(color=CYTIVA_COLORS['primary'], width=3),
        marker=dict(size=10, color=CYTIVA_COLORS['primary']),
        text=counts,
        textposition='top center'
    )])
    
    fig.update_layout(
        title='保养次数 - 按月统计',
        xaxis_title='月份',
        yaxis_title='保养次数',
        font=dict(family="Arial, Microsoft YaHei", size=12),
        margin=dict(t=60, b=60, l=60, r=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(tickangle=-45)
    )
    
    return fig_to_base64(fig, 700, 400)


def create_cost_chart(roi_data):
    """创建成本分析图表"""
    if not roi_data:
        return ''
    
    parts_summary = roi_data.get('parts_summary', {})
    if not parts_summary:
        return ''
    
    labels = ['维修配件', '保养配件', '其他']
    values = [
        parts_summary.get('repair_parts', 0),
        parts_summary.get('pm_parts', 0),
        parts_summary.get('other_parts', 0)
    ]
    
    # 过滤掉值为0的项
    filtered = [(l, v) for l, v in zip(labels, values) if v > 0]
    if not filtered:
        return ''
    
    labels, values = zip(*filtered)
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker=dict(colors=[CYTIVA_COLORS['primary'], CYTIVA_COLORS['orange'], CYTIVA_COLORS['dark_blue']]),
        textinfo='label+value',
        textposition='inside'
    )])
    
    fig.update_layout(
        title='成本构成分析',
        font=dict(family="Arial, Microsoft YaHei", size=12),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(t=60, b=40, l=40, r=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig_to_base64(fig, 700, 400)


def create_year_trend_chart(srv_data):
    """创建年度趋势图表"""
    if not srv_data:
        return ''
    
    year_stats = srv_data.get('year_stats', {})
    if not year_stats:
        return ''
    
    years = sorted(year_stats.keys())
    wo_counts = [year_stats[y].get('wo_count', 0) for y in years]
    visit_counts = [year_stats[y].get('visit_count', 0) for y in years]
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Bar(
            x=years,
            y=wo_counts,
            name='工单数',
            marker_color=CYTIVA_COLORS['primary'],
            text=wo_counts,
            textposition='auto'
        ),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(
            x=years,
            y=visit_counts,
            name='上门次数',
            mode='lines+markers',
            line=dict(color=CYTIVA_COLORS['orange'], width=3),
            marker=dict(size=10)
        ),
        secondary_y=True
    )
    
    fig.update_layout(
        title='年度服务趋势',
        font=dict(family="Arial, Microsoft YaHei", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(t=80, b=60, l=60, r=60),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    fig.update_xaxes(title_text="年份")
    fig.update_yaxes(title_text="工单数", secondary_y=False)
    fig.update_yaxes(title_text="上门次数", secondary_y=True)
    
    return fig_to_base64(fig, 700, 400)


def create_engineer_chart(srv_data):
    """创建工程师服务图表"""
    if not srv_data:
        return ''
    
    engineer_stats = srv_data.get('engineer_stats', {})
    if not engineer_stats:
        return ''
    
    # 取前10名工程师
    sorted_engineers = sorted(engineer_stats.items(), key=lambda x: x[1].get('total_hours', 0), reverse=True)[:10]
    
    names = [e[0] for e in sorted_engineers]
    hours = [e[1].get('total_hours', 0) for e in sorted_engineers]
    
    fig = go.Figure(data=[go.Bar(
        y=names,
        x=hours,
        orientation='h',
        marker_color=CYTIVA_COLORS['primary'],
        text=[f'{h:.1f}h' for h in hours],
        textposition='auto'
    )])
    
    fig.update_layout(
        title='工程师服务时长 Top 10',
        xaxis_title='服务时长 (小时)',
        yaxis_title='',
        font=dict(family="Arial, Microsoft YaHei", size=12),
        margin=dict(t=60, b=40, l=120, r=40),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        yaxis=dict(autorange="reversed")
    )
    
    return fig_to_base64(fig, 700, 500)


def generate_html_report(data: dict, modules: list, manual_data: dict = None) -> str:
    """生成自包含 HTML 报告（含图表）"""
    if manual_data is None:
        manual_data = {}

    meta = data.get('meta', {})
    eq = data.get('module2_equipment', {})
    srv = data.get('module3_service_overview', {})
    fault = data.get('module4_fault_analysis', {})
    maint = data.get('module5_maintenance', {})
    roi = data.get('module6_roi', {})
    summary = manual_data.get('summary', '')

    # 使用 Cytiva 现代仪表盘风格
    PRIMARY = CYTIVA_COLORS['primary']
    ORANGE = CYTIVA_COLORS['orange']
    DARK = CYTIVA_COLORS['dark']
    GRAY = CYTIVA_COLORS['gray']
    WHITE = CYTIVA_COLORS['white']
    BG = '#F6F6F6'
    CARD_BG = CYTIVA_COLORS['white']
    
    # 扩展色彩
    GREEN_LIGHT = '#E6F7EF'
    GREEN_SOFT = '#F0FAF6'
    ORANGE_LIGHT = '#FFF3E0'
    BLUE_LIGHT = '#E3F2FD'
    BLUE = '#419DFF'

    # 读取 Logo 并转为 base64
    logo_base64 = ''
    logo_path = r'E:\cytiva\aura项目\cytiva_logo.png'
    try:
        with open(logo_path, 'rb') as f:
            logo_base64 = base64.b64encode(f.read()).decode('utf-8')
    except Exception:
        pass

    # 生成图表
    equipment_chart = create_equipment_chart(eq.get('equipment_list', []))
    fault_chart = create_fault_chart(fault)
    maintenance_chart = create_maintenance_chart(maint)
    cost_chart = create_cost_chart(roi)
    year_trend_chart = create_year_trend_chart(srv)
    engineer_chart = create_engineer_chart(srv)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>AURA 服务报告 - {meta.get('customer_name', '')}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'Microsoft YaHei', sans-serif; 
            background: {BG}; 
            color: {DARK}; 
            line-height: 1.6; 
        }}
        .container {{ max-width: 1000px; margin: 0 auto; padding: 32px 24px; }}
        
        /* ═══ 头部 - 现代渐变风格 ═══ */
        .header {{ 
            background: linear-gradient(135deg, {PRIMARY} 0%, {CYTIVA_COLORS['dark_blue']} 100%); 
            color: {WHITE}; 
            padding: 48px 40px; 
            border-radius: 16px; 
            margin-bottom: 32px; 
            display: flex; 
            align-items: center; 
            gap: 24px; 
            box-shadow: 0 4px 20px rgba(0,136,111,0.2);
        }}
        .header-logo {{ max-height: 60px; filter: brightness(0) invert(1); }}
        .header-text {{ flex: 1; }}
        .header h1 {{ font-size: 28px; margin-bottom: 8px; color: {WHITE}; font-weight: 700; }}
        .header .subtitle {{ font-size: 16px; opacity: 0.9; color: {WHITE}; }}
        .header .meta {{ margin-top: 20px; font-size: 14px; opacity: 0.85; color: {WHITE}; }}
        .header .meta div {{ margin-bottom: 4px; }}
        
        /* ═══ 内容区块 - 现代卡片风格 ═══ */
        .section {{ 
            background: {CARD_BG}; 
            border-radius: 12px; 
            padding: 28px; 
            margin-bottom: 24px; 
            box-shadow: 0 2px 12px rgba(0,0,0,0.08);
            border: none;
            transition: all 0.2s ease;
        }}
        .section:hover {{
            box-shadow: 0 4px 20px rgba(0,0,0,0.12);
        }}
        .section-title {{ 
            color: {DARK}; 
            font-size: 20px; 
            margin-bottom: 20px; 
            padding-bottom: 12px; 
            border-bottom: 2px solid {GREEN_LIGHT};
            font-weight: 700;
        }}
        .section-title::before {{
            content: '';
            display: inline-block;
            width: 4px;
            height: 20px;
            background: {PRIMARY};
            border-radius: 2px;
            margin-right: 12px;
            vertical-align: middle;
        }}
        
        /* ═══ 指标卡片 - 现代仪表盘风格 ═══ */
        .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin: 20px 0; }}
        .metric {{ 
            background: {CARD_BG}; 
            padding: 20px; 
            border-radius: 12px; 
            text-align: center; 
            box-shadow: 0 2px 12px rgba(0,0,0,0.08);
            transition: all 0.2s ease;
        }}
        .metric:hover {{
            box-shadow: 0 4px 20px rgba(0,0,0,0.12);
            transform: translateY(-2px);
        }}
        .metric .value {{ font-size: 32px; font-weight: 700; color: {PRIMARY}; }}
        .metric .label {{ font-size: 13px; color: {GRAY}; margin-top: 6px; font-weight: 500; }}
        
        /* ═══ 表格 - 现代简洁风格 ═══ */
        table {{ width: 100%; border-collapse: separate; border-spacing: 0; margin: 16px 0; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
        th {{ background: {PRIMARY}; color: {WHITE}; padding: 14px 16px; text-align: left; font-size: 13px; font-weight: 600; }}
        td {{ padding: 12px 16px; border-bottom: 1px solid #f0f0f0; font-size: 13px; color: {DARK}; background: {CARD_BG}; }}
        tr:last-child td {{ border-bottom: none; }}
        tr:hover td {{ background: {GREEN_SOFT}; }}
        
        /* ═══ 徽章 ═══ */
        .badge {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; }}
        .badge-auto {{ background: #c8e6c9; color: #2e7d32; }}
        .badge-manual {{ background: #ffcdd2; color: #c62828; }}
        .badge-review {{ background: #fff3e0; color: #e65100; }}
        
        /* ═══ 高亮区块 ═══ */
        .highlight {{ 
            background: {GREEN_SOFT}; 
            padding: 16px 20px; 
            border-radius: 12px; 
            border-left: 4px solid {PRIMARY}; 
            margin: 16px 0; 
        }}
        .highlight-orange {{
            background: {ORANGE_LIGHT};
            padding: 16px 20px; 
            border-radius: 12px; 
            border-left: 4px solid {ORANGE}; 
            margin: 16px 0;
        }}
        .summary-content {{ white-space: pre-wrap; line-height: 1.8; color: {DARK}; }}
        
        /* ═══ 图表容器 ═══ */
        .chart-container {{ 
            text-align: center; 
            margin: 24px 0; 
            padding: 20px;
            background: {BG};
            border-radius: 12px;
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.04);
        }}
        .chart-container img {{ 
            max-width: 100%; 
            height: auto; 
            border-radius: 8px;
        }}
        
        /* ═══ 页脚 ═══ */
        .footer {{ 
            text-align: center; 
            padding: 24px; 
            color: {GRAY}; 
            font-size: 12px; 
            border-top: 1px solid rgba(0,0,0,0.06);
            margin-top: 40px;
        }}
        
        @media print {{
            .container {{ max-width: 100%; padding: 16px; }}
            .section {{ break-inside: avoid; box-shadow: none; border: 1px solid #eee; }}
            .chart-container {{ break-inside: avoid; }}
            .header {{ box-shadow: none; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            {'<img src="data:image/png;base64,' + logo_base64 + '" alt="Cytiva" class="header-logo">' if logo_base64 else ''}
            <div class="header-text">
                <h1>Cytiva 服务报告</h1>
                <div class="subtitle">AURA 智能客户服务档案</div>
                <div class="meta">
                    <div>客户：{meta.get('customer_name', '')}</div>
                    <div>合同：{meta.get('contract_id', '')}</div>
                    <div>时间：{meta.get('start_date', '')} 至 {meta.get('end_date', '')}</div>
                    <div>生成：{datetime.now().strftime('%Y-%m-%d %H:%M')}</div>
                </div>
            </div>
        </div>
"""

    # 模块1: 服务介绍
    if '模块1: 服务介绍' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块1: 服务介绍</h2>
            <p>本报告基于 Cytiva OptiRun™ 360° 服务解决方案生成，涵盖设备全生命周期服务数据。</p>
            <div class="highlight">
                <strong>服务框架：</strong>OptiRun™ EssentialCare / ExtendedCare / ExpertCare / FullCare
            </div>
        </div>
"""

    # 模块2: 设备清单
    if '模块2: 设备清单' in modules:
        equipment_list = eq.get('equipment_list', [])
        html += f"""
        <div class="section">
            <h2 class="section-title">模块2: 设备清单</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{len(equipment_list)}</div>
                    <div class="label">设备总数</div>
                </div>
                <div class="metric">
                    <div class="value">{eq.get('high_age_count', 0)}</div>
                    <div class="label">高龄设备</div>
                </div>
            </div>
"""
        if equipment_chart:
            html += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{equipment_chart}" alt="设备分布图">
            </div>
"""
        if equipment_list:
            html += """
            <table>
                <tr><th>设备名称</th><th>产品线</th><th>序列号</th><th>安装日期</th></tr>
"""
            for eq_item in equipment_list[:20]:
                html += f"""
                <tr>
                    <td>{eq_item.get('name', '')}</td>
                    <td>{eq_item.get('product_line', '')}</td>
                    <td>{eq_item.get('serial_number', '')}</td>
                    <td>{eq_item.get('install_date', '')}</td>
                </tr>
"""
            html += "</table>"
        html += "</div>"

    # 模块3: 服务总览
    if '模块3: 服务总览' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块3: 服务总览</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{srv.get('total_work_orders', 0)}</div>
                    <div class="label">总工单数</div>
                </div>
                <div class="metric">
                    <div class="value">{srv.get('total_visits', 0)}</div>
                    <div class="label">上门次数</div>
                </div>
                <div class="metric">
                    <div class="value">{srv.get('total_hours', 0):.1f}h</div>
                    <div class="label">总服务时长</div>
                </div>
                <div class="metric">
                    <div class="value">¥{srv.get('total_cost', 0):,.0f}</div>
                    <div class="label">总成本</div>
                </div>
            </div>
"""
        if year_trend_chart:
            html += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{year_trend_chart}" alt="年度趋势图">
            </div>
"""
        if engineer_chart:
            html += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{engineer_chart}" alt="工程师服务图">
            </div>
"""
        html += "</div>"

    # 模块4: 故障分析
    if '模块4: 故障分析' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块4: 故障分析</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{fault.get('total_faults', 0)}</div>
                    <div class="label">故障总数</div>
                </div>
                <div class="metric">
                    <div class="value">{fault.get('repair_count', 0)}</div>
                    <div class="label">维修次数</div>
                </div>
            </div>
"""
        if fault_chart:
            html += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{fault_chart}" alt="故障分布图">
            </div>
"""
        # AI 生成的故障分析
        ai_fault = manual_data.get('ai_fault_analysis', '')
        if ai_fault:
            html += f"""
            <div class="highlight">
                <strong>AI 分析：</strong>{ai_fault}
            </div>
"""
        html += "</div>"

    # 模块5: 维护保养
    if '模块5: 维护保养' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块5: 维护保养</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{maint.get('pm_count', 0)}</div>
                    <div class="label">保养次数</div>
                </div>
                <div class="metric">
                    <div class="value">¥{maint.get('pm_parts_cost', 0):,.0f}</div>
                    <div class="label">保养配件成本</div>
                </div>
            </div>
"""
        if maintenance_chart:
            html += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{maintenance_chart}" alt="保养趋势图">
            </div>
"""
        # AI 生成的维护建议
        ai_maintenance = manual_data.get('ai_maintenance_advice', '')
        if ai_maintenance:
            html += f"""
            <div class="highlight">
                <strong>AI 建议：</strong>{ai_maintenance}
            </div>
"""
        html += "</div>"

    # 模块6: ROI
    if '模块6: ROI' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块6: 投资回报分析</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">¥{roi.get('total_investment', {}).get('total', 0):,.0f}</div>
                    <div class="label">总投入</div>
                </div>
                <div class="metric">
                    <div class="value">¥{roi.get('parts_summary', {}).get('repair_parts', 0):,.0f}</div>
                    <div class="label">维修配件</div>
                </div>
                <div class="metric">
                    <div class="value">¥{roi.get('parts_summary', {}).get('pm_parts', 0):,.0f}</div>
                    <div class="label">保养配件</div>
                </div>
            </div>
"""
        if cost_chart:
            html += f"""
            <div class="chart-container">
                <img src="data:image/png;base64,{cost_chart}" alt="成本分析图">
            </div>
"""
        html += "</div>"

    # 模块7: 总结
    if '模块7: 总结' in modules:
        summary_text = manual_data.get('summary', '（待填写）')
        html += f"""
        <div class="section">
            <h2 class="section-title">模块7: 服务亮点总结</h2>
            <div class="summary-content">{summary_text}</div>
        </div>
"""

    html += """
        <div class="footer">
            AURA — 智能客户服务档案生成系统 | Cytiva Service Report
        </div>
    </div>
</body>
</html>"""

    return html
