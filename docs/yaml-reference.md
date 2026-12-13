# YAML reference

🇪🇸 [Leer en español](es/yaml-reference.md)

A wizard is one file `data/wizards/<id>.yaml` (id: lowercase letters, digits, `-`, `_`). Files are re-read on every
request: edit, refresh, done. **Quote** any text that contains `?`, `:` or starts with `¿` inside `{ }` flow maps.

```yaml
version: 1
title: {en: "Vacation mode", es: "Modo vacaciones"}   # any text can be "plain" or {lang: text}
emoji: ✈️
accent: "#4f9dff"
description: ...
submit_label: ...       # confirm button text
done_message: ...       # shown after success
summary: "{{ days }} days"   # Jinja; every answer is a variable
show_title: true        # false hides the big title above the progress bar
confirm: true           # false: no summary/confirm screen; the last step submits (the summary shows on the final screen)
theme: retro            # auto | light | dark | classic | retro; unset = the server default (see Themes)
history: true           # log calls of this wizard in history.jsonl (shown in /history)
finish: stay            # after a successful submit: stay | url | close
finish_url: /           # url: the page to go to (also used by close when the page cannot close)
finish_delay: 3         # seconds the final screen stays (with "Continue" and "Stay here" buttons)
steps: [...]
on_submit: [...]
```

### When finished (`finish`)
- `stay` (default): the final screen stays, with a button back to the wizard list.
- `url`: after `finish_delay` seconds it goes to `finish_url`. Inside a Home Assistant panel the page that changes is
  Home Assistant itself, so `/` is HA's home and `/lovelace/kitchen` a dashboard (HA's own navigation, no reload). Outside
  HA, `/` is Wizard4All's list; full URLs (`https://…`) work everywhere.
- `close`: closes the tab. Browsers only let a page close a tab that a script opened, and the HA app never lets it, so
  when the page is still there it goes to `finish_url` if set, or back to the previous page, or else it says
  "You can close this screen".

If the submit fails, nothing happens automatically: the error stays on screen.

### Themes (`theme`)
The look of the page: colours, button shapes, cards and progress bar. The logic is the same in all of them.

| Theme | Look |
|---|---|
| `auto` | Light, or dark when the device prefers it (the default) |
| `light` | Light, rounded buttons, thin bar |
| `dark` | Dark navy, rounded buttons with a glow on the chosen option |
| `classic` | An early-2000s desktop window: blue title bar, beige window, bevelled grey buttons, green block bar |
| `retro` | 8-bit console: pixel font, square buttons with hard shadows, chunky block bar |

The first one set wins:
1. `?theme=retro` in the page address, e.g. a notification link `…?w=reminder&theme=retro`.
2. `theme:` in the wizard.
3. `theme:` in `config.yaml`, the server default. The editor changes it too: ⚙ (top right) → *Default theme*.
4. The `WIZARD4ALL_THEME` environment variable.
5. `auto`.

The wizard's `accent` colour applies to `auto`, `light` and `dark`; `classic` and `retro` keep their own palette. The
retro pixel font (Press Start 2P, SIL Open Font License) is served by Wizard4All itself, so it works offline.

