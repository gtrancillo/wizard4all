"""Pydantic schema of a wizard file (and of config.yaml)."""
from __future__ import annotations
import re
from typing import Annotated, Any, Literal, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from .conditions import validate_condition

ID_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
RESERVED_IDS = {"answers", "now", "timedelta", "state", "wizard"}   # names templates already use
I18n = Union[str, dict[str, str]]
FIELD_TYPES = ["text", "textarea", "number", "slider", "toggle", "select", "chips",
               "multichips", "buttons", "date", "time", "info"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Option(Strict):
    value: Any
    label: Optional[I18n] = None


class DefaultFrom(Strict):
    connection: str
    entity: Optional[str] = None       # homeassistant connection
    attribute: Optional[str] = None
    path: Optional[str] = None         # http connection: GET path
    pick: Optional[str] = None         # http: dotted key into the JSON answer


class Field_(Strict):
    id: str
    type: Literal["text", "textarea", "number", "slider", "toggle", "select", "chips",
                  "multichips", "buttons", "date", "time", "info"] = "text"   # buttons: big option buttons
    label: Optional[I18n] = None
    hint: Optional[I18n] = None
    placeholder: Optional[I18n] = None
    text: Optional[I18n] = None        # toggle caption / info body
    required: bool = False
    default: Any = None
    default_template: Optional[str] = None
    default_from: Optional[DefaultFrom] = None
    min: Optional[float] = None
    max: Optional[float] = None
    step: Optional[float] = None
    unit: Optional[I18n] = None
    pattern: Optional[str] = None
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    rows: Optional[int] = None
    options: list[Option] = []
    show_if: Optional[dict] = None

    @field_validator("id")
    @classmethod
    def _id(cls, v):
        if not ID_RE.match(v):
            raise ValueError("field id must be letters, digits or _ (not starting with a digit)")
        if v in RESERVED_IDS:
            raise ValueError(f"field id '{v}' is reserved (used by templates): pick another name")
        return v

    @field_validator("options", mode="before")
    @classmethod
    def _opts(cls, v):
        out = []
        for o in v or []:
            out.append(o if isinstance(o, dict) and "value" in o else {"value": o, "label": str(o)})
        return out

    @field_validator("show_if")
    @classmethod
    def _cond(cls, v):
        validate_condition(v)
        return v

    @model_validator(mode="after")
    def _check(self):
        if self.type in ("select", "chips", "multichips", "buttons") and not self.options:
            raise ValueError(f"field '{self.id}': type {self.type} needs options")
        if self.pattern:
            try:
                re.compile(self.pattern)
            except re.error as e:
                raise ValueError(f"field '{self.id}': bad pattern: {e}")
        return self


class Step(Strict):
    id: str
    title: Optional[I18n] = None     # optional: leave it out to save vertical space (phones)
    description: Optional[I18n] = None
    show_if: Optional[dict] = None
    fields: list[Field_] = []

    @field_validator("id")
    @classmethod
    def _id(cls, v):
        if not SLUG_RE.match(v) and not ID_RE.match(v):
            raise ValueError("step id: letters, digits, - or _")
        return v

    @field_validator("show_if")
    @classmethod
    def _cond(cls, v):
        validate_condition(v)
        return v


class ActionBase(Strict):
    name: Optional[str] = None
    when: Optional[dict] = None
    continue_on_error: bool = False

    @field_validator("when")
    @classmethod
    def _cond(cls, v):
        validate_condition(v, "when")
        return v


class WebhookAction(ActionBase):
    type: Literal["webhook"]
    connection: Optional[str] = None
    url: str
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"] = "POST"
    headers: dict[str, str] = {}
    body: Any = None                   # default: all answers as JSON
    body_format: Literal["json", "form", "raw"] = "json"
    timeout: float = 15
    retries: int = Field(0, ge=0, le=5)
    expect_status: Optional[list[int]] = None


class HomeAssistantAction(ActionBase):
    type: Literal["homeassistant"]
    connection: str
    script: Optional[str] = None       # shortcut: script.turn_on with answers as variables
    service: Optional[str] = None      # "domain.service"
    data: dict[str, Any] = {}
    event: Optional[str] = None        # fire an event instead

    @model_validator(mode="after")
    def _one(self):
        if sum(x is not None for x in (self.script, self.service, self.event)) != 1:
            raise ValueError("homeassistant action: set exactly one of script / service / event")
        return self


class MqttAction(ActionBase):
    type: Literal["mqtt"]
    connection: str
    topic: str
    payload: Any = None
    retain: bool = False
    qos: int = Field(0, ge=0, le=2)


class CommandAction(ActionBase):
    type: Literal["command"]
    argv: list[str] = Field(min_length=1)
    stdin: Literal["json", "none"] = "json"
    env: dict[str, str] = {}
    timeout: float = 30


Action = Annotated[Union[WebhookAction, HomeAssistantAction, MqttAction, CommandAction],
                   Field(discriminator="type")]


THEMES = ("auto", "light", "dark", "classic", "retro")
Theme = Literal["auto", "light", "dark", "classic", "retro"]


class Wizard(Strict):
    version: int = 1
    title: I18n
    emoji: Optional[str] = "🧙"
    accent: str = "#4f9dff"
    description: Optional[I18n] = None
    submit_label: Optional[I18n] = None
    done_message: Optional[I18n] = None
    summary: Optional[I18n] = None
    history: bool = True
    show_title: bool = True   # show the big wizard title above the progress bar
    confirm: bool = True      # false: no summary/confirm screen, the last step submits
    theme: Optional[Theme] = None   # look of the page; unset = the server default (config.yaml theme); ?theme= wins
    # after a successful submit: stay on the final screen, go to a page, or close (or go back)
    finish: Literal["stay", "url", "close"] = "stay"
    finish_url: Optional[str] = None   # "url" (and "close" when the window cannot close): inside a HA panel "/" is HA's home
    finish_delay: float = Field(3, ge=0, le=600)   # seconds the final screen stays before finishing
    steps: list[Step] = Field(min_length=1)
    on_submit: list[Action] = []

    @model_validator(mode="after")
    def _unique(self):
        if self.finish == "url" and not (self.finish_url or "").strip():
            raise ValueError("finish: url needs finish_url")
        sids, fids = set(), set()
        for s in self.steps:
            if s.id in sids:
                raise ValueError(f"duplicated step id '{s.id}'")
            sids.add(s.id)
            for f in s.fields:
                if f.id in fids:
                    raise ValueError(f"duplicated field id '{f.id}'")
                fids.add(f.id)
        return self


class HAConnection(Strict):
    type: Literal["homeassistant"]
    url: str
    token: str = ""
    verify_tls: bool = True


class HttpConnection(Strict):
    type: Literal["http"]
    base_url: str = ""
    headers: dict[str, str] = {}
    verify_tls: bool = True


class MqttConnection(Strict):
    type: Literal["mqtt"]
    host: str
    port: int = 1883
    username: Optional[str] = None
    password: Optional[str] = None
    tls: bool = False


Connection = Annotated[Union[HAConnection, HttpConnection, MqttConnection], Field(discriminator="type")]


class Config(Strict):
    connections: dict[str, Connection] = {}
    timezone: Optional[str] = None
    theme: Optional[Theme] = None   # default look for every wizard (else WIZARD4ALL_THEME, else auto)
    # language of a page opened without ?lang= (else the browser's language)
    language: Optional[str] = Field(None, pattern=r"^[a-z]{2,3}$")
