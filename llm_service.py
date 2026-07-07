"""
AURA LLM 服务模块 v1.0
封装 LLM API 调用，提供文案生成功能
测试阶段使用 mimo-V2.5，正式上线后可切换模型
"""

import requests
import json


class LLMService:
    """LLM 文案生成服务"""

    def __init__(self, api_key, base_url, model="mimo-v2.5"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = 60

    def generate_summary(self, data: dict) -> dict:
        """
        生成模块7总结文案
        返回: {"highlights": str, "findings": str, "suggestions": str}
        """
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

    def _call_llm(self, user_prompt: str) -> str:
        """调用 LLM API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self._get_system_prompt()},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except requests.exceptions.Timeout:
            raise Exception("LLM 服务响应超时，请稍后重试")
        except requests.exceptions.RequestException as e:
            raise Exception(f"LLM 服务调用失败: {str(e)}")
        except (KeyError, IndexError) as e:
            raise Exception(f"LLM 返回格式异常: {str(e)}")

    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        return """你是 Cytiva 的服务报告撰写专家。你的任务是基于服务数据生成专业、客观、数据驱动的报告文案。

文案风格要求：
1. 使用中文，专业术语准确
2. 数据引用精确，与原始数据一致
3. 结论基于数据，不夸大不缩小
4. 使用 bullet 列表呈现要点
5. 风险分析使用对比结构
6. 语言简洁有力，避免冗余
7. 参考梅特勒-托利多服务报告的专业风格"""

    def _build_summary_prompt(self, data: dict) -> str:
        """构建总结生成 prompt"""
        meta = data.get('meta', {})
        eq = data.get('module2_equipment', {})
        srv = data.get('module3_service_overview', {})
        fault = data.get('module4_fault_analysis', {})
        maint = data.get('module5_maintenance', {})
        roi = data.get('module6_roi', {})

        prompt = f"""请基于以下服务数据，生成专业的服务亮点总结报告。

【客户信息】
- 客户名称：{meta.get('customer_name', '未知')}
- 设备数量：{eq.get('total_devices', 0)} 台
- 合同类型：Cytiva 服务合同
- 合同覆盖率：{eq.get('contract_coverage', {}).get('coverage_rate', '未知')}

【服务执行】
- 总工单数：{srv.get('total_work_orders', 0)} 单
- 保养工单：{maint.get('total_pm_plans', 0)} 单
- 维修工单：{fault.get('total_faults', 0)} 单
- 总工时：{srv.get('total_time_hours', 0)} 小时
- 总投入：¥{roi.get('total_investment', {}).get('total', 0):,.0f}

【故障分析】
- 故障设备数：{fault.get('fault_devices', 0)} 台
- 故障设备占比：{fault.get('fault_device_ratio', '未知')}
- 主要故障类型分布：{json.dumps(fault.get('fault_type_distribution', {}), ensure_ascii=False)}

【维护保养】
- PM 执行率：基于 {maint.get('total_pm_plans', 0)} 个保养工单
- 配件投入：¥{maint.get('parts_cost', 0):,.0f}
- 工时投入：{maint.get('labor_hours', 0)} 小时

请按以下格式生成：

## 一、服务亮点总结
（3-5个要点，每个要点用 bullet 列表，包含具体数据支撑）

## 二、关键发现
（2-3个数据洞察，分析趋势或异常）

## 三、改进建议
（2-3条可操作建议，基于数据分析）

## 四、下一年度展望
（基于历史趋势的简要预测和建议）"""

        return prompt

    def _build_fault_prompt(self, fault_data: dict) -> str:
        """构建故障分析 prompt"""
        prompt = f"""请基于以下故障数据，生成专业的故障分析解读。

【故障统计】
- 总故障数：{fault_data.get('total_faults', 0)} 单
- 故障设备数：{fault_data.get('fault_devices', 0)} 台
- 故障设备占比：{fault_data.get('fault_device_ratio', '未知')}

【故障类型分布】
{json.dumps(fault_data.get('fault_type_distribution', {}), ensure_ascii=False, indent=2)}

【年度趋势】
{json.dumps(fault_data.get('year_trend', []), ensure_ascii=False, indent=2)}

请生成：
1. 故障趋势分析（2-3句话）
2. 主要故障类型解读
3. 预防性建议（2-3条）"""

        return prompt

    def _build_maintenance_prompt(self, maint_data: dict) -> str:
        """构建维保建议 prompt"""
        prompt = f"""请基于以下维护保养数据，生成专业的维保效果评估和建议。

【保养统计】
- 保养工单数：{maint_data.get('total_pm_plans', 0)} 单
- 配件投入：¥{maint_data.get('parts_cost', 0):,.0f}
- 工时投入：{maint_data.get('labor_hours', 0)} 小时

请生成：
1. 保养效果评估（2-3句话）
2. 配件使用分析
3. 下一年度维保建议（2-3条）"""

        return prompt

    def _parse_summary_response(self, response: str) -> dict:
        """解析总结生成的响应"""
        sections = {
            'highlights': '',
            'findings': '',
            'suggestions': '',
            'outlook': ''
        }

        current_section = None
        lines = response.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if '服务亮点' in line or '一、' in line:
                current_section = 'highlights'
                continue
            elif '关键发现' in line or '二、' in line:
                current_section = 'findings'
                continue
            elif '改进建议' in line or '三、' in line:
                current_section = 'suggestions'
                continue
            elif '展望' in line or '四、' in line:
                current_section = 'outlook'
                continue

            if current_section:
                sections[current_section] += line + '\n'

        # 如果解析失败，返回原始响应作为 highlights
        if not any(sections.values()):
            sections['highlights'] = response

        return sections


def create_llm_service(api_key=None, base_url=None, model=None):
    """
    创建 LLM 服务实例
    优先使用传入参数，其次使用 secrets，最后使用默认值
    """
    import streamlit as st

    if api_key is None:
        try:
            api_key = st.secrets.get("LLM_API_KEY", "")
        except Exception:
            api_key = ""

    if base_url is None:
        try:
            base_url = st.secrets.get("LLM_BASE_URL", "https://token-plan-cn.xiaomimimo.com/v1")
        except Exception:
            base_url = "https://token-plan-cn.xiaomimimo.com/v1"

    if model is None:
        try:
            model = st.secrets.get("LLM_MODEL", "mimo-v2.5")
        except Exception:
            model = "mimo-v2.5"

    if not api_key:
        return None

    return LLMService(api_key=api_key, base_url=base_url, model=model)
