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
            r = httpx.get(f"{c.url.rstrip('/')}/api/states/{entity}", timeout=5, verify=c.verify_tls,
                          headers={"Authorization": f"Bearer {c.token}"})
            if r.status_code != 200:
                return None
            j = r.json()
            return j["attributes"].get(attribute) if attribute else j["state"]
        return self.cache.get((name, entity, attribute), load)

    def http_get(self, name: str, path: str, pick: Optional[str]) -> Any:
        c = self.get(name)
        if not isinstance(c, HttpConnection):
            raise ConnectionError_(f"connection '{name}' is not http")
        r = httpx.get(c.base_url.rstrip("/") + "/" + path.lstrip("/"), headers=c.headers, timeout=5,
                      verify=c.verify_tls)
        r.raise_for_status()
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
            except Exception:
                return None
        return state
