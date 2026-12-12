# Destinations and integrations

🇪🇸 [Leer en español](es/destinations.md)

When a wizard is sent, its `on_submit` destinations run **in order**. Each one gets the answers (only of the steps and
fields that were visible) and can reshape them with Jinja templates. Connections (addresses, tokens) live in
`data/config.yaml`; wizards refer to them by name.

Keys every destination accepts:

| Key | Meaning |
|---|---|
| `name` | Label shown in the result and in the history (default `<type>#<n>`) |
| `when` | [Condition](yaml-reference.md#conditions): run only if it holds (e.g. only when the user chose "yes") |
| `continue_on_error` | `true`: a failure does not stop the next destinations |

The person answering sees ✅ when every destination worked, or the error of the one that failed. Everything that was
sent and answered is in the [call history](editor-and-history.md#call-history).

## Home Assistant
Connection:
```yaml
connections:
  ha: {type: homeassistant, url: "${HA_URL}", token: "${HA_TOKEN}"}   # verify_tls: false for self-signed HTTPS
```
Use a token of a non-administrator user: see [Home Assistant → token](home-assistant.md#step-2--let-wizard4all-talk-to-home-assistant-a-token).

### Script (recommended)
```yaml
- type: homeassistant
  connection: ha
  script: vacation_start          # or script.vacation_start
```
Calls `script.turn_on` with `variables:` = the answers (declare them as `fields:` in the script). With `data:` you
choose the variables yourself:
```yaml
  data:
    days: "{{ days | int }}"
    simulate: "{{ simulate }}"
    back_on: "{{ (now() + timedelta(days=days|int)).date().isoformat() }}"
```
`script.turn_on` returns as soon as the script starts: the wizard shows ✅ even if a later step of the script fails.
Look at the script's trace in HA for that, or have the script notify the result.

### Service
```yaml
- type: homeassistant
  connection: ha
  service: input_datetime.set_datetime
  data: {entity_id: input_datetime.wake_up, time: "{{ hour }}"}
```

### Event (needs an admin token)
```yaml
- type: homeassistant
  connection: ha
  event: wizard_answered
  data: {wizard: "{{ wizard.id }}", answers: "{{ answers }}"}   # default: the answers
```
Firing events through the REST API requires an administrator token; prefer a script or a webhook.

### Home Assistant webhook trigger
Sends without any HA token: an automation with a **Webhook** trigger receives the answers as JSON.
```yaml
# config.yaml
connections:
  hawh: {type: http, base_url: "${HA_URL}/api/webhook"}
# wizard
on_submit:
  - type: webhook
    connection: hawh
    url: wizard-vacation-7f3a9c2e      # the webhook id: make it long and random, it is the only secret
```
```yaml
# automation in HA
triggers:
  - trigger: webhook
    webhook_id: wizard-vacation-7f3a9c2e
    allowed_methods: [POST]
    local_only: true
actions:
  - action: script.turn_on
    target: {entity_id: script.vacation_start}
    data:
      variables: "{{ trigger.json }}"
```
Only `config.yaml` expands `${ENV_VARS}`; wizard files do not, so addresses go in connections.

## Webhook (any HTTP API: Node-RED, n8n, Zapier, your own service…)
```yaml
- type: webhook
  connection: api                # optional http connection (base_url + headers); or a full url
  url: /orders                   # relative to base_url, or https://…
  method: POST                   # GET POST PUT PATCH DELETE
  headers: {X-Source: wizard4all}
  body: {size: "{{ size }}", total: "{{ price * qty }}"}   # default: all the answers as JSON
  body_format: json              # json | form | raw
  timeout: 15
  retries: 2                     # 0–5, waits 1 s, 2 s, 4 s…
  expect_status: [200, 201]      # default: any 2xx
```
```yaml
connections:
  api: {type: http, base_url: https://example.com/api, headers: {Authorization: "Bearer ${API_TOKEN}"}}
```
**Node-RED**: an `http in` node (POST `/wizard`) → your flow → `http response`. **n8n**: a *Webhook* node with
method POST. Both receive the answers as JSON in the body.

## MQTT
Needs the `mqtt` extra (`pip install "wizard4all[mqtt]"`; the Docker image has it).
```yaml
- type: mqtt
  connection: broker
  topic: "wizards/{{ wizard.id }}"
  payload: {who: "{{ name }}"}   # default: all the answers as JSON
  retain: false
  qos: 0
```
```yaml
connections:
  broker: {type: mqtt, host: 192.168.1.5, port: 1883, username: wizard, password: "${MQTT_PASS}", tls: false}
```
In HA, an automation with an **MQTT trigger** on `wizards/#` gets `trigger.payload_json`.

## Command
Runs a local program. **Disabled** unless the server runs with `WIZARD4ALL_ALLOW_COMMANDS=1`.
```yaml
- type: command
  argv: [/usr/local/bin/backup.sh, "--target", "{{ target }}"]   # no shell; each item is one argument
  env: {WHO: "{{ name }}"}
  stdin: json                    # the answers as JSON on standard input; or none
  timeout: 30
```
Exit code 0 = success; the first 4000 characters of the output are kept in the history.

## Reading data (defaults and texts)
| Where | How |
|---|---|
| Field default from HA | `default_from: {connection: ha, entity: sensor.x, attribute: y}` |
| Field default from an HTTP API | `default_from: {connection: api, path: /settings, pick: user.lang}` (GET, then the dotted key) |
| Any text or template | `{{ state('ha', 'sensor.x') }}`, `{{ state('ha', 'light.x', 'brightness') }}` |
| Computed default | `default_template: "{{ (now() + timedelta(hours=2)).strftime('%H:%M') }}"` |

A value that cannot be read is empty (`unknown`/`unavailable` count as empty for `default_from`); the reason is logged.

## Templates in destinations
Variables: every answer by its id, `answers` (all of them), `wizard.id`, `wizard.user` (when the proxy sends
`X-Remote-User`), `now()`, `timedelta`, `state(connection, entity, attribute)`. A string that is exactly one
`"{{ expression }}"` keeps its type (number, boolean, list, dict); anything else becomes text. Templates run in a
Jinja sandbox.
