# Wizard4All con Home Assistant

🇬🇧 [Read in English](../home-assistant.md)

Wizard4All es un servidor independiente. Home Assistant (HA) puede cumplir tres papeles, por separado o juntos:

1. **Destino**: las respuestas llaman a un script o servicio, o disparan un evento en HA.
2. **Fuente de datos**: los valores por defecto y los textos leen estados de entidades (`state()`, `default_from`).
3. **Dónde se muestran los wizards**: un panel en la barra lateral, y enlaces desde notificaciones del celular que abren un wizard.

## Configuración recomendada: detrás del ingress de Home Assistant

```
 celular / navegador ──HTTPS──▶ Home Assistant ──(panel de hass_ingress, login de HA)──▶ servidor Wizard4All ──▶ API REST de HA ──▶ tus scripts
                     (tu acceso remoto de siempre:          (solo en la red local, sin            (token de un usuario no admin)
                      Nabu Casa, proxy inverso, túnel)        puertos abiertos a Internet)
```

Por qué así:

- **Nadie llega a los wizards sin iniciar sesión en Home Assistant.** Las pantallas de los wizards no tienen login
  propio; la integración [hass_ingress](https://github.com/lovelylain/hass_ingress) las sirve a través de la sesión
  autenticada de HA.
- **Sin un segundo túnel ni puertos abiertos.** Reutilizás el acceso remoto que ya tenés para HA (Nabu Casa, proxy
  inverso, túnel de Cloudflare…). El puerto de Wizard4All queda en tu red local.
- Los enlaces de las notificaciones abren el wizard **dentro de la app de Home Assistant**, con la sesión iniciada.
- Todas las páginas y llamadas de Wizard4All usan rutas relativas: no hay que configurar nada para el prefijo de ruta.

### 1. Levantar el servidor
Corrilo en cualquier equipo de tu red al que HA llegue (ver [instalación](installation.md)): Docker en el mismo equipo
que HA, un NAS, una Raspberry Pi… Home Assistant OS no corre contenedores arbitrarios y todavía no hay complemento
(add-on), así que con HA OS corré el servidor en otro equipo. **No publiques su puerto en Internet.**

### 2. Darle un token con los mínimos permisos
Wizard4All solo lee estados (`GET /api/states/<entidad>`) y llama a `script.turn_on` o servicios. Las dos cosas
funcionan con un usuario **no administrador**, así que no uses un token de administrador:

1. *Ajustes → Personas → Usuarios → Agregar usuario*, por ejemplo `wizard4all`: **Administrador** desactivado,
   **Solo puede iniciar sesión desde la red local** activado (su token se rechaza desde fuera de tu red; el servidor
   le habla a HA por la red local, así que no te cuesta nada).
2. Iniciá sesión una vez con ese usuario, *Perfil → Seguridad → Tokens de acceso de larga duración → Crear token*.
3. Pasalo al servidor como variable de entorno y referencialo en `data/config.yaml`:
   ```yaml
   connections:
     ha:
       type: homeassistant
       url: ${HA_URL:-http://192.168.1.10:8123}   # HA visto DESDE el contenedor de Wizard4All
       token: ${HA_TOKEN}
   ```
   `homeassistant.local` no suele resolverse dentro de Docker: mejor usá la IP.

| Llamada a HA | Para qué | ¿Sirve un usuario no admin? |
|---|---|---|
| `GET /api/` | "Probar conexiones" en el historial | sí |
| `GET /api/states/<entidad>` | `state()`, `default_from` | sí |
| `POST /api/services/<dominio>/<servicio>` | destinos `script:` y `service:` | sí |
| `POST /api/events/<evento>` | destino `event:` | **no, solo admin** |

El límite a tener en cuenta: HA no tiene permisos por entidad, así que un usuario no admin igual puede llamar a
**cualquier** servicio sobre cualquier entidad. No puede cambiar la configuración, leer logs, usar la API de plantillas
ni escribir estados. Para enviar sin ningún token, usá como destino un **disparador webhook** de HA (ver
[destinos](destinations.md#disparador-webhook-de-home-assistant)); el token queda solo para leer estados.

### 3. Agregar el panel de ingress
Instalá **Ingress** desde HACS (`lovelylain/hass_ingress`), reiniciá HA y después:

- **Desde la interfaz**: *Ajustes → Dispositivos y servicios → Agregar integración → Ingress → Local UI → Add ingress*:
  identificador `wizard4all`, título `Wizard4All`, URL `http://192.168.1.20:8099` (el servidor Wizard4All tal como lo
  alcanza HA), icono `mdi:wizard-hat`.
- **En YAML** (`configuration.yaml`, después reiniciá o *Herramientas para desarrolladores → YAML → Ingress*):
  ```yaml
  ingress:
    wizard4all:
      title: Wizard4All
      icon: mdi:wizard-hat
      url: http://192.168.1.20:8099
      headers:
        X-Remote-User: $username     # opcional: quién respondió, en el historial y como {{ wizard.user }}
  ```

Abrí el panel: tenés que ver la lista de wizards. La barra de direcciones muestra `https://<tu-ha>/wizard4all`.

### 4. Instalar la integración Wizard4All (opcional pero práctica)
Arma los enlaces que abren un wizard dentro de ese panel.

1. HACS → ⋮ → *Repositorios personalizados* → `https://github.com/gtrancillo/wizard4all`, tipo *Integración* →
   descargar → reiniciar HA.
2. *Ajustes → Dispositivos y servicios → Agregar integración → Wizard4All*:
   - **URL del servidor**: la misma del panel de ingress (`http://192.168.1.20:8099`); HA prueba `/healthz`.
   - **Cómo se muestra**: *Ingress (recomendado)*.
   - **Panel**: el identificador del ingress (`wizard4all`).

En modo ingress la integración no agrega un panel propio (ya lo hace hass_ingress).

### 5. Un wizard que llama a un script
`data/wizards/reminder.yaml` (el ejemplo que trae Wizard4All) más un destino:
```yaml
on_submit:
  - type: homeassistant
    connection: ha
    script: reminder_reply        # script.turn_on; las respuestas llegan como variables del script
```
El script en HA (declará las variables como `fields`):
```yaml
reminder_reply:
  alias: Respuesta al recordatorio (Wizard4All)
  mode: restart
  fields:
    reply: {description: "done, o vacío si se aplazó"}
    snooze: {description: "5, 15, 30, 60 u other"}
    mode: {description: "in / at (cuando snooze es other)"}
    minutes: {description: "minutos (other + in)"}
    at: {description: "HH:MM (other + at)"}
  sequence:
    - if: "{{ reply == 'done' }}"
      then:
        - action: notify.mobile_app_telefono
          data: {message: clear_notification, data: {tag: reminder}}
        - stop: listo
    - variables:
        wait: >-
          {% if snooze == 'other' and mode == 'at' %}
            {% set t = today_at(at) %}{{ ((t if t > now() else t + timedelta(days=1)) - now()).total_seconds() | int }}
          {% else %}{{ ((minutes if snooze == 'other' else snooze) | int) * 60 }}{% endif %}
    - delay: {seconds: "{{ wait }}"}
    - action: script.reminder_notify
```
Solo se envían las respuestas de los campos visibles; los ocultos no llegan, así que ante la duda usá `| default(...)`.
Las respuestas también se pueden transformar con `data:` (Jinja); ver la [referencia YAML](yaml-reference.md#destinos-on_submit).

### 6. Abrir un wizard desde una notificación
```yaml
- action: wizard4all.get_url
  data: {wizard: reminder, lang: es}
  response_variable: link            # link.url == "/wizard4all?index=%2F%3Fw%3Dreminder%26lang%3Des"
- action: notify.mobile_app_telefono
  data:
    title: Lavarropas
    message: Sacá la ropa del lavarropas
    data:
      tag: reminder
      clickAction: "{{ link.url }}"  # Android: tocar la notificación
      url: "{{ link.url }}"          # iOS
      actions:
        - {action: URI, title: "📝 Responder", uri: "{{ link.url }}"}
```
El enlace es **relativo**: la app de Home Assistant lo abre dentro de la app, con la sesión iniciada. Para correos u
otras apps llamá al servicio con `absolute: true` y obtenés `https://<url externa>/wizard4all?index=…` (necesita
*Ajustes → Sistema → Red → URL de Home Assistant*). Sin la integración, armá el enlace a mano: `/<panel>?index=` seguido
de la página codificada para URL, por ejemplo `/wizard4all?index=%2F%3Fw%3Dreminder`.

Los relojes Wear OS no abren enlaces: el reloj muestra la notificación y se responde desde el celular.

### 7. Proteger el editor y el historial
A través del panel, **todos** los usuarios de HA que lo ven pueden abrir también `/editor` y `/history`. El editor
puede crear wizards que llamen a cualquier servicio con el token del servidor. Elegí una opción:

- `WIZARD4ALL_ADMIN_TOKEN=<valor largo al azar>`: el editor y el historial lo piden (queda guardado mientras dure la
  sesión del navegador).
- `WIZARD4ALL_EDITOR=0` cuando tus wizards estén listos: apaga el editor y el historial.
- `require_admin: true` en el panel de ingress oculta el panel a los usuarios no administradores (entonces tampoco
  pueden responder wizards).

`X-Remote-User` es confiable solo si al servidor no se puede llegar más que a través de HA: mantené su puerto fuera de
Internet e, idealmente, accesible solo desde el equipo de HA.

## Alternativa: modo iframe
Elegí *Iframe* en la integración: agrega un panel en la barra lateral que carga la URL del servidor **directamente en
el navegador**. El navegador y el celular (también fuera de casa) tienen que llegar a esa URL por su cuenta, por HTTPS
si HA se sirve por HTTPS (el contenido mixto se bloquea). Necesitás un proxy inverso o túnel para Wizard4All y, como
las pantallas no tienen login, un proxy con autenticación o una URL imposible de adivinar. `wizard4all.get_url`
devuelve entonces `<url del servidor>/?w=<wizard>`. Preferí ingress salvo que tengas un motivo.

## Leer datos de Home Assistant
```yaml
fields:
  - id: hour
    type: time
    default_from: {connection: ha, entity: input_datetime.despertador}         # estado
  - id: level
    type: slider
    default_from: {connection: ha, entity: light.living, attribute: brightness}
  - id: info
    type: info
    text: "Batería: {{ state('ha', 'sensor.telefono_battery_level') or '?' }}%"
```
Las lecturas se guardan 3 segundos en caché. Un valor que no se puede leer queda vacío; el motivo queda en el
[historial](editor-and-history.md#historial-de-llamados) como *Carga (lectura fallida)*.

## Referencia de la integración
**Entrada de configuración** (*Ajustes → Dispositivos y servicios → Wizard4All*)

| Opción | Significado |
|---|---|
| URL del servidor | Wizard4All tal como lo alcanza Home Assistant; se prueba con `GET /healthz` |
| Cómo se muestra | `ingress` (panel de hass_ingress, recomendado) o `iframe` (panel que agrega esta integración) |
| Panel (ingress) | Identificador del panel de hass_ingress, la ruta después del dominio |
| Título / icono (iframe) | Del panel que agrega esta integración |

**Servicio `wizard4all.get_url`** (devuelve una respuesta: llamalo con `response_variable`)

| Campo | Obligatorio | Significado |
|---|---|---|
| `wizard` | sí | Id del wizard (nombre del archivo sin `.yaml`) |
| `lang` | no | `en`, `es`… (por defecto, el idioma del navegador) |
| `absolute` | no | Modo ingress: anteponer la URL externa de HA |

Respuesta: `{url: "..."}`.

¿Algo no anda? Ver [problemas frecuentes](troubleshooting.md).
