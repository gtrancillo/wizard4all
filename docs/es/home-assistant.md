# Wizard4All con Home Assistant — paso a paso

🇬🇧 [Read in English](../home-assistant.md)

Esta guía te lleva de cero a "una notificación en el celular abre un wizard, respondo y Home Assistant hace algo".
Seguí los pasos en orden; cada uno termina con una **✅ Comprobación** para saber que funcionó antes de seguir.

## Primero, la idea (1 minuto)

Wizard4All es una **app chica aparte** (un servidor web) que Home Assistant muestra en su menú lateral. No es una
integración de HACS. Funcionan juntos así:

```
  📱 notificación ──toque──▶ app de Home Assistant ──(panel del menú lateral, ya logueado)──▶ Wizard4All muestra el wizard
                                                                                               │ tocás "Enviar"
  🏠 Home Assistant ejecuta tu script con las respuestas ◀────────────────────────────────────┘
```

- **Ves los wizards dentro de Home Assistant**, como un ítem **Wizards** en el menú lateral.
- **Nadie puede abrir tus wizards sin loguearse en Home Assistant**: solo se llega a ellos a través de HA.
- **Sin túnel nuevo ni puertos nuevos abiertos a Internet**: si ya entrás a Home Assistant desde afuera (Nabu Casa,
  reverse proxy, túnel de Cloudflare…), los wizards vienen incluidos.
- Al tocar **Enviar**, Wizard4All llama a un **script de Home Assistant** con tus respuestas. El script hace el trabajo
  real (prender cosas, programar, notificar…).

## ¿Qué camino? Elegí uno

Mirá *Ajustes → Acerca de → Método de instalación* en Home Assistant:

| Tenés | Camino | Tiempo |
|---|---|---|
| **Home Assistant OS** o **Supervised** (tenés *Ajustes → Complementos* o *Apps*) | **A — Complemento (add-on)**: se instala como cualquier otro | 5 minutos |
| **Home Assistant Container** (Docker) o **Core** | **B — Docker**: corre al lado de Home Assistant | 20 minutos |

