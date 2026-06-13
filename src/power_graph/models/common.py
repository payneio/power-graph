"""Common enums, types, and pagination models."""

import uuid
from enum import StrEnum
from typing import Generic, TypeVar

from pydantic import BaseModel


def new_id() -> str:
    """Generate a new unique ID."""
    return str(uuid.uuid4())


class EntityType(StrEnum):
    PERSON = "Person"
    ORGANIZATION = "Organization"
    LOCATION = "Location"
    ASSET = "Asset"


class PartyRole(StrEnum):
    BUYER = "buyer"
    SELLER = "seller"
    ADVISOR = "advisor"
    GUARANTOR = "guarantor"
    INVESTOR = "investor"
    LENDER = "lender"
    BORROWER = "borrower"


class OrgType(StrEnum):
    CORPORATION = "corporation"
    LLC = "llc"
    NONPROFIT = "nonprofit"
    GOVERNMENT = "government"
    POLITICAL = "political"
    TRUST = "trust"
    FUND = "fund"
    OTHER = "other"


class SourceType(StrEnum):
    NEWS = "news"
    GOVERNMENT = "government"
    COURT = "court"
    SEC = "sec"
    LOBBYIST = "lobbyist"
    CAMPAIGN = "campaign"
    CORPORATE = "corporate"
    ACADEMIC = "academic"
    OTHER = "other"


T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    skip: int
    limit: int
