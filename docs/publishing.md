# Publishing checklist (maintainers)

🇪🇸 [Leer en español](es/publishing.md)

## Every release
1. `CHANGELOG.md`: move the changes under the new version and date.
2. Same version in `pyproject.toml`, `src/wizard4all/__init__.py` and `custom_components/wizard4all/manifest.json`.
3. CI green on `main`: `tests` (server + HA integration), `hacs`, `hassfest`.
4. Tag and release:
   ```bash
   git tag v0.2.0 && git push origin v0.2.0
   ```
   then *Releases → Draft a new release* from the tag, with the changelog section as notes. The tag builds and pushes
   the Docker image `ghcr.io/gtrancillo/wizard4all:<version>` and `:latest` (workflow `docker`); HACS offers the
   release to users.

## Once
- *Settings → General* (repository *About*, the ⚙ next to it): description and topics. **HACS requires both**; the
  `hacs` workflow fails without them. Topics: `home-assistant`, `hacs`, `hacs-integration`, `homeassistant`, `wizard`,
  `forms`, `yaml`, `self-hosted`, `no-code`.
- *Settings → Code security → Private vulnerability reporting*: enable (referenced by `SECURITY.md`).
- *Packages*: after the first image build, make `wizard4all` public so it can be pulled without logging in.
- *Settings → Branches*: protect `main` (require the CI checks).

## HACS
- As a custom repository it works today: HACS → ⋮ → *Custom repositories* → this URL, type *Integration*.
- To appear in the default HACS list (https://hacs.xyz/docs/publish/include): at least one GitHub release, passing
  `hacs` and `hassfest` checks, description and topics, and brand images (`icon.png` 256×256, optionally `logo.png`)
  added to [home-assistant/brands](https://github.com/home-assistant/brands) under `custom_integrations/wizard4all/`.
  Then open a pull request to [hacs/default](https://github.com/hacs/default) adding `gtrancillo/wizard4all` to the
  `integration` file. Remove `ignore: brands` from `.github/workflows/hacs.yml` once the brand images are merged.
