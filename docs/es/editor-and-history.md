# Editor e historial de llamados

🇬🇧 [Read in English](../editor-and-history.md)

Los dos viven en el mismo servidor: `/editor` y `/history` (a través del ingress de HA: `https://<tu-ha>/<panel>` y los
enlaces al pie de la lista de wizards). Protegelos con `WIZARD4ALL_ADMIN_TOKEN` o apagalos con `WIZARD4ALL_EDITOR=0`
(ver [seguridad](security.md)).

## Editor
<p align="center"><img src="../img/editor.png" width="760" alt="Editor visual con vista previa en vivo"></p>

- **Pestaña Constructor**: opciones generales (título, emoji, color, descripción, resumen, mensaje final, "pantalla de
  resumen/confirmación", "guardar historial"), pasos, campos y destinos como formularios. Arrastrá las manijas para
  reordenar; ▲▼ también sirven. Las opciones de un campo (botones, chips, listas) también tienen manijas, y botones
  **Ascendente** / **Descendente** que las ordenan por su valor: como números si todos los valores son números (5, 15,
  30, 120), si no como texto.
- **Link** (General): la dirección que abre este wizard, lista para una notificación. Dentro de Home Assistant es la
  dirección del panel (complemento: `/<complemento>?w=<id>`; hass_ingress: `/<panel>?index=…`), fuera de HA la del
  servidor.
- **Al terminar** (General): quedarse en la pantalla final, ir a una página (dentro de Home Assistant `/` es el inicio
  de HA) o cerrar, a los pocos segundos. Ver [`finish`](yaml-reference.md#al-terminar-finish).
- **Condiciones** ("Mostrar solo si…"): elegís el campo, el operador (`es igual a`, `es uno de`, `mayor que`…) y el
  valor, o combinás con todas/alguna. Las mismas condiciones deciden qué se envía.
- **Traducciones**: cualquier texto puede ser uno solo o uno por idioma (`{en: …, es: …}`).
- **Vista previa en vivo** a la derecha: sigue el paso que estás editando; también puede mostrar el wizard completo o la
  pantalla de resumen, e ignorar condiciones para ver pasos ocultos. Los errores aparecen junto a la vista previa y la
  pausan. Su selector de tema muestra el wizard en cualquier tema sin cambiarlo; el tema del wizard se elige en
  General → Tema, y el de todos los demás wizards en ⚙.
- **⚙ Configuración del servidor** (al lado del selector de idioma): tema por defecto, idioma por defecto y zona
  horaria, que se guardan en `config.yaml` apenas los cambiás (el resto del archivo y sus comentarios quedan igual).
  También tiene una sección **Acerca de** con la versión y links al repositorio, la documentación y los reportes de
  problemas.
- El título **🧙 Wizard4All** de arriba vuelve a la lista de wizards.
- **Prueba**: en la vista previa, el botón de envío arma cada destino con las respuestas que diste **sin enviar
  nada**: URL, cuerpo, variables del script…
- **Pestaña YAML**: el archivo exacto del wizard abierto. Lo que escribas pasa solo al constructor y a la vista previa
  (un error se ve en la vista previa); el botón **Guardar** guarda el texto tal como lo escribiste, con tus
  comentarios, y solo si es válido. Después de un cambio en el constructor, la pestaña YAML muestra el wizard como lo
  escribe el constructor.
- **Pestaña Historial**: el historial de llamados del wizard abierto.
- *Nuevo* crea un wizard (su id es el nombre del archivo `data/wizards/<id>.yaml`); *Eliminar wizard* borra el archivo.

Todo se guarda como YAML plano: si preferís, editá los archivos a mano, se releen en cada pedido. La interfaz del
editor está en inglés y en español (selector arriba).

## Historial de llamados
<p align="center"><img src="../img/history.png" width="760" alt="Historial de llamados con una fila expandida"></p>

Cada llamado es una línea de `data/history.jsonl`:

| Tipo | Cuándo |
|---|---|
| **Envío** | Alguien envió un wizard: respuestas, resumen, duración, navegador, usuario (cuando el proxy envía `X-Remote-User`) y, **por cada destino**, qué se envió y qué volvió |
| **Carga (lectura fallida)** | Se abrió la página de un wizard pero no se pudo leer un valor (`state()`, `default_from`): qué URL y por qué. Es lo que ves como `?` o un defecto vacío |
| **Prueba de conexión** | El botón *Probar conexiones*: revisa cada conexión de `config.yaml` (HA: `GET /api/` con el token) |

La tabla se filtra por wizard, tipo, resultado (OK / error), rango de fechas y texto libre (busca en todo el registro:
`401`, `script.x`, `timeout`…), se ordena por fecha (clic en el encabezado *Fecha*) y se pagina. Los filtros quedan en
la dirección, así que una vista filtrada se puede guardar en favoritos. Clic en una fila para expandirla:

- **Enviado**: método, URL, cabeceras (los secretos enmascarados: `Bearer ***`) y cuerpo, tal como salieron del servidor.
- **Respuesta**: código HTTP, algunas cabeceras y el cuerpo (interpretado si es JSON), o *sin respuesta* cuando el
  pedido no se completó (equipo inalcanzable, tiempo agotado…), con el error.
- **Registro completo (JSON)** con un botón *Copiar JSON*, y *Abrir aparte ↗* (`/history?id=<registro>`), un enlace
  que podés compartir.

La pantalla final de un envío fallido muestra el id del registro ("Registro en el historial: …") para encontrarlo rápido.

Almacenamiento: los cuerpos se cortan en 4000 caracteres; el archivo se recorta a sus 2000 líneas más nuevas cuando
pasa los 5 MB. `history: false` en un wizard no guarda registros de él.
