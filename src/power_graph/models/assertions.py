"""Assertion models: Deal, Donation, Role, OwnershipStake, LegalAction, Sanction."""

from datetime import datetime

from pydantic import BaseModel, Field

from .common import PartyRole


class DealCreate(BaseModel):
    description: str = Field(..., description="What the deal is")
    date: str | None = Field(default=None, description="Date (YYYY-MM-DD)")
    amount: float | None = Field(default=None, description="Dollar amount")
    currency: str = Field(default="USD")
    instrument: str | None = Field(default=None, description="e.g. loan, equity, grant")
    status: str | None = Field(default=None, description="e.g. completed, pending, rumored")
    source_id: str = Field(..., description="Source documenting this deal")


class DealResponse(BaseModel):
    id: str
    description: str
    date: str | None = None
    amount: float | None = None
    currency: str = "USD"
    instrument: str | None = None
    status: str | None = None
    created_at: datetime
    parties: list[dict] = Field(default_factory=list)
    sources: list[dict] = Field(default_factory=list)


class DealPartyAdd(BaseModel):
    entity_id: str = Field(..., description="Canonical ID of the entity")
    entity_type: str = Field(default="Person", description="Person or Organization")
    role: PartyRole = Field(..., description="Role in the deal")


class RoleCreate(BaseModel):
    person_id: str = Field(..., description="Person canonical ID")
    organization_id: str = Field(..., description="Organization canonical ID")
    title: str = Field(..., description="Role title")
    start_date: str | None = Field(default=None, description="Start date (YYYY-MM-DD)")
    end_date: str | None = Field(default=None, description="End date (YYYY-MM-DD)")
    is_current: bool = Field(default=True)
    source_id: str = Field(..., description="Source documenting this role")


class RoleResponse(BaseModel):
    id: str
    title: str
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool = True
    person: dict = Field(default_factory=dict)
    organization: dict = Field(default_factory=dict)
    created_at: datetime


class DonationCreate(BaseModel):
    donor_id: str = Field(..., description="Donor canonical ID")
    donor_type: str = Field(default="Person", description="Person or Organization")
    recipient_id: str = Field(..., description="Recipient canonical ID")
    recipient_type: str = Field(default="Organization", description="Person or Organization")
    amount: float = Field(..., description="Dollar amount")
    date: str | None = Field(default=None, description="Date (YYYY-MM-DD)")
    election_cycle: str | None = Field(default=None, description="e.g. 2024")
    source_id: str = Field(..., description="Source documenting this donation")


class DonationResponse(BaseModel):
    id: str
    amount: float
    date: str | None = None
    election_cycle: str | None = None
    donor: dict = Field(default_factory=dict)
    recipient: dict = Field(default_factory=dict)
    created_at: datetime


class OwnershipStakeCreate(BaseModel):
    owner_id: str = Field(..., description="Owner canonical ID")
    owner_type: str = Field(default="Person")
    target_id: str = Field(..., description="Target entity canonical ID")
    target_type: str = Field(default="Organization")
    percentage: float | None = Field(default=None, description="Ownership percentage")
    start_date: str | None = Field(default=None)
    end_date: str | None = Field(default=None)
    source_id: str = Field(..., description="Source documenting this stake")


class OwnershipStakeResponse(BaseModel):
    id: str
    percentage: float | None = None
    start_date: str | None = None
    end_date: str | None = None
    owner: dict = Field(default_factory=dict)
    target: dict = Field(default_factory=dict)
    created_at: datetime


class LegalActionCreate(BaseModel):
    type: str = Field(..., description="e.g. lawsuit, investigation, indictment")
    filing_date: str | None = Field(default=None)
    status: str | None = Field(default=None, description="e.g. active, settled, dismissed")
    jurisdiction: str | None = Field(default=None)
    description: str | None = Field(default=None)
    source_id: str = Field(..., description="Source documenting this action")


class LegalActionResponse(BaseModel):
    id: str
    type: str
    filing_date: str | None = None
    status: str | None = None
    jurisdiction: str | None = None
    description: str | None = None
    parties: list[dict] = Field(default_factory=list)
    created_at: datetime


class SanctionCreate(BaseModel):
    type: str = Field(..., description="e.g. OFAC, EU, UN")
    authority: str = Field(..., description="Sanctioning authority")
    start_date: str | None = Field(default=None)
    end_date: str | None = Field(default=None)
    description: str | None = Field(default=None)
    source_id: str = Field(..., description="Source documenting this sanction")


class SanctionResponse(BaseModel):
    id: str
    type: str
    authority: str
    start_date: str | None = None
    end_date: str | None = None
    description: str | None = None
    entity: dict = Field(default_factory=dict)
    created_at: datetime
