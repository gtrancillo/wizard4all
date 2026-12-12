# Lista para publicar (mantenedores)

🇬🇧 [Read in English](../publishing.md)

## En cada versión
1. `CHANGELOG.md`: pasar los cambios bajo la nueva versión y fecha.
2. La misma versión en `pyproject.toml` y `src/wizard4all/__init__.py`.
3. CI en verde en `main` (`tests`).
4. Etiqueta y release:
   ```bash
   git tag v0.2.0 && git push origin v0.2.0
   ```
   después *Releases → Draft a new release* desde la etiqueta, con la sección del changelog como notas. La etiqueta
   construye y publica la imagen Docker `ghcr.io/gtrancillo/wizard4all:<versión>` y `:latest` (workflow `docker`).

## Una sola vez
- *Settings → General* (el ⚙ junto a *About* del repositorio): descripción y topics, para que la gente lo encuentre.
  Topics: `home-assistant`, `homeassistant`, `wizard`, `forms`, `yaml`, `self-hosted`, `no-code`, `docker`.
- *Settings → Code security → Private vulnerability reporting*: activarlo (lo menciona `SECURITY.md`).
- *Packages*: tras la primera imagen, hacer público `wizard4all` para poder descargarla sin iniciar sesión.
- *Settings → Branches*: proteger `main` (exigir los checks de CI).

