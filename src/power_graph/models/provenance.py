"""Provenance models: Source, ExternalRef, Alias."""

from datetime import datetime

from pydantic import BaseModel, Field

from .common import SourceType


class SourceCreate(BaseModel):
    name: str = Field(..., description="Source name/title")
    url: str | None = Field(default=None, description="Source URL")
    type: SourceType = Field(default=SourceType.OTHER)
    quality_rating: int | None = Field(
        default=None, ge=1, le=5, description="Quality rating 1-5"
    )
    publication_date: str | None = Field(default=None, description="Publication date")


class SourceResponse(BaseModel):
    id: str
    name: str
    url: str | None = None
    type: SourceType
    quality_rating: int | None = None
    publication_date: str | None = None
    retrieved_at: datetime
    created_at: datetime


class ExternalRefCreate(BaseModel):
    system: str = Field(..., description="External system (e.g. opensecrets, sec, wikipedia)")
    external_id: str = Field(..., description="ID in the external system")
    url: str | None = Field(default=None, description="URL to the external record")


class ExternalRefResponse(BaseModel):
    system: str
    external_id: str
    url: str | None = None
    created_at: datetime


class AliasCreate(BaseModel):
    name: str = Field(..., description="Alternative name")
    lang: str | None = Field(default=None, description="Language code")
    script: str | None = Field(default=None, description="Script (e.g. cyrillic, latin)")


class AliasResponse(BaseModel):
    name: str
    lang: str | None = None
    script: str | None = None
    created_at: datetime
