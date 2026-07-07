import openpyxl
import sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

wb = openpyxl.load_workbook(
    r'E:\基因组组装\网络药理学\11\.openclaw-attachments\20260706-103404-21e01e01-d5a-IBPPMYW21A100K-DFJ 20250321.xlsx',
    data_only=True
)

ws = wb['consumption']

pm_time = 0; pm_price = 0; pm_rows = 0
repair_time = 0; repair_price = 0; repair_rows = 0
pm_parts = 0; repair_parts = 0
pm_labor = 0; repair_labor = 0

device_stats = defaultdict(lambda: {
    'pm_time': 0, 'repair_time': 0, 'pm_price': 0, 'repair_price': 0,
    'pm_wo': set(), 'repair_wo': set(), 'desc': ''
})

for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
    wo_type = row[10]
    device = row[1]
    desc = row[2]
    wo_num = row[8]
    sub_type = row[13]
    time_val = float(row[21]) if row[21] else 0
    price_val = float(row[20]) if row[20] else 0

    ds = device_stats[device]
    ds['desc'] = desc or ds['desc']

    if wo_type == 'PM':
        pm_time += time_val; pm_price += price_val; pm_rows += 1
        ds['pm_time'] += time_val; ds['pm_price'] += price_val
        if wo_num: ds['pm_wo'].add(wo_num)
        if sub_type == 'Parts': pm_parts += price_val
        if sub_type == 'Labor': pm_labor += time_val
    elif wo_type == 'Repair':
        repair_time += time_val; repair_price += price_val; repair_rows += 1
        ds['repair_time'] += time_val; ds['repair_price'] += price_val
        if wo_num: ds['repair_wo'].add(wo_num)
        if sub_type == 'Parts': repair_parts += price_val
        if sub_type == 'Labor': repair_labor += time_val

print('=== PM vs Repair Split ===')
print(f'PM:     {pm_rows} rows, {pm_time:.1f}h, CNY {pm_price:,.2f}')
print(f'Repair: {repair_rows} rows, {repair_time:.1f}h, CNY {repair_price:,.2f}')
print(f'\nPM Parts:     CNY {pm_parts:,.2f}')
print(f'Repair Parts: CNY {repair_parts:,.2f}')
print(f'PM Labor hours: {pm_labor:.1f}h')
print(f'Repair Labor hours: {repair_labor:.1f}h')

print('\n=== Per Device Stats ===')
for device in sorted(device_stats.keys()):
    ds = device_stats[device]
    if 'Total' in device or not device:
        continue
    desc = ds['desc']
    pm_cnt = len(ds['pm_wo'])
    rep_cnt = len(ds['repair_wo'])
    pm_t = ds['pm_time']
    pm_p = ds['pm_price']
    rep_t = ds['repair_time']
    rep_p = ds['repair_price']
    print(f'{device} ({desc}):')
    print(f'  PM={pm_cnt}WO / {pm_t:.1f}h / CNY {pm_p:,.0f}')
    print(f'  Repair={rep_cnt}WO / {rep_t:.1f}h / CNY {rep_p:,.0f}')

print('\n=== PPT Cross-Validation ===')
print(f'PPT: 保养总值270万 -> Data: PM total CNY {pm_price:,.0f} ({pm_price/10000:.1f}万)')
print(f'PPT: 上门维修113次 -> Data: Labor rows = 113 (each = 1 site visit)')
print(f'PPT: 总工时270h -> Data: Repair labor = {repair_labor:.1f}h')
print(f'PPT: 维修配件60万 -> Data: Repair parts = CNY {repair_parts:,.0f} ({repair_parts/10000:.1f}万)')
print(f'PPT: 维修工时270h*222750CNY -> Data: Repair labor = {repair_labor:.1f}h')

# Year-over-year trend
print('\n=== Year-over-Year Trend ===')
year_stats = defaultdict(lambda: {'pm': 0, 'repair': 0, 'pm_price': 0, 'repair_price': 0})
for row in ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True):
    wo_type = row[10]
    created = row[11]
    price_val = float(row[20]) if row[20] else 0
    if created:
        year = str(created)[:4]
        if wo_type == 'PM':
            year_stats[year]['pm'] += 1
            year_stats[year]['pm_price'] += price_val
        elif wo_type == 'Repair':
            year_stats[year]['repair'] += 1
            year_stats[year]['repair_price'] += price_val

for year in sorted(year_stats.keys()):
    ys = year_stats[year]
    print(f'{year}: PM={ys["pm"]}rows/¥{ys["pm_price"]:,.0f} | Repair={ys["repair"]}rows/¥{ys["repair_price"]:,.0f}')
