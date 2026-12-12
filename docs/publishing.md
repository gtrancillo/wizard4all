# Publishing checklist (maintainers)

🇪🇸 [Leer en español](es/publishing.md)

## Every release
1. `CHANGELOG.md`: move the changes under the new version and date.
2. Same version in `pyproject.toml` and `src/wizard4all/__init__.py`.
3. CI green on `main` (`tests`).
4. Tag and release:
   ```bash
   git tag v0.2.0 && git push origin v0.2.0
   ```
   then *Releases → Draft a new release* from the tag, with the changelog section as notes. The tag builds and pushes
   the Docker image `ghcr.io/gtrancillo/wizard4all:<version>` and `:latest` (workflow `docker`).

## Once
- *Settings → General* (repository *About*, the ⚙ next to it): description and topics, so people find it. Topics: `home-assistant`, `homeassistant`, `wizard`, `forms`, `yaml`,
  `self-hosted`, `no-code`, `docker`.
- *Settings → Code security → Private vulnerability reporting*: enable (referenced by `SECURITY.md`).
- *Packages*: after the first image build, make `wizard4all` public so it can be pulled without logging in.
- *Settings → Branches*: protect `main` (require the CI checks).

