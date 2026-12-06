#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工作台账 CSV → 可视化 xlsx 生成器（幂等，可反复重跑）
读 工作台账.csv，生成同目录 工作台账.xlsx：深灰表头/冻结首行/自动筛选/状态色标。
用法: python csv_to_xlsx.py
"""
import csv, sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).parent          # server/
CSV_FILE = ROOT.parent / '工作台账.csv'
XLSX_FILE = ROOT.parent / '工作台账.xlsx'

def main():
    rows = list(csv.reader(CSV_FILE.open('r', encoding='utf-8-sig')))
    wb = Workbook()
    ws = wb.active
    ws.title = '工作台账'

    thin = Side(style='thin', color='C0C0C0')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    f_header = Font(bold=True, color='FFFFFF')
    fill_header = PatternFill('solid', fgColor='404040')
    al_center = Alignment(horizontal='center', vertical='center')
    al_left = Alignment(vertical='center')
    al_wrap = Alignment(vertical='center', wrap_text=True)
    f_done = Font(color='377621')
    f_out = Font(color='808080')
    f_live = Font(bold=True, color='1F4E79')
    fill_done = PatternFill('solid', fgColor='E2EFDA')
    fill_out = PatternFill('solid', fgColor='F2F2F2')

    for c, v in enumerate(rows[0], 1):
        cell = ws.cell(row=1, column=c, value=v)
        cell.font = f_header
        cell.fill = fill_header
        cell.alignment = al_center
        cell.border = border
    ws.row_dimensions[1].height = 26

    for r, row in enumerate(rows[1:], 2):
        st = row[4] if len(row) > 4 else ''
        for c, v in enumerate(row, 1):
            cell = ws.cell(row=r, column=c, value=v)
            cell.border = border
            if c in (1, 2, 3, 5):
                cell.alignment = al_center
            elif c == 4:
                cell.alignment = al_wrap
            else:
                cell.alignment = al_left
            if c == 5:
                if st == '已完成':
                    cell.fill = fill_done
                    cell.font = f_done
                elif st == '已移出轮播':
                    cell.fill = fill_out
                    cell.font = f_out
                else:
                    cell.font = f_live

    for col, w in zip('ABCDEF', (13, 13, 11, 44, 13, 30)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = f'A1:F{len(rows)}'
    wb.save(XLSX_FILE)
    print(f'[csv_to_xlsx] {XLSX_FILE.name}: {len(rows)-1} records')

if __name__ == '__main__':
    main()
