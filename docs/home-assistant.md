# Wizard4All with Home Assistant — step by step

🇪🇸 [Leer en español](es/home-assistant.md)

This guide takes you from zero to "a notification on my phone opens a wizard, I answer, and Home Assistant does
something". Follow the steps in order; each one ends with a **✅ Check** so you know it worked before moving on.

## First, the idea (1 minute)

Wizard4All is a **small separate app** (a web server) that Home Assistant shows in its sidebar. It is not a HACS
integration. They work together like this:

```
  📱 notification ──tap──▶ Home Assistant app ──(sidebar panel, already logged in)──▶ Wizard4All shows the wizard
                                                                                        │ you press "Send"
  🏠 Home Assistant runs your script with the answers ◀────────────────────────────────┘
```

- **You see the wizards inside Home Assistant**, as a **Wizards** item in the sidebar.
- **Nobody can open your wizards without logging in to Home Assistant**: they are only reachable through it.
- **No new tunnel, no new port open to the Internet**: if you already reach Home Assistant from outside (Nabu Casa,
  reverse proxy, Cloudflare tunnel…), the wizards come along.
- When you press **Send**, Wizard4All calls a **script in Home Assistant** with your answers. The script does the
  real work (turn things on, schedule, notify…).

## Which way? Choose one

Look at *Settings → About → Installation method* in Home Assistant:

| You have | Way | Time |
|---|---|---|
| **Home Assistant OS** or **Supervised** (you have *Settings → Add-ons* or *Apps*) | **A — Add-on**: install it like any other add-on | 5 minutes |
| **Home Assistant Container** (Docker) or **Core** | **B — Docker**: run it next to Home Assistant | 20 minutes |

