"""Start Wizard4All with the add-on options (/data/options.json, written by Supervisor)."""
import json
import os

try:
    with open("/data/options.json", encoding="utf-8") as f:
        options = json.load(f)
except (OSError, ValueError):
    options = {}

if options.get("allow_commands"):
    os.environ["WIZARD4ALL_ALLOW_COMMANDS"] = "1"
os.execvp("wizard4all", ["wizard4all", "serve", "--host", "0.0.0.0", "--port", "8099"])
