# 🧙 Wizard4All

[![tests](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml/badge.svg)](https://github.com/gtrancillo/wizard4all/actions/workflows/tests.yml)
[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-green.svg)](LICENSE)

**Wizards de varios pasos definidos en YAML, con un editor visual sin código.** Una pregunta por pantalla, condiciones,
validación, un resumen final y un solo "Confirmar" que envía las respuestas adonde quieras: un webhook HTTP, Home Assistant,
MQTT o un comando local.

Es una app independiente. Home Assistant es solo un destino posible y un lugar posible donde mostrarla.
🇬🇧 [Read in English](README.md)

<p align="center">
  <img src="docs/img/runner-step1.png" width="190" alt="Paso con chips">
  <img src="docs/img/runner-step2.png" width="190" alt="Paso con interruptor">
  <img src="docs/img/runner-summary.png" width="190" alt="Resumen">
  <img src="docs/img/runner-done.png" width="190" alt="Listo">
</p>

## Por qué
Las notificaciones del celular y los dashboards sirven para una decisión, pero son torpes para un cuestionario
("¿cuántos días?, ¿simulo presencia?, ¿a qué hora?…"). Las cadenas de botones y entidades auxiliares se vuelven frágiles.
Wizard4All te da pantallas de verdad, definidas en un YAML corto, que se abren desde un enlace (por ejemplo desde una
notificación) y terminan en una sola acción. Comparación con otras herramientas en [docs/alternatives.md](docs/alternatives.md).

## Funciones
- Una pregunta (o grupo) por pantalla, barra de progreso, atrás/siguiente, resumen y un solo confirmar.
- Tipos de campo: `text`, `textarea`, `number`, `slider`, `toggle`, `select`, `chips`, `multichips`, `date`, `time`, `info`.
- Pasos y campos que aparecen solo si se cumple una condición (`show_if`, con `all` / `any` / `not`).
- Validación (obligatorio, mín/máx, largo, regex) en pantalla **y** otra vez en el servidor.
- Plantillas Jinja en sandbox para resúmenes, valores por defecto y lo que se envía; un `{{ valor }}` solo conserva su tipo.
- Valores por defecto en vivo desde Home Assistant o cualquier endpoint HTTP.
- Textos en varios idiomas (`{en: …, es: …}`); interfaz en español e inglés.
- Destinos en orden, con condición `when`, reintentos y `continue_on_error`.
- Los secretos no van en los wizards: las conexiones están en `config.yaml` y leen `${VARIABLES_DE_ENTORNO}`.
- Historial de llamados (`/history`): tabla filtrable con lo enviado y respondido por cada destino, y prueba de conexiones.

<p align="center"><img src="docs/img/editor.png" width="760" alt="Editor visual con vista previa"></p>

**Editor sin código** en `/editor`: agregás pasos, campos y destinos con formularios, los reordenás arrastrando, ves la vista
previa en vivo y una simulación de lo que se enviaría. Todo se guarda como YAML común, y hay una pestaña YAML para quien la prefiera.

## Inicio rápido
**Docker** (recomendado)
```bash
git clone https://github.com/gtrancillo/wizard4all && cd wizard4all
docker compose up -d --build        # al primer inicio copia los 3 ejemplos a ./data (config.yaml + wizards/)
```
Cuando exista una versión publicada podés usar la imagen: `ghcr.io/gtrancillo/wizard4all:latest`.

**pip**
```bash
pip install .                       # con ".[mqtt]" para destinos MQTT
wizard4all serve --data ./examples/data
```
Abrí <http://localhost:8099/> (wizards) y <http://localhost:8099/editor> (editor). Los tres ejemplos de
`examples/data/wizards/` (`hello`, `pizza`, `survey`) funcionan sin ninguna conexión.

## Un wizard en pocas líneas
Mirá `examples/data/wizards/pizza.yaml` (pasos, condición, resumen en español e inglés) y la
[referencia completa](docs/yaml-reference.md). Se abre en `http://localhost:8099/?w=<nombre del archivo sin .yaml>&lang=es`.

## Home Assistant
Se usa como destino (`type: homeassistant`: llama a un script o servicio con las respuestas), como fuente de valores por
defecto y, opcionalmente, con la integración liviana de `custom_components/wizard4all` (panel lateral + servicio
`wizard4all.get_url`). Detalles en [docs/home-assistant.md](docs/home-assistant.md).

## Seguridad
Las pantallas de los wizards **no tienen login**: dejá el servidor en tu red o detrás de un proxy con autenticación. Protegé
el editor con `WIZARD4ALL_ADMIN_TOKEN`. Los destinos de tipo comando están apagados salvo `WIZARD4ALL_ALLOW_COMMANDS=1`.
Ver [docs/security.md](docs/security.md).

## Estado
Versión 0.1.0. El motor, la API, las pantallas, el editor y los destinos tienen tests automáticos y se probaron en un navegador
real. La **integración de Home Assistant todavía no se probó dentro de un Home Assistant real** y la imagen de Docker aún no está
publicada. Los comentarios y issues son bienvenidos.

## Licencia
[MIT](LICENSE) © Gonzalo Trancillo