## Steps and fields
```yaml
steps:
  - id: duration              # unique
    title: "How long?"        # optional: omit it on a step to save space
    description: "Planned return: {{ state('ha', 'input_datetime.x') }}"   # templates allowed
    show_if: {field: other, equals: 1}                                       # optional
    fields:
      - id: days              # letters/digits/_ ; becomes a template variable (not: answers now timedelta state wizard)
        type: slider          # text textarea number slider toggle select chips multichips buttons date time info
        label: Days
        hint: ...
        required: true
        default: 7
        default_template: "{{ ... }}"
        default_from: {connection: ha, entity: sensor.x, attribute: y}   # or {connection: api, path: /x, pick: a.b}
        min: 1  max: 60  step: 1  unit: days          # number / slider
        pattern: "[0-9]{4}"  min_length: 2  max_length: 50  rows: 4   # text / textarea
        text: "caption"       # toggle caption / info body
        options: [a, b]       # select / chips / multichips / buttons (or [{value: 1, label: One}])
        show_if: {...}
```
`buttons`: one big button per option. A tap only **picks** it (the picked button is highlighted; fields and steps
whose `show_if` depend on it appear at once): moving on is always the Next / Send button. Picking in one `buttons`
field clears the other `buttons` fields of that step, so several groups can share a step (a main answer +
"snooze for…"); give the main one a `default` so "Send" works right away. Without `label` no title is shown.
The button of the screen that sends reads "Confirm" on the summary, otherwise "Send" (or `submit_label`).
Typical reply, with "Other…" opening a second screen:
```yaml
confirm: false
steps:
  - id: reply
    fields:
      - {id: ack, type: buttons, default: ok, options: [{value: ok, label: "OK"}]}   # preselected
      - {id: snooze, type: buttons, label: "Snooze for…", options: [{value: 15, label: "15 min"}, {value: 60, label: "1 h"}, {value: other, label: "Other…"}]}
  - id: custom
    show_if: {field: snooze, equals: other}
    fields: [{id: minutes, type: number, min: 1, required: true}]
```
Values: `number/slider` → number, `toggle` → boolean, `multichips` → list, option fields (`select chips buttons`) keep the type written in `options`.
Hidden steps/fields are **not** validated and **not** sent.

## Conditions
`{field: x, equals|not_equals: v}` · `{field: x, in|not_in: [..]}` · `{field: x, gt|lt: n}` · `{field: x, truthy: true}` ·
`{all: [...]}` · `{any: [...]}` · `{not: {...}}`

They are evaluated the same way in the browser and on the server. Values are compared as text (`true`, `2` and `2.0`
match `"true"`, `"2"`); an empty value or an empty list counts as "no value" for `truthy`.

## Templates
Jinja2 (sandboxed). Variables: every answer by id, `answers`, `wizard.id`, `wizard.user` (user name sent by the proxy in
`X-Remote-User`, empty otherwise), `now()` (in `config.yaml`'s `timezone`), `timedelta`, `state(conn, entity, attr)`.
Texts shown on screen (titles, labels, options, `info`) are rendered when the page opens, without answers;
`summary` and destinations are rendered with the answers.
A string that is exactly `"{{ expr }}"` keeps the native type (number, bool, list); anything else renders to text.

## Destinations (`on_submit`)
Run in order. Common keys: `name`, `when` (condition), `continue_on_error`. Explained with examples (Home Assistant
scripts, HA webhook triggers, Node-RED, n8n, MQTT…) in [destinations](destinations.md).
```yaml
- type: webhook
  connection: api              # optional http connection (base_url + headers); or a full url
  url: /feedback
  method: POST                 # GET POST PUT PATCH DELETE
  headers: {X-Key: "{{ name }}"}
  body: {who: "{{ name }}"}    # default: all answers as JSON
  body_format: json            # json | form | raw
  retries: 1
  expect_status: [200, 201]    # default: any 2xx
- type: homeassistant
  connection: ha
  script: my_script            # script.turn_on with variables = answers (or `data` if given)
  # service: light.turn_on  data: {entity_id: light.x}
  # event: my_event         data: {...}
- type: mqtt
  connection: broker
  topic: "wizards/{{ wizard.id }}"
  payload: ...                 # default: all answers as JSON
  retain: false
  qos: 0
- type: command               # needs WIZARD4ALL_ALLOW_COMMANDS=1
  argv: [sh, -c, "echo $WHO"]  # no shell unless you write one; answers go via env/stdin
  env: {WHO: "{{ name }}"}
  stdin: json                  # json | none
```

## config.yaml
Details and environment variables in [installation](installation.md#configyaml).
```yaml
timezone: Europe/Madrid
theme: auto          # default theme for every wizard (see Themes)
language: es         # language of pages opened without ?lang= (unset: the browser's)
connections:
  ha:     {type: homeassistant, url: "${HA_URL}", token: "${HA_TOKEN}"}
  api:    {type: http, base_url: https://example.com/api, headers: {Authorization: "Bearer ${API_TOKEN}"}}
  broker: {type: mqtt, host: localhost, port: 1883, username: u, password: "${MQTT_PASS}"}
```
