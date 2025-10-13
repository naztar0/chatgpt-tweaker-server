from typing import List, Dict, Optional, Union
from pydantic import BaseModel, AnyUrl, Field
from pydantic import ConfigDict


class ParserError(Exception):
    pass


class Link(BaseModel):
    href: AnyUrl
    rel: List[str] = Field(default_factory=list)
    as_type: Optional[str] = Field(default=None, alias='as')
    crossorigin: Optional[Union[bool, str]] = None
    params: Dict[str, Union[str, bool]] = Field(default_factory=dict)

    model_config = ConfigDict(populate_by_name=True, extra='ignore')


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
