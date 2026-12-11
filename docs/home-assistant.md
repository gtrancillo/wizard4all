# Using Wizard4All with Home Assistant

The wizard engine is independent. Home Assistant can be (1) a **destination**, (2) a **data source** for defaults,
and (3) the **place where the wizards are shown**.

## 1 + 2: connection in `config.yaml`
```yaml
connections:
  ha: {type: homeassistant, url: "http://192.168.1.10:8123", token: "${HA_TOKEN}"}   # long-lived token
```
Destination: `{type: homeassistant, connection: ha, script: my_script}` — the answers arrive as script variables
(declare them under `fields:` in the script). Defaults: `default_from: {connection: ha, entity: input_datetime.x}`;
templates: `{{ state('ha', 'sensor.x') }}`.

## 3: show it inside Home Assistant
**Custom component** (copy `custom_components/wizard4all` to your HA config, or add the repo to HACS as a custom
repository, then *Settings → Devices & services → Add integration → Wizard4All*): adds a sidebar panel that embeds the
server, and the service `wizard4all.get_url` (returns the link of a wizard, for notifications).

Mixed content: if HA is served over HTTPS the browser blocks an `http://` iframe. Put the server behind HTTPS
(reverse proxy) or proxy it through HA (e.g. `hass_ingress`) and give that URL.

## Notification that opens a wizard (Android)
```yaml
action: notify.mobile_app_phone
data:
  message: "Tap to configure"
  data:
    clickAction: https://wizards.example.com/?w=pizza&lang=es
```
