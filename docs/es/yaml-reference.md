# Referencia YAML

🇬🇧 [Read in English](../yaml-reference.md)

Un wizard es un archivo `data/wizards/<id>.yaml` (id: minúsculas, dígitos, `-`, `_`). Los archivos se releen en cada
pedido: editás, recargás y listo. **Poné entre comillas** cualquier texto que tenga `?`, `:` o empiece con `¿` dentro
de mapas `{ }`.

```yaml
version: 1
title: {en: "Vacation mode", es: "Modo vacaciones"}   # cualquier texto puede ser "simple" o {idioma: texto}
emoji: ✈️
accent: "#4f9dff"
description: ...
submit_label: ...       # texto del botón que envía
done_message: ...       # se muestra tras enviar con éxito
summary: "{{ dias }} días"   # Jinja; cada respuesta es una variable
show_title: true        # false oculta el título grande sobre la barra de progreso
confirm: true           # false: sin pantalla de resumen; el último paso envía (el resumen se ve en la pantalla final)
theme: retro            # auto | light | dark | classic | retro; sin poner = el del servidor (ver Temas)
history: true           # registrar los llamados de este wizard en history.jsonl (se ven en /history)
finish: stay            # tras enviar con éxito: stay | url | close
finish_url: /           # url: la página a la que va (close también la usa si la página no se puede cerrar)
finish_delay: 3         # segundos que queda la pantalla final (con los botones "Continuar" y "Quedarme acá")
steps: [...]
on_submit: [...]
```

### Al terminar (`finish`)
- `stay` (por defecto): queda la pantalla final, con un botón para volver a la lista de wizards.
- `url`: a los `finish_delay` segundos va a `finish_url`. Dentro de un panel de Home Assistant la página que cambia es
  el propio Home Assistant: `/` es el inicio de HA y `/lovelace/cocina` un panel (con la navegación de HA, sin recargar).
  Fuera de HA, `/` es la lista de Wizard4All; las direcciones completas (`https://…`) andan en todos lados.
- `close`: cierra la pestaña. Los navegadores solo dejan cerrar una pestaña que abrió un script, y la app de HA nunca lo
  deja, así que si la página sigue ahí va a `finish_url` si está puesta, si no vuelve a la página anterior, y si no hay
  anterior dice "Ya podés cerrar esta pantalla".

Si el envío falla no pasa nada automático: el error queda en pantalla.

### Temas (`theme`)
El aspecto de la página: colores, forma de los botones, tarjetas y barra de progreso. La lógica es la misma en todos.

| Tema | Aspecto |
|---|---|
| `auto` | Claro, u oscuro si el dispositivo lo prefiere (el valor por defecto) |
| `light` | Claro, botones redondeados, barra fina |
| `dark` | Azul noche, botones redondeados y un halo en la opción elegida |
| `classic` | Una ventana de escritorio de principios de los 2000: barra de título azul, ventana beige, botones grises con relieve, barra verde en bloques |
| `retro` | Consola de 8 bits: fuente pixelada, botones cuadrados con sombra dura, barra en bloques gruesos |

Gana el primero que esté puesto:
1. `?theme=retro` en la dirección de la página, por ejemplo en el link de una notificación `…?w=reminder&theme=retro`.
2. `theme:` en el wizard.
3. `theme:` en `config.yaml`, el tema por defecto del servidor. También se cambia desde el editor: ⚙ (arriba a la derecha) → *Tema por defecto*.
4. La variable de entorno `WIZARD4ALL_THEME`.
5. `auto`.

El color `accent` del wizard se usa en `auto`, `light` y `dark`; `classic` y `retro` mantienen su propia paleta. La
fuente pixelada del tema retro (Press Start 2P, licencia SIL Open Font License) la sirve el propio Wizard4All, así que
funciona sin internet.

