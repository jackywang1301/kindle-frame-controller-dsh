# -*- coding: utf-8 -*-
"""判定某日是否为工作日（周末 / 法定节假日 = 休息日；调休上班日 = 工作日）。

用法：
    python is_workday.py                # 判定今天
    python is_workday.py 2026-12-12     # 判定指定日期（YYYY-MM-DD）

退出码：0 = 工作日，1 = 休息日，2 = 参数错误
输出（单行）：WORK 2026-12-09 周三
             REST 2026-12-12 周六（周末）
             REST 2026-10-01 周四（法定节假日）
             WORK 2026-02-14 周六（调休上班日）

口径与 worklog.py 的 is_rest() 完全一致：workdays 优先 → holidays → 周末。
holidays.json 与脚本同目录；缺文件时退化为纯周末规则（并告警）。
定时任务第一步调用本脚本，退出码 1 时直接跳过当日更新与记账，不联网、不写盘。
"""
import json
import sys
from datetime import date, datetime
from pathlib import Path

HOLIDAY_FILE = Path(__file__).resolve().parent / 'holidays.json'
WEEK_CN = '一二三四五六日'


def load_calendar():
    hol, work, year = set(), set(), None
    if HOLIDAY_FILE.exists():
        try:
            cfg = json.loads(HOLIDAY_FILE.read_text('utf-8'))
            hol = {str(x) for x in cfg.get('holidays', [])}
            work = {str(x) for x in cfg.get('workdays', [])}
            year = cfg.get('year')
        except Exception as e:
            print('[is_workday] ! holidays.json 解析失败，按纯周末规则: %s' % e)
    else:
        print('[is_workday] ! 缺 holidays.json，按纯周末规则')
    return hol, work, year


def judge(d, hol, work):
    """返回 (is_work, reason)"""
    s = d.isoformat()
    if s in work:
        return True, '调休上班日'
    if s in hol:
        return False, '法定节假日'
    if d.weekday() >= 5:
        return False, '周末'
    return True, ''


def main(argv):
    hol, work, year = load_calendar()
    if len(argv) > 1:
        try:
            d = datetime.strptime(argv[1], '%Y-%m-%d').date()
        except ValueError:
            print('用法: python is_workday.py [YYYY-MM-DD]')
            return 2
    else:
        d = date.today()
    if year and str(year) != str(d.year):
        print('[is_workday] ! holidays.json 仅覆盖 %s 年，%s 年法定节假日未知，结果可能误判'
              % (year, d.year))
    is_work, reason = judge(d, hol, work)
    tag = 'WORK' if is_work else 'REST'
    tail = '（%s）' % reason if reason else ''
    print('%s %s 周%s%s' % (tag, d.isoformat(), WEEK_CN[d.weekday()], tail))
    return 0 if is_work else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
