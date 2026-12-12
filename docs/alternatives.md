# Alternatives and why this exists (checked 2026-12-11)

🇪🇸 [Leer en español](es/alternatives.md)

A web search (standard search engine, not an exhaustive crawl of GitHub/HACS) found nothing that does the same thing.
Closest options:

| Option | What it covers | What it does not |
|---|---|---|
| [`bendikrb/lovelace-form-card`](https://github.com/bendikrb/lovelace-form-card) (HACS, MIT) | One form card on a dashboard, fields from Home Assistant selectors, `save_action` with the values, Jinja in fields | Its README does not mention steps/progress, conditional fields, translations or use outside a dashboard (e.g. opened from a notification) |
| Actionable notification blueprints (Home Assistant companion app) | Buttons / text reply inside a notification | One decision per notification; multi-question flows become chains of button scripts (what motivated this project) |
| Form builders (OpnForm, HeyForm, Formscale, Form.io) | Full multi-step forms, no-code builders, webhooks | AGPL or hosted, database-backed, built for public web forms; no YAML-first definition, no Home Assistant destination, heavy for a homelab |
| Home Assistant *data entry flow* | The engine behind setup wizards | Internal API for integrations; not a user-facing, YAML-defined form tool |

**Where Wizard4All fits:** small, self-hosted, YAML-first (and visual-editor) multi-step wizards that can be opened from a phone
notification and send their answers to Home Assistant, a webhook, MQTT or a command. If you only need a single-screen form inside a
dashboard, `form-card` is probably enough and you don't need this.
