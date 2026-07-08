# AURA 项目 Claude Code 任务提示词

## 项目背景
AURA 是 Cytiva 公司的智能客户服务档案生成系统，基于 Streamlit 构建。系统读取 SFDC 导出的 Excel 数据，自动统计并生成专业的服务报告。

## 当前问题

### 问题1: 设备清单页面无数据
**现象**: 模块2「设备清单」页面上传数据后显示空白，没有任何设备信息。
**可能原因**: 
- `app.py` 中模块2页面的代码可能与 `data_engine.py` 返回的数据结构不匹配
- 需要检查 `eq['equipment_list']` 是否正确生成
- 需要检查 `pd.DataFrame(eq['equipment_list'])` 是否能正确转换

### 问题2: 输出报告未集成所有图表和数据
**现象**: 导出的 HTML 报告中缺少 Web 应用中展示的图表、数据表格、分析结果。
**要求**: 
- 报告必须包含 Web 应用中所有模块的**全部信息**
- 特别是所有 Plotly 生成的图表（饼图、柱状图、折线图等）
- 所有数据表格、统计数据、分析结果
- AI 生成的文案内容
- 人工填写的字段内容

## 技术架构

### 文件结构
```
E:\cytiva\aura项目\
├── app.py                 # Streamlit 主应用
├── data_engine.py         # 数据处理引擎
├── report_generator_v3.py # 报告生成器（当前版本）
├── llm_service.py         # LLM API 服务
├── requirements.txt       # 依赖包
└── .streamlit/secrets.toml # API 配置（不提交 Git）
```

### 数据流
1. 用户上传 Excel → `AURADataEngine.run_all()` → 返回结构化数据字典
2. 数据字典包含: `meta`, `module1`~`module7`, `manual_fields`
3. 各模块页面读取对应数据并展示
4. 报告生成器读取所有数据 + 人工填写数据 → 生成 HTML 报告

### 数据结构（module2_equipment 示例）
```python
{
    'total_devices': 10,
    'equipment_list': [
        {
            'installed_product': '设备序列号',
            'ip_description': '设备型号',
            'contract': '合同号',
            'wo_count': 5,
            'install_date': '',
            'production_line': '',
            'department': '',
        },
        ...
    ],
    'type_distribution': {'AKTA PILOT': 4, ...},
    'contract_coverage': {
        'covered': 10,
        'uncovered': 0,
        'coverage_rate': '100.0%',
    },
}
```

## 任务要求

### 任务1: 修复设备清单页面
1. 检查 `data_engine.py` 的 `_module2_equipment()` 方法，确认数据正确生成
2. 检查 `app.py` 中模块2页面的数据读取和展示逻辑
3. 确保 `equipment_list` 正确传递到前端并以表格形式展示
4. 添加必要的空值检查和错误处理

### 任务2: 完善报告生成器（核心任务）
**目标**: 使 `report_generator_v3.py` 生成的 HTML 报告包含 Web 应用中的**所有信息和图表**

**具体要求**:

#### 2.1 图表集成
- 使用 Plotly 生成图表，转换为 base64 图片嵌入 HTML
- 需要安装 `kaleido` 库用于 Plotly 静态图片导出
- 图表类型包括:
  - **模块2**: 设备型号分布饼图、设备年限分布饼图
  - **模块3**: 工单类型分布饼图、年度工单趋势柱状图
  - **模块4**: 故障设备分布柱状图、故障年度趋势折线图
  - **模块5**: PM 年度趋势柱状图
  - **模块6**: 配件成本分布饼图、服务投入分析

#### 2.2 数据表格
- 所有数据表格必须以 HTML `<table>` 形式嵌入报告
- 表格样式统一: 圆角边框、斑马纹、hover 效果
- 包含: 设备清单表、工单统计表、故障类型表、PM 执行表、配件消耗表

#### 2.3 统计指标
- 所有 KPI 指标以卡片形式展示
- 包含: 设备总数、工单总数、故障率、PM 完成率、总投入等

#### 2.4 AI 与人工内容
- AI 生成的故障分析、维保建议、总结文案
- 人工填写的所有字段（团队信息、KPI、根因分析、Highlight Case 等）

#### 2.5 报告样式
- 使用 Cytiva 品牌色: 绿色 #00886F、深灰 #18181B、橙色 #FF5900
- 现代仪表盘风格: 圆角卡片、轻微阴影、充足留白
- 响应式布局，支持打印
- 嵌入 Cytiva Logo（base64）

## 参考资源

### 参考截图风格
用户提供了5张参考截图，展示了期望的 UI 风格:
- 背景色: `#F5F7FA` / `#F6F6F6`
- 文字色: `#18181B`
- 强调色: `#0068C9`（蓝色）、`#00886F`（绿色）
- 卡片风格: 白色背景、圆角、轻微阴影
- 图表风格: 清晰、现代、色彩丰富

### 品牌规范
- 主色: Cytiva Green `#00886F`
- 辅助色: Orange `#FF5900`, Dark `#18181B`
- Logo: `E:\cytiva\Cytiva Logo-horizontal\png\cytiva_logo_hz_color_pos_rgb.png`

### 齐鲁制药参考模板
- 135 段落、17 个表格
- 包含: 设备数量分布、故障维修类型分布、热线服务时间分布、保养次数、合同费用、维修备件更换统计
- 风格: 专业、数据驱动、图文并茂

## 验收标准

1. **设备清单页面**: 上传 Excel 后能正确显示设备列表、型号分布、合同覆盖情况
2. **报告完整性**: HTML 报告包含 Web 应用中所有模块的全部信息
3. **图表质量**: 所有 Plotly 图表清晰、色彩统一、嵌入正确
4. **数据一致性**: 报告中的数据与 Web 应用中展示的数据完全一致
5. **样式统一**: 报告风格与 Web 应用一致，符合 Cytiva 品牌规范
6. **可打印性**: 浏览器 Ctrl+P 打印效果良好

## 注意事项

- 使用 `plotly.io.to_image()` + `base64.b64encode()` 将图表转为 base64
- 确保 `kaleido` 已安装: `pip install kaleido`
- 所有文本内容使用 UTF-8 编码
- 图表标题和标签使用中文
- 价格格式: `¥X,XXX.XX`
- 百分比格式: `XX.X%`
