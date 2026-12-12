import asyncio
import httpx
from ..models import HttpConnection, HAConnection
from ..templating import render


def _target(a, conns, ctx):
    url = render(a.url, ctx)
    headers = dict(render(a.headers, ctx))
    verify = True
    if a.connection:
        c = conns.get(a.connection)
        if not isinstance(c, HttpConnection):
            raise ValueError(f"connection '{a.connection}' is not http")
        if not url.startswith(("http://", "https://")):
            url = c.base_url.rstrip("/") + "/" + url.lstrip("/")
        headers = {**c.headers, **headers}
        verify = c.verify_tls
    if not url.startswith(("http://", "https://")):
        raise ValueError("url must start with http(s):// (or use a connection with base_url)")
    return url, headers, verify


def plan(a, ctx, answers, conns):
    url, headers, verify = _target(a, conns, ctx)
    body = answers if a.body is None else render(a.body, ctx)
    return {"method": a.method, "url": url, "headers": headers, "body_format": a.body_format,
            "body": body, "verify": verify}


async def execute(a, p, conns, trace):
    from . import http_response, mask_headers
    kw = {"headers": p["headers"]}
    trace["request"] = {"method": p["method"], "url": p["url"], "headers": mask_headers(p["headers"]),
                        "body_format": p["body_format"], "body": p["body"] if p["method"] != "GET" else None}
    trace["attempts"] = []
    if p["method"] != "GET":
        if p["body_format"] == "json":
            kw["json"] = p["body"]
        elif p["body_format"] == "form":
            kw["data"] = p["body"]
        else:
            kw["content"] = p["body"] if isinstance(p["body"], (str, bytes)) else str(p["body"])
    last = None
    async with httpx.AsyncClient(timeout=a.timeout, verify=p["verify"]) as c:
        for attempt in range(a.retries + 1):
            try:
                r = await c.request(p["method"], p["url"], **kw)
                trace["response"] = http_response(r)
                ok = (r.status_code in a.expect_status) if a.expect_status else r.is_success
                trace["attempts"].append(f"HTTP {r.status_code}")
                if ok:
                    return f"HTTP {r.status_code}"
                last = f"HTTP {r.status_code}: {r.text[:120]}"
            except httpx.HTTPError as e:
                last = f"{type(e).__name__}: {e}"
                trace["attempts"].append(last)
            if attempt < a.retries:
                await asyncio.sleep(min(2 ** attempt, 5))
    raise RuntimeError(last or "request failed")
