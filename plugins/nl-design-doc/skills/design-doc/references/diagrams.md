# Diagrams

The diagrams are how the design reaches a room with no context in one hour. They are drawn with the kit in `scripts/` — hand-laid-out SVG rendered to PNG — not with mermaid.

## 1. Storyboard first

Before drawing, write the list: one row per diagram, in the order you would present it. This order is the meeting, and it is the order of the doc.

| # | Diagram | Where it goes | Template |
|---|---|---|---|
| 1 | What the user does and sees | 使用者會看到什麼 | `sequence` |
| 2 | The system today | 現有系統長什麼樣 | boxes + `link` |
| 3… | One per 條線 | 設計 | `sequence` for request flows, `vchain` for jobs |
| | The lifecycle of the main object | 設計 | boxes + `link` |
| | Failure scenarios A／B／C | 設計 | `lanes` |
| | One contrast per contestable decision | 替代方案與取捨 | `contrast` |
| last | Rollout order | 上線與驗證 | boxes + `link` |

For each row write the **claim**: one sentence the picture proves (「排程每五分鐘輪詢，不靠事件觸發」), not a label (「排程流程圖」). The claim is the third field of the `DIAGRAMS` entry, the image's alt text in the doc, and the headline of its page in the walkthrough — the same sentence in all three.

A diagram with two claims is two diagrams.

## 2. Set up

```
<doc dir>/diagrams/
  diagram_kit.py     copied from scripts/diagram_kit.py — do not edit
  gen.py             copied from scripts/gen_template.py — your diagrams go here
  NN-english-slug.svg / .png   written by gen.py
```

`python3 gen.py` draws everything; `python3 gen.py 03 07` redraws by name prefix. `gen.py` is the only source of a diagram: no parallel mermaid copy to keep in sync.

## 3. Rules that make a diagram readable from the back of the room

- **One cast.** Fill `CAST` once: every actor gets one name, used in every diagram, and one colour wherever you place the box yourself. If Rubato is a white box called 「Rubato」 in diagram 2, it is that in diagram 9. (`sequence` draws all its heads gray; that is fine — the name carries it.)
- **Sequence: at most five actors, no message from an actor to itself.** A sixth actor means the flow is two 條線. Internal work is a word in the next message's label, not a self-arrow.
- **Fits one page.** `gen.py` prints `TALL` for anything over 900px: split it or cut rows. A diagram the presenter has to scroll loses the room. Draw the diagram at its natural size — do not pad it to steer how the walkthrough lays the page out.
- **Labels are what happens, in the reader's words** (「把區間內每天的數字加總」), not function or endpoint names. A `sequence` message between neighbouring actors holds about 11 full-width characters (9 with five actors) before it runs into the step number; one that spans more actors has more room.
- **Wrap by hand.** `\n` forces a line break; `|` suggests one. Text after 「：」 tends to split badly — break it yourself.
- **Contrast lanes:** rejected on top, chosen below; end each lane with a box starting `✕` or `✓` so it colours itself. Same starting box in both lanes, so the eye sees where they diverge.
- **Colour means something or is absent.** Use `d.legend([...])` when a ramp carries meaning (new vs existing, table vs view).
- **Need a shape the templates lack?** Write it in `gen.py` from `D.box`, `D.arrow`, `D.link`, `D.poly`, `D.text`. Never change `diagram_kit.py`: every doc carries a copy, and an edited copy forks the look.

## 4. Look at every PNG

After rendering, open each PNG (Read the image). Check: no text touching a box edge, no label overlapping an arrow or another label, no orphaned single character on a line, arrows land on the box they mean. Redraw until clean. A render that exited 0 is not a diagram you have seen.

## Kit reference

- `D()` — a canvas 680 wide; height grows with content.
- `d.box(x, y, w, text, ramp='white', dashed=False)` → a box you can link from; a second line in `text` becomes a smaller subtitle. Ramps: `white gray teal red coral purple amber`.
- `d.link(a, b)` / `d.arrow(x1, y1, x2, y2, dashed=False)` / `d.poly([(x, y), …])` — connectors.
- `d.text(x, y, t, fs, fill)` / `d.label(...)` / `d.badge(x, y, n)` / `d.legend([(ramp, text), ('dashed', text)])`.
- `sequence(d, heads, msgs, loop=(i, j), loop_label='…', cxs=(…))` — `msgs` are `(from, to, label, dashed)`; two to five actors, spaced evenly unless you pass `cxs`. Each message becomes one reveal step in the walkthrough.
- `vchain(d, x, y, w, nodes, labels)` — a vertical chain; `nodes` are `(text, ramp, dashed)`.
- `lanes(d, [(title, kind, rows), …])` — titled panels of left-to-right chains; `kind` is `'yes'`, `'no'` or `None`.
- `contrast(no_title, no_rows, yes_title, yes_rows)` — two lanes, returns the canvas.
- `run(__file__, DIAGRAMS)` — renders; PNG needs `chrome-headless-shell` under `~/.cache/puppeteer` (`npx puppeteer browsers install chrome-headless-shell`).
