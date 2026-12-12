# Security

🇪🇸 [Leer en español](es/security.md)

## Who can open the wizards
The wizard screens have **no login of their own**: whoever reaches the server can open a wizard and trigger its
destinations. Recommended: serve it **only through Home Assistant's ingress** ([how](home-assistant.md)), so only
people logged in to HA get in, and keep the server's port off the Internet (ideally reachable only from the HA host).
Otherwise put it behind a reverse proxy with authentication.

## The Home Assistant add-on
- Reachable **only through Home Assistant's ingress**: no port is published, and the server answers only the ingress
  proxy (`WIZARD4ALL_ALLOW_FROM=172.30.32.2,127.0.0.1`); other add-ons get 403.
- Every Home Assistant user can answer wizards; the editor, the history and the admin API need the `system-admin`
  group (`WIZARD4ALL_ADMIN_GROUP`), which Supervisor sends in `X-Remote-User-Groups` and strips from what the browser
  sends.
- It calls Home Assistant through Supervisor with the add-on's own token (`homeassistant_api`), which is **not**
  limited like a non-admin user: a wizard can call any service and fire events. Only administrators can write wizards.
- `command` destinations stay off unless you turn on the add-on option.

## Editor, history and admin API
They can create wizards that call any service with the server's tokens, and the history holds the answers.
- `WIZARD4ALL_ADMIN_TOKEN=<long random value>`: required as `X-Admin-Token` (the pages ask for it once per browser session).
- `WIZARD4ALL_EDITOR=0`: switches the editor, the history and the admin API off.
- Through HA ingress every HA user who sees the panel can open `/editor`: set one of the two above, or
  `require_admin: true` on the panel.

## Tokens and secrets
- Secrets live in environment variables referenced as `${VAR}` in `config.yaml`, never in wizard files.
- Use a Home Assistant token of a **non-administrator**, local-only user ([details](home-assistant.md#step-2--let-wizard4all-talk-to-home-assistant-a-token)).
  HA cannot limit a user to some entities: a non-admin token can still call any service.
- To send without any HA token, use an HA webhook trigger ([destinations](destinations.md#home-assistant-webhook-trigger)).

## Commands
`command` destinations are **off** unless `WIZARD4ALL_ALLOW_COMMANDS=1`. No shell is used unless you write one in
`argv`; answers reach the program only through arguments, environment and standard input.

## Templates and answers
Templates run in a Jinja sandbox. Wizard authors are trusted (they choose URLs, scripts and topics). Answers are
validated again on the server: hidden steps and fields are dropped, unknown ids are ignored, options must be one of
the defined values. Answers are inserted into templates as values, never evaluated as templates.

## Call history
`data/history.jsonl` keeps, per call, the answers, the summary and what was sent to each destination and answered
(bodies cut at 4000 characters). Headers whose name contains auth, token, key, secret, pass, cookie or signature are
masked, so the HA token is never written. `history: false` on a wizard keeps no record of it. The file is trimmed to
its newest 2000 lines when it passes 5 MB.

## `X-Remote-User`
The user name a proxy sends in `X-Remote-User` (or `X-Remote-User-Name`, Supervisor's ingress) is logged and available as `{{ wizard.user }}`. It is only as
trustworthy as the path to the server: if the server can be reached without going through the proxy, anyone can
send that header.

## Reporting a vulnerability
Open a private report in *Security → Report a vulnerability* of the GitHub repository instead of a public issue.
