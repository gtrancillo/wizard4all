# Seguridad

🇬🇧 [Read in English](../security.md)

## Quién puede abrir los wizards
Las pantallas de los wizards **no tienen login propio**: quien llega al servidor puede abrir un wizard y disparar sus
destinos. Recomendado: servirlo **solo a través del ingress de Home Assistant** ([cómo](home-assistant.md)), así solo
entra quien inició sesión en HA, y mantener el puerto del servidor fuera de Internet (idealmente accesible solo desde
el equipo de HA). Si no, ponelo detrás de un proxy inverso con autenticación.

## El complemento de Home Assistant
- Se llega **solo a través del ingress de Home Assistant**: no publica ningún puerto y el servidor responde solo al
  proxy de ingress (`WIZARD4ALL_ALLOW_FROM=172.30.32.2,127.0.0.1`); otros complementos reciben 403.
- Todos los usuarios de Home Assistant pueden responder wizards; el editor, el historial y la API de administración
  requieren el grupo `system-admin` (`WIZARD4ALL_ADMIN_GROUP`), que Supervisor manda en `X-Remote-User-Groups` y borra
  de lo que manda el navegador.
- Llama a Home Assistant a través de Supervisor con el token propio del complemento (`homeassistant_api`), que **no**
  está limitado como un usuario no admin: un wizard puede llamar cualquier servicio y disparar eventos. Solo los
  administradores pueden escribir wizards.
- Los destinos `command` siguen apagados salvo que actives la opción del complemento.

## Editor, historial y API de administración
Pueden crear wizards que llamen a cualquier servicio con los tokens del servidor, y el historial guarda las respuestas.
- `WIZARD4ALL_ADMIN_TOKEN=<valor largo al azar>`: se exige como `X-Admin-Token` (las páginas lo piden una vez por
  sesión del navegador).
- `WIZARD4ALL_EDITOR=0`: apaga el editor, el historial y la API de administración.
- A través del ingress de HA, cualquier usuario de HA que vea el panel puede abrir `/editor`: definí una de las dos
  opciones anteriores, o `require_admin: true` en el panel.

## Tokens y secretos
- Los secretos van en variables de entorno referenciadas como `${VAR}` en `config.yaml`, nunca en los wizards.
- Usá un token de Home Assistant de un usuario **no administrador** y solo de red local
  ([detalles](home-assistant.md#paso-2--que-wizard4all-pueda-hablar-con-home-assistant-un-token)). HA no puede limitar un usuario a algunas
  entidades: un token no admin igual puede llamar a cualquier servicio.
- Para enviar sin ningún token de HA, usá un disparador webhook de HA ([destinos](destinations.md#disparador-webhook-de-home-assistant)).

## Comandos
Los destinos `command` están **apagados** salvo `WIZARD4ALL_ALLOW_COMMANDS=1`. No se usa shell salvo que lo escribas
en `argv`; las respuestas llegan al programa solo por argumentos, entorno y entrada estándar.

## Plantillas y respuestas
Las plantillas corren en un sandbox de Jinja. Quien escribe los wizards es de confianza (elige URLs, scripts y
tópicos). Las respuestas se validan de nuevo en el servidor: los pasos y campos ocultos se descartan, los ids
desconocidos se ignoran, las opciones tienen que ser uno de los valores definidos. Las respuestas entran a las
plantillas como valores, nunca se evalúan como plantillas.

## Historial de llamados
`data/history.jsonl` guarda, por llamado, las respuestas, el resumen y lo que se envió a cada destino y se respondió
(cuerpos cortados en 4000 caracteres). Las cabeceras cuyo nombre contiene auth, token, key, secret, pass, cookie o
signature se enmascaran, así que el token de HA nunca se escribe. `history: false` en un wizard no guarda registros de
él. El archivo se recorta a sus 2000 líneas más nuevas cuando pasa los 5 MB.

## `X-Remote-User`
El nombre de usuario que un proxy envía en `X-Remote-User` (o `X-Remote-User-Name`, el ingress de Supervisor) queda registrado y disponible como `{{ wizard.user }}`. Es
tan confiable como el camino hasta el servidor: si se puede llegar al servidor sin pasar por el proxy, cualquiera
puede mandar esa cabecera.

## Reportar una vulnerabilidad
Abrí un reporte privado en *Security → Report a vulnerability* del repositorio en GitHub, no un issue público.
