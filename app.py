"""
AURA — 智能客户服务档案生成系统 v2.2
优化：Cytiva 品牌规范、简化导出为 HTML
"""

import streamlit as st
import json
import os
import io
import base64
from datetime import datetime

import pandas as pd
import plotly.express as px

from data_engine import AURADataEngine
from report_generator_v3 import generate_html_report

# ═══ 品牌色系统（参考截图分析） ═══
# 截图分析结果：
# 背景色: #f5f7fa / #f6f6f6 (浅灰)
# 文字色: #1b1b1b / #18181b (深灰/黑)
# 强调色: #83c9ff / #0068c9 (明亮蓝)
# 图表色: #ffabab (浅红), #83c9ff (浅蓝), #daecdb (浅绿)
# 边框色: #e0e0e1, #c9cbcd (灰色)

CYTIVA_GREEN = '#00886F'
CYTIVA_DARK = '#18181B'
CYTIVA_LOGO_PATH = r'E:\cytiva\Cytiva Logo-horizontal\png\cytiva_logo_hz_color_pos_rgb.png'

# 扩展色彩系统 - 基于参考截图
CYTIVA_COLORS = {
    'green': '#00886F',
    'green_light': '#E6F7EF',
    'green_dark': '#006B57',
    'blue': '#0068C9',        # 参考截图中的明亮蓝
    'blue_light': '#83C9FF',  # 参考截图中的浅蓝
    'blue_soft': '#E3F2FD',
    'orange': '#FF5900',
    'orange_light': '#FFF3E0',
    'red_light': '#FFABAB',   # 参考截图中的浅红
    'gray': '#18181B',
    'gray_light': '#666666',
    'gray_border': '#E0E0E1', # 参考截图中的边框色
    'bg': '#F5F7FA',          # 参考截图中的背景色
    'white': '#FFFFFF',
}

