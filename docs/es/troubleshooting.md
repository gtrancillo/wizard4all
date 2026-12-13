# Problemas frecuentes

🇬🇧 [Read in English](../troubleshooting.md)

Empezá por el **historial de llamados** (`/history`): cada envío muestra qué se mandó a cada destino y qué respondió, y
*Probar conexiones* revisa todas las conexiones. Ver [editor e historial](editor-and-history.md#historial-de-llamados).

| Síntoma | Causa probable | Qué hacer |
|---|---|---|
| Complemento: instalar o actualizar falla con *manifest unknown* / *not found* de `ghcr.io/gtrancillo/wizard4all` | La imagen de esa versión todavía se está construyendo | Esperá unos minutos después de una versión nueva y probá de nuevo |
| Complemento: no aparece *Wizards* en el menú | *Mostrar en la barra lateral* está apagado | Página del complemento → *Mostrar en la barra lateral* |
| Complemento: no aparece el link *Editor de wizards* | No sos administrador de Home Assistant | Pedíselo a un administrador, o dale permisos de admin a tu usuario |
| Complemento: la notificación abre la lista y no el wizard | El link no es la dirección del panel del complemento | Copiá el **Link** del editor (*General*) |
| Un valor aparece como `?` o un defecto queda vacío | El servidor no pudo leerlo de HA | Historial → *Carga (lectura fallida)* muestra la URL y el error. Después *Probar conexiones* |
| *Probar conexiones*: `ConnectError` / `Name or service not known` | La `url` de la conexión no es alcanzable **desde el contenedor de Wizard4All** | Usá la IP de HA (`http://192.168.x.x:8123`); `homeassistant.local` rara vez se resuelve dentro de Docker |
| *Probar conexiones*: `HTTP 401` | Token incorrecto o vacío | Revisá que `HA_TOKEN` esté definido para el servidor (un `${HA_TOKEN}` vacío da un token vacío) |
| El envío falla con `script.… does not exist in Home Assistant` | El wizard llama a un id de script que HA no tiene. Al guardar, HA suele armar el id a partir del nombre (por ejemplo `w4a_bateria_del_reloj`) | En HA abrí el script → ⋮ → *Información* para ver su id, y poné ese en el `script:` del wizard |
| El envío falla con `HTTP 400` de `script/turn_on` | El script rechaza una variable | Compará el cuerpo *Enviado* con los `fields` del script |
| El envío falla con `HTTP 403`/`401` en `/api/events/…` | Los eventos requieren token de administrador | Usá `script:` / `service:` o un disparador webhook de HA |
| ✅ en el celular pero en HA no pasa nada | `script.turn_on` solo arranca el script | Abrí la traza del script en HA (*Ajustes → Automatizaciones y escenas → Scripts → ⋮ → Trazas*) |
| "HTTP 502 … respuesta no JSON (¿proxy/ingress?)" en la pantalla del wizard | Algo entre el navegador y el servidor respondió en lugar de Wizard4All (tiempo agotado del proxy, servidor caído, URL del panel equivocada) | Revisá que el servidor ande (`/healthz`) y la URL del panel de ingress; el texto después de los dos puntos es lo que dijo el proxy |
| El panel de ingress queda en blanco / 502 | hass_ingress no llega al servidor | La URL del panel es el servidor tal como lo alcanza **HA**; probá `curl http://<servidor>:8099/healthz` desde el equipo de HA |
| La notificación abre el login del navegador en vez de la app | El enlace es absoluto a otro dominio, o no se abre con la app de HA | Usá un enlace relativo (`/<panel>?index=…`, ver [Home Assistant, paso 5](home-assistant.md#paso-5--abrir-el-wizard-desde-una-notificación-del-celular)) con la app de HA |
| Al tocar la notificación se abre el inicio del panel, no el wizard | La página después de `?index=` no está codificada | Armala con `{{ '/?w=<wizard>' \| urlencode }}` |
| Instalé "Wizard4All" desde HACS y no pasa nada | Hasta la 0.2.0 este repositorio traía una integración opcional de HA; se quitó en la 0.3.0 | Quitala (*Ajustes → Dispositivos y servicios → Wizard4All → Eliminar*, después HACS → Wizard4All → Eliminar) y seguí [Home Assistant](home-assistant.md) |
| Un campo de botones se ve como cuadro de texto | Página vieja en la caché del navegador (servidores anteriores a 0.2) | Actualizá el servidor; ahora las páginas cargan sus scripts con un hash del contenido |
| "field id '…' is reserved" | Un campo se llama `answers`, `now`, `timedelta`, `state` o `wizard` | Cambiale el nombre |
| El editor pide un token | Está definido `WIZARD4ALL_ADMIN_TOKEN` | Ingresalo (queda guardado durante la sesión del navegador) |
| `command actions are disabled` | Los comandos están apagados por defecto | Arrancá el servidor con `WIZARD4ALL_ALLOW_COMMANDS=1` si de verdad los necesitás |

Logs del servidor: `docker logs wizard4all` (o la terminal donde corre `wizard4all serve`). ¿Seguís trabado? Abrí un
[issue](https://github.com/gtrancillo/wizard4all/issues) con el registro copiado del historial (*Copiar JSON*; no
tiene tokens, pero revisalo por si tiene datos personales).
