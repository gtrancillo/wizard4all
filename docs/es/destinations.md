# Destinos e integraciones

🇬🇧 [Read in English](../destinations.md)

Cuando se envía un wizard, sus destinos de `on_submit` se ejecutan **en orden**. Cada uno recibe las respuestas
(solo de los pasos y campos que estaban visibles) y puede transformarlas con plantillas Jinja. Las conexiones
(direcciones, tokens) viven en `data/config.yaml`; los wizards se refieren a ellas por nombre.

Claves que acepta cualquier destino:

| Clave | Significado |
|---|---|
| `name` | Etiqueta en el resultado y en el historial (por defecto `<tipo>#<n>`) |
| `when` | [Condición](yaml-reference.md#condiciones): solo se ejecuta si se cumple (p. ej. solo si respondió "sí") |
| `continue_on_error` | `true`: si falla, los destinos siguientes igual se ejecutan |

Quien responde ve ✅ si todos los destinos funcionaron, o el error del que falló. Todo lo enviado y respondido queda
en el [historial de llamados](editor-and-history.md#historial-de-llamados).

## Home Assistant
Conexión:
```yaml
connections:
  ha: {type: homeassistant, url: "${HA_URL}", token: "${HA_TOKEN}"}   # verify_tls: false para HTTPS autofirmado
```
Usá un token de un usuario no administrador: ver [Home Assistant → token](home-assistant.md#paso-2--que-wizard4all-pueda-hablar-con-home-assistant-un-token).

### Script (recomendado)
```yaml
- type: homeassistant
  connection: ha
  script: vacaciones_iniciar      # o script.vacaciones_iniciar
```
Llama a `script.turn_on` con `variables:` = las respuestas (declaralas como `fields:` en el script). Con `data:`
elegís vos las variables:
```yaml
  data:
    dias: "{{ dias | int }}"
    simular: "{{ simular }}"
    regreso: "{{ (now() + timedelta(days=dias|int)).date().isoformat() }}"
```
`script.turn_on` vuelve apenas el script arranca: el wizard muestra ✅ aunque un paso posterior del script falle. Para
eso mirá la traza del script en HA, o hacé que el script notifique el resultado.

### Servicio
```yaml
- type: homeassistant
  connection: ha
  service: input_datetime.set_datetime
  data: {entity_id: input_datetime.despertador, time: "{{ hora }}"}
```

### Evento (necesita token de administrador)
```yaml
- type: homeassistant
  connection: ha
  event: wizard_respondido
  data: {wizard: "{{ wizard.id }}", respuestas: "{{ answers }}"}   # por defecto: las respuestas
```
Disparar eventos por la API REST requiere un token de administrador; preferí un script o un webhook.

### Disparador webhook de Home Assistant
Envía sin ningún token de HA: una automatización con disparador **Webhook** recibe las respuestas como JSON.
```yaml
# config.yaml
connections:
  hawh: {type: http, base_url: "${HA_URL}/api/webhook"}
# wizard
on_submit:
  - type: webhook
    connection: hawh
    url: wizard-vacaciones-7f3a9c2e    # el id del webhook: largo y al azar, es el único secreto
```
```yaml
# automatización en HA
triggers:
  - trigger: webhook
    webhook_id: wizard-vacaciones-7f3a9c2e
    allowed_methods: [POST]
    local_only: true
actions:
  - action: script.turn_on
    target: {entity_id: script.vacaciones_iniciar}
    data:
      variables: "{{ trigger.json }}"
```
Solo `config.yaml` expande `${VARIABLES}`; los wizards no, así que las direcciones van en las conexiones.

## Webhook (cualquier API HTTP: Node-RED, n8n, Zapier, tu propio servicio…)
```yaml
- type: webhook
  connection: api                # conexión http opcional (base_url + headers); o una url completa
  url: /pedidos                  # relativa a base_url, o https://…
  method: POST                   # GET POST PUT PATCH DELETE
  headers: {X-Origen: wizard4all}
  body: {tamano: "{{ tamano }}", total: "{{ precio * cantidad }}"}   # por defecto: todas las respuestas en JSON
  body_format: json              # json | form | raw
  timeout: 15
  retries: 2                     # 0–5, espera 1 s, 2 s, 4 s…
  expect_status: [200, 201]      # por defecto: cualquier 2xx
```
```yaml
connections:
  api: {type: http, base_url: https://example.com/api, headers: {Authorization: "Bearer ${API_TOKEN}"}}
```
**Node-RED**: un nodo `http in` (POST `/wizard`) → tu flujo → `http response`. **n8n**: un nodo *Webhook* con método
POST. Los dos reciben las respuestas como JSON en el cuerpo.

## MQTT
Necesita el extra `mqtt` (`pip install "wizard4all[mqtt]"`; la imagen de Docker ya lo trae).
```yaml
- type: mqtt
  connection: broker
  topic: "wizards/{{ wizard.id }}"
  payload: {quien: "{{ nombre }}"}   # por defecto: todas las respuestas en JSON
  retain: false
  qos: 0
```
```yaml
connections:
  broker: {type: mqtt, host: 192.168.1.5, port: 1883, username: wizard, password: "${MQTT_PASS}", tls: false}
```
En HA, una automatización con **disparador MQTT** en `wizards/#` recibe `trigger.payload_json`.

## Comando
Ejecuta un programa local. **Desactivado** salvo que el servidor corra con `WIZARD4ALL_ALLOW_COMMANDS=1`.
```yaml
- type: command
  argv: [/usr/local/bin/backup.sh, "--destino", "{{ destino }}"]   # sin shell; cada elemento es un argumento
  env: {QUIEN: "{{ nombre }}"}
  stdin: json                    # las respuestas en JSON por la entrada estándar; o none
  timeout: 30
```
Código de salida 0 = éxito; los primeros 4000 caracteres de la salida quedan en el historial.

## Leer datos (valores por defecto y textos)
| Dónde | Cómo |
|---|---|
| Defecto de un campo desde HA | `default_from: {connection: ha, entity: sensor.x, attribute: y}` |
| Defecto desde una API HTTP | `default_from: {connection: api, path: /ajustes, pick: usuario.idioma}` (GET y después la clave con puntos) |
| Cualquier texto o plantilla | `{{ state('ha', 'sensor.x') }}`, `{{ state('ha', 'light.x', 'brightness') }}` |
| Defecto calculado | `default_template: "{{ (now() + timedelta(hours=2)).strftime('%H:%M') }}"` |

Un valor que no se puede leer queda vacío (`unknown`/`unavailable` cuentan como vacío para `default_from`); el motivo
queda registrado.

## Plantillas en los destinos
Variables: cada respuesta por su id, `answers` (todas), `wizard.id`, `wizard.user` (cuando el proxy envía
`X-Remote-User`), `now()`, `timedelta`, `state(conexión, entidad, atributo)`. Un texto que es exactamente una
`"{{ expresión }}"` conserva su tipo (número, booleano, lista, diccionario); cualquier otro se vuelve texto. Las
plantillas corren en un sandbox de Jinja.
