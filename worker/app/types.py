from typing import List
from pydantic import BaseModel, AnyUrl, Field
from pydantic import ConfigDict


class ParserError(Exception):
    pass


class Link(BaseModel):
    href: AnyUrl

    model_config = ConfigDict(populate_by_name=True, extra='ignore', frozen=True)


class ScriptConfig(BaseModel):
    url: AnyUrl
    last_seen: int = Field(alias='lastSeen')

    model_config = ConfigDict(populate_by_name=True, extra='forbid')


class Config(BaseModel):
    ok: bool
    remote_matches: List[int] = Field(default_factory=list, alias='remoteMatches')
    scripts_count: int = Field(alias='scriptsCount')
    scripts_config: List[ScriptConfig] = Field(default_factory=list, alias='scriptsConfig')

    model_config = ConfigDict(populate_by_name=True, extra='forbid')
