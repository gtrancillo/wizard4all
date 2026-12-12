# Wizard4All

🇪🇸 Guía en español: <https://github.com/gtrancillo/wizard4all/blob/main/docs/es/home-assistant.md>

## Start (2 minutes)

1. **Start** the add-on, turn on **Show in sidebar**, open **Wizards** in the sidebar.
2. ✅ You see example wizards (*Hello*, *Pizza*, *Reminder*…). Open one and click through it.

Nothing else to configure: the add-on talks to this Home Assistant by itself (connection `ha`), and only Home
Assistant administrators see the **Wizard editor** and **Call history** links at the bottom of the page.

## Make Home Assistant act on the answers

A wizard sends its answers to a **script** of yours. In the editor: choose the wizard → **Destinations (on submit)** →
**＋ Destination** → *Home Assistant* → connection `ha`, script `my_script` → **Save**. The answers arrive in the
script as variables with the field ids as names (declare them under `fields:` in the script).

✅ Answer the wizard and press **Send**; **Call history** shows exactly what was sent and what Home Assistant answered.

## Open a wizard from a notification

The editor shows the **Link** of each wizard (in *General*), for example `/0bae2000_wizard4all?w=reminder`. Use it in a
notification of the Home Assistant app:

```yaml
action: notify.mobile_app_my_phone
data:
  title: Laundry
  message: Take the clothes out of the washer
  data:
    clickAction: /0bae2000_wizard4all?w=reminder     # Android
    url: /0bae2000_wizard4all?w=reminder             # iPhone
    actions:
      - {action: URI, title: "📝 Answer", uri: /0bae2000_wizard4all?w=reminder}
```

Add `&lang=en` or `&lang=es` to force a language. The part before `?` is your sidebar address of the add-on; copy the
**Link** from the editor rather than typing it.

## Where are my wizards?

In the add-on's folder `/addon_configs/0bae2000_wizard4all/` (Samba share *addon_configs*, Studio Code Server, File
editor…): `wizards/*.yaml`, `config.yaml` (connections) and `history.jsonl`. They are included in Home Assistant
backups of the add-on.

## Options

| Option | Meaning |
|---|---|
| Allow "command" destinations | Lets wizards run programs inside the add-on container. Off by default; not needed for scripts. |

## Something wrong?

- The panel is blank or shows 502: look at the add-on **Log** tab.
- *Send* fails: open **Call history**, click the row, read *Sent* and *Answer*.
- More: <https://github.com/gtrancillo/wizard4all/blob/main/docs/troubleshooting.md>
