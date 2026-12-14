# Changelog

## 0.4.2
- Editor: a ⚙ button opens the server settings (default theme, default language, time zone) and an About section.
- `language:` in `config.yaml`: the language of pages opened without `?lang=`.

## 0.4.1
- Editor: change the server's default theme (General → Server default theme); the 🧙 Wizard4All title goes back to the
  wizard list.
- A `script:` that does not exist in Home Assistant now fails the submit with a clear error instead of reporting success.

## 0.4.0
- Themes: light, dark, classic (an early-2000s desktop window) and retro 8-bit, besides auto. Per wizard (`theme:`),
  for the whole server (`theme:` in `config.yaml`) or per link (`?theme=retro`). See the YAML reference.

## 0.3.2
- Editor: the YAML tab applies what you type by itself and saves with the main Save button (comments kept); it no
  longer goes blank when you open another wizard from it.

## 0.3.1
- Wizards can go back to Home Assistant (or to any page) when finished: `finish: url` with `finish_url: /`, or close.
  See the YAML reference.

## 0.3.0
- First version of the add-on: Wizard4All in the sidebar through Home Assistant's ingress, connection to Home
  Assistant without a token, editor and history for administrators only.
