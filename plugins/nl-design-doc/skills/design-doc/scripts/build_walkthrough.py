#!/usr/bin/env python3
"""Build the meeting walkthrough: one self-contained HTML page from a design doc.

Usage: python3 build_walkthrough.py <design.md> [--title "..."] [-o walkthrough.html]

One page per diagram, in document order: the diagram's claim (its alt text) as the
headline, the diagram, and the prose that sits with it. Sections without a diagram
become text pages. Diagrams are inlined from the .svg beside each linked .png (or the PNG itself when there is no .svg), so
the page needs no network. Sequence diagrams drawn with diagram_kit reveal one
message per key press; click a diagram (or press z) to give it the whole page.

The page is generated: edit the markdown or gen.py and rebuild, never the HTML.
Exit status 1 when a diagram could not be inlined (the page still builds).
"""
import argparse
import base64
import html
import os
import re
import sys
import xml.etree.ElementTree as ET

IMG = re.compile(r'^!\[(.*?)\]\((.+?)\)\s*$')


def inline(s):
    s = html.escape(s, quote=True)  # quotes too: link targets land inside an attribute
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[([^\]]+)\]\((https?://(?:[^)\s"\'<>&]|&amp;)+)\)', r'<a href="\2">\1</a>', s)
    return s.replace('&lt;br/&gt;', '<br>').replace('&lt;br&gt;', '<br>')


def cells(row):
    row = row.strip()
    row = row[1:] if row.startswith('|') else row
    row = row[:-1] if row.endswith('|') and not row.endswith('\\|') else row
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', row)]


def render(lines):
    """Small markdown subset: paragraphs, lists, tables, quotes, fences, #### headings."""
    out, i, n = [], 0, len(lines)
    while i < n:
        ln = lines[i]
        if not ln.strip() or ln.strip() == '---':
            i += 1
        elif ln.startswith('```'):
            j = i + 1
            while j < n and not lines[j].startswith('```'):
                j += 1
            out.append('<pre>' + html.escape('\n'.join(lines[i + 1:j])) + '</pre>')
            i = j + 1
        elif ln.lstrip().startswith('|') and i + 1 < n and re.match(r'^\s*\|[\s:|-]+\|\s*$', lines[i + 1]):
            head, j, rows = cells(ln), i + 2, []
            while j < n and lines[j].lstrip().startswith('|'):
                rows.append(cells(lines[j]))
                j += 1
            t = '<table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr></thead><tbody>'
            t += ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows)
            out.append(t + '</tbody></table>')
            i = j
        elif re.match(r'^\s*([-*]|\d+\.)\s+', ln):
            tag = 'ol' if re.match(r'^\s*\d+\.', ln) else 'ul'
            items = []
            mark = r'^\s*\d+\.\s+' if tag == 'ol' else r'^\s*[-*]\s+'
            while i < n and (re.match(mark, lines[i]) or
                             (lines[i].startswith('  ') and lines[i].strip() and items) or
                             (not lines[i].strip() and i + 1 < n and re.match(mark, lines[i + 1]))):
                if not lines[i].strip():
                    i += 1
                    continue
                m = re.match(r'^\s*([-*]|\d+\.)\s+(.*)$', lines[i])
                if m:
                    items.append(m.group(2))
                else:
                    items[-1] += ' ' + lines[i].strip()
                i += 1
            out.append(f'<{tag}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tag}>')
        elif ln.startswith('>'):
            j = i
            while j < n and lines[j].startswith('>'):
                j += 1
            out.append('<blockquote>' + inline(' '.join(x.lstrip('> ') for x in lines[i:j])) + '</blockquote>')
            i = j
        elif ln.startswith('####'):
            out.append('<h4>' + inline(ln.lstrip('# ')) + '</h4>')
            i += 1
        else:
            j = i
            while j < n and lines[j].strip() and not re.match(r'^(\s*([-*]|\d+\.)\s|```|>|\||#)', lines[j]):
                j += 1
            j = max(j, i + 1)
            out.append('<p>' + inline(' '.join(x.strip() for x in lines[i:j])) + '</p>')
            i = j
    return '\n'.join(out)


SVG_NS = 'http://www.w3.org/2000/svg'
# exactly what diagram_kit.py draws; anything else did not come from the kit
SVG_TAGS = {'svg', 'defs', 'marker', 'g', 'rect', 'line', 'path', 'circle', 'text'}
SVG_ATTRS = {'class', 'cx', 'cy', 'd', 'data-step', 'dominant-baseline', 'fill', 'font-family', 'font-size',
             'font-weight', 'height', 'id', 'marker-end', 'markerHeight', 'markerWidth', 'orient', 'r', 'refX',
             'refY', 'rx', 'ry', 'stroke', 'stroke-dasharray', 'stroke-linecap', 'stroke-linejoin', 'stroke-width',
             'opacity', 'fill-opacity', 'stroke-opacity', 'text-anchor', 'transform', 'viewBox', 'width', 'x',
             'x1', 'x2', 'y', 'y1', 'y2'}


def clean_svg(text):
    """Parse an SVG, accept only kit elements and attributes, and return it re-serialized.

    Returns (svg, None) or (None, reason). The file's own bytes never reach the page:
    what is inlined is the serializer's output, with text escaped.
    """
    if '<!' in text.replace('<!--', ''):  # DOCTYPE, ENTITY, CDATA: the kit writes none
        return None, 'holds a DOCTYPE, entity or CDATA block'
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return None, f'is not well-formed XML ({e})'
    for el in root.iter():
        if not isinstance(el.tag, str):
            return None, 'holds a comment or processing instruction inside the drawing'
        ns, _, tag = el.tag.rpartition('}')
        if ns != '{' + SVG_NS or tag not in SVG_TAGS:
            return None, f'holds <{tag}>'
        for k, v in el.attrib.items():
            if k not in SVG_ATTRS:
                return None, f'holds the attribute {k}'
            if re.search(r'url\s*\(|[\\<>]|\w+\s*:', v) and not re.fullmatch(r'url\(#[\w-]+\)', v):
                return None, f'holds {k}="{v[:30]}"'
    if root.tag != '{' + SVG_NS + '}svg':
        return None, 'does not start with <svg>'
    root.attrib.pop('width', None)   # the page sizes the drawing
    root.attrib.pop('height', None)
    ET.register_namespace('', SVG_NS)
    return ET.tostring(root, encoding='unicode'), None


def inside(base, path):
    """True when path, with symlinks resolved, stays under the doc's own folder."""
    root, real = os.path.realpath(base), os.path.realpath(path)
    return os.path.commonpath([root, real]) == root


def load_svg(base, target, missing):
    if re.match(r'^(https?:)?/', target):
        missing.append(f'{target} (not a local path: point the doc at diagrams/NN-name.png)')
        return None
    path = os.path.join(base, os.path.splitext(target)[0] + '.svg')
    png = os.path.join(base, target)
    if not (inside(base, path) and inside(base, png)):
        missing.append(f'{target} (outside the doc folder: only diagrams beside the doc are inlined)')
        return None
    if not os.path.exists(path):
        if os.path.exists(png) and png.endswith('.png'):  # older docs kept only the PNG
            raw = open(png, 'rb').read()
            if raw[:8] != b'\x89PNG\r\n\x1a\n':
                missing.append(f'{target} (not a PNG file)')
                return None
            return f'<img alt="" src="data:image/png;base64,{base64.b64encode(raw).decode()}">'
        missing.append(f'{path} (run gen.py)')
        return None
    svg, why = clean_svg(open(path, encoding='utf-8').read())
    if svg is None:
        missing.append(f'{path} ({why}: redraw it with gen.py)')
    return svg


def pages(md, base, missing):
    section = sub = None
    buf, out = [], []

    def flush():
        nonlocal buf
        chunks, cur = [], {'alt': None, 'svg': None, 'text': [], 'target': None}
        for ln in buf:
            m = IMG.match(ln.strip())
            if m and cur['alt'] is not None:
                chunks.append(cur)
                cur = {'alt': None, 'svg': None, 'text': [], 'target': None}
            if m:
                cur['alt'], cur['target'] = m.group(1), m.group(2)
                cur['svg'] = load_svg(base, m.group(2), missing)
            else:
                cur['text'].append(ln)
        chunks.append(cur)
        for c in chunks:
            if c['alt'] is None and not any(x.strip() and x.strip() != '---' for x in c['text']):
                continue
            out.append(dict(section=section, sub=sub, **c))
        buf = []

    fenced = False
    for ln in md.split('\n'):
        if ln.lstrip().startswith('```'):
            fenced = not fenced
        if fenced or ln.lstrip().startswith('```'):
            buf.append(ln)
        elif ln.startswith('## '):
            flush()
            section, sub = ln[3:].strip(), None
        elif ln.startswith('### '):
            flush()
            sub = ln[4:].strip()
        elif ln.startswith('# '):
            continue
        else:
            buf.append(ln)
    flush()
    return out


CSS = """
:root{--ink:#1F1F1E;--sub:#5F5E5A;--hair:#D3D1C7;--bg:#FAF9F6;--card:#fff;--accent:#D85A30}
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{font-family:'PingFang TC','Noto Sans TC','Microsoft JhengHei',system-ui,sans-serif;color:var(--ink);background:var(--bg)}
#deck{display:flex;height:100vh;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none}
#deck::-webkit-scrollbar{display:none}
.page{flex:0 0 100vw;min-width:0;height:100vh;scroll-snap-align:start;display:flex;flex-direction:column;padding:20px 32px 56px}
.crumb{font-size:14px;color:var(--sub);margin-bottom:6px}
.claim{font-size:clamp(20px,2.4vw,30px);font-weight:600;line-height:1.35;margin:0 0 14px}
.body{flex:1;min-height:0;display:flex;gap:28px}
.fig{flex:3;min-width:0;background:var(--card);border:1px solid var(--hair);border-radius:12px;padding:12px;display:flex;align-items:center;justify-content:center}
.fig svg{width:100%;height:100%}.fig img{max-width:100%;max-height:100%;object-fit:contain}
.fig{cursor:zoom-in}.page.zoom .notes{display:none}.page.zoom .fig{cursor:zoom-out}
.fig.gone{color:var(--sub);font-size:15px;border-style:dashed}
.notes{flex:2;min-width:0;overflow-y:auto;font-size:clamp(15px,1.25vw,19px);line-height:1.7;padding-right:6px}
.page.text .notes{flex:1;max-width:980px;margin:0 auto;font-size:clamp(17px,1.5vw,22px)}
.page.wide .body{flex-direction:column}.page.wide .fig{flex:3}.page.wide .notes{flex:1}
.notes p{margin:0 0 .8em}.notes ul,.notes ol{margin:0 0 .8em;padding-left:1.3em}
.notes table{border-collapse:collapse;width:100%;margin:0 0 1em;font-size:.92em}
.notes th,.notes td{border:1px solid var(--hair);padding:6px 10px;text-align:left;vertical-align:top}
.notes th{background:#F1EFE8}.notes code,.notes pre{font-family:ui-monospace,Menlo,monospace;font-size:.9em;background:#F1EFE8;border-radius:4px;padding:1px 5px}
.notes pre{padding:10px;overflow:auto}.notes blockquote{margin:0 0 .8em;padding-left:12px;border-left:3px solid var(--hair);color:var(--sub)}
g.step{transition:opacity .15s}g.step.off{opacity:.08}
#bar{position:fixed;left:0;right:0;bottom:0;height:44px;display:flex;align-items:center;gap:10px;padding:0 16px;background:var(--bg);border-top:1px solid var(--hair);font-size:14px;color:var(--sub)}
#bar button{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--hair);border-radius:8px;padding:4px 12px;cursor:pointer}
#bar .grow{flex:1}#where{color:var(--ink)}
#toc{position:fixed;top:0;bottom:44px;left:0;width:min(340px,86vw);background:var(--card);border-right:1px solid var(--hair);overflow-y:auto;padding:16px;transform:translateX(-100%);transition:transform .15s;z-index:2}
#toc.open{transform:none}#toc h2{font-size:13px;color:var(--sub);margin:14px 0 4px;font-weight:500}
#toc a{display:block;padding:4px 8px;border-radius:6px;color:var(--ink);text-decoration:none;font-size:14px;line-height:1.4}
#toc a.on{background:#FAECE7;color:#712B13}
@media (max-width:900px){.body{flex-direction:column}.page{padding:14px 14px 56px}}
"""

JS = """
const deck=document.getElementById('deck'),pages=[...deck.children],toc=document.getElementById('toc');
let cur=0,stepwise=true;
const steps=p=>[...p.querySelectorAll('g.step')];
function paint(p){const s=steps(p),n=stepwise?+(p.dataset.shown||0):s.length;s.forEach((g,i)=>g.classList.toggle('off',i>=n));}
function show(i,fromEnd){cur=Math.max(0,Math.min(pages.length-1,i));const p=pages[cur];
  if(stepwise&&steps(p).length)p.dataset.shown=fromEnd?steps(p).length:Math.max(1,+(p.dataset.shown||0));
  paint(p);p.scrollIntoView({behavior:'instant',inline:'start',block:'nearest'});
  document.getElementById('where').textContent=(cur+1)+' / '+pages.length+(steps(p).length&&stepwise?'　步驟 '+p.dataset.shown+'/'+steps(p).length:'');
  toc.querySelectorAll('a').forEach(a=>a.classList.toggle('on',+a.dataset.i===cur));
  try{history.replaceState(null,'','#page-'+(cur+1))}catch(e){}}
function next(){const p=pages[cur],s=steps(p).length,n=+(p.dataset.shown||0);
  if(stepwise&&s&&n<s){p.dataset.shown=n+1;show(cur)}else show(cur+1)}
function prev(){const p=pages[cur],n=+(p.dataset.shown||0);
  if(stepwise&&steps(p).length&&n>1){p.dataset.shown=n-1;show(cur)}else show(cur-1,true)}
document.getElementById('next').onclick=next;document.getElementById('prev').onclick=prev;
document.getElementById('menu').onclick=()=>toc.classList.toggle('open');
document.getElementById('all').onclick=e=>{stepwise=!stepwise;e.target.textContent=stepwise?'逐步顯示：開':'逐步顯示：關';pages.forEach(paint);show(cur)};
deck.addEventListener('click',e=>{const f=e.target.closest('.fig');if(f)f.closest('.page').classList.toggle('zoom')});
toc.addEventListener('click',e=>{const a=e.target.closest('a');if(a){e.preventDefault();toc.classList.remove('open');show(+a.dataset.i)}});
addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key===' '||e.key==='PageDown'){e.preventDefault();next()}
  else if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();prev()}
  else if(e.key==='t')toc.classList.toggle('open');else if(e.key==='z')pages[cur].classList.toggle('zoom');else if(e.key==='Escape')toc.classList.remove('open')});
let tm;deck.addEventListener('scroll',()=>{clearTimeout(tm);tm=setTimeout(()=>{const i=Math.round(deck.scrollLeft/deck.clientWidth);if(i!==cur)show(i)},120)});
const m=/^#page-(\\d+)$/.exec(location.hash);show(m?+m[1]-1:0);
"""


def build(md_path, title, out_path):
    base = os.path.dirname(os.path.abspath(md_path))
    missing = []
    ps = pages(open(md_path, encoding='utf-8').read(), base, missing)
    body, toc, last = [], [], None
    for i, p in enumerate(ps):
        crumb = ' › '.join(x for x in (p['section'], p['sub']) if x)
        claim = p['alt'] or p['sub'] or p['section'] or title
        notes = render(p['text'])
        if p['alt'] is None:
            cls, fig = 'page text', ''
        elif p['svg']:
            vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', p['svg'][:400])
            # a short, wide diagram goes above its notes only when the notes are a few lines
            wide = (vb and float(vb.group(1)) / float(vb.group(2)) > 2.2
                    and len(re.sub(r'\s', '', ''.join(p['text']))) < 220)
            cls, fig = ('page wide' if wide else 'page'), f'<div class="fig">{p["svg"]}</div>'
        else:
            cls, fig = 'page', f'<div class="fig gone">圖未內嵌：{html.escape(p["target"])}</div>'
        body.append(f'<section class="{cls}" id="page-{i + 1}"><div class="crumb">{html.escape(crumb)}</div>'
                    f'<h1 class="claim">{inline(claim)}</h1><div class="body">{fig}'
                    f'<div class="notes">{notes}</div></div></section>')
        if p['section'] != last:
            toc.append(f'<h2>{html.escape(p["section"] or title)}</h2>')
            last = p['section']
        toc.append(f'<a href="#page-{i + 1}" data-i="{i}">{inline(claim)}</a>')
    doc = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="claude:search" content="A design review walkthrough. Each page shows one diagram with a one-sentence claim above it and short notes beside it; arrow keys or the buttons move between pages, and sequence diagrams reveal one step at a time. Looks like a slide deck with a table of contents.">
<style>{CSS}</style></head><body>
<nav id="toc">{''.join(toc)}</nav>
<main id="deck">{''.join(body)}</main>
<div id="bar"><button id="menu">目錄 (t)</button><button id="all">逐步顯示：開</button><span class="grow"></span>
<span id="where"></span><button id="prev">←</button><button id="next">→</button></div>
<script>{JS}</script></body></html>
"""
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(doc)
    figs = sum(1 for p in ps if p['alt'] is not None)
    print(f'{out_path}: {len(ps)} pages, {figs} diagrams, {len(missing)} not inlined')
    for m in missing:
        print('  missing:', m)
    return 1 if missing else 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('md')
    ap.add_argument('--title')
    ap.add_argument('-o', '--out')
    a = ap.parse_args()
    stem = os.path.splitext(os.path.basename(a.md))[0]
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.md)), stem + '-walkthrough.html')
    sys.exit(build(a.md, a.title or stem, out))