# 读取 Logo base64
def get_logo_base64():
    try:
        with open(CYTIVA_LOGO_PATH, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')
    except Exception:
        return ''

st.set_page_config(
    page_title="AURA — Cytiva 智能客户服务档案",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Cytiva 现代仪表盘风格 CSS
logo_b64 = get_logo_base64()
logo_html = f'<img src="data:image/png;base64,{logo_b64}" style="height:40px;margin-right:12px;" />' if logo_b64 else ''

st.markdown(f"""
<style>
    /* ═══ 现代仪表盘色彩系统（基于参考截图） ═══ */
    :root {{
        /* 主色调 - 基于截图分析 */
        --primary: #00886F;
        --primary-dark: #006B57;
        --primary-light: #E6F7EF;
        --primary-soft: #F0FAF6;
        
        /* 强调色 - 截图中的蓝色系 */
        --accent-blue: #0068C9;
        --accent-blue-light: #83C9FF;
        --accent-orange: #FF5900;
        --accent-red-light: #FFABAB;
        
        /* 中性色 - 截图中的灰色系 */
        --text-primary: #18181B;
        --text-secondary: #666666;
        --text-muted: #999999;
        --bg-main: #F5F7FA;
        --bg-card: #FFFFFF;
        --border-color: #E0E0E1;
        --border-light: #F0F0F0;
        
        /* 阴影 - 截图中的轻微阴影 */
        --shadow-sm: 0 1px 3px rgba(0,0,0,0.08);
        --shadow-md: 0 4px 12px rgba(0,0,0,0.1);
        --shadow-lg: 0 8px 24px rgba(0,0,0,0.12);
        
        /* 圆角 - 戟图中的圆润风格 */
        --radius-sm: 6px;
        --radius-md: 10px;
        --radius-lg: 14px;
        --radius-xl: 20px;
        
        /* 间距 */
        --spacing-xs: 4px;
        --spacing-sm: 8px;
        --spacing-md: 16px;
        --spacing-lg: 24px;
        --spacing-xl: 32px;
    }}
    
    /* ═══ 全局样式 ═══ */
    .stApp {{ 
        background-color: var(--bg-main) !important;
        color: var(--text-primary) !important;
    }}
    .main .block-container {{ 
        max-width: 1200px; 
        padding: var(--spacing-xl) var(--spacing-lg);
        color: var(--text-primary);
    }}
    
    /* ═══ 文字层级 ═══ */
    h1, h2, h3, h4, h5, h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {{
        color: var(--text-primary) !important;
        font-weight: 700;
        letter-spacing: -0.02em;
    }}
    .stMarkdown h1 {{ font-size: 1.875rem; margin-bottom: var(--spacing-lg); }}
    .stMarkdown h2 {{ font-size: 1.5rem; margin-bottom: var(--spacing-md); }}
    .stMarkdown h3 {{ font-size: 1.25rem; margin-bottom: var(--spacing-sm); }}
    
    p, li, span, label,
    .stMarkdown p, .stMarkdown li, .stMarkdown span,
    .stText, .stCaption {{
        color: var(--text-primary) !important;
        line-height: 1.6;
    }}
    
    /* ═══ 模块标题卡片 ═══ */
    .module-header {{ 
        background: var(--bg-card);
        border-left: 4px solid var(--primary); 
        padding: var(--spacing-md) var(--spacing-lg); 
        margin-bottom: var(--spacing-lg); 
        border-radius: 0 var(--radius-md) var(--radius-md) 0;
        box-shadow: var(--shadow-sm);
    }}
    .module-header h2 {{ 
        color: var(--text-primary) !important;
        margin: 0;
        font-size: 1.25rem;
        font-weight: 600;
    }}
    
    /* ═══ 状态徽章 ═══ */
    .status-badge {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: var(--radius-xl);
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.02em;
    }}
    .badge-auto {{ background: #c8e6c9; color: #2e7d32; }}
    .badge-review {{ background: #fff3e0; color: #e65100; }}
    .badge-manual {{ background: #ffcdd2; color: #c62828; }}
    .badge-fixed {{ background: #e3f2fd; color: #1565c0; }}
    
    /* ═══ 侧边栏 ═══ */
    [data-testid="stSidebar"] {{
        background-color: var(--bg-card) !important;
        border-right: 1px solid var(--border-color);
        padding-top: var(--spacing-md);
    }}
    [data-testid="stSidebar"] .stMarkdown,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stCheckbox label {{
        color: var(--text-primary) !important;
    }}
    
    /* ═══ 按钮 - 圆润现代风格 ═══ */
    .stButton > button,
    .stDownloadButton > button,
    button[kind="secondary"] {{
        background-color: var(--primary) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: var(--radius-md);
        padding: 10px 24px;
        font-weight: 600;
        font-size: 14px;
        transition: all 0.2s ease;
        box-shadow: 0 2px 8px rgba(0,136,111,0.25);
    }}
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    button[kind="secondary"]:hover {{
        background-color: var(--primary-dark) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 12px rgba(0,136,111,0.35);
        transform: translateY(-1px);
    }}
    
    /* ═══ 输入框 ═══ */
    .stSelectbox label, .stTextInput label, .stTextArea label, .stDateInput label,
    .stNumberInput label, .stSlider label {{
        color: var(--text-primary) !important;
        font-weight: 500;
        font-size: 14px;
    }}
    
    /* ═══ Expander ═══ */
    .streamlit-expanderHeader {{
        background-color: var(--primary-soft);
        color: var(--text-primary) !important;
        border-radius: var(--radius-md);
        font-weight: 600;
        padding: var(--spacing-sm) var(--spacing-md);
        border: 1px solid rgba(0,136,111,0.1);
    }}
    .streamlit-expanderContent {{
        background: var(--bg-card);
        border-radius: 0 0 var(--radius-md) var(--radius-md);
        padding: var(--spacing-md);
        box-shadow: var(--shadow-sm);
    }}
    
    /* ═══ 分割线 ═══ */
    hr {{
        border-color: var(--border-color) !important;
        margin: var(--spacing-lg) 0;
    }}
    
    /* ═══ 提示框 ═══ */
    .stAlert {{
        color: var(--text-primary) !important;
        border-radius: var(--radius-md);
    }}
    
    /* ═══ 指标卡片 - 参考截图中的现代卡片风格 ═══ */
    [data-testid="stMetric"] {{
        background-color: var(--bg-card);
        padding: var(--spacing-md) var(--spacing-lg);
        border-radius: var(--radius-md);
        border: 1px solid var(--border-light);
        box-shadow: var(--shadow-sm);
        transition: all 0.2s ease;
    }}
    [data-testid="stMetric"]:hover {{
        box-shadow: var(--shadow-md);
        transform: translateY(-2px);
    }}
    [data-testid="stMetric"] label {{
        color: var(--text-secondary) !important;
        font-size: 13px;
        font-weight: 500;
    }}
    [data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: var(--primary) !important;
        font-size: 28px;
        font-weight: 700;
    }}
    
    /* ═══ 数据表格 - 参考截图中的简洁表格 ═══ */
    .stDataFrame {{
        border-radius: var(--radius-md);
        overflow: hidden;
        box-shadow: var(--shadow-sm);
        border: 1px solid var(--border-color);
    }}
    
    /* ═══ 图表容器 ═══ */
    .stPlotlyChart {{
        background: var(--bg-card);
        border-radius: var(--radius-md);
        padding: var(--spacing-md);
        box-shadow: var(--shadow-sm);
        border: 1px solid var(--border-light);
    }}
    
    /* ═══ Tab 标签 ═══ */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 2px;
        background: var(--bg-main);
        border-radius: var(--radius-md);
        padding: 4px;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: var(--radius-sm);
        padding: 8px 16px;
        font-weight: 500;
    }}
    .stTabs [aria-selected="true"] {{
        background: var(--bg-card) !important;
        box-shadow: var(--shadow-sm);
    }}
    
    /* ═══ 表单提交按钮 ═══ */
    .stFormSubmitButton > button {{
        background-color: var(--primary) !important;
        color: var(--bg-card) !important;
        border-radius: var(--radius-md);
        font-weight: 600;
    }}
    
    /* ═══ 多列布局间距 ═══ */
    [data-testid="stHorizontalBlock"] {{
        gap: var(--spacing-md);
    }}
    
    /* ═══ 复选框/单选框 ═══ */
    .stCheckbox > label,
    .stRadio > label {{
        color: var(--text-primary) !important;
    }}
</style>
""", unsafe_allow_html=True)


# ── Session State ──
def init_session_state():
    defaults = {
        'data': None, 'engine': None,
        'module_visibility': {f'module{i}': True for i in range(1, 8)},
        'manual_data': {},
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_session_state()


def show_badge(tag):
    badges = {
        'auto': '<span class="status-badge badge-auto">自动统计</span>',
        'review': '<span class="status-badge badge-review">人工审核</span>',
        'manual': '<span class="status-badge badge-manual">人工填写</span>',
        'fixed': '<span class="status-badge badge-fixed">固定模板</span>',
    }
    return badges.get(tag, '')


@st.cache_data
def load_excel(file_bytes):
    """缓存 Excel 解析结果"""
    temp_path = os.path.join(os.path.dirname(__file__), "temp_upload.xlsx")
    with open(temp_path, "wb") as f:
        f.write(file_bytes)
    engine = AURADataEngine(temp_path)
    return engine.run_all(), engine


# ── 侧边栏 ──
with st.sidebar:
    # Cytiva Logo
    if logo_b64:
        st.markdown(f'<div style="text-align:center;margin-bottom:16px;"><img src="data:image/png;base64,{logo_b64}" style="width:150px;" /></div>', unsafe_allow_html=True)
    st.markdown("## AURA")
    st.caption("AI-powered Service Report Automation")

    st.divider()
    st.markdown("### ⚙️ 模块配置")
    for key, label in [
        ('module1', '模块1: 服务介绍'), ('module2', '模块2: 设备清单'),
        ('module3', '模块3: 服务总览'), ('module4', '模块4: 故障分析'),
        ('module5', '模块5: 维护保养'), ('module6', '模块6: ROI'),
        ('module7', '模块7: 总结'),
    ]:
        st.session_state.module_visibility[key] = st.checkbox(
            label, value=st.session_state.module_visibility[key], key=f"vis_{key}"
        )

    st.divider()
    st.markdown("### 📅 时间范围")
    time_filter = st.selectbox(
        "统计时间范围", ["全部", "近1年", "近2年", "近3年", "近5年", "自定义"], key="time_filter"
    )
    if time_filter == "自定义":
        st.date_input("开始日期", key="start_date")
        st.date_input("结束日期", key="end_date")

    st.divider()
    page = st.radio(
        "导航",
        ["📤 数据上传", "🏢 模块1: 服务介绍", "📋 模块2: 设备清单", "📊 模块3: 服务总览",
         "🔧 模块4: 故障分析", "🛡️ 模块5: 维护保养", "💰 模块6: ROI", "📝 模块7: 总结",
         "✏️ 人工填写字段", "📄 生成报告"],
        label_visibility="collapsed",
    )

    if st.session_state.data:
        st.divider()
        meta = st.session_state.data['meta']
        st.caption(f"客户: {meta['customer_name']}")
        st.caption(f"数据: {meta['date_range']['start']} ~ {meta['date_range']['end']}")


# ═══════════════════════════════════════════
# 页面: 数据上传
# ═══════════════════════════════════════════
if page == "📤 数据上传":
    st.markdown('<div class="module-header"><h2>📤 数据上传</h2></div>', unsafe_allow_html=True)
    st.markdown("上传 SFDC 导出的 Excel 文件，系统将自动解析并统计数据。")

    uploaded = st.file_uploader("选择 SFDC Excel 文件", type=['xlsx'])

    if uploaded:
        try:
            with st.spinner("正在解析数据..."):
                result, engine = load_excel(uploaded.getvalue())
                st.session_state.engine = engine
                st.session_state.data = result

            st.success("✅ 数据解析完成！")
            meta = result['meta']
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("客户", meta['customer_name'])
            c2.metric("设备总数", result['module2_equipment']['total_devices'])
            c3.metric("总工单数", result['module3_service_overview']['total_work_orders'])
            c4.metric("总投入", f"¥{result['module6_roi']['total_investment']['total']:,.0f}")
            st.info(f"📋 共有 **{len(result['manual_fields'])}** 项数据需要人工填写或审核。")
        except ValueError as e:
            st.error(f"❌ 文件格式错误: {e}")
        except Exception as e:
            st.error(f"❌ 解析失败: {e}")


# ═══════════════════════════════════════════
# 模块1: 服务介绍
# ═══════════════════════════════════════════
elif page == "🏢 模块1: 服务介绍":
    st.markdown('<div class="module-header"><h2>🏢 模块1: 服务介绍</h2></div>', unsafe_allow_html=True)
    vis = st.session_state.module_visibility

    st.subheader("Cytiva 服务介绍")
    st.caption(f'{show_badge("fixed")} 固定内容，无动态数据 | 不可编辑，不可隐藏', unsafe_allow_html=True)

    service_intro = st.session_state.manual_data.get('service_intro', """**Cytiva**（前 GE Healthcare Life Sciences）是全球领先的生命科学仪器与服务提供商。

### 服务定位
为生命科学客户提供全生命周期的设备服务解决方案，确保设备稳定运行、生产连续性保障。

### 服务理念
以客户为中心，通过专业技术团队和标准化服务流程，为客户创造可量化的价值。

### 服务范围
- 设备安装调试与验收
- 预防性维护保养（PM）
- 故障维修与紧急响应
- 设备搬迁与改造升级
- 技术培训与咨询

### 核心能力
- 全国 50+ 专业工程师团队
- 原厂配件供应保障
- 标准化服务流程（SOP）
- 数字化服务平台支持
""")
    st.markdown(service_intro)

    if vis.get('module1', True):
        st.divider()
        st.subheader("Service Offering Portfolio")
        st.caption(f'{show_badge("fixed")} esscare / fullcare / sitecare 三档服务 | 可隐藏', unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        c1.markdown("#### esscare\n- 基础维保服务\n- 定期巡检\n- 远程技术支持\n- 标准响应时间")
        c2.markdown("#### fullcare\n- 全面维保服务\n- 预防性维护保养\n- 现场应急响应\n- 原厂配件保障")
        c3.markdown("#### sitecare\n- 驻场服务\n- 专属工程师团队\n- 定制化服务方案\n- 最快响应保障")

        st.divider()
        st.subheader("服务团队与资质介绍")
        st.caption(f'{show_badge("manual")} 可编辑 | 可隐藏', unsafe_allow_html=True)

        team_data = st.session_state.manual_data.get('team_data', {
            '技术优势': '团队资质、认证、技术能力、行业经验（待填写）',
            '仓储情况': '备件总金额、仓库分布、规模、管理模式（待填写）',
            '人员部署': '团队架构、人数、区域分布（待填写）',
        })

        with st.form("team_form"):
            tech = st.text_area("技术优势", value=team_data.get('技术优势', ''), height=100, key="m1_tech")
            wh = st.text_area("仓储情况", value=team_data.get('仓储情况', ''), height=100, key="m1_warehouse")
            dep = st.text_area("人员部署", value=team_data.get('人员部署', ''), height=100, key="m1_deploy")
            if st.form_submit_button("保存"):
                st.session_state.manual_data['team_data'] = {'技术优势': tech, '仓储情况': wh, '人员部署': dep}
                st.success("✅ 已保存")


# ═══════════════════════════════════════════
# 模块2: 设备清单
# ═══════════════════════════════════════════
elif page == "📋 模块2: 设备清单":
    st.markdown('<div class="module-header"><h2>📋 模块2: 设备清单</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        eq = st.session_state.data.get('module2_equipment', {})
        equipment_list = eq.get('equipment_list', [])

        c1, c2, c3 = st.columns(3)
        c1.metric("设备总数", eq.get('total_devices', 0))
        c2.metric("合同覆盖", f"{eq.get('contract_coverage', {}).get('covered', 0)}台")
        c3.metric("覆盖率", eq.get('contract_coverage', {}).get('coverage_rate', 'N/A'))

        st.subheader("设备资产全景")
        st.caption(f'{show_badge("auto")} + {show_badge("review")} | 不可隐藏', unsafe_allow_html=True)

        if equipment_list:
            equip_df = pd.DataFrame(equipment_list).rename(columns={
                'installed_product': '设备序列号', 'ip_description': '设备型号',
                'contract': '合同号', 'wo_count': '工单数',
                'install_date': '装机日期', 'production_line': '产线', 'department': '部门',
            })
            st.data_editor(equip_df, use_container_width=True, num_rows="dynamic", key="equip_editor")
        else:
            st.warning("⚠️ 未检测到设备数据。请确认 Excel 文件的 consumption 表中包含有效的设备信息。")

        type_dist = eq.get('type_distribution', {})
        if type_dist:
            type_df = pd.DataFrame([{'型号': k, '数量': v} for k, v in type_dist.items()])
            st.bar_chart(type_df.set_index('型号'))
        else:
            st.info("暂无设备型号分布数据。")

        st.divider()
        st.subheader("设备使用年限分布")
        st.caption(f'{show_badge("manual")} 按区间统计 | 可隐藏', unsafe_allow_html=True)

        age_data = st.session_state.manual_data.get('age_distribution', {})
        c1, c2, c3, c4 = st.columns(4)
        new_count = c1.number_input("新设备（<1年）", min_value=0, value=age_data.get('new', 0), key="age_new")
        y1_3 = c2.number_input("1-3年", min_value=0, value=age_data.get('1_3', 0), key="age_1_3")
        y3_5 = c3.number_input("3-5年", min_value=0, value=age_data.get('3_5', 0), key="age_3_5")
        y5_plus = c4.number_input("5年以上", min_value=0, value=age_data.get('5_plus', 0), key="age_5plus")

        total = new_count + y1_3 + y3_5 + y5_plus
        if total > 0:
            aging_ratio = (y3_5 + y5_plus) / total * 100
            st.metric("老龄化设备占比（3年+）", f"{aging_ratio:.1f}%")
            age_df = pd.DataFrame([
                {'年限': '新设备(<1年)', '数量': new_count}, {'年限': '1-3年', '数量': y1_3},
                {'年限': '3-5年', '数量': y3_5}, {'年限': '5年+', '数量': y5_plus},
            ])
            st.plotly_chart(px.pie(age_df, values='数量', names='年限', title='设备年限分布'), use_container_width=True)
            if aging_ratio > 50:
                st.warning(f"⚠️ 老龄化设备占比 {aging_ratio:.1f}%，建议关注设备升级计划。")

        st.divider()
        st.subheader("设备合同覆盖情况")
        st.caption(f'{show_badge("auto")} + {show_badge("review")} | 可隐藏', unsafe_allow_html=True)

        cd = st.session_state.manual_data.get('contract_detail', {})
        with st.form("contract_form"):
            c1, c2 = st.columns(2)
            ct = c1.text_input("合同类型", value=cd.get('type', 'Fullcare'), key="m2_ct")
            cs = c1.text_input("合同开始日期", value=cd.get('start', '2021-09'), key="m2_cs")
            ce = c2.text_input("合同结束日期", value=cd.get('end', '2025-08'), key="m2_ce")
            ad = c2.number_input("到期预警天数", min_value=0, value=cd.get('alert_days', 90), key="m2_ad")
            pos = st.text_area("POS设备清单", value=cd.get('pos_devices', ''), height=80, key="m2_pos")
            if st.form_submit_button("保存合同信息"):
                st.session_state.manual_data['contract_detail'] = {
                    'type': ct, 'start': cs, 'end': ce, 'alert_days': ad, 'pos_devices': pos
                }
                st.success("✅ 合同信息已保存")


# ═══════════════════════════════════════════
# 模块3: 服务总览
# ═══════════════════════════════════════════
elif page == "📊 模块3: 服务总览":
    st.markdown('<div class="module-header"><h2>📊 模块3: 服务总览</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        srv = st.session_state.data['module3_service_overview']

        c1, c2 = st.columns(2)
        c1.metric("总工单数", srv['total_work_orders'])
        c2.metric("总工时", f"{srv['total_time_hours']}h")

        st.subheader("工单分类统计")
        st.caption(f'{show_badge("auto")} | 可隐藏', unsafe_allow_html=True)

        type_df = pd.DataFrame(srv['type_stats'])
        c1, c2 = st.columns(2)
        c1.dataframe(type_df, use_container_width=True, hide_index=True)
        c2.plotly_chart(px.pie(type_df, values='count', names='type', title='工单类型分布'), use_container_width=True)

        st.subheader("近五年工单数量与类型变化趋势")
        st.caption(f'{show_badge("auto")} | 可隐藏 | 时间范围可选', unsafe_allow_html=True)

        trend_df = pd.DataFrame(srv['year_trend'])
        if not trend_df.empty and 'year' in trend_df.columns:
            trend_cols = [c for c in trend_df.columns if c in ['PM', 'Repair', 'total']]
            st.plotly_chart(px.bar(trend_df, x='year', y=trend_cols, title='年度工单趋势', barmode='group'), use_container_width=True)
            st.dataframe(trend_df, use_container_width=True, hide_index=True)

        st.subheader("客户 KPI 与全国对比")
        st.caption(f'{show_badge("manual")} + {show_badge("review")} | 可隐藏 | 数据可编辑', unsafe_allow_html=True)

        kpi = srv['kpi']
        with st.form("kpi_form"):
            c1, c2 = st.columns(2)
            ftf = c1.text_input("FTF (首次修复率)", value=kpi.get('ftf', ''), key="m3_ftf")
            dt = c1.text_input("Customer Downtime", value=kpi.get('customer_downtime', ''), key="m3_dt")
            rt = c1.text_input("Onsite Response Time", value=kpi.get('onsite_response_time', ''), key="m3_rt")
            sat = c2.text_input("客户满意度", value=kpi.get('customer_satisfaction', ''), key="m3_sat")
            sla = c2.text_input("within SLA", value=kpi.get('within_sla', ''), key="m3_sla")
            nat = c2.text_input("全国平均值（对比参考）", value=kpi.get('national_avg', ''), key="m3_nat")
            if st.form_submit_button("保存 KPI"):
                st.session_state.data['module3_service_overview']['kpi'] = {
                    'ftf': ftf, 'customer_downtime': dt, 'onsite_response_time': rt,
                    'customer_satisfaction': sat, 'within_sla': sla, 'national_avg': nat,
                }
                st.success("✅ KPI 数据已保存")


# ═══════════════════════════════════════════
# 模块4: 故障分析
# ═══════════════════════════════════════════
elif page == "🔧 模块4: 故障分析":
    st.markdown('<div class="module-header"><h2>🔧 模块4: 故障分析</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        fault = st.session_state.data['module4_fault_analysis']

        c1, c2, c3 = st.columns(3)
        c1.metric("故障工单", fault['total_faults'])
        c2.metric("故障设备", f"{fault['fault_devices']}台")
        c3.metric("故障设备占比", fault['fault_device_ratio'])

        st.subheader("历史故障分析")
        st.caption(f'{show_badge("auto")} | 可隐藏', unsafe_allow_html=True)

        device_fault_df = pd.DataFrame([{'设备序列号': k, '故障次数': v} for k, v in fault['fault_by_device'].items()])
        c1, c2 = st.columns(2)
        c1.dataframe(device_fault_df, use_container_width=True, hide_index=True)
        c2.plotly_chart(px.bar(device_fault_df, x='设备序列号', y='故障次数', title='故障分布'), use_container_width=True)

        st.subheader("故障次数与设备年限趋势分析")
        st.caption(f'{show_badge("auto")} + {show_badge("review")} | 可隐藏', unsafe_allow_html=True)

        year_fault_df = pd.DataFrame([{'年份': k, '故障次数': v} for k, v in fault['fault_by_year'].items()])
        if not year_fault_df.empty:
            st.plotly_chart(px.line(year_fault_df, x='年份', y='故障次数', title='故障年度趋势', markers=True), use_container_width=True)

        st.subheader("高频故障类型与根因分析")
        st.caption(f'{show_badge("auto")} + {show_badge("manual")} | 可隐藏', unsafe_allow_html=True)

        if fault['fault_type_distribution']:
            freq_df = pd.DataFrame([{'故障类型': k, '次数': v} for k, v in fault['fault_type_distribution'].items()])
            st.dataframe(freq_df, use_container_width=True, hide_index=True)

        st.markdown("**故障根因分析**（工程师手动录入）")
        root_data = st.session_state.manual_data.get('root_cause', [{'故障类型': '', '根因': '', '现象': '', '处理方式': '', '频次': '', '严重程度': ''}])
        edited_root = st.data_editor(pd.DataFrame(root_data), use_container_width=True, num_rows="dynamic", key="root_cause_editor",
            column_config={'根因': st.column_config.TextColumn(width="large"), '现象': st.column_config.TextColumn(width="large"), '处理方式': st.column_config.TextColumn(width="large")})
        if st.button("保存根因分析", key="save_root"):
            st.session_state.manual_data['root_cause'] = edited_root.to_dict('records')
            st.success("✅ 根因分析已保存")

        st.subheader("紧急和 Highlight Case")
        st.caption(f'{show_badge("auto")} + {show_badge("manual")} | 可隐藏', unsafe_allow_html=True)

        hl_data = st.session_state.manual_data.get('highlight_cases', [{'事件': '', '日期': '', '设备': '', '描述': '', '处理结果': '', '影响': ''}])
        edited_hl = st.data_editor(pd.DataFrame(hl_data), use_container_width=True, num_rows="dynamic", key="highlight_editor")
        if st.button("保存 Highlight Case", key="save_hl"):
            st.session_state.manual_data['highlight_cases'] = edited_hl.to_dict('records')
            st.success("✅ Highlight Case 已保存")

        # AI 故障分析
        st.divider()
        st.subheader("🤖 AI 故障分析")

        from llm_service import create_llm_service
        llm = create_llm_service()

        if llm is None:
            st.info("💡 LLM 服务未配置。请在 `.streamlit/secrets.toml` 中配置 LLM_API_KEY。")
        else:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🚀 AI 生成故障分析", type="primary", use_container_width=True, key="m4_ai_gen"):
                    with st.spinner("AI 正在分析故障数据..."):
                        try:
                            ai_fault = llm.generate_fault_analysis(fault)
                            st.session_state.manual_data['ai_fault_analysis_draft'] = ai_fault
                            st.success("✅ AI 故障分析生成完成！请在下方审核并保存。")
                        except Exception as e:
                            st.error(f"❌ AI 生成失败: {str(e)}")
            with c2:
                if st.button("🔄 重新生成", use_container_width=True, key="m4_ai_regenerate"):
                    with st.spinner("AI 正在重新分析..."):
                        try:
                            ai_fault = llm.generate_fault_analysis(fault)
                            st.session_state.manual_data['ai_fault_analysis_draft'] = ai_fault
                            st.success("✅ AI 故障分析已更新！请在下方审核并保存。")
                        except Exception as e:
                            st.error(f"❌ AI 生成失败: {str(e)}")

            # 人工审核、编辑、保存
            ai_draft = st.session_state.manual_data.get('ai_fault_analysis_draft', '')
            if ai_draft:
                st.markdown("**AI 分析结果（可编辑）：**")
                edited_ai_fault = st.text_area(
                    "编辑 AI 故障分析",
                    value=ai_draft,
                    height=200,
                    key="m4_ai_edit",
                    help="AI 生成的内容仅供参考，请根据实际情况修改后保存"
                )
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("💾 保存故障分析", type="primary", use_container_width=True, key="m4_ai_save"):
                        st.session_state.manual_data['ai_fault_analysis'] = edited_ai_fault
                        st.success("✅ 故障分析已保存！")
                with c2:
                    if st.button("↩️ 恢复原内容", use_container_width=True, key="m4_ai_restore"):
                        original = st.session_state.manual_data.get('ai_fault_analysis', '')
                        st.session_state.manual_data['ai_fault_analysis_draft'] = original
                        st.rerun()

            # 显示已保存的内容
            saved_fault = st.session_state.manual_data.get('ai_fault_analysis', '')
            if saved_fault and not ai_draft:
                st.markdown("**已保存的故障分析：**")
                st.markdown(saved_fault)


# ═══════════════════════════════════════════
# 模块5: 维护保养
# ═══════════════════════════════════════════
elif page == "🛡️ 模块5: 维护保养":
    st.markdown('<div class="module-header"><h2>🛡️ 模块5: 维护保养</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        maint = st.session_state.data['module5_maintenance']

        c1, c2, c3 = st.columns(3)
        c1.metric("PM工单数", maint['total_pm_plans'])
        c2.metric("配件费用", f"¥{maint['parts_cost']:,.0f}")
        c3.metric("人工工时", f"{maint['labor_hours']}h")

        st.subheader("维护保养计划执行情况")
        st.caption(f'{show_badge("auto")} + {show_badge("review")} | 不可隐藏', unsafe_allow_html=True)

        with st.form("pm_exec_form"):
            c1, c2, c3 = st.columns(3)
            tp = c1.number_input("计划总数", min_value=0, value=maint['total_pm_plans'], key="m5_tp")
            ex = c2.number_input("已执行", min_value=0, value=maint['executed'], key="m5_ex")
            ne = c3.number_input("未执行", min_value=0, value=0, key="m5_ne")
            if st.form_submit_button("保存"):
                cr = f"{ex/tp*100:.1f}%" if tp > 0 else "N/A"
                st.session_state.data['module5_maintenance']['not_executed'] = ne
                st.session_state.data['module5_maintenance']['completion_rate'] = cr
                st.success(f"✅ 完成率: {cr}")

        year_pm_df = pd.DataFrame([{'年份': k, 'PM工单数': v} for k, v in maint['pm_by_year'].items()])
        if not year_pm_df.empty:
            st.dataframe(year_pm_df, use_container_width=True, hide_index=True)

        if st.button("📥 批量下载保养工单"):
            st.info("保养工单批量下载功能将在后续版本中实现。")

        st.divider()
        st.subheader("维护保养过程中发现的问题")
        st.caption(f'{show_badge("manual")} | 可隐藏 | ZM手动录入', unsafe_allow_html=True)

        issues_data = st.session_state.manual_data.get('pm_issues', [{'设备': '', '问题类型': '', '问题描述': '', '严重程度': '', '处理建议': ''}])
        edited_issues = st.data_editor(pd.DataFrame(issues_data), use_container_width=True, num_rows="dynamic", key="issues_editor")
        if st.button("保存保养问题", key="save_issues"):
            st.session_state.manual_data['pm_issues'] = edited_issues.to_dict('records')
            st.success("✅ 保养问题已保存")

        st.divider()
        st.subheader("不做保养风险分析")
        st.caption(f'{show_badge("fixed")} + {show_badge("manual")} | 可隐藏', unsafe_allow_html=True)

        risk_default = """### 脱保风险分析

**1. 故障率上升** — 设备脱离定期维护保养后，故障发生率预计上升 30%-50%，导致非计划停机增加。

**2. 设备老化加速** — 缺乏定期校准和部件更换，设备精度下降，使用寿命缩短 20%-30%。

**3. 维修成本上升** — 从预防性维护转为事后维修，单次维修成本增加 2-3 倍。

**4. 停机时间延长** — 无合同保障的维修响应时间延长，平均停机时间增加 50%-100%。

**5. 合规风险** — 未按规范维护的设备可能面临 GMP/FDA 审计风险。
"""
        risk_text = st.text_area("风险分析内容", value=st.session_state.manual_data.get('risk_analysis', risk_default), height=250, key="m5_risk")

        st.divider()
        st.subheader("设备维护保养建议与优化方案")
        st.caption(f'{show_badge("manual")} | 可隐藏', unsafe_allow_html=True)

        # AI 维保建议生成
        from llm_service import create_llm_service
        llm = create_llm_service()

        if llm is None:
            st.info("💡 LLM 服务未配置。请在 `.streamlit/secrets.toml` 中配置 LLM_API_KEY。")
        else:
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🚀 AI 生成维保建议", type="primary", use_container_width=True, key="m5_ai_gen"):
                    with st.spinner("AI 正在分析维保数据..."):
                        try:
                            ai_advice = llm.generate_maintenance_advice(maint)
                            st.session_state.manual_data['ai_maintenance_draft'] = ai_advice
                            st.success("✅ AI 维保建议生成完成！请在下方审核并保存。")
                        except Exception as e:
                            st.error(f"❌ AI 生成失败: {str(e)}")
            with c2:
                if st.button("🔄 重新生成", use_container_width=True, key="m5_ai_regenerate"):
                    with st.spinner("AI 正在重新分析..."):
                        try:
                            ai_advice = llm.generate_maintenance_advice(maint)
                            st.session_state.manual_data['ai_maintenance_draft'] = ai_advice
                            st.success("✅ AI 维保建议已更新！请在下方审核并保存。")
                        except Exception as e:
                            st.error(f"❌ AI 生成失败: {str(e)}")

        # AI 生成内容审核与编辑
        ai_draft = st.session_state.manual_data.get('ai_maintenance_draft', '')
        if ai_draft:
            st.markdown("**AI 维保建议（可编辑）：**")
            edited_ai_advice = st.text_area(
                "编辑 AI 维保建议",
                value=ai_draft,
                height=200,
                key="m5_ai_edit",
                help="AI 生成的内容仅供参考，请根据实际情况修改后保存"
            )
            c1, c2 = st.columns(2)
            with c1:
                if st.button("💾 保存维保建议", type="primary", use_container_width=True, key="m5_ai_save"):
                    st.session_state.manual_data['ai_maintenance_advice'] = edited_ai_advice
                    st.success("✅ 维保建议已保存！")
            with c2:
                if st.button("↩️ 恢复原内容", use_container_width=True, key="m5_ai_restore"):
                    original = st.session_state.manual_data.get('ai_maintenance_advice', '')
                    st.session_state.manual_data['ai_maintenance_draft'] = original
                    st.rerun()

        # 显示已保存的 AI 维保建议
        saved_advice = st.session_state.manual_data.get('ai_maintenance_advice', '')
        if saved_advice and not ai_draft:
            st.markdown("**已保存的维保建议：**")
            st.markdown(saved_advice)

        # 手动填写区域
        st.divider()
        st.markdown("**手动填写维保计划**")
        with st.form("maintenance_plan"):
            dm = st.text_area("日常维护建议", value=st.session_state.manual_data.get('daily_maintenance', ''), height=100, key="m5_dm", help="引用 TS 标准维护文件")
            np = st.text_area("下一年度专项保养计划", value=st.session_state.manual_data.get('next_year_plan', ''), height=150, key="m5_np")
            if st.form_submit_button("保存"):
                st.session_state.manual_data['daily_maintenance'] = dm
                st.session_state.manual_data['next_year_plan'] = np
                st.success("✅ 维保计划已保存")


# ═══════════════════════════════════════════
# 模块6: ROI
# ═══════════════════════════════════════════
elif page == "💰 模块6: ROI":
    st.markdown('<div class="module-header"><h2>💰 模块6: ROI 分析</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        roi = st.session_state.data['module6_roi']

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("配件总金额", f"¥{roi['parts_summary']['total_parts_cost']:,.0f}")
        c2.metric("PM配件", f"¥{roi['parts_summary']['pm_parts']:,.0f}")
        c3.metric("Repair配件", f"¥{roi['parts_summary']['repair_parts']:,.0f}")
        c4.metric("总投入", f"¥{roi['total_investment']['total']:,.0f}")

        st.subheader("保内维修配件清单与消耗统计")
        st.caption(f'{show_badge("auto")} | 不可隐藏 | 价格可调整', unsafe_allow_html=True)

        if st.session_state.engine:
            parts_data = st.session_state.engine.get_parts_summary()
            if parts_data:
                parts_df = pd.DataFrame(parts_data).rename(columns={
                    'ip_description': '设备型号', 'installed_product': '设备序列号',
                    'work_order': '工单号', 'work_order_type': '工单类型',
                    'part': '配件名', 'quantity': '数量', 'price': '金额',
                })
                st.data_editor(parts_df, use_container_width=True,
                    column_config={'金额': st.column_config.NumberColumn(format="¥%.2f")}, key="parts_editor")

        st.subheader("服务投入总成本统计")
        st.caption(f'{show_badge("auto")} | 不可隐藏', unsafe_allow_html=True)

        st.dataframe(pd.DataFrame([
            {'类别': '保养(PM)', '金额': f"¥{roi['parts_summary']['pm_parts']:,.0f}"},
            {'类别': '维修(Repair)', '金额': f"¥{roi['parts_summary']['repair_parts']:,.0f}"},
            {'类别': '总计', '金额': f"¥{roi['total_investment']['total']:,.0f}"},
        ]), use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("ROI 计算参数")
        st.caption(f'{show_badge("manual")} | 可隐藏', unsafe_allow_html=True)

        rp = st.session_state.manual_data.get('roi_params', {})
        with st.form("roi_params_form"):
            c1, c2 = st.columns(2)
            frd = c1.number_input("有保养/无保养故障率差值 (%)", min_value=0.0, max_value=100.0, value=float(rp.get('failure_rate_diff', 0)), key="m6_frd")
            arc = c1.number_input("单次维修平均金额 (¥)", min_value=0.0, value=float(rp.get('avg_repair_cost', 0)), key="m6_arc")
            dh = c1.number_input("Customer Downtime (小时/次)", min_value=0.0, value=float(rp.get('downtime_hours', 8)), key="m6_dh")
            uo = c2.number_input("单位产值 (¥/小时)", min_value=0.0, value=float(rp.get('unit_output', 0)), key="m6_uo")
            ley = c2.number_input("设备寿命延长年限", min_value=0.0, max_value=20.0, value=float(rp.get('life_ext_years', 0)), key="m6_ley")
            dav = c2.number_input("设备年度价值 (¥/台)", min_value=0.0, value=float(rp.get('device_annual_value', 0)), key="m6_dav")
            if st.form_submit_button("保存 ROI 参数"):
                st.session_state.manual_data['roi_params'] = {
                    'failure_rate_diff': frd, 'avg_repair_cost': arc, 'downtime_hours': dh,
                    'unit_output': uo, 'life_ext_years': ley, 'device_annual_value': dav,
                }
                st.success("✅ ROI 参数已保存")

        if frd > 0:
            st.subheader("服务 ROI 整体计算")
            dr_ret = (frd / 100) * dh * uo
            rep_ret = (frd / 100) * arc
            life_ret = ley * dav
            total_ret = dr_ret + rep_ret + life_ret
            roi_val = (total_ret / roi['total_investment']['total'] * 100) if roi['total_investment']['total'] > 0 else 0

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("减少停机回报", f"¥{dr_ret:,.0f}/次")
            c2.metric("降低维修成本回报", f"¥{rep_ret:,.0f}/次")
            c3.metric("延长设备寿命价值", f"¥{life_ret:,.0f}")
            c4.metric("ROI", f"{roi_val:.1f}%")

        st.divider()
        st.subheader("保外维修金额统计与趋势")
        st.metric("保外维修总金额", f"¥{roi['out_of_contract']['total']:,.0f}")

        st.subheader("降本增效分析")
        st.caption(f'{show_badge("manual")} | 可隐藏', unsafe_allow_html=True)
        cs = st.text_area("降本增效分析内容", value=st.session_state.manual_data.get('cost_saving', ''), height=150, key="m6_cs")
        if st.button("保存降本增效", key="save_cs"):
            st.session_state.manual_data['cost_saving'] = cs
            st.success("✅ 已保存")


# ═══════════════════════════════════════════
# 模块7: 总结
# ═══════════════════════════════════════════
elif page == "📝 模块7: 总结":
    st.markdown('<div class="module-header"><h2>📝 模块7: 服务亮点总结</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        st.caption(f'{show_badge("auto")} + {show_badge("review")} | 可隐藏', unsafe_allow_html=True)

        d = st.session_state.data
        meta, eq = d['meta'], d['module2_equipment']
        srv, fault, maint = d['module3_service_overview'], d['module4_fault_analysis'], d['module5_maintenance']
        roi = d['module6_roi']

        # 静态模板（默认）
        summary_draft = f"""## 服务亮点总结

### 一、服务覆盖
- 合同期内为 **{meta['customer_name']}** 提供全面维保服务，覆盖 **{eq['total_devices']}** 台 Cytiva 设备
- 合同覆盖率 **{eq['contract_coverage']['coverage_rate']}**

### 二、服务执行
- 累计完成 **{srv['total_work_orders']}** 个服务工单，总工时 **{srv['total_time_hours']}** 小时
- 保养工单 **{maint['total_pm_plans']}** 个，配件投入 **¥{maint['parts_cost']:,.0f}**
- 维修工单 **{fault['total_faults']}** 个，覆盖 **{fault['fault_devices']}** 台设备

### 三、设备可靠性
- 故障设备占比 **{fault['fault_device_ratio']}**
- 故障年度分布: {'、'.join([f'{k}年{v}次' for k,v in fault['fault_by_year'].items()])}

### 四、持续改进
（此部分需工程师补充）

### 五、下一年展望
（此部分需工程师补充）
"""

        # AI 文案生成区域
        st.divider()
        st.subheader("🤖 AI 文案生成")

        from llm_service import create_llm_service
        llm = create_llm_service()

        if llm is None:
            st.info("💡 LLM 服务未配置。请在 `.streamlit/secrets.toml` 中配置 LLM_API_KEY。")
        else:
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("🚀 AI 生成总结文案", type="primary", use_container_width=True, key="m7_ai_gen"):
                    with st.spinner("AI 正在分析数据并生成文案..."):
                        try:
                            ai_result = llm.generate_summary(d)
                            st.session_state.manual_data['ai_summary'] = ai_result
                            st.success("✅ AI 文案生成完成！")
                        except Exception as e:
                            st.error(f"❌ AI 生成失败: {str(e)}")

            with col2:
                if st.button("🔄 重新生成", use_container_width=True, key="m7_ai_regenerate"):
                    with st.spinner("AI 正在重新生成文案..."):
                        try:
                            ai_result = llm.generate_summary(d)
                            st.session_state.manual_data['ai_summary'] = ai_result
                            st.success("✅ AI 文案已更新！")
                        except Exception as e:
                            st.error(f"❌ AI 生成失败: {str(e)}")

            # 显示 AI 生成的文案
            ai_summary = st.session_state.manual_data.get('ai_summary', {})
            if ai_summary:
                st.divider()
                st.subheader("AI 生成结果预览")

                tab1, tab2, tab3, tab4 = st.tabs(["服务亮点", "关键发现", "改进建议", "年度展望"])

                with tab1:
                    highlights = ai_summary.get('highlights', '')
                    if highlights:
                        st.markdown(highlights)
                    else:
                        st.info("暂无内容")

                with tab2:
                    findings = ai_summary.get('findings', '')
                    if findings:
                        st.markdown(findings)
                    else:
                        st.info("暂无内容")

                with tab3:
                    suggestions = ai_summary.get('suggestions', '')
                    if suggestions:
                        st.markdown(suggestions)
                    else:
                        st.info("暂无内容")

                with tab4:
                    outlook = ai_summary.get('outlook', '')
                    if outlook:
                        st.markdown(outlook)
                    else:
                        st.info("暂无内容")

                # 合并 AI 文案到编辑区
                if st.button("✅ 使用 AI 文案", use_container_width=True, key="m7_use_ai"):
                    ai_text = "## 服务亮点总结\n\n"
                    if ai_summary.get('highlights'):
                        ai_text += "### 一、服务亮点\n" + ai_summary['highlights'] + "\n\n"
                    if ai_summary.get('findings'):
                        ai_text += "### 二、关键发现\n" + ai_summary['findings'] + "\n\n"
                    if ai_summary.get('suggestions'):
                        ai_text += "### 三、改进建议\n" + ai_summary['suggestions'] + "\n\n"
                    if ai_summary.get('outlook'):
                        ai_text += "### 四、下一年展望\n" + ai_summary['outlook'] + "\n"
                    st.session_state.manual_data['summary'] = ai_text
                    st.success("✅ AI 文案已应用到编辑区")
                    st.rerun()

        # 编辑区
        st.divider()
        st.subheader("📝 编辑总结内容")
        edited = st.text_area("编辑总结内容", value=st.session_state.manual_data.get('summary', summary_draft), height=400, key="m7_summary")
        if st.button("保存总结", key="save_summary"):
            st.session_state.manual_data['summary'] = edited
            st.success("✅ 总结已保存")


# ═══════════════════════════════════════════
# 人工填写字段
# ═══════════════════════════════════════════
elif page == "✏️ 人工填写字段":
    st.markdown('<div class="module-header"><h2>✏️ 人工填写字段清单</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        manual_fields = st.session_state.data['manual_fields']
        st.markdown(f"共 **{len(manual_fields)}** 项需要人工填写或确认。")

        by_owner = {}
        for mf in manual_fields:
            by_owner.setdefault(mf['who'], []).append(mf)

        for owner, fields in by_owner.items():
            with st.expander(f"👤 {owner} ({len(fields)}项)", expanded=True):
                st.dataframe(pd.DataFrame(fields).rename(columns={
                    'module': '模块', 'field': '字段', 'who': '责任人', 'note': '说明'
                }), use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════
# 生成报告
# ═══════════════════════════════════════════
elif page == "📄 生成报告":
    st.markdown('<div class="module-header"><h2>📄 生成报告</h2></div>', unsafe_allow_html=True)

    if not st.session_state.data:
        st.warning("请先在「数据上传」页面上传 Excel 文件。")
    else:
        st.markdown("确认所有数据无误后，选择模块和格式导出报告。")

        st.subheader("选择导出模块")
        vis = st.session_state.module_visibility
        module_names = {f'module{i}': n for i, n in
            [(1,'服务介绍'),(2,'设备清单'),(3,'服务总览'),(4,'故障分析'),(5,'维护保养'),(6,'投资回报分析'),(7,'服务亮点总结')]}

        modules_to_export = []
        for key, name in module_names.items():
            if vis.get(key, True) and st.checkbox(name, value=True, key=f"export_{key}"):
                modules_to_export.append(name)

        # 只保留 HTML 导出
        st.divider()

        if st.button("🚀 生成报告", type="primary", use_container_width=True):
            with st.spinner("正在生成报告..."):
                try:
                    html_content = generate_html_report(st.session_state.data, modules_to_export, st.session_state.manual_data)
                    st.download_button("📥 下载 HTML 报告", data=html_content,
                        file_name=f"aura_report_{datetime.now().strftime('%Y%m%d')}.html", mime="text/html")
                    st.success("✅ HTML 报告已生成！可在浏览器中打开后按 Ctrl+P 打印为 PDF。")
                except Exception as e:
                    st.error(f"❌ 报告生成失败: {str(e)}")


