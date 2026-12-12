import asyncio
import json
from ..models import MqttConnection
from ..templating import render


def plan(a, ctx, answers, conns):
    c = conns.get(a.connection)
    if not isinstance(c, MqttConnection):
        raise ValueError(f"connection '{a.connection}' is not mqtt")
    payload = answers if a.payload is None else render(a.payload, ctx)
    if not isinstance(payload, (str, bytes)):
        payload = json.dumps(payload, ensure_ascii=False, default=str)
    return {"topic": render(a.topic, ctx), "payload": payload, "retain": a.retain, "qos": a.qos}


async def execute(a, p, conns, trace):
    try:
        import paho.mqtt.publish as publish
    except ImportError:
        raise RuntimeError("install the mqtt extra: pip install 'wizard4all[mqtt]'")
    c = conns.get(a.connection)
    trace["request"] = {"broker": f"{c.host}:{c.port}", "tls": bool(c.tls), "user": c.username, **p}
    auth = {"username": c.username, "password": c.password or ""} if c.username else None

    def send():
        publish.single(p["topic"], p["payload"], qos=p["qos"], retain=p["retain"], hostname=c.host,
                       port=c.port, auth=auth, tls={} if c.tls else None)
    await asyncio.to_thread(send)
    trace["response"] = {"published": True}
    return f"published to {p['topic']}"
