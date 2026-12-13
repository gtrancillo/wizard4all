# Installation

🇪🇸 [Leer en español](es/installation.md)

Wizard4All is one small Python web server (FastAPI). It keeps everything in a data folder:

```
data/
├── config.yaml        # connections (Home Assistant, HTTP APIs, MQTT) and timezone
├── wizards/*.yaml     # one file per wizard; the file name is its id
└── history.jsonl      # call history (created on the first call)
```
Wizard files and `config.yaml` are re-read on every request: edit, reload the page, done.

## Docker (recommended)
Published image (from the first release on): `ghcr.io/gtrancillo/wizard4all` (`linux/amd64`, `linux/arm64`).

```bash
docker run -d --name wizard4all --restart unless-stopped \
  -p 8099:8099 -v "$PWD/data:/data" \
  -e HA_URL=http://192.168.1.10:8123 -e HA_TOKEN=... \
  ghcr.io/gtrancillo/wizard4all:latest
```
or with `docker compose` (the repository has a `docker-compose.yml`; set `image:` or keep `build: .`):
```bash
git clone https://github.com/gtrancillo/wizard4all && cd wizard4all
docker compose up -d --build
```
On the first start an **empty** data folder gets the examples (`hello`, `pizza`, `survey`, `reminder`) and a commented
`config.yaml`. Update with `docker compose pull && docker compose up -d` (or `--build` when building from source).

To expose the port only to the machine that runs Home Assistant (recommended with the [ingress setup](home-assistant.md)),
publish it on a specific interface, e.g. `-p 192.168.1.20:8099:8099`, or use a firewall.

## pip
Python 3.10 or newer.
```bash
pip install "wizard4all[mqtt] @ git+https://github.com/gtrancillo/wizard4all"   # or, from a clone: pip install ".[mqtt]"
wizard4all serve --data ./data          # --host 0.0.0.0 --port 8099 are the defaults
```
Open <http://localhost:8099/> (wizards), `/editor` (editor) and `/history` (call history).

Check wizard files without starting the server (useful in CI):
```bash
wizard4all validate data/wizards/*.yaml
```

## Environment variables
| Variable | Default | Meaning |
|---|---|---|
| `WIZARD4ALL_DATA` | `./data` (`/data` in Docker) | Data folder |
| `WIZARD4ALL_HOST` / `WIZARD4ALL_PORT` | `0.0.0.0` / `8099` | Listen address |
| `WIZARD4ALL_ADMIN_TOKEN` | empty | When set, the editor, history and admin API ask for it (`X-Admin-Token` header) |
| `WIZARD4ALL_EDITOR` | `1` | `0` turns the editor, history and admin API off |
| `WIZARD4ALL_ALLOW_COMMANDS` | `0` | `1` allows `command` destinations (run local programs) |
| `WIZARD4ALL_SEED` | `/seed` in Docker | Folder copied into an empty data folder on start |
| `WIZARD4ALL_ADMIN_GROUP` | empty | Users whose `X-Remote-User-Groups` header contains this group may use the editor and history (the add-on sets `system-admin`). Only safe behind a proxy that sets that header |
| `WIZARD4ALL_ALLOW_FROM` | empty | Comma-separated client addresses allowed to connect; empty = anyone (the add-on allows only the ingress proxy) |
| `TZ` | | Timezone for `now()` when `config.yaml` has no `timezone` |
| `WIZARD4ALL_THEME` | `auto` | Default theme when `config.yaml` has no `theme`: `auto`, `light`, `dark`, `classic` or `retro` |
| anything else | | Referenced from `config.yaml` as `${NAME}` or `${NAME:-default}`, e.g. `HA_TOKEN` |

Secrets never go in wizard files: put them in environment variables and reference them from `config.yaml`.

## config.yaml
```yaml
timezone: Europe/Madrid          # for now() in templates (IANA name)
theme: auto                      # default look: auto | light | dark | classic | retro (?theme= in a link wins)
language: es                     # pages opened without ?lang= (unset: the browser's language)
connections:
  ha:     {type: homeassistant, url: "${HA_URL}", token: "${HA_TOKEN}"}          # verify_tls: true
  api:    {type: http, base_url: https://example.com/api, headers: {Authorization: "Bearer ${API_TOKEN}"}}
  broker: {type: mqtt, host: localhost, port: 1883, username: u, password: "${MQTT_PASS}", tls: false}
```
Each wizard refers to a connection by its name. See [destinations](destinations.md).

## Behind a proxy
All links and API calls are relative, so the server works under any path prefix (HA ingress, `location /wizards/`
in nginx…). The recommended proxy is Home Assistant itself: see [Home Assistant](home-assistant.md). If you put it
behind your own reverse proxy, remember that the wizard screens have **no login**: add authentication at the proxy.

## Health check
`GET /healthz` → `{"ok": true, "version": "…"}` (used by the Docker `HEALTHCHECK`).
