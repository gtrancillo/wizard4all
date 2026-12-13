# Troubleshooting

🇪🇸 [Leer en español](es/troubleshooting.md)

Start with the **call history** (`/history`): every submit shows what was sent to each destination and what it
answered, and *Test connections* checks every connection. See [editor and history](editor-and-history.md#call-history).

| Symptom | Likely cause | What to do |
|---|---|---|
| Add-on: installing or updating fails with *manifest unknown* / *not found* for `ghcr.io/gtrancillo/wizard4all` | That version's image is still being built | Wait a few minutes after a new release and try again |
| Add-on: the *Wizards* item is missing | *Show in sidebar* is off | Add-on page → *Show in sidebar* |
| Add-on: no *Wizard editor* link | You are not a Home Assistant administrator | Ask an administrator, or give your user admin rights |
| Add-on: the notification opens the list, not the wizard | The link is not the add-on panel's address | Copy the **Link** from the editor (*General*) |
| A value shows `?` or a default is empty | The server could not read it from HA | History → *Page load (read failed)* shows the URL and error. Then *Test connections* |
| *Test connections*: `ConnectError` / `Name or service not known` | `url` of the connection is not reachable **from the Wizard4All container** | Use HA's IP (`http://192.168.x.x:8123`); `homeassistant.local` rarely resolves inside Docker |
| *Test connections*: `HTTP 401` | Wrong or empty token | Check `HA_TOKEN` is set for the server (an empty `${HA_TOKEN}` gives an empty token) |
| Submit fails with `script.… does not exist in Home Assistant` | The wizard calls a script id that HA does not have. HA often makes the id from the name when you save (e.g. `w4a_bateria_del_reloj`) | In HA open the script → ⋮ → *Information* to see its id, and put that in the wizard's `script:` |
| Submit fails with `HTTP 400` from `script/turn_on` | The script rejects a variable | Compare the *Sent* body with the script's `fields` |
| Submit fails with `HTTP 403`/`401` on `/api/events/…` | Events need an admin token | Use `script:` / `service:` or an HA webhook trigger |
| ✅ on the phone but nothing happens in HA | `script.turn_on` only starts the script | Open the script's trace in HA (*Settings → Automations & scenes → Scripts → ⋮ → Traces*) |
| "HTTP 502 … non-JSON answer (proxy/ingress?)" on the wizard screen | Something between the browser and the server answered instead of Wizard4All (proxy timeout, server down, wrong panel URL) | Check the server runs (`/healthz`) and the ingress panel URL; the text after the colon is what the proxy said |
| The ingress panel is blank / 502 | hass_ingress cannot reach the server | The panel URL is the server as **HA** reaches it; try `curl http://<server>:8099/healthz` from the HA host |
| The notification opens the browser login instead of the app | The link is absolute to another host, or the app is not the HA app | Use a relative link (`/<panel>?index=…`, see [Home Assistant, step 5](home-assistant.md#step-5--open-the-wizard-from-a-phone-notification)) with the HA app |
| Tapping the notification opens the panel's home page, not the wizard | The page after `?index=` is not URL-encoded | Build it with `{{ '/?w=<wizard>' \| urlencode }}` |
| I installed "Wizard4All" from HACS and nothing happens | Up to 0.2.0 this repository had an optional HA integration; it was removed in 0.3.0 | Remove it (*Settings → Devices & services → Wizard4All → Delete*, then HACS → Wizard4All → Remove) and follow [Home Assistant](home-assistant.md) |
| A button field looks like a text box | An outdated page cached by the browser (pre-0.2 servers) | Update the server; pages now load their scripts with a content hash |
| "field id '…' is reserved" | A field is called `answers`, `now`, `timedelta`, `state` or `wizard` | Rename the field |
| The editor asks for a token | `WIZARD4ALL_ADMIN_TOKEN` is set | Enter it (kept for the browser session) |
| `command actions are disabled` | Commands are off by default | Start the server with `WIZARD4ALL_ALLOW_COMMANDS=1` if you really need them |

Server logs: `docker logs wizard4all` (or the terminal running `wizard4all serve`). Still stuck? Open an
[issue](https://github.com/gtrancillo/wizard4all/issues) with the entry copied from the history (*Copy JSON*; it has
no tokens, but check it for personal data first).
