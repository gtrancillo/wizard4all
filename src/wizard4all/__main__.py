import argparse
import os


def main():
    p = argparse.ArgumentParser(prog="wizard4all", description="Wizard4All server")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("serve", help="run the server (default)")
    for sp in (p, s):
        sp.add_argument("--host", default=os.environ.get("WIZARD4ALL_HOST", "0.0.0.0"))
        sp.add_argument("--port", type=int, default=int(os.environ.get("WIZARD4ALL_PORT", "8099")))
        sp.add_argument("--data", default=os.environ.get("WIZARD4ALL_DATA", "./data"),
                        help="folder with config.yaml and wizards/")
    v = sub.add_parser("validate", help="validate wizard YAML files")
    v.add_argument("files", nargs="+")
    a = p.parse_args()
    if a.cmd == "validate":
        import sys, yaml
        from pydantic import ValidationError
        from .config import format_errors
        from .models import Wizard
        bad = 0
        for f in a.files:
            try:
                Wizard.model_validate(yaml.safe_load(open(f, encoding="utf-8")) or {})
                print(f"OK    {f}")
            except ValidationError as e:
                bad += 1
                print(f"FAIL  {f}")
                for er in format_errors(e):
                    print(f"      {er['path']}: {er['message']}")
        sys.exit(1 if bad else 0)
    import uvicorn
    from .server import create_app
    uvicorn.run(create_app(a.data), host=a.host, port=a.port)


if __name__ == "__main__":
    main()
