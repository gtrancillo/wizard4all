import asyncio
import json
import os
from ..templating import render


def plan(a, ctx, answers, conns):
    return {"argv": [str(x) for x in render(a.argv, ctx)],
            "env": {k: str(v) for k, v in render(a.env, ctx).items()},
            "stdin": json.dumps(answers, ensure_ascii=False, default=str) if a.stdin == "json" else ""}


async def execute(a, p, conns, trace):
    # no shell: argv is passed as-is, answers only reach the program through args/env/stdin
    trace["request"] = {"argv": p["argv"], "env": sorted(p["env"]), "stdin": p["stdin"]}
    proc = await asyncio.create_subprocess_exec(
        *p["argv"], stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT, env={**os.environ, **p["env"]})
    try:
        out, _ = await asyncio.wait_for(proc.communicate(p["stdin"].encode()), timeout=a.timeout)
    except asyncio.TimeoutError:
        proc.kill()
        raise RuntimeError(f"timed out after {a.timeout:g}s")
    trace["response"] = {"exit": proc.returncode, "output": out.decode(errors="replace")[:4000]}
    if proc.returncode != 0:
        raise RuntimeError(f"exit {proc.returncode}: {out.decode(errors='replace')[:160]}")
    return f"exit 0 {out.decode(errors='replace')[:80]}".strip()
