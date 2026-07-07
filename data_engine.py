"""
AURA 数据处理引擎 v2.2
Claude Code 审查优化：安全除法、安全类型转换、工作簿资源清理
"""

import json
from datetime import datetime
from collections import defaultdict, Counter

import openpyxl


def _safe_float(val, default=0.0):
    """安全浮点数转换，处理 N/A、空值、格式化数字"""
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def _safe_div(numerator, denominator, default="0%"):
    """安全除法，避免 ZeroDivisionError"""
    if not denominator:
        return default
    return numerator / denominator


class AURADataEngine:
    """AURA 数据处理引擎"""

    REQUIRED_SHEETS = ['Summary', 'consumption', 'parts']

    def __init__(self, excel_path):
        self.excel_path = excel_path
        self.wb = openpyxl.load_workbook(excel_path, data_only=True)
        self._validate_sheets()
        self.summary_ws = self.wb['Summary']
        self.consumption_ws = self.wb['consumption']
        self.parts_ws = self.wb['parts']

        self.result = {
            'meta': {},
            'module1_service_intro': {},
            'module2_equipment': {},
            'module3_service_overview': {},
            'module4_fault_analysis': {},
            'module5_maintenance': {},
            'module6_roi': {},
            'module7_summary': {},
            'manual_fields': [],
        }

    def close(self):
        """释放工作簿资源"""
        if self.wb:
            self.wb.close()
            self.wb = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def __del__(self):
        self.close()

    def _validate_sheets(self):
        missing = [s for s in self.REQUIRED_SHEETS if s not in self.wb.sheetnames]
        if missing:
            raise ValueError(f"Excel 缺少必需的 Sheet: {', '.join(missing)}")

    def run_all(self):
        """执行全部统计（单次遍历 consumption）"""
        try:
            self._parse_consumption_data()
            self._parse_meta()
            self._module2_equipment()
            self._module3_service_overview()
            self._module4_fault_analysis()
            self._module5_maintenance()
            self._module6_roi()
            self._mark_manual_fields()
            return self.result
        finally:
            self.close()

    def _parse_consumption_data(self):
        """单次遍历 consumption 表，提取所有需要的数据"""
        self._consumption_rows = []
        dates = []
        account = None

        for row in self.consumption_ws.iter_rows(min_row=2, max_row=self.consumption_ws.max_row, values_only=True):
            if not row[8]:  # skip rows without WO number
                continue

            account = account or row[5]
            ip = row[1]
            desc = row[2]
            contract = row[7]
            wo_num = row[8]
            wo_type = row[10]
            created = row[11]
            sub_type = row[13]
            time_val = _safe_float(row[21])
            price_val = _safe_float(row[20])

            if created:
                try:
                    dates.append(str(created)[:10])
                except Exception:
                    pass

            self._consumption_rows.append({
                'ip': ip, 'desc': desc, 'contract': contract,
                'wo_num': wo_num, 'wo_type': wo_type, 'created': created,
                'sub_type': sub_type, 'time': time_val, 'price': price_val,
            })

        self._account = account
        self._dates = dates

    def _parse_meta(self):
        self.result['meta'] = {
            'customer_name': self._account or '未知客户',
            'data_source': 'SFDC',
            'date_range': {
                'start': min(self._dates) if self._dates else '未知',
                'end': max(self._dates) if self._dates else '未知',
            },
            'summary_rows': self.summary_ws.max_row - 5,
            'consumption_rows': self.consumption_ws.max_row - 1,
            'parts_rows': self.parts_ws.max_row - 1,
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }

    def _module2_equipment(self):
        devices = {}
        for r in self._consumption_rows:
            ip = r['ip']
            if ip and 'Total' not in str(ip):
                if ip not in devices:
                    devices[ip] = {
                        'installed_product': ip,
                        'ip_description': r['desc'] or '',
                        'contract': r['contract'] or '',
                        'work_orders': set(),
                    }
                devices[ip]['work_orders'].add(r['wo_num'])

        equipment_list = []
        for ip, info in sorted(devices.items()):
            equipment_list.append({
                'installed_product': ip,
                'ip_description': info['ip_description'],
                'contract': info['contract'],
                'wo_count': len(info['work_orders']),
                'install_date': '',
                'production_line': '',
                'department': '',
            })

        type_counter = Counter(info['ip_description'] for info in devices.values() if info['ip_description'])

        covered = sum(1 for d in devices.values() if d['contract'])
        uncovered = len(devices) - covered

        self.result['module2_equipment'] = {
            'total_devices': len(devices),
            'equipment_list': equipment_list,
            'type_distribution': dict(type_counter),
            'contract_coverage': {
                'covered': covered,
                'uncovered': uncovered,
                'coverage_rate': f'{_safe_div(covered, len(devices), 0)*100:.1f}%' if devices else '0%',
            },
        }

    def _module3_service_overview(self):
        wo_by_type = defaultdict(set)
        wo_by_year_type = defaultdict(lambda: defaultdict(set))
        total_time_by_type = defaultdict(float)

        for r in self._consumption_rows:
            wo_by_type[r['wo_type']].add(r['wo_num'])
            if r['created']:
                year = str(r['created'])[:4]
                wo_by_year_type[year][r['wo_type']].add(r['wo_num'])
            total_time_by_type[r['wo_type']] += r['time']

        all_wos = set()
        for wos in wo_by_type.values():
            all_wos.update(wos)

        type_stats = [
            {'type': t, 'count': len(w), 'percentage': f'{_safe_div(len(w), len(all_wos), 0)*100:.1f}%'}
            for t, w in sorted(wo_by_type.items())
        ]

        year_trend = []
        for year in sorted(wo_by_year_type.keys()):
            year_data = {'year': year}
            total = 0
            for wo_type, wos in wo_by_year_type[year].items():
                year_data[wo_type] = len(wos)
                total += len(wos)
            year_data['total'] = total
            year_trend.append(year_data)

        self.result['module3_service_overview'] = {
            'total_work_orders': len(all_wos),
            'type_stats': type_stats,
            'year_trend': year_trend,
            'time_by_type': {k: round(v, 1) for k, v in total_time_by_type.items()},
            'total_time_hours': round(sum(total_time_by_type.values()), 1),
            'kpi': {
                'ftf': '', 'customer_downtime': '', 'onsite_response_time': '',
                'customer_satisfaction': '', 'within_sla': '',
            },
        }

    def _module4_fault_analysis(self):
        repair_wos = set()
        repair_devices = set()
        repair_by_device = defaultdict(int)
        repair_by_year = defaultdict(int)
        all_devices = set()

        for r in self._consumption_rows:
            if r['ip']:
                all_devices.add(r['ip'])
            if r['wo_type'] == 'Repair':
                repair_wos.add(r['wo_num'])
                if r['ip']:
                    repair_devices.add(r['ip'])
                    repair_by_device[r['ip']] += 1
                if r['created']:
                    year = str(r['created'])[:4]
                    repair_by_year[year] += 1

        fault_types = Counter()
        for row in self.summary_ws.iter_rows(min_row=6, max_row=self.summary_ws.max_row, values_only=True):
            if row[6] == 'Repair' and row[12]:
                fault_types[row[12]] += 1

        self.result['module4_fault_analysis'] = {
            'total_faults': len(repair_wos),
            'fault_devices': len(repair_devices),
            'fault_device_ratio': f'{_safe_div(len(repair_devices), len(all_devices), 0)*100:.1f}%' if all_devices else '0%',
            'fault_by_device': dict(repair_by_device),
            'fault_by_year': dict(repair_by_year),
            'fault_type_distribution': dict(fault_types),
        }

    def _module5_maintenance(self):
        pm_wos = set()
        pm_parts_cost = 0
        pm_labor_hours = 0
        pm_by_year = defaultdict(int)

        for r in self._consumption_rows:
            if r['wo_type'] == 'PM':
                pm_wos.add(r['wo_num'])
                if r['sub_type'] == 'Parts':
                    pm_parts_cost += r['price']
                if r['sub_type'] == 'Labor':
                    pm_labor_hours += r['time']
                if r['created']:
                    year = str(r['created'])[:4]
                    pm_by_year[year] += 1

        self.result['module5_maintenance'] = {
            'total_pm_plans': len(pm_wos),
            'executed': len(pm_wos),
            'not_executed': '',
            'completion_rate': '',
            'parts_cost': round(pm_parts_cost, 2),
            'labor_hours': round(pm_labor_hours, 1),
            'pm_by_year': dict(pm_by_year),
            'risk_analysis': '',
            'optimization_plan': '',
        }

    def _module6_roi(self):
        parts_by_wo_type = defaultdict(float)
        total_investment = 0

        for row in self.parts_ws.iter_rows(min_row=2, max_row=self.parts_ws.max_row, values_only=True):
            wo_type = row[3]
            price = _safe_float(row[6])
            parts_by_wo_type[wo_type] += price
            total_investment += price

        repair_parts_cost = parts_by_wo_type.get('Repair', 0)
        pm_parts_cost = parts_by_wo_type.get('PM', 0)

        total_consumption = sum(r['price'] for r in self._consumption_rows)

        self.result['module6_roi'] = {
            'parts_summary': {
                'total_parts_cost': round(total_investment, 2),
                'pm_parts': round(pm_parts_cost, 2),
                'repair_parts': round(repair_parts_cost, 2),
                'parts_count': self.parts_ws.max_row - 1,
            },
            'total_investment': {
                'total': round(total_consumption, 2),
            },
            'out_of_contract': {
                'total': round(repair_parts_cost, 2),
            },
        }

    def _mark_manual_fields(self):
        self.result['manual_fields'] = [
            {'module': '2-设备清单', 'field': '装机日期', 'who': '工程师', 'note': '用于计算设备年限分布'},
            {'module': '2-设备清单', 'field': '产线/部门', 'who': '工程师', 'note': '用于按产线/部门分布统计'},
            {'module': '3-服务总览', 'field': 'FTF', 'who': '工程师/SFDC', 'note': '首次修复率'},
            {'module': '3-服务总览', 'field': 'Customer Downtime', 'who': '工程师/SFDC', 'note': '客户停机时间'},
            {'module': '3-服务总览', 'field': 'Onsite Response Time', 'who': '工程师/SFDC', 'note': '现场响应时间'},
            {'module': '3-服务总览', 'field': '客户满意度', 'who': '工程师', 'note': '客户满意度评分'},
            {'module': '3-服务总览', 'field': 'within SLA', 'who': '工程师/SFDC', 'note': 'SLA 达标率'},
            {'module': '4-故障分析', 'field': '高频故障根因分析', 'who': '工程师', 'note': '故障根因、现象、处理方式'},
            {'module': '4-故障分析', 'field': 'Highlight Case', 'who': 'ZM', 'note': 'AI识别范围 + ZM确认'},
            {'module': '5-维护保养', 'field': '未执行保养计划数', 'who': '工程师', 'note': '用于计算完成率'},
            {'module': '5-维护保养', 'field': '保养发现的问题', 'who': 'ZM', 'note': '设备隐患、异常、潜在故障'},
            {'module': '5-维护保养', 'field': '不做保养风险分析', 'who': 'ZM', 'note': '结合客户情况手动输入'},
            {'module': '5-维护保养', 'field': '下一年度维保计划', 'who': '工程师', 'note': '专项保养计划、优化方案'},
            {'module': '6-ROI', 'field': '有保养/无保养故障率差值', 'who': '公司固定值', 'note': 'ROI核心参数'},
            {'module': '6-ROI', 'field': '单位产值', 'who': '销售', 'note': 'ROI停机回报计算'},
            {'module': '6-ROI', 'field': '单次维修平均金额', 'who': '确认/推算', 'note': 'ROI维修成本计算'},
            {'module': '6-ROI', 'field': '设备价值核算标准', 'who': '确认', 'note': '设备寿命延长价值'},
            {'module': '6-ROI', 'field': '保外配件折扣率', 'who': 'service sales', 'note': '降本增效分析'},
        ]

    def get_parts_summary(self):
        parts = []
        for row in self.parts_ws.iter_rows(min_row=2, max_row=self.parts_ws.max_row, values_only=True):
            parts.append({
                'ip_description': row[0] or '',
                'installed_product': row[1] or '',
                'work_order': row[2] or '',
                'work_order_type': row[3] or '',
                'part': row[4] or '',
                'quantity': row[5] or 0,
                'price': _safe_float(row[6]),
            })
        return parts

    def save_json(self, output_path):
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
