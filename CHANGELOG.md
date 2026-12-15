# Changelog
All notable changes to this project are documented here. Format based on [Keep a Changelog](https://keepachangelog.com/), versions follow [SemVer](https://semver.org/).

## [Unreleased]
### Added
- Editor: the options of a field can be dragged to reorder them, and sorted by value with **Ascending** / **Descending**
  (as numbers when every value is a number, else as text).

## [0.4.2] - 2026-12-14
### Added
- Editor: a ⚙ button next to the language picker opens the server settings: default theme, default language and time
  zone, saved in `config.yaml` (other lines and comments kept). It also has an About section (version, repository,
  documentation, issue tracker). The default theme moved there from General.
- `language:` in `config.yaml`: the language of pages opened without `?lang=` (unset: the browser's), also the editor's
  until you pick one.

## [0.4.1] - 2026-12-13
### Added
- Editor: General → *Server default theme* changes `theme:` in `config.yaml` (other lines and comments kept).
- Editor: the 🧙 Wizard4All title goes back to the wizard list.

### Fixed
- A Home Assistant destination with a `script:` that does not exist reported success: Home Assistant answers 200 to
  `script.turn_on` for an unknown script and only logs a warning. Wizard4All now checks the script exists first, and the
  submit fails with "script.… does not exist in Home Assistant" (shown on screen and in the history).

## [0.4.0] - 2026-12-13
### Added
- **Themes**: `auto` (light or dark, as before), `light`, `dark`, `classic` (an early-2000s desktop window) and `retro`
  (8-bit console). Each changes the palette, the shape of buttons and cards, and the progress bar. The first one set
  wins: `?theme=` in the address, `theme:` in the wizard, `theme:` in `config.yaml`, `WIZARD4ALL_THEME`, `auto`.
  In the editor: General → Theme, and a theme picker on the live preview. The retro pixel font (Press Start 2P, SIL Open
  Font License) is bundled.

## [0.3.2] - 2026-12-13
### Changed
- Editor, YAML tab: what you type is applied to the builder and the preview by itself, and the main **Save** button
  saves the text as typed (comments included). The *Apply to builder* and *Save YAML as is* buttons are gone.

### Fixed
- Editor, YAML tab: opening another wizard while on the YAML tab left it empty until you went to the builder and back.

## [0.3.1] - 2026-12-13
### Added
- **When finished** (`finish`, `finish_url`, `finish_delay`): after a successful submit the wizard can stay on the final
  screen (default), go to a page or close. Inside a Home Assistant panel the page is Home Assistant's own (`/` is HA's
  home), opened with HA's navigation, without reloading. The final screen counts down with *Continue* and *Stay here*
  buttons. Also in the editor (General → When finished).

## [0.3.0] - 2026-12-12
### Added
- **Home Assistant add-on** (`addon/`, repository file `repository.yaml`) for Home Assistant OS / Supervised: Wizards in
  the sidebar through Home Assistant's own ingress, connection to Home Assistant through Supervisor (no token to
  create), every user can answer wizards, only administrators open the editor and the history. Built on the regular
  image of the same version.
- The editor shows each wizard's **Link** for notifications (General section): the add-on panel address with `?w=`, the
  hass_ingress panel address with `?index=`, or the server's own address.
- A link to the add-on panel with `?w=<wizard>&lang=<lang>` opens that wizard (the page reads it from Home Assistant's
  address, once).
