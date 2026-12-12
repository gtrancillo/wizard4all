# Wizard4All with Home Assistant

🇪🇸 [Leer en español](es/home-assistant.md)

Wizard4All is a standalone server. Home Assistant (HA) can play three roles, alone or together:

1. **Destination**: the answers call a script, a service or fire an event in HA.
2. **Data source**: defaults and texts read entity states (`state()`, `default_from`).
3. **Where the wizards are shown**: a sidebar panel, and links from phone notifications that open a wizard.

## Recommended setup: behind Home Assistant's ingress

```
 phone / browser ──HTTPS──▶ Home Assistant ──(hass_ingress panel, HA login)──▶ Wizard4All server ──▶ HA REST API ──▶ your scripts
                 (your usual remote access:          (LAN only, no port          (token of a non-admin user)
                  Nabu Casa, reverse proxy, tunnel)    exposed to the Internet)
```

Why this way:

- **Nobody reaches the wizards without logging in to Home Assistant.** The wizard screens have no login of their own;
  the [hass_ingress](https://github.com/lovelylain/hass_ingress) integration proxies them through HA's authenticated session.
- **No second tunnel or open port.** You reuse the remote access you already have for HA (Nabu Casa, reverse proxy,
  Cloudflare tunnel…). The Wizard4All port stays on your LAN.
- Notification links open the wizard **inside the Home Assistant app**, already logged in.
- All pages and API calls of Wizard4All use relative URLs, so nothing has to be configured for the path prefix.

### 1. Run the server
Run it on any machine of your LAN that HA can reach (see [installation](installation.md)): Docker on the same host as
HA, a NAS, a Raspberry Pi… Home Assistant OS cannot run arbitrary containers and there is no add-on yet, so on HA OS
run the server on another machine. **Do not publish its port to the Internet.**

### 2. Give it a token with the fewest rights
Wizard4All only reads states (`GET /api/states/<entity>`) and calls `script.turn_on` / services. Both work with a
**non-administrator** user, so do not use an admin token:

1. *Settings → People → Users → Add user*, e.g. `wizard4all`: **Administrator** off, **Can only log in from the local
   network** on (its token is refused from outside your LAN; the server talks to HA locally, so this costs nothing).
2. Log in once as that user, *Profile → Security → Long-lived access tokens → Create token*.
3. Pass it to the server as an environment variable and reference it in `data/config.yaml`:
   ```yaml
   connections:
     ha:
       type: homeassistant
       url: ${HA_URL:-http://192.168.1.10:8123}   # HA as seen FROM the Wizard4All container
       token: ${HA_TOKEN}
   ```
   `homeassistant.local` usually does not resolve inside Docker: prefer the IP address.

| HA call | Used for | Non-admin user? |
|---|---|---|
| `GET /api/` | "Test connections" in the history page | yes |
| `GET /api/states/<entity>` | `state()`, `default_from` | yes |
| `POST /api/services/<domain>/<service>` | `script:` and `service:` destinations | yes |
| `POST /api/events/<event>` | `event:` destination | **no, admin only** |

Limit to keep in mind: HA has no per-entity permissions, so a non-admin user can still call **any** service on any
entity. It cannot change the configuration, read logs, use the template API or write states. To need no token at all
for sending, use an HA **webhook trigger** as destination (see [destinations](destinations.md#home-assistant-webhook-trigger));
a token is then only needed for reading states.

### 3. Add the ingress panel
Install **Ingress** from HACS (`lovelylain/hass_ingress`), restart HA, then either:

- **UI**: *Settings → Devices & services → Add integration → Ingress → Local UI → Add ingress*: identifier `wizard4all`,
  title `Wizard4All`, URL `http://192.168.1.20:8099` (the Wizard4All server as HA reaches it), icon `mdi:wizard-hat`.
- **YAML** (`configuration.yaml`, then restart or *Developer tools → YAML → Ingress*):
  ```yaml
  ingress:
    wizard4all:
      title: Wizard4All
      icon: mdi:wizard-hat
      url: http://192.168.1.20:8099
      headers:
        X-Remote-User: $username     # optional: who answered, shown in the history and as {{ wizard.user }}
  ```

Open the panel: you should see the list of wizards. The address bar shows `https://<your-ha>/wizard4all`.

### 4. Install the Wizard4All integration (optional but handy)
It builds the links that open a wizard inside that panel.

1. HACS → ⋮ → *Custom repositories* → `https://github.com/gtrancillo/wizard4all`, type *Integration* → download → restart HA.
2. *Settings → Devices & services → Add integration → Wizard4All*:
   - **Server URL**: same URL as the ingress panel (`http://192.168.1.20:8099`); HA checks `/healthz`.
   - **How it is shown**: *Ingress (recommended)*.
   - **Panel**: the ingress identifier (`wizard4all`).

In ingress mode the integration adds no panel of its own (hass_ingress already does).

### 5. A wizard that calls a script
`data/wizards/reminder.yaml` (the example shipped with Wizard4All) plus a destination:
```yaml
on_submit:
  - type: homeassistant
    connection: ha
    script: reminder_reply        # script.turn_on, the answers arrive as script variables
```
The script in HA (declare the variables as `fields`):
```yaml
reminder_reply:
  alias: Reminder reply (Wizard4All)
  mode: restart
  fields:
    reply: {description: "done, or empty when snoozed"}
    snooze: {description: "5, 15, 30, 60 or other"}
    mode: {description: "in / at (when snooze is other)"}
    minutes: {description: "minutes (other + in)"}
    at: {description: "HH:MM (other + at)"}
  sequence:
    - if: "{{ reply == 'done' }}"
      then:
        - action: notify.mobile_app_phone
          data: {message: clear_notification, data: {tag: reminder}}
        - stop: done
    - variables:
        wait: >-
          {% if snooze == 'other' and mode == 'at' %}
            {% set t = today_at(at) %}{{ ((t if t > now() else t + timedelta(days=1)) - now()).total_seconds() | int }}
          {% else %}{{ ((minutes if snooze == 'other' else snooze) | int) * 60 }}{% endif %}
    - delay: {seconds: "{{ wait }}"}
    - action: script.reminder_notify
```
Only the answers of visible fields are sent; hidden ones are missing, so use `| default(...)` when in doubt.
Every answer can also be reshaped with `data:` (Jinja), see the [YAML reference](yaml-reference.md#destinations-on_submit).

### 6. Open a wizard from a notification
```yaml
- action: wizard4all.get_url
  data: {wizard: reminder, lang: en}
  response_variable: link            # link.url == "/wizard4all?index=%2F%3Fw%3Dreminder%26lang%3Den"
- action: notify.mobile_app_phone
  data:
    title: Laundry
    message: Take the clothes out of the washer
    data:
      tag: reminder
      clickAction: "{{ link.url }}"  # Android: tap on the notification
      url: "{{ link.url }}"          # iOS
      actions:
        - {action: URI, title: "📝 Answer", uri: "{{ link.url }}"}
```
The link is **relative**: the Home Assistant app opens it inside the app, logged in. For e-mails or other apps call
the service with `absolute: true` to get `https://<external url>/wizard4all?index=…` (needs *Settings → System →
Network → Home Assistant URL*). Without the integration, write the link by hand: `/<panel>?index=` followed by the
URL-encoded page, e.g. `/wizard4all?index=%2F%3Fw%3Dreminder`.

Wear OS watches cannot open links: the watch shows the notification, the answer is given on the phone.

### 7. Protect the editor and the history
Through the panel, **every** HA user who sees it can also open `/editor` and `/history`. The editor can create
wizards that call any service with the server's token. Choose one:

- `WIZARD4ALL_ADMIN_TOKEN=<long random value>`: the editor and history ask for it (stored for the browser session).
- `WIZARD4ALL_EDITOR=0` once your wizards are ready: editor and history are switched off.
- `require_admin: true` on the ingress panel hides the panel from non-admin users (then they cannot answer wizards either).

`X-Remote-User` is trustworthy only when the server cannot be reached except through HA: keep its port off the
Internet and, ideally, restricted to the HA host.

## Alternative: iframe mode
Choose *Iframe* in the integration: it adds a sidebar panel that loads the server URL **directly in the browser**.
The browser and the phone (also away from home) must reach that URL by themselves, over HTTPS when HA is served over
HTTPS (mixed content is blocked). You need a reverse proxy or tunnel for Wizard4All and, since the wizard screens
have no login, an authenticating proxy or an unguessable URL. `wizard4all.get_url` then returns
`<server url>/?w=<wizard>`. Prefer ingress unless you have a reason.

## Reading data from Home Assistant
```yaml
fields:
  - id: hour
    type: time
    default_from: {connection: ha, entity: input_datetime.wake_up}            # state
  - id: level
    type: slider
    default_from: {connection: ha, entity: light.living, attribute: brightness}
  - id: info
    type: info
    text: "Battery: {{ state('ha', 'sensor.phone_battery_level') or '?' }}%"
```
Reads are cached for 3 seconds. A value that cannot be read becomes empty; the reason is logged in the
[history](editor-and-history.md#call-history) as *Page load (read failed)*.

## Integration reference
**Config entry** (`Settings → Devices & services → Wizard4All`)

| Option | Meaning |
|---|---|
| Server URL | Wizard4All as Home Assistant reaches it; checked with `GET /healthz` |
| How it is shown | `ingress` (hass_ingress panel, recommended) or `iframe` (panel added by this integration) |
| Panel (ingress) | Identifier of the hass_ingress panel, the path after the domain |
| Sidebar title / icon (iframe) | Of the panel this integration adds |

**Service `wizard4all.get_url`** (returns a response, call it with `response_variable`)

| Field | Required | Meaning |
|---|---|---|
| `wizard` | yes | Wizard id (file name without `.yaml`) |
| `lang` | no | `en`, `es`… (default: the browser's language) |
| `absolute` | no | Ingress mode: prefix HA's external URL |

Response: `{url: "..."}`.

Something not working? See [troubleshooting](troubleshooting.md).
