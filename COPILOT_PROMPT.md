# AURA 项目 — Copilot 继续开发提示词

## 项目背景

你正在开发 **AURA**（AI-Universal Report Automation），一个基于 Streamlit 的智能客户服务档案生成系统，面向 **Cytiva**（生命科学设备公司）的售后服务团队。

**核心功能：** 工程师上传 SFDC 导出的 Excel 原始数据 → 系统自动解析统计 → 生成标准化客户服务档案（7 大模块）→ 人工审核确认 → 输出最终报告。

**参考模板：** 齐鲁制药 PDF（梅特勒-托利多制作的 Power BI 报告，13 页），复用结构和排版思路，适配 Cytiva AKTA 设备业务。

---

## 技术栈

- **前端框架：** Streamlit（Python 全栈）
- **数据处理：** Python + openpyxl + Pandas
- **图表可视化：** Plotly
- **AI 文案：** 待定（LLM 集成）
- **报告导出：** JSON/Excel（已实现）、PDF/PPT/HTML（待实现）

---

## 已完成的工作

### Phase 1: 原型验证 ✅
- 数据引擎（data_engine.py）：单次遍历 3 张 Excel Sheet
- 交叉验证：10台设备、89工单、51故障、38 PM
- 输出：JSON 结构化数据 + 验证报告

### Phase 2: Web 应用搭建 ⏳ 进行中
- Streamlit 应用（app.py）：10 个页面，覆盖 32/32 项需求
- 数据处理引擎（data_engine.py）：单次遍历、安全除法、资源清理
- 已修复：widget key 冲突、API 大小写、DOM 错误

---

## 待完成的工作

### Phase 3: AI 文案生成
- 集成 LLM，实现模块7 总结的 AI 自动生成
- 故障根因分析建议、维保建议的 AI 辅助生成
- 需要确定 LLM 选型

### Phase 4: 报告排版导出
- PDF 导出（HTML → PDF，需 WeasyPrint 或 pdfkit）
- PPT 导出（需 python-pptx）
- HTML 自包含报告
- 需要 Cytiva Logo、品牌色值、字体规范

### Phase 5: 测试迭代上线
- 完整流程测试
- 边界测试：缺失数据、异常值
- 多客户适配测试
- 数据安全加固

---

## 核心代码结构

### data_engine.py — 数据处理引擎

```python
class AURADataEngine:
    REQUIRED_SHEETS = ['Summary', 'consumption', 'parts']

    def __init__(self, excel_path):
        # 加载 Excel，验证必需 Sheet
        # 初始化 result 字典（7 个模块 + manual_fields）

    def run_all(self):
        # 执行全部统计（单次遍历 consumption 表）
        # 调用各模块统计方法

    def _parse_consumption_data(self):
        # 单次遍历 consumption 表，提取所有需要的数据

    def _module2_equipment(self):
        # 设备清单统计

    def _module3_service_overview(self):
        # 服务总览统计

    def _module4_fault_analysis(self):
        # 故障分析统计

    def _module5_maintenance(self):
        # 维护保养统计

    def _module6_roi(self):
        # ROI 分析统计

    def _mark_manual_fields(self):
        # 标记 18 项人工填写字段

    def get_parts_summary(self):
        # 获取配件消耗明细

    def save_json(self, output_path):
        # 保存 JSON 输出
```

### app.py — Streamlit 主应用

**10 个页面：**
1. 📤 数据上传 — 文件上传 + 数据解析 + 概览指标
2. 🏢 模块1: 服务介绍 — Cytiva 固定模板 + esscare/fullcare/sitecare + 团队介绍
3. 📋 模块2: 设备清单 — 设备全景表 + 型号分布 + 年限分布 + 合同覆盖
4. 📊 模块3: 服务总览 — 工单统计 + 年度趋势 + KPI 与全国对比
5. 🔧 模块4: 故障分析 — 故障分布 + 年度趋势 + 根因分析 + Highlight Case
6. 🛡️ 模块5: 维护保养 — PM 执行率 + 保养问题 + 风险分析 + 维保计划
7. 💰 模块6: ROI — 6 参数 ROI 计算 + 配件消耗 + 降本增效
8. 📝 模块7: 总结 — 基于前 6 模块数据自动生成 + 人工编辑
9. ✏️ 人工填写字段 — 18 项字段，按责任人分组
10. 📄 生成报告 — JSON/Excel 导出 + PDF/PPT/HTML（桩代码）