- `WIZARD4ALL_ADMIN_GROUP`: users whose `X-Remote-User-Groups` header contains this group may use the editor and the
  history (set by the add-on; Supervisor's ingress sends the header and strips it from clients). `/api/info` says
  whether the current visitor gets the editor links.
- `WIZARD4ALL_ALLOW_FROM`: only these client addresses may connect (the add-on allows only the ingress proxy).
- `X-Remote-User-Name` (Supervisor's ingress) is used as the user, like `X-Remote-User`.
### Fixed
- `{{ wizard.user }}` was empty in the summary shown after sending and in the preview.
- Cancelling the admin token prompt of the editor or the history asked again forever.
### Removed
- The optional Home Assistant integration (`custom_components/wizard4all`, HACS). It added nothing a user could see in
  ingress mode and made the setup confusing. Wizard4All is a separate server; inside Home Assistant it is shown with a
  [hass_ingress](https://github.com/lovelylain/hass_ingress) panel, and notification links are written with a template:
  `/<panel>?index={{ '/?w=<wizard>' | urlencode }}`. If you installed it: delete the integration entry, then remove it in HACS.
### Changed
- [Home Assistant guide](docs/home-assistant.md) rewritten as a step-by-step tutorial with a check after every step
  (English and Spanish).

## [0.2.0] - 2026-12-12
### Added
- **Call history** page (`/history`, also the editor's History tab): filterable table (wizard, type, result, date range,
  free text, ascending/descending date, paging) whose rows expand to show, per destination, the exact request sent
  (method, URL, headers with secrets masked, body) and the answer received (status, headers, body); failed reads of
  `state()`/`default_from` when a page is opened; a **Test connections** button. `?id=<entry>` opens one entry alone.
- `buttons` field type (big option buttons) and `confirm: false` (no summary screen; the summary shows on the final screen).
- Home Assistant integration: **ingress mode** (recommended). The server is shown through a
  [hass_ingress](https://github.com/lovelylain/hass_ingress) panel behind Home Assistant's login, and
  `wizard4all.get_url` returns links that open a wizard inside that panel (`/<panel>?index=…`, or absolute with
  `absolute: true`). Iframe mode is kept for existing setups.
- The user name sent by a proxy in `X-Remote-User` (hass_ingress `headers: {X-Remote-User: $username}`) is logged and
  available to templates as `wizard.user`.
- Example `reminder` (buttons + snooze + second screen). Tests of the HA integration against a real Home Assistant
  core (`tests_ha/`), browser tests of the editor and a Python/JavaScript parity test of conditions run in CI.
- Documentation in English and Spanish: installation, Home Assistant, destinations, editor and history, troubleshooting.
### Changed
- The last screen's button reads **Send** (or the summary's **Confirm**); a tap on an option never sends anything.
- `/api/wizards/{id}/submit` answers JSON 200 also when a destination fails (`ok: false`, `log_id`): proxies such as HA
  ingress or Cloudflare may replace a 5xx body with their own HTML page. Unexpected errors are JSON too, and the
  runner shows the HTTP status and the start of the body when an answer is not JSON.
- `GET /api/admin/history` takes filters and returns `{total, wizards, kinds, items}`; new `GET /api/admin/history/{id}`
  and `POST /api/admin/test-connections`.
- The editor is fully translated (condition operators, field types, destination options).
- Pages link their scripts with a content hash, so browsers never keep an outdated runner.
### Fixed
- Conditions gave different results in the browser and on the server for booleans written as text, empty values and
  empty lists; both now share one definition (checked by a test).
- The `lang` URL parameter was put into links without escaping (reflected XSS); only language codes are accepted now.
- Field ids that shadow template names (`answers`, `now`, `timedelta`, `state`, `wizard`) are rejected.
- A field whose `show_if` depends on another field of the same step appears as soon as that field changes.
- The admin token is compared in constant time.

## [0.1.0] - 2026-12-11
### Added
- Wizards defined in YAML: steps, fields (`text`, `textarea`, `number`, `slider`, `toggle`, `select`, `chips`, `multichips`, `date`, `time`, `info`), conditions (`show_if`), validation, live defaults, sandboxed Jinja templates, texts in several languages.
- Destinations: webhook, Home Assistant, MQTT, local command (disabled unless `WIZARD4ALL_ALLOW_COMMANDS=1`).
- Visual no-code editor (`/editor`) with a sticky live preview that follows the step you are editing (no need to click through the wizard; also summary screen and full flow), errors shown next to the preview, dry-run, drag & reorder and a YAML tab. On narrow screens the preview is a bottom panel.
- Runner UI in English and Spanish, submission history.
- Optional Home Assistant integration: sidebar panel and `wizard4all.get_url` service (not yet tested inside a real Home Assistant).
- Docker image, CI (tests, HACS, hassfest), examples `hello`, `pizza`, `survey`.
