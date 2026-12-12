# Lista para publicar (mantenedores)

🇬🇧 [Read in English](../publishing.md)

## En cada versión
1. `CHANGELOG.md`: pasar los cambios bajo la nueva versión y fecha.
2. La misma versión en `pyproject.toml`, `src/wizard4all/__init__.py` y `custom_components/wizard4all/manifest.json`.
3. CI en verde en `main`: `tests` (servidor + integración de HA), `hacs`, `hassfest`.
4. Etiqueta y release:
   ```bash
   git tag v0.2.0 && git push origin v0.2.0
   ```
   después *Releases → Draft a new release* desde la etiqueta, con la sección del changelog como notas. La etiqueta
   construye y publica la imagen Docker `ghcr.io/gtrancillo/wizard4all:<versión>` y `:latest` (workflow `docker`);
   HACS ofrece la versión a los usuarios.

## Una sola vez
- *Settings → General* (el ⚙ junto a *About* del repositorio): descripción y topics. **HACS exige los dos**; el
  workflow `hacs` falla sin ellos. Topics: `home-assistant`, `hacs`, `hacs-integration`, `homeassistant`, `wizard`,
  `forms`, `yaml`, `self-hosted`, `no-code`.
- *Settings → Code security → Private vulnerability reporting*: activarlo (lo menciona `SECURITY.md`).
- *Packages*: tras la primera imagen, hacer público `wizard4all` para poder descargarla sin iniciar sesión.
- *Settings → Branches*: proteger `main` (exigir los checks de CI).

## HACS
- Como repositorio personalizado ya funciona: HACS → ⋮ → *Repositorios personalizados* → esta URL, tipo *Integración*.
- Para aparecer en la lista por defecto de HACS (https://hacs.xyz/docs/publish/include): al menos un release de
  GitHub, checks de `hacs` y `hassfest` en verde, descripción y topics, e imágenes de marca (`icon.png` de 256×256,
  opcionalmente `logo.png`) en [home-assistant/brands](https://github.com/home-assistant/brands) bajo
  `custom_integrations/wizard4all/`. Después, un pull request a [hacs/default](https://github.com/hacs/default)
  agregando `gtrancillo/wizard4all` al archivo `integration`. Cuando las imágenes de marca estén aceptadas, quitar
  `ignore: brands` de `.github/workflows/hacs.yml`.
