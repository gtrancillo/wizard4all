# Instalación

🇬🇧 [Read in English](../installation.md)

Wizard4All es un servidor web pequeño en Python (FastAPI). Guarda todo en una carpeta de datos:

```
data/
├── config.yaml        # conexiones (Home Assistant, APIs HTTP, MQTT) y zona horaria
├── wizards/*.yaml     # un archivo por wizard; el nombre del archivo es su id
└── history.jsonl      # historial de llamados (se crea con el primer llamado)
```
Los wizards y `config.yaml` se releen en cada pedido: editás, recargás la página y listo.

## Docker (recomendado)
Imagen publicada (desde la primera versión publicada): `ghcr.io/gtrancillo/wizard4all` (`linux/amd64`, `linux/arm64`).

```bash
docker run -d --name wizard4all --restart unless-stopped \
  -p 8099:8099 -v "$PWD/data:/data" \
  -e HA_URL=http://192.168.1.10:8123 -e HA_TOKEN=... \
  ghcr.io/gtrancillo/wizard4all:latest
```
o con `docker compose` (el repositorio trae un `docker-compose.yml`; poné `image:` o dejá `build: .`):
```bash
git clone https://github.com/gtrancillo/wizard4all && cd wizard4all
docker compose up -d --build
```
En el primer arranque, una carpeta de datos **vacía** recibe los ejemplos (`hello`, `pizza`, `survey`, `reminder`) y
un `config.yaml` comentado. Para actualizar: `docker compose pull && docker compose up -d` (o `--build` si compilás
desde el código).

Para exponer el puerto solo al equipo donde corre Home Assistant (recomendado con la
[configuración con ingress](home-assistant.md)), publicalo en una interfaz concreta, por ejemplo
`-p 192.168.1.20:8099:8099`, o usá un firewall.

## pip
Python 3.10 o más nuevo.
```bash
pip install "wizard4all[mqtt] @ git+https://github.com/gtrancillo/wizard4all"   # o, desde un clon: pip install ".[mqtt]"
wizard4all serve --data ./data          # --host 0.0.0.0 --port 8099 son los valores por defecto
```
Abrí <http://localhost:8099/> (wizards), `/editor` (editor) y `/history` (historial de llamados).

Validar wizards sin levantar el servidor (útil en CI):
```bash
wizard4all validate data/wizards/*.yaml
```

## Variables de entorno
| Variable | Por defecto | Significado |
|---|---|---|
| `WIZARD4ALL_DATA` | `./data` (`/data` en Docker) | Carpeta de datos |
| `WIZARD4ALL_HOST` / `WIZARD4ALL_PORT` | `0.0.0.0` / `8099` | Dirección donde escucha |
| `WIZARD4ALL_ADMIN_TOKEN` | vacío | Si se define, el editor, el historial y la API de administración lo piden (cabecera `X-Admin-Token`) |
| `WIZARD4ALL_EDITOR` | `1` | `0` apaga el editor, el historial y la API de administración |
| `WIZARD4ALL_ALLOW_COMMANDS` | `0` | `1` permite destinos `command` (ejecutar programas locales) |
| `WIZARD4ALL_SEED` | `/seed` en Docker | Carpeta que se copia a una carpeta de datos vacía al arrancar |
| `WIZARD4ALL_ADMIN_GROUP` | vacío | Los usuarios cuya cabecera `X-Remote-User-Groups` incluye este grupo pueden usar el editor y el historial (el complemento pone `system-admin`). Solo es seguro detrás de un proxy que ponga esa cabecera |
| `WIZARD4ALL_ALLOW_FROM` | vacío | Direcciones de cliente permitidas, separadas por comas; vacío = cualquiera (el complemento solo permite el proxy de ingress) |
| `TZ` | | Zona horaria de `now()` si `config.yaml` no define `timezone` |
| `WIZARD4ALL_THEME` | `auto` | Tema por defecto si `config.yaml` no define `theme`: `auto`, `light`, `dark`, `classic` o `retro` |
| cualquier otra | | Se usa desde `config.yaml` como `${NOMBRE}` o `${NOMBRE:-defecto}`, por ejemplo `HA_TOKEN` |

Los secretos nunca van en los wizards: ponelos en variables de entorno y referencialos desde `config.yaml`.

## config.yaml
```yaml
timezone: Europe/Madrid          # para now() en las plantillas (nombre IANA)
theme: auto                      # aspecto por defecto: auto | light | dark | classic | retro (?theme= en un link gana)
language: es                     # páginas abiertas sin ?lang= (sin poner: el idioma del navegador)
connections:
  ha:     {type: homeassistant, url: "${HA_URL}", token: "${HA_TOKEN}"}          # verify_tls: true
  api:    {type: http, base_url: https://example.com/api, headers: {Authorization: "Bearer ${API_TOKEN}"}}
  broker: {type: mqtt, host: localhost, port: 1883, username: u, password: "${MQTT_PASS}", tls: false}
```
Cada wizard se refiere a una conexión por su nombre. Ver [destinos](destinations.md).

## Detrás de un proxy
Todos los enlaces y llamadas son relativos, así que el servidor funciona con cualquier prefijo de ruta (ingress de
HA, `location /wizards/` en nginx…). El proxy recomendado es el propio Home Assistant: ver
[Home Assistant](home-assistant.md). Si lo ponés detrás de tu propio proxy inverso, recordá que las pantallas de los
wizards **no tienen login**: agregá autenticación en el proxy.

## Chequeo de salud
`GET /healthz` → `{"ok": true, "version": "…"}` (lo usa el `HEALTHCHECK` de Docker).
