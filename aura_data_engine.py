"""
AURA 数据处理引擎 v2.0
流程：自动统计 → 输出结构化结果 → 人工审核修改 → 生成报告

严格按 AURA 项目需求表执行：
- 自动统计：从 SFDC Excel 自动计算
- 人工审核：所有统计数据均可编辑
- 手动录入：标记需工程师/销售填写的字段
"""

import json
import sys
from datetime import datetime
from collections import defaultdict, Counter

import openpyxl

sys.stdout.reconfigure(encoding='utf-8')


class AURADataEngine:
    """AURA 数据处理引擎"""

    def __init__(self, excel_path):
        self.excel_path = excel_path
        self.wb = openpyxl.load_workbook(excel_path, data_only=True)
        self.summary_ws = self.wb['Summary']
        self.consumption_ws = self.wb['consumption']
        self.parts_ws = self.wb['parts']

        # 统计结果容器
        self.result = {
            'meta': {},
            'module1_service_intro': {},
            'module2_equipment': {},
            'module3_service_overview': {},
            'module4_fault_analysis': {},
            'module5_maintenance': {},
            'module6_roi': {},
            'module7_summary': {},
            'manual_fields': [],  # 需人工填写的字段清单
        }

    def run_all(self):
        """执行全部统计"""
        self._parse_meta()
        self._module2_equipment()
        self._module3_service_overview()
        self._module4_fault_analysis()
        self._module5_maintenance()
        self._module6_roi()
        self._mark_manual_fields()
        return self.result

    # ─────────────────────────────────────────────
    # 元数据解析
    # ─────────────────────────────────────────────
    def _parse_meta(self):
        """解析数据元信息"""
        # 从 consumption 表获取客户名
        account = None
        for row in self.consumption_ws.iter_rows(min_row=2, max_row=2, values_only=True):
            account = row[5]  # Account column

        # 时间范围
        dates = []
        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            if row[11]:  # Created Date Time
                try:
                    d = str(row[11])[:10]
                    dates.append(d)
                except:
                    pass

        self.result['meta'] = {
            'customer_name': account or '未知客户',
            'data_source': 'SFDC',
            'date_range': {
                'start': min(dates) if dates else '未知',
                'end': max(dates) if dates else '未知',
            },
            'summary_rows': self.summary_ws.max_row - 5,
            'consumption_rows': self.consumption_ws.max_row - 1,
            'parts_rows': self.parts_ws.max_row - 1,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }

    # ─────────────────────────────────────────────
    # 模块2：设备清单（自动统计 → 人工审核）
    # ─────────────────────────────────────────────
    def _module2_equipment(self):
        """模块2：设备资产全景"""
        devices = {}
        contracts = {}

        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            ip = row[1]      # Installed Product
            desc = row[2]    # IP Description
            contract = row[7]  # Service Contract

            if ip and 'Total' not in str(ip):
                if ip not in devices:
                    devices[ip] = {
                        'installed_product': ip,
                        'ip_description': desc or '',
                        'contract': contract or '',
                        'work_orders': set(),
                    }
                if row[8]:
                    devices[ip]['work_orders'].add(row[8])

                if contract and ip not in contracts:
                    contracts[ip] = contract

        # 从 Summary 获取装机日期
        install_dates = {}
        for row in self.summary_ws.iter_rows(min_row=6, max_row=self.summary_ws.max_row, values_only=True):
            ip = row[0]
            if ip and 'Total' not in str(ip) and ip not in install_dates:
                # 装机日期不在 consumption 表中，从 Summary 的 first WO date 推算
                pass

        # 设备资产总表
        equipment_list = []
        for ip, info in sorted(devices.items()):
            equipment_list.append({
                'installed_product': ip,
                'ip_description': info['ip_description'],
                'contract': info['contract'],
                'wo_count': len(info['work_orders']),
                # 以下字段需人工补充
                'install_date': '【需人工填写】',
                'production_line': '【需人工填写】',
                'department': '【需人工填写】',
            })

        # 设备类型分布
        type_counter = Counter()
        for info in devices.values():
            desc = info['ip_description']
            if desc:
                type_counter[desc] += 1

        # 合同覆盖情况
        covered = sum(1 for d in devices.values() if d['contract'])
        uncovered = len(devices) - covered

        self.result['module2_equipment'] = {
            'total_devices': len(devices),
            'equipment_list': equipment_list,
            'type_distribution': dict(type_counter),
            'contract_coverage': {
                'covered': covered,
                'uncovered': uncovered,
                'coverage_rate': f'{covered/len(devices)*100:.1f}%' if devices else '0%',
            },
            'note': '设备年限分布需要装机日期数据，当前需人工补充',
        }

    # ─────────────────────────────────────────────
    # 模块3：服务总览（自动统计 → 人工审核）
    # ─────────────────────────────────────────────
    def _module3_service_overview(self):
        """模块3：服务状况总览"""
        # 工单统计
        wo_by_type = defaultdict(set)
        wo_by_year_type = defaultdict(lambda: defaultdict(set))
        wo_by_device = defaultdict(set)

        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            wo_num = row[8]     # Work Order Number
            wo_type = row[10]   # Work Order Type
            device = row[1]     # Installed Product
            created = row[11]   # Created Date Time

            if wo_num and wo_type:
                wo_by_type[wo_type].add(wo_num)
                if device:
                    wo_by_device[device].add(wo_num)
                if created:
                    year = str(created)[:4]
                    wo_by_year_type[year][wo_type].add(wo_num)

        # 总工单数
        all_wos = set()
        for wos in wo_by_type.values():
            all_wos.update(wos)

        # 分类统计
        type_stats = []
        for wo_type, wos in sorted(wo_by_type.items()):
            type_stats.append({
                'type': wo_type,
                'count': len(wos),
                'percentage': f'{len(wos)/len(all_wos)*100:.1f}%',
            })

        # 年度趋势
        year_trend = []
        for year in sorted(wo_by_year_type.keys()):
            year_data = {'year': year}
            total = 0
            for wo_type, wos in wo_by_year_type[year].items():
                year_data[wo_type] = len(wos)
                total += len(wos)
            year_data['total'] = total
            year_trend.append(year_data)

        # 工时统计
        total_time_by_type = defaultdict(float)
        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            wo_type = row[10]
            time_val = float(row[21]) if row[21] else 0
            if wo_type:
                total_time_by_type[wo_type] += time_val

        self.result['module3_service_overview'] = {
            'total_work_orders': len(all_wos),
            'type_stats': type_stats,
            'year_trend': year_trend,
            'time_by_type': {k: round(v, 1) for k, v in total_time_by_type.items()},
            'total_time_hours': round(sum(total_time_by_type.values()), 1),
            'kpi': {
                'ftf': '【需人工填写或从SFDC拉取】',
                'customer_downtime': '【需人工填写或从SFDC拉取】',
                'onsite_response_time': '【需人工填写或从SFDC拉取】',
                'customer_satisfaction': '【需人工填写】',
                'within_sla': '【需人工填写或从SFDC拉取】',
            },
        }

    # ─────────────────────────────────────────────
    # 模块4：故障分析（自动统计 + AI识别 → 人工审核补充）
    # ─────────────────────────────────────────────
    def _module4_fault_analysis(self):
        """模块4：故障分析"""
        repair_wos = set()
        repair_devices = set()
        repair_by_device = defaultdict(int)
        repair_by_year = defaultdict(int)
        non_worktime_wos = []  # 非工作时间工单（AI识别）

        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            wo_num = row[8]
            wo_type = row[10]
            device = row[1]
            created = row[11]   # Created Date Time
            start_time = row[16]  # Start Date and Time

            if wo_type == 'Repair' and wo_num:
                repair_wos.add(wo_num)
                if device:
                    repair_devices.add(device)
                    repair_by_device[device] += 1
                if created:
                    year = str(created)[:4]
                    repair_by_year[year] += 1

                # AI识别：非工作时间工单（周末或节假日）
                if start_time:
                    try:
                        dt = str(start_time)
                        # 简单判断：如果日期包含周末标记
                        # 实际需要更精确的日期解析
                    except:
                        pass

        # 故障设备占比
        all_devices = set()
        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            if row[1]:
                all_devices.add(row[1])

        # 高频故障统计（从 Summary 表的 Line Sub Type 分析）
        fault_types = Counter()
        for row in self.summary_ws.iter_rows(min_row=6, max_row=self.summary_ws.max_row, values_only=True):
            wo_type = row[6]  # Work Order Type
            line_sub = row[12]  # Line Sub Type
            if wo_type == 'Repair' and line_sub:
                fault_types[line_sub] += 1

        self.result['module4_fault_analysis'] = {
            'total_faults': len(repair_wos),
            'fault_devices': len(repair_devices),
            'fault_device_ratio': f'{len(repair_devices)/len(all_devices)*100:.1f}%' if all_devices else '0%',
            'fault_by_device': dict(repair_by_device),
            'fault_by_year': dict(repair_by_year),
            'fault_type_distribution': dict(fault_types),
            'high_freq_faults': {
                'note': '高频故障来源于系统数据，工程师可手动添加更多高频故障',
                'auto_data': dict(fault_types),
                'manual_add': '【工程师手动添加高频故障】',
            },
            'root_cause_analysis': '【需工程师手动录入：故障根因、现象、处理方式】',
            'highlight_cases': {
                'non_worktime_wos': '【AI识别非工作时间工单，待实现】',
                'highlight_cases': '【ZM识别Highlight Case，人工录入】',
            },
        }

    # ─────────────────────────────────────────────
    # 模块5：维护保养（自动统计 → 人工审核补充）
    # ─────────────────────────────────────────────
    def _module5_maintenance(self):
        """模块5：维护保养"""
        pm_wos = set()
        pm_parts_cost = 0
        pm_labor_hours = 0
        pm_by_year = defaultdict(int)

        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            wo_type = row[10]
            wo_num = row[8]
            sub_type = row[13]
            time_val = float(row[21]) if row[21] else 0
            price_val = float(row[20]) if row[20] else 0
            created = row[11]

            if wo_type == 'PM' and wo_num:
                pm_wos.add(wo_num)
                if sub_type == 'Parts':
                    pm_parts_cost += price_val
                if sub_type == 'Labor':
                    pm_labor_hours += time_val
                if created:
                    year = str(created)[:4]
                    pm_by_year[year] += 1

        self.result['module5_maintenance'] = {
            'total_pm_plans': len(pm_wos),
            'executed': len(pm_wos),  # SFDC 中的 PM 工单即已执行
            'not_executed': '【需人工填写：未执行的保养计划数】',
            'completion_rate': '【需人工填写：基于计划总数计算】',
            'parts_cost': round(pm_parts_cost, 2),
            'labor_hours': round(pm_labor_hours, 1),
            'pm_by_year': dict(pm_by_year),
            'issues_found': '【需ZM手动录入：保养中发现的设备隐患、异常、潜在故障】',
            'risk_analysis': '【需ZM结合客户情况手动输入：不做保养的风险分析】',
            'optimization_plan': {
                'daily_maintenance': '【引用TS标准维护文件】',
                'next_year_plan': '【需工程师编写：下一年度专项保养计划、优化方案】',
            },
        }

    # ─────────────────────────────────────────────
    # 模块6：ROI（自动计算 → 人工审核）
    # ─────────────────────────────────────────────
    def _module6_roi(self):
        """模块6：ROI分析"""
        # 配件消耗统计
        parts_by_wo_type = defaultdict(float)
        parts_detail = []
        total_investment = 0

        for row in self.parts_ws.iter_rows(min_row=2, max_row=self.parts_ws.max_row, values_only=True):
            desc = row[0]       # IP Description
            device = row[1]     # Installed Product
            wo_num = row[2]     # Work Order Number
            wo_type = row[3]    # Work Order Type
            part = row[4]       # Part
            qty = row[5]        # Line Qty
            price = float(row[6]) if row[6] else 0  # Total Line Price

            parts_by_wo_type[wo_type] += price
            total_investment += price

            parts_detail.append({
                'ip_description': desc,
                'installed_product': device,
                'work_order': wo_num,
                'work_order_type': wo_type,
                'part': part,
                'quantity': qty,
                'price': round(price, 2),
            })

        # 保外维修金额（Repair 类型的配件）
        repair_parts_cost = parts_by_wo_type.get('Repair', 0)
        pm_parts_cost = parts_by_wo_type.get('PM', 0)

        # 总投入（consumption 表）
        total_consumption = 0
        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            if row[20]:
                total_consumption += float(row[20])

        self.result['module6_roi'] = {
            'parts_summary': {
                'total_parts_cost': round(total_investment, 2),
                'pm_parts': round(pm_parts_cost, 2),
                'repair_parts': round(repair_parts_cost, 2),
                'parts_count': self.parts_ws.max_row - 1,
            },
            'total_investment': {
                'total': round(total_consumption, 2),
                'pm_total': '【自动统计PM部分】',
                'repair_total': '【自动统计Repair部分】',
            },
            'roi_calculations': {
                'downtime_reduction': {
                    'formula': '(有保养故障率 - 无保养故障率) × customer downtime × 单位产值',
                    'failure_rate_diff': '【固定值，需确认】',
                    'customer_downtime': '【需从SFDC拉取或人工填写】',
                    'unit_output_value': '【需销售录入】',
                },
                'repair_cost_reduction': {
                    'formula': '(有保养故障率 - 无保养故障率) × 单次维修平均金额',
                    'failure_rate_diff': '【固定值，需确认】',
                    'avg_repair_cost': '【需确认或从历史数据推算】',
                },
                'equipment_lifespan': '【需依据设备价值核算标准计算】',
            },
            'out_of_contract': {
                'total': round(repair_parts_cost, 2),
                'trend': '【自动统计年度趋势】',
            },
            'cost_saving': '【需service sales提供：保外配件保养额外折扣】',
        }

    # ─────────────────────────────────────────────
    # 标记需人工填写的字段
    # ─────────────────────────────────────────────
    def _mark_manual_fields(self):
        """汇总所有需人工填写的字段"""
        self.result['manual_fields'] = [
            # 模块2
            {'module': '2-设备清单', 'field': '装机日期', 'who': '工程师', 'note': '用于计算设备年限分布'},
            {'module': '2-设备清单', 'field': '产线/部门', 'who': '工程师', 'note': '用于按产线/部门分布统计'},
            {'module': '2-设备清单', 'field': '设备年限分布（可选）', 'who': '工程师', 'note': '需要装机日期后自动计算'},
            # 模块3
            {'module': '3-服务总览', 'field': 'FTF', 'who': '工程师/SFDC', 'note': '首次修复率'},
            {'module': '3-服务总览', 'field': 'Customer Downtime', 'who': '工程师/SFDC', 'note': '客户停机时间'},
            {'module': '3-服务总览', 'field': 'Onsite Response Time', 'who': '工程师/SFDC', 'note': '现场响应时间'},
            {'module': '3-服务总览', 'field': '客户满意度', 'who': '工程师', 'note': '客户满意度评分'},
            {'module': '3-服务总览', 'field': 'within SLA', 'who': '工程师/SFDC', 'note': 'SLA 达标率'},
            # 模块4
            {'module': '4-故障分析', 'field': '高频故障根因分析', 'who': '工程师', 'note': '故障根因、现象、处理方式'},
            {'module': '4-故障分析', 'field': 'Highlight Case', 'who': 'ZM', 'note': 'AI识别范围 + ZM确认'},
            # 模块5
            {'module': '5-维护保养', 'field': '未执行保养计划数', 'who': '工程师', 'note': '用于计算完成率'},
            {'module': '5-维护保养', 'field': '保养发现的问题', 'who': 'ZM', 'note': '设备隐患、异常、潜在故障'},
            {'module': '5-维护保养', 'field': '不做保养风险分析', 'who': 'ZM', 'note': '结合客户情况手动输入'},
            {'module': '5-维护保养', 'field': '下一年度维保计划', 'who': '工程师', 'note': '专项保养计划、优化方案'},
            # 模块6
            {'module': '6-ROI', 'field': '有保养/无保养故障率差值', 'who': '公司固定值', 'note': 'ROI核心参数'},
            {'module': '6-ROI', 'field': '单位产值', 'who': '销售', 'note': 'ROI停机回报计算'},
            {'module': '6-ROI', 'field': '单次维修平均金额', 'who': '确认/推算', 'note': 'ROI维修成本计算'},
            {'module': '6-ROI', 'field': '设备价值核算标准', 'who': '确认', 'note': '设备寿命延长价值'},
            {'module': '6-ROI', 'field': '保外配件折扣率', 'who': 'service sales', 'note': '降本增效分析'},
        ]

    # ─────────────────────────────────────────────
    # 输出
    # ─────────────────────────────────────────────
    def save_json(self, output_path):
        """保存为 JSON（供人工审核）"""
        # 将 set 转为 list 以便 JSON 序列化
        def convert(obj):
            if isinstance(obj, set):
                return sorted(list(obj))
            if isinstance(obj, dict):
                return {k: convert(v) for k, v in obj.items()}
            if isinstance(obj, list):
                return [convert(i) for i in obj]
            return obj

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(convert(self.result), f, ensure_ascii=False, indent=2)
        print(f'JSON saved to: {output_path}')

    def print_summary(self):
        """打印统计摘要"""
        r = self.result
        meta = r['meta']
        eq = r['module2_equipment']
        srv = r['module3_service_overview']
        fault = r['module4_fault_analysis']
        maint = r['module5_maintenance']
        roi = r['module6_roi']

        print('=' * 60)
        print(f'AURA 数据统计结果 — {meta["customer_name"]}')
        print(f'数据时间范围: {meta["date_range"]["start"]} ~ {meta["date_range"]["end"]}')
        print(f'生成时间: {meta["generated_at"]}')
        print('=' * 60)

        print(f'\n【模块2】设备清单')
        print(f'  设备总数: {eq["total_devices"]}')
        print(f'  合同覆盖: {eq["contract_coverage"]["covered"]}台 ({eq["contract_coverage"]["coverage_rate"]})')
        print(f'  设备类型: {eq["type_distribution"]}')

        print(f'\n【模块3】服务总览')
        print(f'  总工单数: {srv["total_work_orders"]}')
        print(f'  总工时: {srv["total_time_hours"]}h')
        for ts in srv['type_stats']:
            print(f'    {ts["type"]}: {ts["count"]} ({ts["percentage"]})')
        print(f'  年度趋势:')
        for yt in srv['year_trend']:
            print(f'    {yt["year"]}: {yt}')

        print(f'\n【模块4】故障分析')
        print(f'  故障工单: {fault["total_faults"]}')
        print(f'  故障设备: {fault["fault_devices"]}台 ({fault["fault_device_ratio"]})')
        print(f'  故障分布(按设备): {fault["fault_by_device"]}')
        print(f'  故障分布(按年): {fault["fault_by_year"]}')

        print(f'\n【模块5】维护保养')
        print(f'  PM工单数: {maint["total_pm_plans"]}')
        print(f'  配件费用: ¥{maint["parts_cost"]:,.2f}')
        print(f'  人工工时: {maint["labor_hours"]}h')

        print(f'\n【模块6】ROI')
        print(f'  配件总金额: ¥{roi["parts_summary"]["total_parts_cost"]:,.2f}')
        print(f'  PM配件: ¥{roi["parts_summary"]["pm_parts"]:,.2f}')
        print(f'  Repair配件: ¥{roi["parts_summary"]["repair_parts"]:,.2f}')
        print(f'  总投入: ¥{roi["total_investment"]["total"]:,.2f}')

        print(f'\n【需人工填写字段】共{len(r["manual_fields"])}项')
        for mf in r['manual_fields']:
            print(f'  [{mf["module"]}] {mf["field"]} — {mf["who"]}')


if __name__ == '__main__':
    excel_path = r'E:\基因组组装\网络药理学\11\.openclaw-attachments\20260706-103404-21e01e01-d5a-IBPPMYW21A100K-DFJ 20250321.xlsx'
    output_json = r'E:\cytiva\aura项目\aura_stats_output.json'

    engine = AURADataEngine(excel_path)
    result = engine.run_all()
    engine.print_summary()
    engine.save_json(output_json)