Los dos caminos siguen en el [paso 4](#paso-4--un-script-que-recibe-las-respuestas).

## Camino A — Complemento (Home Assistant OS / Supervised)

### A1. Instalar

1. Tocá este botón (o *Ajustes → Complementos* — *Apps* en las versiones nuevas — *→ Tienda de complementos → ⋮ →
   Repositorios*, pegá `https://github.com/gtrancillo/wizard4all` → **Agregar**):

   [![Agregar el repositorio a mi Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fgtrancillo%2Fwizard4all)
2. En la tienda abrí **Wizard4All** → **Instalar** (tarda uno o dos minutos).
3. Activá **Mostrar en la barra lateral** → **Iniciar**.

**✅ Comprobación:** aparece **Wizards** en el menú lateral. Tocalo: ves wizards de ejemplo (*Hello*, *Pizza*,
*Reminder*…). Abrí *Reminder* y recorrelo.

Esa es toda la configuración: el complemento habla solo con Home Assistant (no hay token que crear; la conexión se
llama `ha`), todos los usuarios pueden responder wizards y solo los **administradores** ven los links *Editor de
wizards* e *Historial de llamados* abajo de la página. Tus wizards quedan en `/addon_configs/0bae2000_wizard4all/`
(Samba, Studio Code Server, File editor…) y entran en las copias de seguridad del complemento.

➡️ Seguí en el [paso 4](#paso-4--un-script-que-recibe-las-respuestas).

## Camino B — Docker (Home Assistant Container / Core)

Necesitás una máquina de tu red que corra **Docker** (normalmente la misma de Home Assistant) y
[HACS](https://hacs.xyz), para instalar la integración chica *Ingress* que muestra Wizard4All en el menú lateral.

## Paso 1 — Correr Wizard4All

En la máquina de Home Assistant (o cualquier máquina de tu red siempre encendida) creá una carpeta, por ejemplo
`wizard4all`, y adentro un archivo `docker-compose.yml`:

```yaml
services:
  wizard4all:
    image: ghcr.io/gtrancillo/wizard4all:latest
    container_name: wizard4all
    restart: unless-stopped
    ports:
      - "8099:8099"
    volumes:
      - ./data:/data                     # acá viven tus wizards y la configuración
    environment:
      TZ: America/Argentina/Buenos_Aires # tu zona horaria
      HA_URL: http://192.168.1.10:8123   # tu Home Assistant, por IP (el paso 2 lo explica)
      HA_TOKEN: ""                       # se completa en el paso 2
      WIZARD4ALL_ADMIN_TOKEN: "cambiame-por-un-texto-largo-al-azar"   # contraseña del editor y del historial
```

Arrancalo desde esa carpeta:

```bash
docker compose up -d
```

El primer arranque crea `data/` con wizards de ejemplo.

**✅ Comprobación:** desde una compu de tu red abrí `http://<IP de esa máquina>:8099`. Ves una lista de wizards
(*Hello*, *Pizza*, *Reminder*…). Abrí *Reminder* y recorrelo: funciona sin Home Assistant.

> No abras el puerto 8099 en el router. Vas a entrar a Wizard4All a través de Home Assistant (paso 3).

## Paso 2 — Que Wizard4All pueda hablar con Home Assistant (un token)

Wizard4All necesita un **token** (una llave) para ejecutar tus scripts. Creá un usuario aparte con **pocos permisos**,
en vez de usar tu cuenta de administrador:

1. *Ajustes → Personas →* pestaña *Usuarios* → **Agregar usuario**.
   - Nombre: `wizard4all`
   - **Solo puede iniciar sesión desde la red local**: activado
   - **Administrador**: desactivado
2. Cerrá sesión y entrá como `wizard4all` (lo más fácil es una ventana privada del navegador).
3. Tocá el nombre de usuario abajo a la izquierda (*Perfil*) → pestaña **Seguridad** → *Tokens de acceso de larga
   duración* → **Crear token** → nombre `wizard4all` → **copialo** (se muestra una sola vez).
4. Pegalo en `docker-compose.yml` como `HA_TOKEN: "eyJ…"` y revisá `HA_URL`: tiene que ser la **IP** de Home Assistant
   con su puerto, vista desde la máquina de Wizard4All (`homeassistant.local` casi nunca funciona dentro de Docker).
5. Aplicá el cambio: `docker compose up -d`

Decile a Wizard4All que use esa conexión: abrí `data/config.yaml` (se creó en el paso 1) y reemplazá la línea
`connections: {}` por:

```yaml
connections:
  ha:
    type: homeassistant
    url: ${HA_URL}
    token: ${HA_TOKEN}
```

y reiniciá: `docker compose restart`

**✅ Comprobación:** abrí `http://<IP>:8099` → **Historial de llamados** (abajo de la página), escribí tu
`WIZARD4ALL_ADMIN_TOKEN` cuando lo pida y tocá **Probar conexiones**. `ha` tiene que mostrar **✓ OK**. Si no, el
mensaje dice por qué (IP equivocada, token incorrecto…); mirá [problemas frecuentes](troubleshooting.md).

<details><summary>¿Qué puede hacer ese usuario? (mínimo privilegio)</summary>

| Wizard4All usa | ¿Funciona con un usuario no admin? |
|---|---|
| Leer un estado (`state()`, `default_from`) | sí |
| Ejecutar un script o un servicio (`script:`, `service:`) | sí |
| Disparar un evento (`event:`) | **no, necesita admin** — usá un script |
| *Probar conexiones* | sí |

Home Assistant no tiene permisos por entidad: un usuario no admin igual puede ejecutar cualquier servicio sobre
cualquier entidad, pero no puede cambiar tu configuración, ver logs ni crear usuarios. "Solo red local" hace que el
token no sirva fuera de tu casa. Si no querés ningún token para enviar, usá un
[disparador webhook](destinations.md#disparador-webhook-de-home-assistant) en vez de un script.
</details>

## Paso 3 — Mostrar Wizard4All en el menú lateral de Home Assistant

1. **HACS** → buscá **Ingress** (de *lovelylain*) → **Descargar** → reiniciá Home Assistant
   (*Ajustes → Sistema → ⏻ → Reiniciar*).
2. Agregá un panel. Lo más fácil es por YAML: abrí `configuration.yaml` (add-on File editor / Studio Code Server, o la
   carpeta `config` de tu contenedor) y agregá:

   ```yaml
   ingress:
     wizards:                              # ← nombre del panel; queda como dirección /wizards
       title: Wizards
       icon: mdi:wizard-hat
       url: http://192.168.1.20:8099       # ← Wizard4All tal como lo ve Home Assistant
       headers:
         X-Remote-User: $username          # opcional: el historial muestra quién respondió
   ```

   (¿Preferís hacer clic? *Ajustes → Dispositivos y servicios → Agregar integración → Ingress* pide lo mismo: nombre,
   título, URL, ícono.)
3. Reiniciá Home Assistant.

**✅ Comprobación:** aparece **Wizards** en el menú lateral. Tocalo: ves la misma lista de wizards, ahora dentro de
Home Assistant. La barra de direcciones muestra `https://<tu-home-assistant>/wizards`. Probalo también en la app del
celular, incluso fuera de casa (con datos móviles).

Anotá el nombre del panel (`wizards`): lo usan los links del paso 5.

## Paso 4 — Un script que recibe las respuestas

El wizard de ejemplo **Reminder** pregunta "¿Listo, o aplazar por cuánto?". Hagamos que Home Assistant actúe según la
respuesta.

**4a. El script en Home Assistant.** *Ajustes → Automatizaciones y escenas → Scripts → + Crear script → ⋮ → Editar en
YAML*, pegá y guardá:

```yaml
alias: Respuesta del recordatorio (Wizard4All)
mode: restart
fields:                      # las respuestas llegan con estos nombres
  reply: {description: "done, o vacío si se aplazó"}
  snooze: {description: "5, 15, 30, 60 u other"}
  mode: {description: "in / at (cuando snooze es other)"}
  minutes: {description: "minutos (other + in)"}
  at: {description: "HH:MM (other + at)"}
sequence:
  - if: "{{ reply == 'done' }}"
    then:
      - action: persistent_notification.create
        data: {title: Recordatorio, message: "✅ ¡Listo!"}
      - stop: listo
  - variables:
      wait: >-
        {% if snooze == 'other' and mode == 'at' %}
          {% set t = today_at(at) %}{{ ((t if t > now() else t + timedelta(days=1)) - now()).total_seconds() | int }}
        {% else %}{{ ((minutes if snooze == 'other' else snooze) | int) * 60 }}{% endif %}
  - action: persistent_notification.create
    data: {title: Recordatorio, message: "⏰ Aplazado {{ (wait / 60) | round }} minutos"}
```

Guardalo con el id `reminder_reply` (*ID de entidad* `script.reminder_reply`).

**4b. Decirle al wizard que lo llame.** Abrí el editor (link **Editor de wizards** abajo de la página de inicio de
Wizards; en el camino B pide tu token de admin) → elegí *Reminder* → sección **Destinos (al enviar)** → **＋ Destino** → *Home
Assistant* → conexión `ha`, script `reminder_reply` → **Guardar**. O editá `wizards/reminder.yaml` en tu carpeta de
datos y agregá al final:

```yaml
on_submit:
  - type: homeassistant
    connection: ha
    script: reminder_reply
```

**✅ Comprobación:** en el panel Wizards abrí *Reminder*, elegí **15 min** y tocá **Enviar**. Home Assistant muestra la
notificación "⏰ Aplazado 15 minutos" (ícono de campana). El **Historial de llamados** muestra el llamado en verde; tocalo para ver
exactamente qué se envió y qué contestó Home Assistant.

## Paso 5 — Abrir el wizard desde una notificación del celular

**Copiá el link desde el editor**: abrí el wizard en el editor, sección *General* → **Link**. Se ve así:

| Camino | Link al wizard *Reminder* |
|---|---|
| A — Complemento | `/0bae2000_wizard4all?w=reminder` |
| B — Docker + panel Ingress `wizards` | `/wizards?index=%2F%3Fw%3Dreminder` |

Para forzar un idioma agregá al final `&lang=es` (camino A) o `%26lang%3Des` (camino B). En el camino B, Home
Assistant también lo puede armar con una plantilla: `/wizards?index={{ '/?w=reminder&lang=es' | urlencode }}`.

Un script de prueba (*Scripts → + Crear script → Editar en YAML*); cambiá `mobile_app_mi_celular` por el tuyo
(*Herramientas para desarrolladores → Acciones*, escribí `notify.mobile_app` para verlo):

```yaml
alias: Probar notificación de Wizard4All
sequence:
  - variables:
      link: "/0bae2000_wizard4all?w=reminder&lang=es"     # ← pegá TU link del editor
  - action: notify.mobile_app_mi_celular
    data:
      title: Lavarropas
      message: Sacá la ropa del lavarropas
      data:
        tag: reminder
        clickAction: "{{ link }}"      # Android: tocar la notificación
        url: "{{ link }}"              # iPhone: tocar la notificación
        actions:
          - action: URI
            title: "📝 Responder"
            uri: "{{ link }}"
```

**✅ Comprobación:** ejecutá el script. Tocá la notificación en el celular: la app de Home Assistant abre el wizard, ya
logueada. Respondé y tocá **Enviar**: aparece "⏰ Aplazado…" en Home Assistant. 🎉

Desde acá, usá las mismas tres piezas para tus casos: **un wizard** (en el editor), **un script** que recibe las
respuestas y **una notificación** con el link, normalmente enviada desde una automatización.

Notas:
- El link es **relativo** (empieza con `/`): solo lo entiende la app de Home Assistant. Para un mail o un chat,
  anteponé tu dirección externa: `https://mi-casa.example.com/0bae2000_wizard4all?w=reminder`.
- Los relojes Wear OS no abren links: el reloj muestra la notificación y respondés en el celular.

## Paso 6 — Proteger el editor

**Camino A (complemento): no hay nada que hacer.** Solo los administradores de Home Assistant pueden abrir el editor y
el historial; los demás usuarios solo responden wizards.

**Camino B (Docker):** todo usuario de Home Assistant que vea el panel **Wizards** también puede abrir el editor y el historial, y el editor
puede crear wizards que ejecuten cualquier script con tu token. Dejá activa una de estas:

- `WIZARD4ALL_ADMIN_TOKEN` (ya está en el paso 1): el editor y el historial lo piden. Usá un texto largo al azar.
- `WIZARD4ALL_EDITOR: "0"` cuando tus wizards estén listos: editor e historial quedan apagados.
- `require_admin: true` en el panel `ingress:`: solo lo ven los administradores de Home Assistant (los demás usuarios
  tampoco pueden responder wizards).

Y mantené el puerto de Wizard4All **fuera de Internet**; idealmente que solo la máquina de Home Assistant llegue a él.

## Leer datos de Home Assistant

Los wizards pueden mostrar valores en vivo y precargar respuestas:

```yaml
fields:
  - id: hora
    type: time
    default_from: {connection: ha, entity: input_datetime.despertar}          # precargado con su estado
  - id: nivel
    type: slider
    default_from: {connection: ha, entity: light.living, attribute: brightness}
  - id: info
    type: info
    text: "Batería: {{ state('ha', 'sensor.telefono_nivel_carga') or '?' }}%"
```

Un `?` quiere decir que no se pudo leer el valor; el historial muestra por qué (*Carga (lectura fallida)*).

## Otras formas (no recomendadas para empezar)

- **Sin la integración Ingress:** abrir Wizard4All directo (`http://<IP>:8099/?w=reminder`). Solo funciona en casa,
  salvo que lo publiques vos con un reverse proxy o túnel; en ese caso tenés que protegerlo, porque las pantallas de
  los wizards no tienen login propio (ver [seguridad](security.md)).
- **Webhooks en vez de scripts:** no hace falta token para enviar, ver
  [destinos](destinations.md#disparador-webhook-de-home-assistant).

¿Algo no anda? → [problemas frecuentes](troubleshooting.md). Cada llamado, con lo enviado y lo recibido, queda en el
[historial](editor-and-history.md#historial-de-llamados).
