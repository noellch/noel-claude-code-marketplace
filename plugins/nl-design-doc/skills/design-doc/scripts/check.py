#!/usr/bin/env python3
"""Mechanical half of the design-doc self-check. The fresh reader does the other half.

Usage: python3 check.py <design.md> [--revise] [--baseline <copy made before editing>]

--revise    the doc predates this skeleton or was hand-edited after publishing:
            missing sections, 取捨 parts and Outline-hosted images are notes, not failures.
--baseline  a copy of the doc as it was before this revision: anything that already
            failed there is reported as "old", so only what the revision broke fails.
Exit status 1 when any line is FAIL.
"""
import os
import re
import sys

ORDER = ['一句話', '會看到什麼|會怎麼用', '為什麼要做', '現有系統長什麼樣', 'Goals', 'Non-Goals', '設計',
         '整體代價', '替代方案與取捨', '跨領域考量', '上線與驗證', '未決問題', '想請 reviewer 特別看的地方']
IMG = re.compile(r'^!\[(.*?)\]\((.+?)\)\s*$', re.M)
URL = re.compile(r'https?://[^\s)）>」]+')
BANNED = r'REQ-\d|(?<![\w/&])#\d{4,5}(?!\w)|\bPR-?#?\d{1,2}(?!\d)|\bTask \d|估點|人天|估工時|工時估'
EXT = r'(py|tsx?|jsx?|go|sql|ya?ml|json|md|html|css|sh)'
CODEISH = rf'[\w-]+/[\w./-]+\.{EXT}\b|\b[\w-]+\.{EXT}\b|```sql|實作時(?!間)'
TOP_ITEM = re.compile(r'^(?:[-*]|\d+\.)\s+', re.M)


def blank_fences(lines):
    """Same lines with fenced code emptied, so a '## ' or '---' in an ASCII mock is not structure."""
    out, inside = [], False
    for ln in lines:
        fence = ln.lstrip().startswith('```')
        out.append('' if inside or fence else ln)
        if fence:
            inside = not inside
    return out


