"""
AURA 报告生成模块 v1.1
支持 PDF、PPT、HTML 格式导出
更新：集成 Cytiva 品牌色
"""

import io
import json
from datetime import datetime

import pandas as pd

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


def generate_html_report(data: dict, modules: list, manual_data: dict = None) -> str:
    """生成自包含 HTML 报告"""
    import base64
    if manual_data is None:
        manual_data = {}

    meta = data.get('meta', {})
    eq = data.get('module2_equipment', {})
    srv = data.get('module3_service_overview', {})
    fault = data.get('module4_fault_analysis', {})
    maint = data.get('module5_maintenance', {})
    roi = data.get('module6_roi', {})
    summary = manual_data.get('summary', '')

    # 使用 Cytiva 品牌色
    PRIMARY = CYTIVA_COLORS['primary']
    ORANGE = CYTIVA_COLORS['orange']
    DARK = CYTIVA_COLORS['dark']
    GRAY = CYTIVA_COLORS['gray']
    WHITE = CYTIVA_COLORS['white']
    BG = '#F5F7FA'
    CARD_BG = CYTIVA_COLORS['white']

    # 读取 Logo 并转为 base64
    logo_base64 = ''
    logo_path = r'E:\cytiva\aura项目\cytiva_logo.png'
    try:
        with open(logo_path, 'rb') as f:
            logo_base64 = base64.b64encode(f.read()).decode('utf-8')
    except Exception:
        pass

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>AURA 服务报告 - {meta.get('customer_name', '')}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: Arial, "Microsoft YaHei", sans-serif; background: {BG}; color: {DARK}; line-height: 1.6; }}
        .container {{ max-width: 1000px; margin: 0 auto; padding: 20px; }}
        
        /* ═══ 头部 - Cytiva Green ═══ */
        .header {{ 
            background: {PRIMARY}; 
            color: {WHITE}; 
            padding: 40px 30px; 
            border-radius: 8px; 
            margin-bottom: 24px; 
            display: flex; 
            align-items: center; 
            gap: 20px; 
        }}
        .header-logo {{ max-height: 60px; }}
        .header-text {{ flex: 1; }}
        .header h1 {{ font-size: 28px; margin-bottom: 8px; color: {WHITE}; }}
        .header .subtitle {{ font-size: 16px; opacity: 0.9; color: {WHITE}; }}
        .header .meta {{ margin-top: 16px; font-size: 14px; opacity: 0.8; color: {WHITE}; }}
        
        /* ═══ 内容区块 ═══ */
        .section {{ 
            background: {CARD_BG}; 
            border-radius: 8px; 
            padding: 24px; 
            margin-bottom: 20px; 
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            border-left: 4px solid {PRIMARY};
        }}
        .section-title {{ 
            color: {DARK}; 
            font-size: 20px; 
            margin-bottom: 16px; 
            padding-bottom: 8px; 
            border-bottom: 2px solid {PRIMARY}; 
        }}
        
        /* ═══ 指标卡片 ═══ */
        .metrics {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin: 16px 0; }}
        .metric {{ 
            background: {BG}; 
            padding: 16px; 
            border-radius: 6px; 
            text-align: center; 
            border-left: 4px solid {PRIMARY}; 
        }}
        .metric .value {{ font-size: 28px; font-weight: bold; color: {PRIMARY}; }}
        .metric .label {{ font-size: 13px; color: {GRAY}; margin-top: 4px; }}
        
        /* ═══ 表格 ═══ */
        table {{ width: 100%; border-collapse: collapse; margin: 12px 0; }}
        th {{ background: {PRIMARY}; color: {WHITE}; padding: 10px 12px; text-align: left; font-size: 13px; }}
        td {{ padding: 8px 12px; border-bottom: 1px solid #eee; font-size: 13px; color: {DARK}; }}
        tr:hover td {{ background: #f5f5f5; }}
        
        /* ═══ 徽章 ═══ */
        .badge {{ display: inline-block; padding: 2px 10px; border-radius: 12px; font-size: 12px; font-weight: 600; }}
        .badge-auto {{ background: #c8e6c9; color: #2e7d32; }}
        .badge-manual {{ background: #ffcdd2; color: #c62828; }}
        .badge-review {{ background: #fff3e0; color: #e65100; }}
        
        /* ═══ 高亮区块 - 橙色强调 ═══ */
        .highlight {{ 
            background: #FFF3E0; 
            padding: 12px 16px; 
            border-radius: 6px; 
            border-left: 4px solid {ORANGE}; 
            margin: 12px 0; 
        }}
        .summary-content {{ white-space: pre-wrap; line-height: 1.8; color: {DARK}; }}
        
        /* ═══ 页脚 ═══ */
        .footer {{ 
            text-align: center; 
            padding: 20px; 
            color: {GRAY}; 
            font-size: 12px; 
            border-top: 2px solid {PRIMARY};
            margin-top: 30px;
        }}
        
        @media print {{
            .container {{ max-width: 100%; }}
            .section {{ break-inside: avoid; }}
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
                    客户：{meta.get('customer_name', '')} | 
                    生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')} | 
                    数据范围：{meta.get('date_range', {}).get('start', '')} ~ {meta.get('date_range', {}).get('end', '')}
                </div>
            </div>
        </div>
"""

    # 模块1: 服务介绍
    if '模块1: 服务介绍' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块1: 服务介绍</h2>
            <p>Cytiva 为 <strong>{meta.get('customer_name', '')}</strong> 提供全面的设备维保服务，覆盖设备全生命周期。</p>
            <div class="highlight">
                <strong>OptiRun™ 服务解决方案：</strong>360°全方位服务解决方案，确保生命科学研究、开发和生物制造设备始终处于最佳运行状态。
            </div>
            <p><strong>服务类型：</strong></p>
            <ul>
                <li><strong>EssentialCare</strong> — 主动预防仪器故障，减少非计划停机时间</li>
                <li><strong>FullCare</strong> — 全保套餐，包括年度预防性维护、人工、差旅和备件</li>
                <li><strong>ExpertCare</strong> — 延长服务覆盖范围，包括年度PM和优先响应</li>
                <li><strong>SiteCare</strong> — 保护现场所有 Cytiva 设备，加速响应时间</li>
            </ul>
            <p>服务团队由 1300+ 名专家和工程师组成的全球网络支持，提供快速、高效的服务响应。</p>
        </div>
"""

    # 模块2: 设备清单
    if '模块2: 设备清单' in modules:
        eq_list = eq.get('equipment_list', [])
        html += f"""
        <div class="section">
            <h2 class="section-title">模块2: 设备清单</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{eq.get('total_devices', 0)}</div>
                    <div class="label">设备总数</div>
                </div>
                <div class="metric">
                    <div class="value">{eq.get('contract_coverage', {}).get('coverage_rate', '0%')}</div>
                    <div class="label">合同覆盖率</div>
                </div>
            </div>
            <table>
                <tr><th>设备型号</th><th>序列号</th><th>合同编号</th></tr>
"""
        for item in eq_list[:20]:
            html += f"                <tr><td>{item.get('ip_description', '')}</td><td>{item.get('installed_product', '')}</td><td>{item.get('contract', '')}</td></tr>\n"
        if len(eq_list) > 20:
            html += f"                <tr><td colspan='3'>... 共 {len(eq_list)} 台设备</td></tr>\n"
        html += "            </table>\n        </div>\n"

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
                    <div class="value">{srv.get('total_time_hours', 0)}</div>
                    <div class="label">总工时</div>
                </div>
                <div class="metric">
                    <div class="value">{fault.get('total_faults', 0)}</div>
                    <div class="label">维修工单</div>
                </div>
                <div class="metric">
                    <div class="value">{maint.get('total_pm_plans', 0)}</div>
                    <div class="label">保养工单</div>
                </div>
            </div>
        </div>
"""

    # 模块4: 故障分析
    if '模块4: 故障分析' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块4: 故障分析</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{fault.get('total_faults', 0)}</div>
                    <div class="label">故障工单</div>
                </div>
                <div class="metric">
                    <div class="value">{fault.get('fault_devices', 0)}</div>
                    <div class="label">故障设备</div>
                </div>
                <div class="metric">
                    <div class="value">{fault.get('fault_device_ratio', '0%')}</div>
                    <div class="label">故障设备占比</div>
                </div>
            </div>
"""
        # 故障类型分布
        ft_dist = fault.get('fault_type_distribution', {})
        if ft_dist:
            html += "            <table><tr><th>故障类型</th><th>数量</th></tr>\n"
            for k, v in sorted(ft_dist.items(), key=lambda x: -x[1]):
                html += f"            <tr><td>{k}</td><td>{v}</td></tr>\n"
            html += "            </table>\n"

        # AI 生成的故障分析
        ai_fault = manual_data.get('ai_fault_analysis', '')
        if ai_fault:
            html += f"            <div class='highlight'><strong>AI 分析：</strong><br>{ai_fault}</div>\n"

        html += "        </div>\n"

    # 模块5: 维护保养
    if '模块5: 维护保养' in modules:
        html += f"""
        <div class="section">
            <h2 class="section-title">模块5: 维护保养</h2>
            <div class="metrics">
                <div class="metric">
                    <div class="value">{maint.get('total_pm_plans', 0)}</div>
                    <div class="label">保养工单</div>
                </div>
                <div class="metric">
                    <div class="value">¥{maint.get('parts_cost', 0):,.0f}</div>
                    <div class="label">配件投入</div>
                </div>
                <div class="metric">
                    <div class="value">{maint.get('labor_hours', 0)}</div>
                    <div class="label">工时投入</div>
                </div>
            </div>
"""
        # AI 生成的维保建议
        ai_maint = manual_data.get('ai_maintenance_advice', '')
        if ai_maint:
            html += f"            <div class='highlight'><strong>AI 维保建议：</strong><br>{ai_maint}</div>\n"

        html += "        </div>\n"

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
        </div>
"""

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


def generate_pdf_report(data: dict, modules: list, manual_data: dict = None) -> bytes:
    """生成 PDF 报告（通过 WeasyPrint）"""
    try:
        from weasyprint import HTML
        html_content = generate_html_report(data, modules, manual_data)
        return HTML(string=html_content).write_pdf()
    except Exception as e:
        # WeasyPrint 不可用时，抛出异常提示替代方案
        raise RuntimeError(f"PDF 生成需要 GTK+ 库。请使用 HTML 格式，然后在浏览器中打印为 PDF (Ctrl+P)。原始错误: {e}")


def generate_ppt_report(data: dict, modules: list, manual_data: dict = None) -> bytes:
    """生成 PPT 报告"""
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN

    if manual_data is None:
        manual_data = {}

    meta = data.get('meta', {})
    eq = data.get('module2_equipment', {})
    srv = data.get('module3_service_overview', {})
    fault = data.get('module4_fault_analysis', {})
    maint = data.get('module5_maintenance', {})
    roi = data.get('module6_roi', {})

    # 使用 Cytiva 品牌色（基于 Cytiva VI 品牌视觉识别规范）
    PRIMARY = RGBColor(0x00, 0xB8, 0x6F)   # Cytiva Green
    DARK = RGBColor(0x1B, 0x1B, 0x1B)      # Cytiva Gray
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)      # White
    ORANGE = RGBColor(0xFF, 0x59, 0x00)     # Cytiva Orange

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    def add_title_slide(title, subtitle=""):
        slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = PRIMARY

        # 添加 Cytiva Logo
        logo_path = r"E:\cytiva\aura项目\cytiva_logo.png"
        try:
            slide.shapes.add_picture(logo_path, Inches(0.5), Inches(0.3), height=Inches(0.8))
        except Exception:
            pass  # Logo 文件不存在时跳过

        txBox = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(1.5))
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(36)
        p.font.color.rgb = WHITE
        p.font.bold = True
        p.alignment = PP_ALIGN.CENTER

        if subtitle:
            p2 = tf.add_paragraph()
            p2.text = subtitle
            p2.font.size = Pt(18)
            p2.font.color.rgb = WHITE
            p2.alignment = PP_ALIGN.CENTER

    def add_content_slide(title, content_lines):
        slide = prs.slides.add_slide(prs.slide_layouts[6])

        # Title bar
        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(24)
        p.font.color.rgb = PRIMARY
        p.font.bold = True

        # Content
        content_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.3), Inches(12), Inches(5.5))
        tf = content_box.text_frame
        tf.word_wrap = True

        for line in content_lines:
            p = tf.add_paragraph()
            p.text = line
            p.font.size = Pt(14)
            p.space_after = Pt(8)

    def add_metrics_slide(title, metrics_dict):
        slide = prs.slides.add_slide(prs.slide_layouts[6])

        title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.8))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(24)
        p.font.color.rgb = PRIMARY
        p.font.bold = True

        x_start = 0.5
        y_start = 1.5
        width = 2.8
        height = 1.8
        gap = 0.3

        for i, (label, value) in enumerate(metrics_dict.items()):
            col = i % 4
            row = i // 4
            x = x_start + col * (width + gap)
            y = y_start + row * (height + gap)

            box = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(width), Inches(height))  # Rectangle
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(0xF0, 0xF4, 0xF8)
            box.line.fill.background()

            tf = box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = str(value)
            p.font.size = Pt(28)
            p.font.color.rgb = PRIMARY
            p.font.bold = True
            p.alignment = PP_ALIGN.CENTER

            p2 = tf.add_paragraph()
            p2.text = label
            p2.font.size = Pt(12)
            p2.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
            p2.alignment = PP_ALIGN.CENTER

    # 生成 PPT 内容
    add_title_slide(
        f"Cytiva 服务报告",
        f"{meta.get('customer_name', '')} | {datetime.now().strftime('%Y-%m-%d')}"
    )

    if '模块1: 服务介绍' in modules:
        add_content_slide("模块1: 服务介绍", [
            f"客户：{meta.get('customer_name', '')}",
            "服务类型：EssentialCare / FullCare / SiteCare",
            "OptiRun™ 服务解决方案 —— 360°全方位服务",
            "通过经验丰富的服务工程师，最大限度地提高资产生产率",
            "服务团队由专业工程师组成，提供预防性维护、故障维修、远程支持等全方位服务"
        ])

    if '模块2: 设备清单' in modules:
        add_metrics_slide("模块2: 设备清单", {
            "设备总数": eq.get('total_devices', 0),
            "合同覆盖率": eq.get('contract_coverage', {}).get('coverage_rate', '0%'),
        })

    if '模块3: 服务总览' in modules:
        add_metrics_slide("模块3: 服务总览", {
            "总工单数": srv.get('total_work_orders', 0),
            "总工时": f"{srv.get('total_time_hours', 0)}h",
            "维修工单": fault.get('total_faults', 0),
            "保养工单": maint.get('total_pm_plans', 0),
        })

    if '模块4: 故障分析' in modules:
        add_metrics_slide("模块4: 故障分析", {
            "故障工单": fault.get('total_faults', 0),
            "故障设备": fault.get('fault_devices', 0),
            "故障设备占比": fault.get('fault_device_ratio', '0%'),
        })

    if '模块5: 维护保养' in modules:
        add_metrics_slide("模块5: 维护保养", {
            "保养工单": maint.get('total_pm_plans', 0),
            "配件投入": f"¥{maint.get('parts_cost', 0):,.0f}",
            "工时投入": f"{maint.get('labor_hours', 0)}h",
        })

    if '模块6: ROI' in modules:
        add_metrics_slide("模块6: 投资回报分析", {
            "总投入": f"¥{roi.get('total_investment', {}).get('total', 0):,.0f}",
            "维修配件": f"¥{roi.get('parts_summary', {}).get('repair_parts', 0):,.0f}",
            "保养配件": f"¥{roi.get('parts_summary', {}).get('pm_parts', 0):,.0f}",
        })

    if '模块7: 总结' in modules:
        summary_text = manual_data.get('summary', '（待填写）')
        lines = summary_text.split('\n')[:10]
        add_content_slide("模块7: 服务亮点总结", lines)

    # 输出到 BytesIO
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.getvalue()