## Pasos y campos
```yaml
steps:
  - id: duracion              # único
    title: "¿Cuánto tiempo?"  # opcional: omitilo para ahorrar espacio
    description: "Regreso previsto: {{ state('ha', 'input_datetime.x') }}"   # admite plantillas
    show_if: {field: otro, equals: 1}                                         # opcional
    fields:
      - id: dias              # letras/dígitos/_ ; se vuelve una variable (no: answers now timedelta state wizard)
        type: slider          # text textarea number slider toggle select chips multichips buttons date time info
        label: Días
        hint: ...
        required: true
        default: 7
        default_template: "{{ ... }}"
        default_from: {connection: ha, entity: sensor.x, attribute: y}   # o {connection: api, path: /x, pick: a.b}
        min: 1  max: 60  step: 1  unit: días          # number / slider
        pattern: "[0-9]{4}"  min_length: 2  max_length: 50  rows: 4   # text / textarea
        text: "texto"         # leyenda del toggle / cuerpo de info
        options: [a, b]       # select / chips / multichips / buttons (o [{value: 1, label: Uno}])
        show_if: {...}
```
`buttons`: un botón grande por opción. Tocarlo solo lo **elige** (el botón elegido queda resaltado; los campos y pasos
cuyo `show_if` depende de él aparecen enseguida): para avanzar siempre está el botón Siguiente / Enviar. Elegir en un
campo `buttons` desmarca los otros campos `buttons` del mismo paso, así varios grupos comparten un paso (una respuesta
principal + "¿aplazar por…?"); dale un `default` a la principal para que "Enviar" funcione de entrada. Sin `label` no
se muestra título. El botón de la pantalla que envía dice "Confirmar" en el resumen y si no "Enviar" (o `submit_label`).
Respuesta típica, con "Otro…" que abre una segunda pantalla:
```yaml
confirm: false
steps:
  - id: respuesta
    fields:
      - {id: ok, type: buttons, default: listo, options: [{value: listo, label: "✅ Listo"}]}   # preseleccionado
      - {id: aplazar, type: buttons, label: "¿Aplazar por…?", options: [{value: 15, label: "15 min"}, {value: 60, label: "1 h"}, {value: otro, label: "Otro…"}]}
  - id: otro
    show_if: {field: aplazar, equals: otro}
    fields: [{id: minutos, type: number, min: 1, required: true}]
```
Valores: `number/slider` → número, `toggle` → booleano, `multichips` → lista, los campos con opciones
(`select chips buttons`) conservan el tipo escrito en `options`. Los pasos/campos ocultos **no** se validan ni se envían.

## Condiciones
`{field: x, equals|not_equals: v}` · `{field: x, in|not_in: [..]}` · `{field: x, gt|lt: n}` · `{field: x, truthy: true}` ·
`{all: [...]}` · `{any: [...]}` · `{not: {...}}`

Se evalúan igual en el navegador y en el servidor. Los valores se comparan como texto (`true`, `2` y `2.0` coinciden
con `"true"`, `"2"`); un valor vacío o una lista vacía cuentan como "sin valor" para `truthy`.

## Plantillas
Jinja2 (en sandbox). Variables: cada respuesta por su id, `answers`, `wizard.id`, `wizard.user` (usuario que envía el
proxy en `X-Remote-User`, vacío si no), `now()` (en la `timezone` de `config.yaml`), `timedelta`,
`state(conexión, entidad, atributo)`. Un texto que es exactamente `"{{ expr }}"` conserva su tipo (número, booleano,
lista); cualquier otro se vuelve texto. Los textos de pantalla (títulos, etiquetas, opciones, `info`) se arman al abrir
la página, sin respuestas; `summary` y los destinos se arman con las respuestas.

## Destinos (`on_submit`)
Se ejecutan en orden. Claves comunes: `name`, `when` (condición), `continue_on_error`. Explicados con ejemplos (scripts
de Home Assistant, disparadores webhook de HA, Node-RED, n8n, MQTT…) en [destinos](destinations.md).
```yaml
- type: webhook
  connection: api              # conexión http opcional (base_url + headers); o una url completa
  url: /comentarios
  method: POST                 # GET POST PUT PATCH DELETE
  headers: {X-Clave: "{{ nombre }}"}
  body: {quien: "{{ nombre }}"}    # por defecto: todas las respuestas en JSON
  body_format: json            # json | form | raw
  retries: 1
  expect_status: [200, 201]    # por defecto: cualquier 2xx
- type: homeassistant
  connection: ha
  script: mi_script            # script.turn_on con variables = respuestas (o `data` si se indica)
  # service: light.turn_on  data: {entity_id: light.x}
  # event: mi_evento        data: {...}
- type: mqtt
  connection: broker
  topic: "wizards/{{ wizard.id }}"
  payload: ...                 # por defecto: todas las respuestas en JSON
  retain: false
  qos: 0
- type: command               # necesita WIZARD4ALL_ALLOW_COMMANDS=1
  argv: [sh, -c, "echo $QUIEN"]  # sin shell salvo que lo escribas; las respuestas van por env/stdin
  env: {QUIEN: "{{ nombre }}"}
  stdin: json                  # json | none
```

## config.yaml
Detalles y variables de entorno en [instalación](installation.md#configyaml).
```yaml
timezone: Europe/Madrid
theme: auto          # tema por defecto de todos los wizards (ver Temas)
language: es         # idioma de las páginas abiertas sin ?lang= (sin poner: el del navegador)
connections:
  ha:     {type: homeassistant, url: "${HA_URL}", token: "${HA_TOKEN}"}
  api:    {type: http, base_url: https://example.com/api, headers: {Authorization: "Bearer ${API_TOKEN}"}}
  broker: {type: mqtt, host: localhost, port: 1883, username: u, password: "${MQTT_PASS}"}
```
