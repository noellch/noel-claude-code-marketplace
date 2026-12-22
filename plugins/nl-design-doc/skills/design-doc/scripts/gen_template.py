#!/usr/bin/env python3
"""Diagrams for one design doc. Copy to <doc dir>/diagrams/gen.py beside diagram_kit.py.

Usage: python3 gen.py [name-prefix ...]   (no args = every diagram)
"""
from diagram_kit import *

# One name and one colour per actor, used by every diagram, so the room
# recognises it without re-reading. Ramps: white gray teal red coral purple amber.
CAST = {
    'user': ('品牌營運', 'gray'),
    'admin': ('MAAC 後台', 'white'),
    'api': ('Rubato', 'white'),
    'store': ('PG 日表\n（一天一列）', 'purple'),
}


def who(*keys):
    return [CAST[k][0] for k in keys]


def d01():
    """Request flow: at most 5 actors (pass cxs for 5), no message from an actor to itself."""
    d = D()
    sequence(d, who('user', 'admin', 'api', 'store'), [
        # (from, to, label, dashed=reply)
        (0, 1, '打開報表頁，選日期區間', False),
        (1, 2, '要這段區間的報表', False),
        (2, 3, '把區間內每天的數字加總', False),
        (3, 2, '合計', True),
        (2, 1, '和現在一樣的欄位', True),
        (1, 0, '畫面不變', True),
    ])
    return d


def d02():
    """Trade-off: rejected lane on top, chosen lane below; ✕ / ✓ prefix colours the box."""
    return contrast(
        '每次查詢都掃原始事件（未採用）', [['查詢進來', '掃 90 天事件', '✕ 一次 18 秒']],
        '查每天預先算好的日表（採用）', [['查詢進來', '加總 90 列', '✓ 一次 40 毫秒']],
    )


def d03():
    """Anything the templates lack: place boxes yourself, then link them."""
    d = D()
    a = d.box(40, 20, 180, '排程\n每天 09:00', ramp='gray')
    b = d.box(260, 20, 180, CAST['api'][0])
    c = d.box(480, 20, 160, CAST['store'][0], ramp=CAST['store'][1])
    d.link(a, b)
    d.link(b, c)
    return d


# (file name, function, the one-sentence claim — also the image alt text in the doc)
DIAGRAMS = [
    ('01-user-flow', d01, '營運選完日期，報表頁照舊顯示七個數字'),
    ('02-tradeoff-read-path', d02, '查預先算好的日表，不在查詢時掃原始事件'),
    ('03-daily-job', d03, '排程每天把前一天的事件寫成一列'),
]

if __name__ == '__main__':
    run(__file__, DIAGRAMS)
