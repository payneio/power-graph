"""Organization endpoints."""

from fastapi import APIRouter, HTTPException, Query, status

from power_graph.graph.organizations import (
    OrganizationNotFoundError,
    create_organization,
    get_organization,
    list_organizations,
)
from power_graph.models import (
    OrganizationCreate,
    OrganizationResponse,
    PaginatedResponse,
)

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create(request: OrganizationCreate) -> OrganizationResponse:
    return await create_organization(request)


@router.get("", response_model=PaginatedResponse[OrganizationResponse])
async def list_all(
    q: str | None = Query(default=None, description="Name search"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> PaginatedResponse[OrganizationResponse]:
    orgs, total = await list_organizations(q=q, skip=skip, limit=limit)
    return PaginatedResponse(items=orgs, total=total, skip=skip, limit=limit)


@router.get("/{canonical_id}", response_model=OrganizationResponse)
async def get(canonical_id: str) -> OrganizationResponse:
    try:
        return await get_organization(canonical_id)
    except OrganizationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )
