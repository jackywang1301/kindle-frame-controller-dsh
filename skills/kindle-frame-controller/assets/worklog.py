#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工作任务台账生成器
从 Kindle 相框轮播数据(frame_data.json)摘取三类任务——今日待办 / 周待办 / 月度待办，
每日去重合并写入 工作台账.csv（UTF-8 BOM，Excel 双击直开），长期记录在案存档。

字段：首次记录,最后记录,类型,事项,状态,备注
状态机：
  新任务出现        → 进行中（月待办 done:true 直接记 已完成）
  持续出现          → 刷新「最后记录」
  今日/周任务消失   → 已移出轮播（备注记移出日期）
  月待办 done:true  → 已完成；已完成又被置回 false → 恢复进行中
  已移出任务再次出现 → 恢复进行中（首末日期如实保留）
用法: python worklog.py
"""
import csv, json, sys
from pathlib import Path
from datetime import date

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).parent
DATA_FILE = ROOT / 'frame_data.json'
LOG_FILE = ROOT.parent / '工作台账.csv'   # 台账放项目目录（与 server/ 同级）
TODAY = date.today().isoformat()

TYPE_TODAY, TYPE_WEEK, TYPE_MONTH = '今日待办', '周待办', '月度待办'

def load_data():
    return json.loads(DATA_FILE.read_text('utf-8'))

def collect_current(data):
    """提取当前在播任务集合 {(类型, 事项): 状态标记(月done=True/其余None)}"""
    cur = {}
    for t in data.get('today_todos', []):
        t = t.strip()
        if t:
            cur[(TYPE_TODAY, t)] = None
    seen_w = set()
    for wd in data.get('week', []):
        for it in wd.get('items', []):
            it = (it or '').strip()
            if it and it != '—' and (TYPE_WEEK, it) not in seen_w:
                seen_w.add((TYPE_WEEK, it))
                cur[(TYPE_WEEK, it)] = None
    for m in data.get('month_todos', []):
        t = (m.get('text') or '').strip()
        if t:
            cur[(TYPE_MONTH, t)] = True if m.get('done') else None
    return cur

FIELDS = ['首次记录', '最后记录', '类型', '事项', '状态', '备注']

def load_log():
    if not LOG_FILE.exists():
        return []
    with LOG_FILE.open('r', encoding='utf-8-sig', newline='') as f:
        return [dict(r) for r in csv.DictReader(f)]

def save_log(rows):
    with LOG_FILE.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

def main():
    data = load_data()
    cur = collect_current(data)
    rows = load_log()
    index = {(r['类型'], r['事项']): r for r in rows}

    changed, added, removed, done_now = [], [], [], []

    # 1) 更新已有行
    for r in rows:
        key = (r['类型'], r['事项'])
        if key in cur:
            r['最后记录'] = TODAY
            if r['类型'] == TYPE_MONTH:
                if cur[key] is True and r['状态'] != '已完成':
                    r['状态'], r['备注'] = '已完成', '轮播中标记完成于' + TODAY
                    done_now.append(r['事项'])
                elif cur[key] is None and r['状态'] == '已完成':
                    r['状态'], r['备注'] = '进行中', '已完成被重新开启于' + TODAY
                    changed.append(r['事项'])
            elif r['状态'] == '已移出轮播':
                r['状态'], r['备注'] = '进行中', ''
                changed.append(r['事项'])
            elif r['状态'] == '进行中':
                pass  # 仅刷新日期
        else:
            # 任务从轮播中消失
            if r['状态'] in ('进行中',):
                r['状态'] = '已移出轮播'
                r['备注'] = '最后在播 ' + r['最后记录']
                removed.append(r['事项'])
            elif r['状态'] == '已完成' and r['类型'] == TYPE_MONTH:
                pass  # 已完成的月待办正常退场，保留
    # 2) 新增行
    for (typ, task), done_flag in cur.items():
        if (typ, task) not in index:
            rows.append({'首次记录': TODAY, '最后记录': TODAY, '类型': typ,
                         '事项': task,
                         '状态': '已完成' if done_flag else '进行中',
                         '备注': '' if not done_flag else '轮播中标记完成于' + TODAY})
            (done_now if done_flag else added).append(task)

    # 3) 排序（按首次记录、类型）并落盘
    order = {TYPE_TODAY: 0, TYPE_WEEK: 1, TYPE_MONTH: 2}
    rows.sort(key=lambda r: (r['首次记录'], order.get(r['类型'], 9), r['事项']))
    save_log(rows)

    print(f'[worklog] {LOG_FILE.name}: {len(rows)} 条记录')
    if added:      print('[worklog]   新增:', '、'.join(added))
    if done_now:   print('[worklog]   完成:', '、'.join(done_now))
    if removed:    print('[worklog]   移出:', '、'.join(removed))
    if changed:    print('[worklog]   状态变更:', '、'.join(changed))

if __name__ == '__main__':
    main()
