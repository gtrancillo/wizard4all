# Lista para publicar (mantenedores)

🇬🇧 [Read in English](../publishing.md)

## En cada versión
1. `CHANGELOG.md`: pasar los cambios bajo la nueva versión y fecha.
2. La misma versión en `pyproject.toml`, `src/wizard4all/__init__.py`, `addon/config.yaml` y la línea `FROM` de
   `addon/Dockerfile` (un test lo verifica); una línea en `addon/CHANGELOG.md` (se ve en la pestaña *Registro de
   cambios* del complemento).
3. CI en verde en `main` (`tests`).
4. Etiqueta y release:
   ```bash
   git tag v0.3.0 && git push origin v0.3.0
   ```
   después *Releases → Draft a new release* desde la etiqueta, con la sección del changelog como notas. La etiqueta
   construye y publica la imagen Docker `ghcr.io/gtrancillo/wizard4all:<versión>` y `:latest` (workflow `docker`).
   **Hacelo apenas mergeás a `main`:** Home Assistant ofrece la actualización del complemento en cuanto cambia `main`,
   y el complemento se construye sobre esa imagen; hasta que exista, instalarlo o actualizarlo falla.

## Una sola vez
- *Settings → General* (el ⚙ junto a *About* del repositorio): descripción y topics, para que la gente lo encuentre.
  Topics: `home-assistant`, `homeassistant`, `wizard`, `forms`, `yaml`, `self-hosted`, `no-code`, `docker`.
- *Settings → Code security → Private vulnerability reporting*: activarlo (lo menciona `SECURITY.md`).
- *Packages*: tras la primera imagen, hacer público `wizard4all` para poder descargarla sin iniciar sesión.
- *Settings → Branches*: proteger `main` (exigir los checks de CI).

