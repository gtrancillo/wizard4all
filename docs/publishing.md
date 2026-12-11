# Publishing checklist (GitHub + HACS + Docker)
1. Create the repository `gtrancillo/wizard4all` on GitHub (public, no README/license: they already exist) and push `main`.
2. Repository settings → **About**: add a description ("Multi-step wizards defined in YAML, with a no-code editor") and the topics
   `home-assistant`, `hacs`, `wizard`, `forms`, `yaml`, `self-hosted`. HACS requires a description and topics.
3. Settings → Actions → General: allow GitHub Actions. Check that the `tests`, `hacs` and `hassfest` workflows pass.
4. Settings → Packages: after the first image build, make `wizard4all` public if you want anonymous pulls.
5. Tag a release to publish the Docker image and give HACS a version: `git tag v0.1.0 && git push --tags`, then create a GitHub Release from that tag.
6. Install in Home Assistant: HACS → ⋮ → *Custom repositories* → `https://github.com/gtrancillo/wizard4all`, category *Integration*.
7. To appear in the default HACS list, follow https://hacs.xyz/docs/publish/include (needs brand images in `home-assistant/brands`, at least one release, and passing HACS/hassfest checks).
