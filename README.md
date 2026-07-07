# AURA — 智能客户服务档案生成系统

AI-驱动的标准化客户服务档案生成系统，面向 Cytiva 售后服务团队。

## 功能特性

- **数据自动解析**：上传 SFDC 导出的 Excel 文件，自动解析 3 张 Sheet（Summary、consumption、parts）
- **7 大报告模块**：
  - 模块1：服务介绍（Cytiva 固定模板 + esscare/fullcare/sitecare）
  - 模块2：设备清单（设备全景表 + 型号分布 + 年限分布 + 合同覆盖）
  - 模块3：服务总览（工单统计 + 年度趋势 + KPI 对比）
  - 模块4：故障分析（故障分布 + 根因分析 + Highlight Case）
  - 模块5：维护保养（PM 执行率 + 保养问题 + 风险分析）
  - 模块6：ROI 分析（6 参数 ROI 计算 + 降本增效）
  - 模块7：总结（自动生成 + 人工编辑）
- **人工审核**：18 项字段按责任人分组，支持在线编辑
- **模块显隐控制**：每个模块可独立开关
- **时间范围筛选**：全部/近1年/近2年/近3年/近5年/自定义
- **报告导出**：JSON/Excel 已实现，PDF/PPT/HTML 待开发

## 快速开始

### 本地运行

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
streamlit run app.py
```

访问 http://localhost:8501

### 云端部署

1. Fork 本仓库到你的 GitHub 账号
2. 访问 [Streamlit Cloud](https://share.streamlit.io/)
3. 点击 "New app" → 选择你的仓库 → 选择 `app.py` → Deploy

## 项目结构

```
├── app.py                    # Streamlit 主应用（10 个页面）
├── data_engine.py            # 数据处理引擎
├── requirements.txt          # Python 依赖
├── AURA项目完整汇总.md       # 项目完整汇总文档
├── COPILOT_PROMPT.md         # 继续开发提示词
├── AURA项目计划书.html       # 项目计划书
├── AURA需求跟踪文档.html     # 需求跟踪文档
└── AURA数据流程设计.html     # 数据流程设计
```

## 输入数据格式

SFDC 导出的 Excel 文件，包含 3 张 Sheet：
- **Summary**（341 行）：工单总览
- **consumption**（486 行）：消耗明细
- **parts**（261 行）：配件清单

## 技术栈

- **前端**：Streamlit
- **数据处理**：Python + openpyxl + Pandas
- **图表**：Plotly

## License

Internal use only — Cytiva Service Team
