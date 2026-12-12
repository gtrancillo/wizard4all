# Security notes
- The runner has **no login**. Anyone who can reach the URL can open a wizard and trigger its destinations. Keep it on
  your LAN or behind a reverse proxy / HA ingress with its own authentication or an unguessable path.
- Editor/admin API: set `WIZARD4ALL_ADMIN_TOKEN` (sent as `X-Admin-Token`; the editor asks for it) or disable with `WIZARD4ALL_EDITOR=0`.
- `command` destinations are **off** unless `WIZARD4ALL_ALLOW_COMMANDS=1`; no shell is used by default and answers only
  reach the program through args/env/stdin.
- Templates run in a Jinja sandbox. Wizard authors are trusted (they choose URLs and topics), so run the editor only for yourself.
- Secrets belong in environment variables referenced as `${VAR}` in `config.yaml`, never in wizard files.
- Answers are validated server-side; hidden steps/fields are dropped; unknown ids are ignored.

## Call history
`data/history.jsonl` keeps, per call, the answers, the summary and what was sent to each destination and answered
(bodies cut at 4000 characters; headers whose name contains auth/token/key/secret/pass/cookie/signature are masked, so
the HA token is never written). The page and its API are protected like the editor (`WIZARD4ALL_ADMIN_TOKEN`,
`WIZARD4ALL_EDITOR=0` turns both off). Set `history: false` on a wizard to keep no record of it. The file is trimmed to
its newest 2000 lines when it passes 5 MB.