**侧边栏功能：**
- 模块显隐控制（7 个独立 checkbox）
- 时间范围筛选（全部/近1年/近2年/近3年/近5年/自定义）
- 导航（10 个页面的 radio button）

---

## 输入数据格式

SFDC 导出的 Excel 文件，包含 3 张 Sheet：

### Summary 表（341 行）
| 列名 | 说明 |
|------|------|
| Installed Product | 设备序列号 |
| IP Description | 设备型号描述 |
| Account | 客户名称 |
| Contract | 合同编号 |
| Work Order Number | 工单号 |
| Work Order Type | 工单类型（PM/Repair） |
| Created Date | 创建日期 |
| Sub-Type | 子类型（Parts/Labor） |

### consumption 表（486 行）
| 列名 | 说明 |
|------|------|
| Service Employee Name | 工程师姓名 |
| Installed Product | 设备序列号 |
| IP Description | 设备型号描述 |
| Work Order Number | 工单号 |
| Work Order Type | 工单类型 |
| Sub-Type | 子类型（Parts/Labor） |
| Total Line Price | 费用 |
| Total Line Time | 工时 |

### parts 表（261 行）
| 列名 | 说明 |
|------|------|
| IP Description | 设备型号描述 |
| Installed Product | 设备序列号 |
| Work Order Number | 工单号 |
| Work Order Type | 工单类型 |
| Part | 备件编号 |
| Quantity | 数量 |
| Price | 总价格 |

---

## 输出数据格式

JSON 结构化数据，包含 7 个模块：

```json
{
  "meta": { "customer_name": "天士力生物医药股份有限公司", "date_range": {...} },
  "module1_service_intro": { ... },
  "module2_equipment": { "total_devices": 10, "equipment_list": [...], "type_distribution": {...}, "contract_coverage": {...} },
  "module3_service_overview": { "total_work_orders": 89, "type_stats": [...], "year_trend": [...], "kpi": {...} },
  "module4_fault_analysis": { "total_faults": 51, "fault_by_device": {...}, "fault_type_distribution": {...} },
  "module5_maintenance": { "total_pm_plans": 38, "parts_cost": ..., "labor_hours": ... },
  "module6_roi": { "parts_summary": {...}, "total_investment": {...}, "out_of_contract": {...} },
  "module7_summary": { ... },
  "manual_fields": [ { "module": "...", "field": "...", "who": "...", "note": "..." }, ... ]
}
```

---

## 人工填写字段清单（18 项）

| 模块 | 字段 | 责任人 |
|------|------|--------|
| 2-设备清单 | 装机日期 | 工程师 |
| 2-设备清单 | 产线/部门 | 工程师 |
| 3-服务总览 | FTF（首次修复率） | 工程师/SFDC |
| 3-服务总览 | Customer Downtime | 工程师/SFDC |
| 3-服务总览 | Onsite Response Time | 工程师/SFDC |
| 3-服务总览 | 客户满意度 | 工程师 |
| 3-服务总览 | within SLA | 工程师/SFDC |
| 4-故障分析 | 高频故障根因分析 | 工程师 |
| 4-故障分析 | Highlight Case | ZM |
| 5-维护保养 | 未执行保养计划数 | 工程师 |
| 5-维护保养 | 保养发现的问题 | ZM |
| 5-维护保养 | 不做保养风险分析 | ZM |
| 5-维护保养 | 下一年度维保计划 | 工程师 |
| 6-ROI | 有保养/无保养故障率差值 | 公司固定值 |
| 6-ROI | 单位产值 | 销售 |
| 6-ROI | 单次维修平均金额 | 确认/推算 |
| 6-ROI | 设备价值核算标准 | 确认 |
| 6-ROI | 保外配件折扣率 | service sales |

---

## 参考模板结构（齐鲁制药 PDF，13 页）

