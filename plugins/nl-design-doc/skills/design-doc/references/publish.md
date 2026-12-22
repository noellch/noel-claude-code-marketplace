# Publishing

The local markdown and `diagrams/gen.py` are the only sources. Outline and the walkthrough are both generated from them; neither is edited directly, and a change goes into the source and is published again.

Nothing here runs before the user says which target to publish. Building the walkthrough HTML locally is not publishing.

Keep what was published in `<doc dir>/publish.json`, so the next revision updates instead of duplicating:

```json
{
  "outline": {"id": "…", "url": "…", "attachments": {"03-daily-job": {"id": "<attachment id>", "sha256": "<of the PNG uploaded>"}}},
  "walkthrough": {"slug": "…", "url": "…"}
}
```

## Outline — the version people read before and after the meeting

1. Upload each PNG as an attachment (`create_attachment` returns a signed form; `curl` the file to it). On an update, upload only the PNGs whose `shasum -a 256` differs from `publish.json` (an entry without a hash counts as changed if you redrew it) and reuse the ids for the rest.
2. Make the published text from the local file: replace each `![claim](diagrams/NN-name.png)` with `![claim](/api/attachments.redirect?id=<id>)`. Nothing else differs.
3. Create or update the document. No H1 (the title is a field); `---` between top-level sections; same collection and parent as the team's other design docs unless told otherwise. On an update, fetch first: if the live text has changed since `revise.md` step 1, stop and reconcile before writing.
4. Fetch the document back and confirm every image resolves and the section count matches the local file.
5. Write the id, url and attachment ids to `publish.json`.

## Walkthrough — the page that is projected in the meeting

```
python3 scripts/build_walkthrough.py <doc>.md --title "<doc title>"
```

It writes `<doc>-walkthrough.html` beside the doc: one page per diagram in document order, the claim as the headline, the diagram inlined as SVG, the prose beside it; sections without a diagram become text pages. Arrow keys or the buttons move between pages; sequence diagrams reveal one message per key press; clicking a diagram (or `z`) gives it the whole page; `t` opens the table of contents. It loads nothing from the network.

1. Build. Exit status 1 means a diagram was not inlined — an image that is not a local path, or a missing SVG. Fix the source and rebuild; do not publish a page with a hole in it.
2. Open the HTML and page through it once: every diagram fills its frame, no page's prose is so long it scrolls past the diagram (move detail to the doc's next paragraph break or cut it — in the markdown).
3. Publish the HTML as an artifact with the artifact tools available in the session (read their page rules first): as `index.html`, titled with the doc's title. On an update, republish to the slug in `publish.json`. A new artifact is private to the user; sharing it is theirs to do.
4. Write the slug and url to `publish.json` and give the user the url.

The walkthrough is a view of the doc, not a second doc. If the meeting changes a decision, that is a revision ([`revise.md`](revise.md)), followed by publishing both again.