Then both ways continue at [step 4](#step-4--a-script-that-receives-the-answers).

## Way A — Add-on (Home Assistant OS / Supervised)

### A1. Install

1. Click this button (or *Settings → Add-ons* — called *Apps* in recent versions — *→ Add-on store → ⋮ → Repositories*, paste
   `https://github.com/gtrancillo/wizard4all` → **Add**):

   [![Add the repository to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fgtrancillo%2Fwizard4all)
2. In the store, open **Wizard4All** → **Install** (it takes a minute or two).
3. Turn on **Show in sidebar** → **Start**.

**✅ Check:** a **Wizards** item appears in the sidebar. Click it: you see example wizards (*Hello*, *Pizza*,
*Reminder*…). Open *Reminder* and click through it.

That's all the setup: the add-on talks to Home Assistant by itself (no token to create; the connection is called
`ha`), every user can answer wizards, and only **administrators** see the *Wizard editor* and *Call history* links at
the bottom of the page. Your wizards live in `/addon_configs/0bae2000_wizard4all/` (Samba share, Studio Code Server,
File editor…) and are part of the add-on's backups.

➡️ Continue at [step 4](#step-4--a-script-that-receives-the-answers).

## Way B — Docker (Home Assistant Container / Core)

You need a machine of your home network that runs **Docker** (normally the one that runs Home Assistant) and
[HACS](https://hacs.xyz), to install the small *Ingress* integration that shows Wizard4All in the sidebar.

## Step 1 — Run Wizard4All

On the machine that runs Home Assistant (or any always-on machine of your network) create a folder, for example
`wizard4all`, and inside it a file `docker-compose.yml`:

```yaml
services:
  wizard4all:
    image: ghcr.io/gtrancillo/wizard4all:latest
    container_name: wizard4all
    restart: unless-stopped
    ports:
      - "8099:8099"
    volumes:
      - ./data:/data                     # your wizards and settings live here
    environment:
      TZ: Europe/Madrid                  # your time zone
      HA_URL: http://192.168.1.10:8123   # your Home Assistant, by IP address (step 2 explains it)
      HA_TOKEN: ""                       # filled in step 2
      WIZARD4ALL_ADMIN_TOKEN: "change-me-to-a-long-random-text"   # password for the editor and history
```

Start it from that folder:

```bash
docker compose up -d
```

The first start creates `data/` with example wizards.

**✅ Check:** from a computer of your network open `http://<IP of that machine>:8099`. You see a list of wizards
(*Hello*, *Pizza*, *Reminder*…). Open *Reminder* and click through it: it works without Home Assistant.

> Don't open port 8099 on your router. You will reach Wizard4All through Home Assistant (step 3).

## Step 2 — Let Wizard4All talk to Home Assistant (a token)

Wizard4All needs a **token** (a key) to run your scripts. Create a dedicated user with **few permissions**, instead of
using your own admin account:

1. *Settings → People → Users* tab → **Add user**.
   - Name: `wizard4all`
   - **Can only log in from the local network**: on
   - **Administrator**: off
2. Log out and log in as `wizard4all` (in a private browser window is easiest).
3. Click the user name at the bottom left (*Profile*) → **Security** tab → *Long-lived access tokens* → **Create
   token** → name it `wizard4all` → **copy it** (it is shown only once).
4. Paste it in `docker-compose.yml` as `HA_TOKEN: "eyJ…"` and check `HA_URL`: it must be the **IP address** of Home
   Assistant with its port, as seen from the Wizard4All machine (`homeassistant.local` usually does not work inside
   Docker).
5. Apply the change: `docker compose up -d`

Tell Wizard4All to use that connection: open `data/config.yaml` (created in step 1) and replace the line
`connections: {}` with:

```yaml
connections:
  ha:
    type: homeassistant
    url: ${HA_URL}
    token: ${HA_TOKEN}
```

and restart: `docker compose restart`

**✅ Check:** open `http://<IP>:8099` → **Call history** (bottom of the page), type your `WIZARD4ALL_ADMIN_TOKEN` when asked, and click **Test
connections**. `ha` must show **✓ OK**. If not, the message says why (wrong IP, wrong token…); see
[troubleshooting](troubleshooting.md).

<details><summary>What can that user do? (least privilege)</summary>

| Wizard4All uses | Works with a non-admin user? |
|---|---|
| Read a state (`state()`, `default_from`) | yes |
| Run a script or a service (`script:`, `service:`) | yes |
| Fire an event (`event:`) | **no, needs admin** — use a script instead |
| *Test connections* | yes |

Home Assistant has no per-entity permissions: a non-admin user can still run any service on any entity, but it cannot
change your configuration, read logs or create users. "Local network only" makes the token useless outside your home.
If you want no token at all for sending, use a [webhook trigger](destinations.md#home-assistant-webhook-trigger)
instead of a script.
</details>

## Step 3 — Show Wizard4All in the Home Assistant sidebar

1. **HACS** → search **Ingress** (by *lovelylain*) → **Download** → restart Home Assistant
   (*Settings → System → ⏻ → Restart*).
2. Add a panel. The easiest way is YAML: open `configuration.yaml` (File editor / Studio Code Server add-on, or the
   `config` folder of your container) and add:

   ```yaml
   ingress:
     wizards:                              # ← the panel name; it becomes the address /wizards
       title: Wizards
       icon: mdi:wizard-hat
       url: http://192.168.1.20:8099       # ← Wizard4All as Home Assistant reaches it
       headers:
         X-Remote-User: $username          # optional: the history shows who answered
   ```

   (Prefer clicking? *Settings → Devices & services → Add integration → Ingress* asks for the same: name, title,
   URL, icon.)
3. Restart Home Assistant.

**✅ Check:** a **Wizards** item appears in the sidebar. Click it: you see the same list of wizards, now inside Home
Assistant. The address bar shows `https://<your-home-assistant>/wizards`. Try it on the phone app too, also away from
home (mobile data).

Write down the panel name (`wizards`): the links of step 5 use it.

## Step 4 — A script that receives the answers

The example wizard **Reminder** asks "Done, or snooze for how long?". Make Home Assistant act on the answer.

**4a. The script in Home Assistant.** *Settings → Automations & scenes → Scripts → + Create script → ⋮ → Edit in
YAML*, paste and save:

```yaml
alias: Reminder reply (Wizard4All)
mode: restart
fields:                      # the answers arrive with these names
  reply: {description: "done, or empty when snoozed"}
  snooze: {description: "5, 15, 30, 60 or other"}
  mode: {description: "in / at (when snooze is other)"}
  minutes: {description: "minutes (other + in)"}
  at: {description: "HH:MM (other + at)"}
sequence:
  - if: "{{ reply == 'done' }}"
    then:
      - action: persistent_notification.create
        data: {title: Reminder, message: "✅ Done!"}
      - stop: done
  - variables:
      wait: >-
        {% if snooze == 'other' and mode == 'at' %}
          {% set t = today_at(at) %}{{ ((t if t > now() else t + timedelta(days=1)) - now()).total_seconds() | int }}
        {% else %}{{ ((minutes if snooze == 'other' else snooze) | int) * 60 }}{% endif %}
  - action: persistent_notification.create
    data: {title: Reminder, message: "⏰ Snoozed {{ (wait / 60) | round }} minutes"}
```

Save it with the id `reminder_reply` (the editor shows it under the name; *Entity ID* `script.reminder_reply`).

**4b. Tell the wizard to call it.** Open the editor (**Wizard editor** link at the bottom of the Wizards home page;
in way B it asks for your admin token) → choose *Reminder* → section **Destinations (on submit)** → **＋ Destination**
→ *Home Assistant* → connection `ha`, script `reminder_reply` → **Save**. Or edit `wizards/reminder.yaml` in your
data folder and add at the end:

```yaml
on_submit:
  - type: homeassistant
    connection: ha
    script: reminder_reply
```

**✅ Check:** in the Wizards panel open *Reminder*, choose **15 min**, press **Send**. Home Assistant shows the
notification "⏰ Snoozed 15 minutes" (bell icon). The **Call history** shows the call in green; click it to see
exactly what was sent and what Home Assistant answered.

## Step 5 — Open the wizard from a phone notification

**Copy the link from the editor**: open the wizard in the editor, section *General* → **Link**. It looks like:

| Way | Link to the *Reminder* wizard |
|---|---|
| A — Add-on | `/0bae2000_wizard4all?w=reminder` |
| B — Docker + Ingress panel `wizards` | `/wizards?index=%2F%3Fw%3Dreminder` |

Add `&lang=en` (way A) or `%26lang%3Den` (way B) at the end to force a language. In way B, Home Assistant can also
build it with a template: `/wizards?index={{ '/?w=reminder&lang=en' | urlencode }}`.

A test script (*Scripts → + Create script → Edit in YAML*); replace `mobile_app_my_phone` with yours (*Developer
tools → Actions*, type `notify.mobile_app` to see it):

```yaml
alias: Test Wizard4All notification
sequence:
  - variables:
      link: "/0bae2000_wizard4all?w=reminder"     # ← paste YOUR link from the editor
  - action: notify.mobile_app_my_phone
    data:
      title: Laundry
      message: Take the clothes out of the washer
      data:
        tag: reminder
        clickAction: "{{ link }}"      # Android: tap the notification
        url: "{{ link }}"              # iPhone: tap the notification
        actions:
          - action: URI
            title: "📝 Answer"
            uri: "{{ link }}"
```

**✅ Check:** run the script. Tap the notification on the phone: the Home Assistant app opens the wizard, already
logged in. Answer and press **Send**: you get "⏰ Snoozed…" in Home Assistant. 🎉

From here, use the same three pieces for your own cases: **a wizard** (in the editor), **a script** that receives the
answers, and **a notification** with the link — usually sent from an automation.

Notes:
- The link is **relative** (starts with `/`): only the Home Assistant app understands it. For an e-mail or a chat
  message, prefix your external address: `https://my-home.example.com/0bae2000_wizard4all?w=reminder`.
- Wear OS watches cannot open links: the watch shows the notification, you answer on the phone.

## Step 6 — Lock the editor

**Way A (add-on): nothing to do.** Only Home Assistant administrators can open the editor and the history; other
users only answer wizards.

**Way B (Docker):** every Home Assistant user who sees the **Wizards** panel can also open `/editor` and `/history`, and the editor can
make wizards that run any script with your token. Keep one of these:

- `WIZARD4ALL_ADMIN_TOKEN` (already in step 1): the editor and history ask for it. Use a long random text.
- `WIZARD4ALL_EDITOR: "0"` once your wizards are ready: editor and history are turned off.
- `require_admin: true` in the `ingress:` panel: only Home Assistant admins see it (other users can't answer wizards
  then).

Also keep Wizard4All's port **off the Internet**; ideally only Home Assistant's machine should reach it.

## Reading data from Home Assistant

Wizards can show live values and pre-fill answers:

```yaml
fields:
  - id: hour
    type: time
    default_from: {connection: ha, entity: input_datetime.wake_up}            # pre-filled with its state
  - id: level
    type: slider
    default_from: {connection: ha, entity: light.living, attribute: brightness}
  - id: info
    type: info
    text: "Battery: {{ state('ha', 'sensor.phone_battery_level') or '?' }}%"
```

A `?` means the value could not be read; the history shows why (*Page load (read failed)*).

## Other ways (not recommended for beginners)

- **Without the Ingress integration:** open Wizard4All directly (`http://<IP>:8099/?w=reminder`). Only works at home,
  unless you publish it yourself with a reverse proxy or tunnel; then you must protect it, because the wizard screens
  have no login of their own (see [security](security.md)).
- **Webhooks instead of scripts:** no token needed for sending, see
  [destinations](destinations.md#home-assistant-webhook-trigger).

Something not working? → [troubleshooting](troubleshooting.md). Every call, with what was sent and what came back, is
in the [history](editor-and-history.md#call-history).
