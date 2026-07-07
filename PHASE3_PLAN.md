# AURA Phase 3: AI 文案生成 — 实现方案

## 一、目标

将模块7（总结）的静态模板文案升级为 LLM 驱动的智能文案生成，同时为模块4（故障分析）和模块5（维护保养）提供 AI 辅助建议。

## 二、LLM 配置

- **模型：** mimo-V2.5（测试阶段）
- **API Base URL：** `https://token-plan-cn.xiaomimimo.com/v1`
- **API Key：** `tp-csm7dmx1zn5c9dm3iwkkibmoqrndmv3wlvkd8skjxnwiu2ht`
- **调用方式：** OpenAI 兼容格式（`/v1/chat/completions`）

> 注：此为测试阶段配置，正式上线后将切换为团队确认的模型。

## 三、参考文案风格

来源：`CP-齐鲁制药(海南)有限公司.docx`（梅特勒-托利多服务报告模板）

**文案风格特征：**
- 专业、客观、数据驱动
- 每个模块开头有简短概述
- 数据指标配合文字说明
- 结论性语句使用加粗或指标卡片突出
- 服务亮点用 bullet 列表
- 风险分析使用对比结构（有保养 vs 无保养）

## 四、AI 文案生成点位

### 4.1 模块7: 总结（核心）

| 文案段落 | 当前方式 | AI 生成方式 |
|----------|----------|-------------|
| 服务亮点总结 | 静态模板 | LLM 基于前6模块数据生成 |
| 关键发现 | 无 | LLM 分析数据趋势生成 |
| 改进建议 | 无 | LLM 基于故障/维护数据生成 |
| 下一年度展望 | 无 | LLM 基于历史趋势预测 |

**Prompt 结构：**
```
系统提示：你是 Cytiva 的服务报告撰写专家，负责为客户生成专业的服务总结报告。
参考风格：[齐鲁制药模板的关键文案片段]

用户提示：
请基于以下服务数据生成服务亮点总结：

【客户信息】
- 客户名称：{customer_name}
- 设备数量：{total_devices}
- 合同类型：{contract_type}

【服务执行】
- 总工单数：{total_work_orders}
- 保养工单：{pm_orders}
- 维修工单：{repair_orders}
- 总工时：{total_hours}

【故障分析】
- 故障设备数：{fault_devices}
- 故障率：{fault_ratio}
- 主要故障类型：{top_fault_types}

【维护保养】
- PM 执行率：{pm_rate}
- 配件投入：{parts_cost}

【ROI】
- 总投入：{total_investment}

请生成：
1. 服务亮点总结（3-5个要点）
2. 关键发现（2-3个数据洞察）
3. 改进建议（2-3条可操作建议）
```

### 4.2 模块4: 故障分析（辅助）

| 文案段落 | 当前方式 | AI 生成方式 |
|----------|----------|-------------|
| 高频故障根因分析 | 人工填写 | AI 初步分析 + 人工审核 |
| 故障趋势解读 | 无 | LLM 基于年度数据生成 |

### 4.3 模块5: 维护保养（辅助）

| 文案段落 | 当前方式 | AI 生成方式 |
|----------|----------|-------------|
| 保养效果评估 | 无 | LLM 基于 PM 数据生成 |
| 维保建议 | 人工填写 | AI 初步建议 + 人工审核 |

## 五、技术实现

### 5.1 新增文件：`llm_service.py`

```python
"""
AURA LLM 服务模块
封装 LLM API 调用，提供文案生成功能
"""

import requests
import json

class LLMService:
    def __init__(self, api_key, base_url, model="mimo-V2.5"):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    def generate_summary(self, data: dict) -> dict:
        """生成模块7总结文案"""
        prompt = self._build_summary_prompt(data)
        response = self._call_llm(prompt)
        return self._parse_summary_response(response)

    def generate_fault_analysis(self, fault_data: dict) -> str:
        """生成故障分析建议"""
        prompt = self._build_fault_prompt(fault_data)
        return self._call_llm(prompt)

    def generate_maintenance_advice(self, maint_data: dict) -> str:
        """生成维保建议"""
        prompt = self._build_maintenance_prompt(maint_data)
        return self._call_llm(prompt)

    def _call_llm(self, prompt: str) -> str:
        """调用 LLM API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self._get_system_prompt()},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        return """你是 Cytiva 的服务报告撰写专家。你的任务是基于服务数据生成专业、客观、数据驱动的报告文案。

文案风格要求：
1. 使用中文，专业术语准确
2. 数据引用精确，与原始数据一致
3. 结论基于数据，不夸大不缩小
4. 使用 bullet 列表呈现要点
5. 风险分析使用对比结构
6. 语言简洁有力，避免冗余"""

    def _build_summary_prompt(self, data: dict) -> str:
        """构建总结生成 prompt"""
        # ... 详见实现
        pass
```

### 5.2 修改 `app.py` — 模块7 页面

在模块7页面添加：
1. **"AI 生成"按钮** — 触发 LLM 生成文案
2. **生成中状态显示** — spinner + 进度提示
3. **文案预览区** — 显示 AI 生成的文案
4. **人工编辑区** — 用户可修改 AI 生成的内容
5. **"确认使用"按钮** — 将文案保存到 session_state

### 5.3 Streamlit Cloud 兼容性

- API Key 通过 `st.secrets` 管理（Streamlit Cloud 支持）
- 本地开发时使用环境变量或 `.streamlit/secrets.toml`

## 六、开发步骤

| 步骤 | 内容 | 预计时间 |
|------|------|----------|
| 1 | 创建 `llm_service.py`，封装 LLM 调用 | 1 小时 |
| 2 | 设计 Prompt 模板（总结/故障/维保） | 1 小时 |
| 3 | 修改模块7页面，添加 AI 生成按钮 | 1 小时 |
| 4 | 集成测试：上传数据 → AI 生成 → 人工编辑 | 1 小时 |
| 5 | 优化：错误处理、加载状态、重试机制 | 0.5 小时 |

## 七、测试计划

### 本地测试
1. 使用天士力数据上传测试
2. 点击"AI 生成"按钮，验证 LLM 调用
3. 检查生成文案的质量和准确性
4. 测试人工编辑功能
5. 测试错误处理（网络超时、API 错误等）

### 用户测试
1. 上传数据后，AI 生成文案
2. 人工审核文案内容
3. 修改不满意的部分
4. 确认保存

## 八、注意事项

1. **数据安全：** API Key 不提交到 GitHub，使用 st.secrets 管理
2. **文案质量：** AI 生成的文案必须人工审核后才能确认
3. **错误处理：** LLM 调用失败时，回退到静态模板
4. **成本控制：** 每次生成限制 token 数量，避免过度消耗
5. **模型切换：** 代码设计为可配置模型，方便后续切换
