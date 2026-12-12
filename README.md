# 🧙 Wizard4All

[![tests](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml/badge.svg)](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml)
[![hacs](https://github.com/gtrancillo/wizard4all/actions/workflows/hacs.yml/badge.svg)](https://github.com/gtrancillo/wizard4all/actions/workflows/hacs.yml)
[![HACS: Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Multi-step wizards defined in YAML, with a no-code visual editor.** Real screens on the phone instead of chains of
notification buttons: one question per screen, conditions, validation, big one-tap options, and one *Send* that
delivers the answers to Home Assistant, a webhook, MQTT or a local command. Every call is logged with what was sent and
what came back.

🇪🇸 [Leer en español](README.es.md)

<p align="center">
  <img src="docs/img/runner-buttons.png" width="190" alt="Reply with big buttons">
  <img src="docs/img/runner-step1.png" width="190" alt="Step with chips">
  <img src="docs/img/runner-summary.png" width="190" alt="Summary">
  <img src="docs/img/runner-done.png" width="190" alt="Done">
</p>

## Why
Actionable notifications are great for one decision and awkward for a questionnaire ("how many days? simulate
presence? at what time?…", "snooze for how long?"). Chains of buttons, `wait_for_trigger` and helper entities get
fragile. Wizard4All opens a short, real form from a link (for example from a notification) and ends in one action.
Comparison with other tools: [docs/alternatives.md](docs/alternatives.md).

## Features
- Screens with progress bar, back / next, optional summary screen (`confirm: false` sends from the last screen).
- Field types: `text`, `textarea`, `number`, `slider`, `toggle`, `select`, `chips`, `multichips`, `buttons` (big
  option buttons), `date`, `time`, `info`.
- Steps and fields that appear only when a condition holds (`show_if`, with `all` / `any` / `not`); the same rules
  decide what is sent.
- Validation (required, min/max, length, regex) on screen **and** again on the server.
- Sandboxed Jinja templates for texts, summaries, defaults and what you send.
- Live defaults and texts from Home Assistant or any HTTP API.
- Texts in several languages; interface in English and Spanish.
- Destinations in order, with `when` conditions, retries and `continue_on_error`.
- **No-code editor** with live preview and dry-run, and a **call history** with filters and the request/answer of
  every destination.
- Secrets stay out of wizard files (`${ENV_VARS}` in `config.yaml`).

<p align="center"><img src="docs/img/editor.png" width="760" alt="Visual editor with live preview"></p>

## Recommended with Home Assistant: behind its ingress
```
phone ──▶ Home Assistant (login, your usual remote access) ──▶ hass_ingress panel ──▶ Wizard4All (LAN only) ──▶ HA scripts
```
No second tunnel, no open port, and nobody reaches the wizards without logging in to Home Assistant. Notification
links open the wizard inside the Home Assistant app. Step by step: **[docs/home-assistant.md](docs/home-assistant.md)**.

1. Run the server on your LAN (Docker below) with a token of a **non-admin** HA user.
2. Add a [hass_ingress](https://github.com/lovelylain/hass_ingress) panel pointing to it.
3. Install this repository in HACS (custom repository, type *Integration*) and add the **Wizard4All** integration in
   *ingress* mode: `wizard4all.get_url` builds the links for your notifications.

## Quick start
```bash
docker run -d --name wizard4all -p 8099:8099 -v "$PWD/data:/data" ghcr.io/gtrancillo/wizard4all:latest
```
(published from the first release on; until then `git clone … && docker compose up -d --build`, or
`pip install . && wizard4all serve --data ./data`). Open <http://localhost:8099/>; `/editor` is the editor and
`/history` the call history. The examples `hello`, `pizza`, `survey` and `reminder` work without any connection.
More: [installation](docs/installation.md).

## A wizard
```yaml
title: {en: "Reminder", es: "Recordatorio"}
emoji: ⏰
confirm: false                      # no summary screen: the last screen sends
steps:
  - id: reply
    title: Take the clothes out of the washer
    fields:
      - {id: reply, type: buttons, default: done, options: [{value: done, label: "✅ Done"}]}
      - {id: snooze, type: buttons, label: "⏰ Snooze for…",
         options: [{value: 15, label: "15 min"}, {value: 60, label: "1 hour"}, {value: other, label: "Other…"}]}
  - id: custom
    show_if: {field: snooze, equals: other}
    fields:
      - {id: minutes, type: slider, min: 5, max: 240, step: 5, default: 90, unit: min}
on_submit:
  - {type: homeassistant, connection: ha, script: reminder_reply}   # the answers arrive as script variables
```
Open it at `/?w=<file name without .yaml>`. Full reference: [docs/yaml-reference.md](docs/yaml-reference.md).

## Documentation
| | English | Español |
|---|---|---|
| Installation, Docker, environment variables | [installation](docs/installation.md) | [instalación](docs/es/installation.md) |
| Home Assistant (ingress, token, notifications, integration) | [home-assistant](docs/home-assistant.md) | [home-assistant](docs/es/home-assistant.md) |
| Destinations and integrations (HA, webhooks, Node-RED, n8n, MQTT, commands) | [destinations](docs/destinations.md) | [destinos](docs/es/destinations.md) |
| YAML reference | [yaml-reference](docs/yaml-reference.md) | [referencia YAML](docs/es/yaml-reference.md) |
| Editor and call history | [editor-and-history](docs/editor-and-history.md) | [editor e historial](docs/es/editor-and-history.md) |
| Troubleshooting | [troubleshooting](docs/troubleshooting.md) | [problemas frecuentes](docs/es/troubleshooting.md) |
| Security | [security](docs/security.md) | [seguridad](docs/es/security.md) |
| Alternatives | [alternatives](docs/alternatives.md) | [alternativas](docs/es/alternatives.md) |
| Publishing (maintainers) | [publishing](docs/publishing.md) | [publicación](docs/es/publishing.md) |

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security policy](SECURITY.md)

## Status
Version 0.2.0. The server, API, wizard screens, editor, history and destinations are covered by automated tests,
including browser tests; the Home Assistant integration is tested against a real Home Assistant core. Feedback and
issues are welcome.

## License
[MIT](LICENSE) © Gonzalo Trancillo
