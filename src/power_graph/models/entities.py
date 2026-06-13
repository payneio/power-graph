"""Entity models: Person, Organization."""

from datetime import datetime

from pydantic import BaseModel, Field

from .common import OrgType


class PersonCreate(BaseModel):
    name: str = Field(..., description="Full name")
    birth_year: int | None = Field(default=None, description="Year of birth")
    nationality: str | None = Field(default=None, description="Country of nationality")
    description: str | None = Field(default=None)


class PersonResponse(BaseModel):
    canonical_id: str
    name: str
    birth_year: int | None = None
    nationality: str | None = None
    description: str | None = None
    created_at: datetime
    updated_at: datetime
    connection_count: int = 0


class OrganizationCreate(BaseModel):
    name: str = Field(..., description="Organization name")
    type: OrgType = Field(default=OrgType.OTHER, description="Organization type")
    jurisdiction: str | None = Field(default=None, description="Primary jurisdiction")
    description: str | None = Field(default=None)


class OrganizationResponse(BaseModel):
    canonical_id: str
    name: str
    type: OrgType
    jurisdiction: str | None = None
    description: str | None = None
    created_at: datetime
    updated_at: datetime
    connection_count: int = 0