def check(path, revise):
    """Return [(level, key, message)] with level in OK / FAIL / note / info."""
    res = []

    def say(ok, msg, note=False, detail=''):
        res.append(('OK' if ok else 'note' if note else 'FAIL', msg, msg + detail))

    base = os.path.dirname(os.path.abspath(path))
    md = open(path, encoding='utf-8').read()
    lines = blank_fences(md.split('\n'))
    plain = '\n'.join(lines)

    say(not re.search(r'^# ', plain, re.M), 'no H1 (Outline keeps the title in its own field)')

    heads = [(i, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith('## ')]
    names = [h for _, h in heads]
    body = {}
    for k, (i, h) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        body[h] = '\n'.join(lines[i + 1:end])

    def find(pat):
        return next((h for h in names if re.search(pat, h)), None)

    pos = []
    for pat in ORDER:
        h = find('^(' + pat + ')$' if pat in ('Goals', 'Non-Goals', '設計') else pat)
        say(h is not None, f'section 「{pat}」 present', note=revise)
        if h:
            pos.append(names.index(h))
    say(pos == sorted(pos), 'sections in skeleton order', note=revise)

    for k, (i, h) in enumerate(heads[1:], 1):
        prev = '\n'.join(lines[heads[k - 1][0]:i])
        has = re.search(r'^---\s*$', prev, re.M) is not None
        if h == 'Non-Goals' and heads[k - 1][1] == 'Goals':
            say(not has, 'no --- between Goals and Non-Goals')
        elif not has:
            say(False, f'--- missing before 「{h}」')

    say('```mermaid' not in md, 'no mermaid fences left (every diagram is a rendered image)')

    imgs = IMG.findall(plain)
    say(bool(imgs), 'the doc has diagrams', detail=f' (found {len(imgs)})')
    used, gens, alts = set(), set(), {}
    for alt, target in imgs:
        if re.match(r'^(https?:)?/', target):
            say(False, f'image is a local path: {target[:60]}', note=revise)
            continue
        stem = os.path.splitext(os.path.join(base, target))[0]
        used.add(os.path.basename(stem))
        alts[os.path.basename(stem)] = alt
        say(os.path.exists(stem + '.png'), f'{target}: png exists')
        say(os.path.exists(stem + '.svg'), f'{target}: svg exists (the walkthrough inlines it)', note=revise)
        gens.add(os.path.join(os.path.dirname(stem), 'gen.py'))
        say(len(alt) >= 10, f'{target}: alt text is a claim sentence, not a label', note=revise, detail=f' (「{alt}」)')
    gens = [g for g in (gens or {os.path.join(base, 'diagrams', 'gen.py')}) if os.path.exists(g)]
    if gens:
        claims = {}
        for g in gens:
            src = open(g, encoding='utf-8').read()
            for name, claim in re.findall(
                    r'''\(\s*['"](\d\d[\w-]+)['"]\s*,\s*\w+\s*(?:,\s*['"](.*?)['"]\s*)?,?\s*\)''', src):
                claims[name] = claim
        drawn = set(claims)
        if used:
            say(not (drawn - used), 'every diagram in gen.py DIAGRAMS is used in the doc', note=revise,
                detail=f' (unused: {sorted(drawn - used) or "none"})')
            say(not (used - drawn), 'every local image is listed in gen.py DIAGRAMS', note=revise,
                detail=f' (not listed: {sorted(used - drawn) or "none"})')
            off = sorted(n for n in used & drawn if claims[n] and claims[n] != alts[n])
            say(not off, 'alt text equals the claim in gen.py DIAGRAMS', note=revise,
                detail=f' (differs: {off or "none"})')
    else:
        say(False, 'diagrams/gen.py exists', note=revise)

    see = body.get(find('會看到什麼|會怎麼用') or '', '')
    m = re.search(r'^\|.*前提.*\|\s*\n\|[\s:|-]+\|\s*\n((?:\|.*\n?)*)', see, re.M)
    if m:
        n = len([r for r in m.group(1).split('\n') if r.strip()])
        say(n >= 3, '前提 table has at least 3 rows', note=revise, detail=f' (found {n})')

    design = body.get('設計', '')
    if design:
        for s in re.split(r'^### ', design, flags=re.M)[1:]:
            title = s.split('\n', 1)[0]
            if re.match(r'第.+條線', title):
                say(IMG.search(s) is not None, f'設計 › {title}: has its diagram')
        hit = re.search(CODEISH, URL.sub('', re.sub(r'!\[.*?\]\(.*?\)', '', design)))
        say(hit is None, '設計 holds no file path, SQL or 「實作時」 list',
            detail=f' ({hit.group(0) if hit else "none"})')

    cost = body.get(find('整體代價') or '', '')
    if cost:
        n = len(TOP_ITEM.findall(cost))
        say(3 <= n <= 5, '整體代價 lists 3–5 costs', detail=f' (found {n})')

    trade = body.get(find('替代方案與取捨') or '', '')
    if trade:
        subs = re.split(r'^### ', trade, flags=re.M)[1:]
        with_fig = 0
        for s in subs:
            title, _, rest = s.partition('\n')
            text = [x.strip() for x in rest.split('\n')
                    if x.strip() and x.strip() != '---' and not IMG.match(x.strip())]
            say('**選擇：' in rest, f'取捨 › {title}: opens with **選擇：**', note=revise)
            say(bool(text) and re.match(r'^\*\*.+\*\*$', text[-1]) is not None,
                f'取捨 › {title}: ends on one bold closing sentence', note=revise)
            say('不做' in rest, f'取捨 › {title}: says what doing nothing costs', note=revise)
            say('先例' in rest, f'取捨 › {title}: has a 先例 line', note=revise)
            with_fig += IMG.search(rest) is not None
        res.append(('info', '', f'取捨: {with_fig} of {len(subs)} decisions have a contrast diagram'))

    roll = body.get(find('上線與驗證') or '', '')
    if roll:
        say('回滾' in roll, '上線與驗證 says how to roll back')
        say(re.search(r'指標|怎麼知道', roll) is not None, '上線與驗證 says how we know it worked')
        say(IMG.search(roll) is not None, '上線與驗證 has the rollout-order diagram')

    openq = body.get(find('未決問題') or '', '')
    if openq:
        rows = [r for r in openq.split('\n') if '|' in r and not re.match(r'^\s*\|?[\s:|-]+\|?\s*$', r)][1:]
        say(len(rows) <= 5, '未決問題 has at most 5 rows', note=revise, detail=f' (found {len(rows)})')
        bad = [r for r in rows if re.match(r'^\s*\|?\s*(要不要|用哪一種|是否)', r.replace('*', ''))]
        say(not bad, '未決問題 holds no row the author could decide')

    rev = body.get(find('reviewer') or '', '')
    if rev:
        items = [x.strip() for x in re.split(r'^\d+\.\s+', rev, flags=re.M)[1:]]
        say(len(items) == 3, 'reviewer items: exactly 3', detail=f' (found {len(items)})')
        say(all('**' in x and ('？' in x or '?' in x) for x in items),
            'each reviewer item is a bold claim plus one question')

    hit = re.search(BANNED, URL.sub('', plain))
    say(hit is None, 'no ticket id, PR code or sizing in the body', detail=f' ({hit.group(0) if hit else "none"})')
    return res


def main():
    argv = sys.argv[1:]
    baseline = None
    if '--baseline' in argv:
        i = argv.index('--baseline')
        baseline = argv[i + 1] if i + 1 < len(argv) else None
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 1 or ('--baseline' in sys.argv and not baseline):
        print(__doc__)
        return 2
    revise = '--revise' in argv or baseline is not None
    old = {k for lv, k, _ in check(baseline, True) if lv == 'FAIL'} if baseline else set()

    fails = 0
    for level, key, msg in check(args[0], revise):
        if level == 'FAIL' and key in old:
            level = 'old'
        fails += level == 'FAIL'
        print(f'{level:<6} {msg}')
    print(f'\n{"FAILED" if fails else "PASSED"}: {fails} failing')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
