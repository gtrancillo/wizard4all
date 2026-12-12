# 🧙 Wizard4All

[![tests](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml/badge.svg)](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![HACS: Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)

**Multi-step wizards defined in YAML, with a no-code visual editor.** One question per screen, conditions, validation,
a final summary, and a single confirm that sends the answers wherever you want: an HTTP webhook, Home Assistant, MQTT or a local command.

It is a standalone app. Home Assistant is just one possible destination and one possible place to show it.
🇪🇸 [Leer en español](README.es.md)

<p align="center">
  <img src="docs/img/runner-step1.png" width="190" alt="Step with chips">
  <img src="docs/img/runner-step2.png" width="190" alt="Toggle step">
  <img src="docs/img/runner-summary.png" width="190" alt="Summary">
  <img src="docs/img/runner-done.png" width="190" alt="Done">
</p>

## Why
Phone notifications and dashboards are great for one decision, but awkward for a questionnaire ("how many days, simulate
presence?, which hour?…"). Chains of buttons and helper entities get fragile. Wizard4All gives you real screens, defined in a
short YAML file, opened from a link (for example from a notification), ending in one action. See
[docs/alternatives.md](docs/alternatives.md) for how it compares with existing tools.

## Features
- One question (or group) per screen, progress bar, back/next, summary and a single confirm.
- Field types: `text`, `textarea`, `number`, `slider`, `toggle`, `select`, `chips`, `multichips`, `date`, `time`, `info`.
- Steps and fields that appear only when a condition is met (`show_if`, with `all` / `any` / `not`).
- Validation (required, min/max, length, regex) on the screen **and** again on the server.
- Sandboxed Jinja templates for summaries, defaults and what you send; single `{{ value }}` keeps its type (number, boolean, list).
- Live defaults from Home Assistant or any HTTP endpoint.
- Texts in several languages (`{en: …, es: …}`); interface in English and Spanish.
- Destinations run in order, with `when` conditions, retries and `continue_on_error`.
- Secrets stay out of wizard files: connections live in `config.yaml` and read `${ENV_VARS}`.
- Call history (`/history`): filterable table with the request/answer of every destination, and a connection test.

<p align="center"><img src="docs/img/editor.png" width="760" alt="Visual editor with live preview"></p>

**No-code editor** at `/editor`: add steps, fields and destinations with forms, reorder them by dragging, see the live preview
and a dry-run of what would be sent. Everything is saved as plain YAML, and there is a YAML tab for power users.

## Quick start
**Docker** (recommended)
```bash
git clone https://github.com/gtrancillo/wizard4all && cd wizard4all
docker compose up -d --build        # first start copies the 3 examples into ./data (config.yaml + wizards/)
```
Once a release exists you can use the published image instead: `ghcr.io/gtrancillo/wizard4all:latest`.

**pip**
```bash
pip install .                       # add ".[mqtt]" for MQTT destinations
wizard4all serve --data ./examples/data
```
Open <http://localhost:8099/> (wizards) and <http://localhost:8099/editor> (editor). The three examples in
`examples/data/wizards/` (`hello`, `pizza`, `survey`) work without any connection.

## A wizard in 20 lines
```yaml
title: {en: "Pizza order", es: "Pedido de pizza"}
emoji: 🍕
summary: "{{ size }} · {{ 'delivery to ' ~ address if delivery else 'pick-up' }}"
steps:
  - id: pizza
    title: Your pizza
    fields:
      - {id: size, type: chips, label: Size, default: medium, options: [small, medium, large]}
  - id: how
    title: Delivery?
    fields:
      - {id: delivery, type: toggle, label: Delivery, text: Deliver to my address}
  - id: where
    title: Where?
    show_if: {field: delivery, equals: true}
    fields:
      - {id: address, type: text, label: Address, required: true}
on_submit:
  - type: webhook
    url: https://example.com/orders
    body: {size: "{{ size }}", address: "{{ address }}"}
```
Open it at `http://localhost:8099/?w=<file name without .yaml>`. Full reference: [docs/yaml-reference.md](docs/yaml-reference.md).

## Home Assistant
Use it as a destination (`type: homeassistant`, calls a script or service with the answers), as a source of defaults, and
optionally install the thin integration in `custom_components/wizard4all` (sidebar panel + `wizard4all.get_url` service).
Details in [docs/home-assistant.md](docs/home-assistant.md).

## Security
The wizard screens have **no login**: keep the server on your network or behind an authenticating reverse proxy. Protect the
editor with `WIZARD4ALL_ADMIN_TOKEN`. Command destinations are off unless `WIZARD4ALL_ALLOW_COMMANDS=1`. See [docs/security.md](docs/security.md).

## Status
Version 0.1.0. The engine, API, wizard screens, editor and destinations are covered by automated tests and were exercised in a
real browser. The **Home Assistant integration has not been run inside a real Home Assistant yet**, and the Docker image has not been
published yet. Feedback and issues are welcome.

## Documentation
[YAML reference](docs/yaml-reference.md) · [Home Assistant](docs/home-assistant.md) · [Security](docs/security.md) ·
[Alternatives](docs/alternatives.md) · [Publishing checklist](docs/publishing.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

## License
[MIT](LICENSE) © Gonzalo Trancillo