| 模块 | 内容 |
|------|------|
| 服务介绍 | BasicCare/StandardCare/ComprehensiveCare 三档 |
| 设备清单 | 134 台设备，按产品线/年限/采购时间分布 |
| 服务总览 | 70 次服务，按类型和年份统计 |
| 故障分析 | 20 次故障，按产品线/年限/维修类型分析 |
| 热线服务 | 119 次热线，在线解决率 54.6% |
| 设备保养 | 保养工单详情 + 服务报告 |
| ROI 分析 | 合同金额 vs 服务金额对比 |

---

## 继续开发的提示词

### 提示词 1：实现 PDF 导出功能

```
请为 AURA 项目实现 PDF 报告导出功能。

当前状态：app.py 已有 JSON/Excel 导出的桩代码，需要实现完整的 PDF 导出。

要求：
1. 使用 WeasyPrint 或 pdfkit 将 HTML 报告转为 PDF
2. PDF 应包含 7 个模块的数据，按齐鲁制药模板的排版风格
3. 支持模块显隐控制（用户可选择导出哪些模块）
4. 使用 Cytiva 品牌色（如未提供，使用默认蓝色系）
5. 包含图表（Plotly 图表转为图片嵌入 PDF）

输入：session_state['data'] 中的结构化数据
输出：可下载的 PDF 文件

代码位置：app.py 的 "📄 生成报告" 页面
```

### 提示词 2：实现 PPT 导出功能

```
请为 AURA 项目实现 PPT 报告导出功能。

当前状态：app.py 已有 JSON/Excel 导出的桩代码，需要实现完整的 PPT 导出。

要求：
1. 使用 python-pptx 生成 PPT 文件
2. 每个模块对应 1-2 页 PPT
3. 包含数据表格和图表
4. 参考齐鲁制药 PPT 的排版风格
5. 支持模块显隐控制

输入：session_state['data'] 中的结构化数据
输出：可下载的 PPT 文件

代码位置：app.py 的 "📄 生成报告" 页面
```

### 提示词 3：集成 LLM 实现 AI 文案生成

```
请为 AURA 项目集成 LLM，实现模块7 总结的 AI 自动生成。

当前状态：模块7 已有基于前 6 模块数据的简单自动生成，需要接入 LLM 实现更智能的文案生成。

要求：
1. 选择合适的 LLM（如 OpenAI、Claude、国产模型等）
2. 将前 6 模块的统计数据作为 prompt 输入
3. 生成服务亮点总结、关键发现、改进建议等文案
4. 生成的文案需人工审核后才能确认
5. 提供"重新生成"功能

输入：session_state['data'] 中的 7 个模块数据
输出：AI 生成的总结文案

代码位置：app.py 的 "📝 模块7: 总结" 页面
```

### 提示词 4：优化报告排版和视觉效果

```
请为 AURA 项目优化报告的排版和视觉效果。

当前状态：Streamlit 应用已有基本功能，但视觉效果需要提升。

要求：
1. 参考齐鲁制药 PDF 的卡片式布局、数据图表、指标展示
2. 适配 Cytiva 品牌（如未提供品牌规范，使用默认蓝色系）
3. 优化图表样式：工单趋势折线图、设备分布饼图、故障热力图、ROI 对比柱状图
4. 添加数据指标卡片（关键数字大字体展示）
5. 优化响应式布局，支持不同屏幕尺寸

代码位置：app.py 的各模块页面
```

### 提示词 5：多客户适配

```
请为 AURA 项目实现多客户适配功能。

当前状态：系统已能处理天士力的 SFDC 数据，需要支持不同客户的数据格式。

要求：
1. 设计灵活的数据映射层，支持字段别名配置
2. 处理不同客户的 Excel 格式差异（列名、列顺序、数据类型）
3. 支持客户级别的配置（如合同预警天数、KPI 基准值等）
4. 提供数据格式验证和错误提示

代码位置：data_engine.py 的数据解析部分
```

---

## 注意事项

1. **数据安全：** 原始数据是敏感信息，上传文件仅在当前会话有效，不持久化存储
2. **三步工作流：** 自动统计 → 人工审核修改确认 → 输出最终报告
3. **人工审核：** 关键文案（故障根因、服务亮点、维保建议）需人工审核后才能确认
4. **模块独立：** 每个模块可独立开关（侧边栏 checkbox）
5. **时间范围：** 支持按时间范围筛选数据（全部/近1年/近2年/近3年/近5年/自定义）
