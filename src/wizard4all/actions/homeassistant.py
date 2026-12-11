import httpx
from ..models import HAConnection
from ..templating import render


def plan(a, ctx, answers, conns):
    c = conns.get(a.connection)
    if not isinstance(c, HAConnection):
        raise ValueError(f"connection '{a.connection}' is not homeassistant")
    base = c.url.rstrip("/")
    if a.script:
        entity = a.script if a.script.startswith("script.") else f"script.{a.script}"
        variables = answers if not a.data else render(a.data, ctx)
        return {"url": f"{base}/api/services/script/turn_on",
                "json": {"entity_id": entity, "variables": variables}}
    if a.service:
        domain, _, svc = a.service.partition(".")
        if not svc:
            raise ValueError("service must be 'domain.service'")
        return {"url": f"{base}/api/services/{domain}/{svc}", "json": render(a.data, ctx)}
    return {"url": f"{base}/api/events/{a.event}", "json": render(a.data, ctx) if a.data else answers}


async def execute(a, p, conns):
    c = conns.get(a.connection)
    async with httpx.AsyncClient(timeout=20, verify=c.verify_tls) as cl:
        r = await cl.post(p["url"], json=p["json"], headers={"Authorization": f"Bearer {c.token}"})
    if not r.is_success:
        raise RuntimeError(f"Home Assistant answered {r.status_code}: {r.text[:120]}")
    return f"HA {r.status_code}"
