# Editor and call history

🇪🇸 [Leer en español](es/editor-and-history.md)

Both live in the same server: `/editor` and `/history` (through HA ingress: `https://<your-ha>/<panel>` and the links
at the bottom of the wizard list). Protect them with `WIZARD4ALL_ADMIN_TOKEN` or switch them off with
`WIZARD4ALL_EDITOR=0` (see [security](security.md)).

## Editor
<p align="center"><img src="img/editor.png" width="760" alt="Visual editor with live preview"></p>

- **Builder tab**: general options (title, emoji, color, description, summary, done message, "summary/confirm screen",
  "keep history"), steps, fields and destinations as forms. Drag the handles to reorder; ▲▼ also work.
  The options of a field (buttons, chips, lists) have handles too, and **Ascending** / **Descending** buttons that sort
  them by their value: as numbers when every value is a number (5, 15, 30, 120), else as text.
- **Link** (General): the address that opens this wizard, ready for a notification. Inside Home Assistant it is the
  panel's address (add-on: `/<add-on>?w=<id>`; hass_ingress: `/<panel>?index=…`), elsewhere the server's own.
- **When finished** (General): stay on the final screen, go to a page (inside Home Assistant `/` is HA's home) or
  close, after a few seconds. See [`finish`](yaml-reference.md#when-finished-finish).
- **Conditions** ("Show only if…"): pick the field, the operator (`is`, `is one of`, `greater than`…) and the
  value, or combine with all/any. The same conditions decide what is sent.
- **Translations**: any text can be a single text or one per language (`{en: …, es: …}`).
- **Live preview** on the right follows the step you are editing; it can also show the full wizard or the summary
  screen, and ignore conditions to see hidden steps. Errors appear next to the preview and pause it. Its theme picker
  shows the wizard in any theme without changing it; the wizard's own theme is set in General → Theme, and the theme
  of every other wizard in ⚙.
- **⚙ Server settings** (next to the language picker): default theme, default language and time zone, saved in
  `config.yaml` as soon as you change them (its other lines and comments stay). It also has an **About** section with
  the version and links to the repository, the documentation and the issue tracker.
- The **🧙 Wizard4All** title at the top goes back to the wizard list.
- **Dry-run**: in the preview, the send button renders every destination with the answers you gave **without sending
  anything**: URL, body, script variables…
- **YAML tab**: the exact file of the open wizard. What you type goes to the builder and the preview by itself (an
  error shows in the preview); the **Save** button saves the text as you typed it, comments included, and only if it
  is valid. After a change in the builder the YAML tab shows the wizard as the builder writes it.
- **History tab**: the call history of the open wizard.
- *New* creates a wizard (its id becomes the file name `data/wizards/<id>.yaml`); *Delete wizard* removes the file.

Everything is stored as plain YAML: edit files by hand if you prefer, they are re-read on every request. The editor
interface is in English and Spanish (selector at the top).

## Call history
<p align="center"><img src="img/history.png" width="760" alt="Call history with one row expanded"></p>

Every call is one row of `data/history.jsonl`:

| Type | When |
|---|---|
| **Submit** | Someone sent a wizard: answers, summary, duration, browser, user (when the proxy sends `X-Remote-User`) and, **per destination**, what was sent and what came back |
| **Page load (read failed)** | A wizard page opened but a value could not be read (`state()`, `default_from`): which URL and why. This is what you see as `?` or an empty default |
| **Connection test** | The *Test connections* button: each connection of `config.yaml` is checked (HA: `GET /api/` with the token) |

The table filters by wizard, type, result (OK / error), date range and free text (searches the whole entry: `401`,
`script.x`, `timeout`…), sorts by date (click the *Date* header) and pages. Filters stay in the address, so a filtered
view can be bookmarked. Click a row to expand it:

- **Sent**: method, URL, headers (secrets masked: `Bearer ***`) and body, exactly as they left the server.
- **Answer**: HTTP status, a few headers and the body (parsed when it is JSON), or *no answer* when the request did not
  complete (unreachable host, timeout…), with the error.
- **Raw entry (JSON)** with a *Copy JSON* button, and *Open alone ↗* (`/history?id=<entry>`), a link you can share.

The final screen of a failed submit shows the entry id ("History entry: …") to find it quickly.

Storage: bodies are cut at 4000 characters; the file is trimmed to its newest 2000 lines when it passes 5 MB.
`history: false` in a wizard keeps no record of it.
