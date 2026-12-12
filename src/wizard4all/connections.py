"""Runtime access to configured connections (HA REST, HTTP, MQTT)."""
from typing import Any, Optional
import httpx
from .models import Config, HAConnection, HttpConnection, MqttConnection
from .templating import StateCache


class ConnectionError_(Exception):
    pass


class Connections:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.cache = StateCache()
        self.reads: list[dict] = []    # failed reads (state()/default_from), kept for the history page

    def get(self, name: str):
        try:
            return self.cfg.connections[name]
        except KeyError:
            raise ConnectionError_(f"unknown connection '{name}'")

    # ---- reading (sync: used while rendering templates) ----
    def ha_state(self, name: str, entity: str, attribute: Optional[str] = None) -> Any:
        c = self.get(name)
        if not isinstance(c, HAConnection):
            raise ConnectionError_(f"connection '{name}' is not homeassistant")

        def load():
            url = f"{c.url.rstrip('/')}/api/states/{entity}"
            try:
                r = httpx.get(url, timeout=5, verify=c.verify_tls, headers={"Authorization": f"Bearer {c.token}"})
            except httpx.HTTPError as e:
                self.reads.append({"connection": name, "url": url, "error": f"{type(e).__name__}: {e}"})
                return None
            if r.status_code != 200:
                self.reads.append({"connection": name, "url": url, "status": r.status_code, "error": r.text[:300]})
                return None
            j = r.json()
            return j["attributes"].get(attribute) if attribute else j["state"]
        return self.cache.get((name, entity, attribute), load)

    def http_get(self, name: str, path: str, pick: Optional[str]) -> Any:
        c = self.get(name)
        if not isinstance(c, HttpConnection):
            raise ConnectionError_(f"connection '{name}' is not http")
        url = c.base_url.rstrip("/") + "/" + path.lstrip("/")
        try:
            r = httpx.get(url, headers=c.headers, timeout=5, verify=c.verify_tls)
            r.raise_for_status()
        except httpx.HTTPError as e:
            self.reads.append({"connection": name, "url": url, "error": f"{type(e).__name__}: {e}"})
            raise
        data = r.json() if pick else r.text
        for part in (pick or "").split("."):
            if part:
                data = data[int(part)] if isinstance(data, list) else data.get(part)
        return data

    def fetch_default(self, spec) -> Any:
        c = self.get(spec.connection)
        if isinstance(c, HAConnection):
            return self.ha_state(spec.connection, spec.entity, spec.attribute)
        if isinstance(c, HttpConnection):
            return self.http_get(spec.connection, spec.path or "", spec.pick)
        raise ConnectionError_("default_from supports homeassistant and http connections")

    def state_fn(self):
        """`state('ha', 'sensor.x', 'attr')` inside templates."""
        def state(conn, entity, attribute=None):
            try:
                return self.ha_state(conn, entity, attribute)
            except Exception as e:  # noqa: BLE001
                self.reads.append({"connection": conn, "entity": entity, "error": str(e)})
                return None
        return state

    async def test(self) -> list[dict]:
        """Check every connection once (used by the history page's "Test connections")."""
        out = []
        for name, c in self.cfg.connections.items():
            item = {"connection": name, "type": c.type}
            try:
                if isinstance(c, HAConnection):
                    item["url"] = c.url.rstrip("/") + "/api/"
                    if not c.token:
                        raise ConnectionError_("no token configured (empty value: is the env var set?)")
                    async with httpx.AsyncClient(timeout=8, verify=c.verify_tls) as cl:
                        r = await cl.get(item["url"], headers={"Authorization": f"Bearer {c.token}"})
                    item.update(status=r.status_code, ok=r.status_code == 200, body=r.text[:300])
                elif isinstance(c, HttpConnection):
                    item["url"] = c.base_url
                    async with httpx.AsyncClient(timeout=8, verify=c.verify_tls) as cl:
                        r = await cl.get(c.base_url, headers=c.headers)
                    item.update(status=r.status_code, ok=r.status_code < 500, body=r.text[:300])
                elif isinstance(c, MqttConnection):
                    import asyncio
                    item["url"] = f"{c.host}:{c.port}"
                    _, w = await asyncio.wait_for(asyncio.open_connection(c.host, c.port), 8)
                    w.close()
                    item.update(ok=True, body="TCP port open")
            except Exception as e:  # noqa: BLE001
                item.update(ok=False, error=f"{type(e).__name__}: {e}")
            out.append(item)
        return out
