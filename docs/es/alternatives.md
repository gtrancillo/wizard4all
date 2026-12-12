# Alternativas y por qué existe este proyecto (revisado el 2026-12-11)

🇬🇧 [Read in English](../alternatives.md)

Una búsqueda web (buscador común, no un recorrido exhaustivo de GitHub/HACS) no encontró nada que haga lo mismo.
Las opciones más cercanas:

| Opción | Qué cubre | Qué no |
|---|---|---|
| [`bendikrb/lovelace-form-card`](https://github.com/bendikrb/lovelace-form-card) (HACS, MIT) | Una tarjeta de formulario en un dashboard, campos con selectores de Home Assistant, `save_action` con los valores, Jinja en los campos | Su README no menciona pasos/progreso, campos condicionales, traducciones ni uso fuera de un dashboard (por ejemplo abierta desde una notificación) |
| Blueprints de notificaciones accionables (app de Home Assistant) | Botones / respuesta de texto dentro de una notificación | Una decisión por notificación; los flujos de varias preguntas se vuelven cadenas de scripts de botones (lo que motivó este proyecto) |
| Constructores de formularios (OpnForm, HeyForm, Formscale, Form.io) | Formularios completos de varios pasos, constructores sin código, webhooks | AGPL o en la nube, con base de datos, pensados para formularios web públicos; sin definición en YAML, sin destino Home Assistant, pesados para un homelab |
| *Data entry flow* de Home Assistant | El motor detrás de los asistentes de configuración | API interna para integraciones; no es una herramienta de formularios para usuarios definida en YAML |

**Dónde encaja Wizard4All:** wizards de varios pasos pequeños, autoalojados, definidos en YAML (y con editor visual),
que se abren desde una notificación del celular y envían las respuestas a Home Assistant, un webhook, MQTT o un
comando. Si solo necesitás un formulario de una pantalla dentro de un dashboard, `form-card` probablemente alcance y
no necesitás esto.
