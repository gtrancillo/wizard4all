# 🧙 Wizard4All

[![tests](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml/badge.svg)](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml)
[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-green.svg)](LICENSE)

**Wizards de varios pasos definidos en YAML, con un editor visual sin código.** Pantallas de verdad en el celular en
lugar de cadenas de botones en notificaciones: una pregunta por pantalla, condiciones, validación, opciones grandes de
un toque y un solo *Enviar* que entrega las respuestas a Home Assistant, un webhook, MQTT o un comando local. Cada
llamado queda registrado con lo que se envió y lo que se respondió.

🇬🇧 [Read in English](README.md)

<p align="center">
  <img src="docs/img/runner-buttons.png" width="190" alt="Respuesta con botones grandes">
  <img src="docs/img/runner-step1.png" width="190" alt="Paso con chips">
  <img src="docs/img/runner-summary.png" width="190" alt="Resumen">
  <img src="docs/img/runner-done.png" width="190" alt="Listo">
</p>

## Por qué
Las notificaciones accionables sirven para una decisión y son torpes para un cuestionario ("¿cuántos días? ¿simulo
presencia? ¿a qué hora?…", "¿aplazar por cuánto?"). Las cadenas de botones, `wait_for_trigger` y entidades auxiliares
se vuelven frágiles. Wizard4All abre un formulario corto y real desde un enlace (por ejemplo desde una notificación) y
termina en una sola acción. Comparación con otras herramientas: [docs/es/alternatives.md](docs/es/alternatives.md).

## Funciones
- Pantallas con barra de progreso, atrás / siguiente, pantalla de resumen opcional (`confirm: false` envía desde la
  última pantalla).
- Tipos de campo: `text`, `textarea`, `number`, `slider`, `toggle`, `select`, `chips`, `multichips`, `buttons` (botones
  grandes de opción), `date`, `time`, `info`.
- Pasos y campos que aparecen solo si se cumple una condición (`show_if`, con `all` / `any` / `not`); las mismas reglas
  deciden qué se envía.
- Validación (obligatorio, mín/máx, largo, regex) en pantalla **y** otra vez en el servidor.
- Plantillas Jinja en sandbox para textos, resúmenes, valores por defecto y lo que se envía.
- Valores y textos en vivo desde Home Assistant o cualquier API HTTP.
- Textos en varios idiomas; interfaz en inglés y español.
- Destinos en orden, con condiciones `when`, reintentos y `continue_on_error`.
- **Editor sin código** con vista previa en vivo y prueba de envío, y un **historial de llamados** con filtros y el
  pedido/respuesta de cada destino.
- **Temas**: claro, oscuro, clásico (una ventana de escritorio de principios de los 2000) y retro 8 bits; por servidor,
  por wizard o por link (`?theme=retro`).
- Los secretos quedan fuera de los wizards (`${VARIABLES}` en `config.yaml`).

<p align="center"><img src="docs/img/editor.png" width="760" alt="Editor visual con vista previa en vivo"></p>

## Con Home Assistant: un panel en el menú lateral, detrás de su login
```
celular ──▶ Home Assistant (login, tu acceso remoto de siempre) ──▶ panel del menú (complemento o hass_ingress) ──▶ Wizard4All ──▶ scripts de HA
```
Sin un segundo túnel, sin puertos abiertos, y nadie llega a los wizards sin iniciar sesión en Home Assistant. Los
enlaces de las notificaciones abren el wizard dentro de la app de Home Assistant.

- **Home Assistant OS / Supervised: instalá el complemento** (5 minutos, nada que configurar):

  [![Agregar el repositorio a mi Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fgtrancillo%2Fwizard4all)

  → instalá **Wizard4All**, activá *Mostrar en la barra lateral*, iniciá. Solo los administradores ven el editor.
- **Home Assistant Container / Core:** corré la imagen Docker al lado de Home Assistant y mostrala en el menú lateral
  con un panel de [hass_ingress](https://github.com/lovelylain/hass_ingress).

Después un script de HA recibe las respuestas, y una notificación abre el wizard con el **Link** que muestra el
editor. Paso a paso, con una comprobación en cada paso: **[docs/es/home-assistant.md](docs/es/home-assistant.md)**.

## Inicio rápido
```bash
docker run -d --name wizard4all -p 8099:8099 -v "$PWD/data:/data" ghcr.io/gtrancillo/wizard4all:latest
```
(publicada desde la primera versión; hasta entonces `git clone … && docker compose up -d --build`, o
`pip install . && wizard4all serve --data ./data`). Abrí <http://localhost:8099/>; `/editor` es el editor y `/history`
el historial de llamados. Los ejemplos `hello`, `pizza`, `survey` y `reminder` funcionan sin ninguna conexión.
Más: [instalación](docs/es/installation.md).

## Un wizard
```yaml
title: {en: "Reminder", es: "Recordatorio"}
emoji: ⏰
confirm: false                      # sin pantalla de resumen: la última pantalla envía
steps:
  - id: respuesta
    title: Sacar la ropa del lavarropas
    fields:
      - {id: ok, type: buttons, default: listo, options: [{value: listo, label: "✅ Listo"}]}
      - {id: aplazar, type: buttons, label: "⏰ ¿Aplazar por…?",
         options: [{value: 15, label: "15 min"}, {value: 60, label: "1 hora"}, {value: otro, label: "Otro…"}]}
  - id: otro
    show_if: {field: aplazar, equals: otro}
    fields:
      - {id: minutos, type: slider, min: 5, max: 240, step: 5, default: 90, unit: min}
on_submit:
  - {type: homeassistant, connection: ha, script: recordatorio_respuesta}   # las respuestas llegan como variables
```
Se abre en `/?w=<nombre del archivo sin .yaml>`. Referencia completa: [docs/es/yaml-reference.md](docs/es/yaml-reference.md).

## Documentación
| | Español | English |
|---|---|---|
| Instalación, Docker, variables de entorno | [instalación](docs/es/installation.md) | [installation](docs/installation.md) |
| Home Assistant, paso a paso (panel, token, script, notificaciones) | [home-assistant](docs/es/home-assistant.md) | [home-assistant](docs/home-assistant.md) |
| Destinos e integraciones (HA, webhooks, Node-RED, n8n, MQTT, comandos) | [destinos](docs/es/destinations.md) | [destinations](docs/destinations.md) |
| Referencia YAML | [referencia YAML](docs/es/yaml-reference.md) | [yaml-reference](docs/yaml-reference.md) |
| Editor e historial de llamados | [editor e historial](docs/es/editor-and-history.md) | [editor-and-history](docs/editor-and-history.md) |
| Problemas frecuentes | [problemas frecuentes](docs/es/troubleshooting.md) | [troubleshooting](docs/troubleshooting.md) |
| Seguridad | [seguridad](docs/es/security.md) | [security](docs/security.md) |
| Alternativas | [alternativas](docs/es/alternatives.md) | [alternatives](docs/alternatives.md) |
| Publicación (mantenedores) | [publicación](docs/es/publishing.md) | [publishing](docs/publishing.md) |

[Changelog](CHANGELOG.md) · [Cómo contribuir](CONTRIBUTING.md) · [Política de seguridad](SECURITY.md)

## Estado
Versión 0.4.2. El servidor, la API, las pantallas, el editor, el historial y los destinos tienen tests automáticos,
incluidos tests en navegador. Comentarios e issues son bienvenidos.

## Licencia
[MIT](LICENSE) © Gonzalo Trancillo. La fuente Press Start 2P incluida tiene licencia
[SIL Open Font License](src/wizard4all/static/fonts/OFL.txt).
