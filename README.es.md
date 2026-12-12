# 🧙 Wizard4All

[![tests](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml/badge.svg)](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml)
[![hacs](https://github.com/gtrancillo/wizard4all/actions/workflows/hacs.yml/badge.svg)](https://github.com/gtrancillo/wizard4all/actions/workflows/hacs.yml)
[![HACS: Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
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
- Los secretos quedan fuera de los wizards (`${VARIABLES}` en `config.yaml`).

<p align="center"><img src="docs/img/editor.png" width="760" alt="Editor visual con vista previa en vivo"></p>

## Recomendado con Home Assistant: detrás de su ingress
```
celular ──▶ Home Assistant (login, tu acceso remoto de siempre) ──▶ panel de hass_ingress ──▶ Wizard4All (solo red local) ──▶ scripts de HA
```
Sin un segundo túnel, sin puertos abiertos, y nadie llega a los wizards sin iniciar sesión en Home Assistant. Los
enlaces de las notificaciones abren el wizard dentro de la app de Home Assistant. Paso a paso:
**[docs/es/home-assistant.md](docs/es/home-assistant.md)**.

1. Corré el servidor en tu red local (Docker, abajo) con el token de un usuario **no administrador** de HA.
2. Agregá un panel de [hass_ingress](https://github.com/lovelylain/hass_ingress) que apunte a él.
3. Instalá este repositorio en HACS (repositorio personalizado, tipo *Integración*) y agregá la integración
   **Wizard4All** en modo *ingress*: `wizard4all.get_url` arma los enlaces para tus notificaciones.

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
| Home Assistant (ingress, token, notificaciones, integración) | [home-assistant](docs/es/home-assistant.md) | [home-assistant](docs/home-assistant.md) |
| Destinos e integraciones (HA, webhooks, Node-RED, n8n, MQTT, comandos) | [destinos](docs/es/destinations.md) | [destinations](docs/destinations.md) |
| Referencia YAML | [referencia YAML](docs/es/yaml-reference.md) | [yaml-reference](docs/yaml-reference.md) |
| Editor e historial de llamados | [editor e historial](docs/es/editor-and-history.md) | [editor-and-history](docs/editor-and-history.md) |
| Problemas frecuentes | [problemas frecuentes](docs/es/troubleshooting.md) | [troubleshooting](docs/troubleshooting.md) |
| Seguridad | [seguridad](docs/es/security.md) | [security](docs/security.md) |
| Alternativas | [alternativas](docs/es/alternatives.md) | [alternatives](docs/alternatives.md) |
| Publicación (mantenedores) | [publicación](docs/es/publishing.md) | [publishing](docs/publishing.md) |

[Changelog](CHANGELOG.md) · [Cómo contribuir](CONTRIBUTING.md) · [Política de seguridad](SECURITY.md)

## Estado
Versión 0.2.0. El servidor, la API, las pantallas, el editor, el historial y los destinos tienen tests automáticos,
incluidos tests en navegador; la integración de Home Assistant se prueba contra un núcleo real de Home Assistant.
Comentarios e issues son bienvenidos.

## Licencia
[MIT](LICENSE) © Gonzalo Trancillo
