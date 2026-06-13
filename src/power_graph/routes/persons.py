"""Person endpoints."""

from fastapi import APIRouter, HTTPException, Query, status

from power_graph.graph.persons import PersonNotFoundError, create_person, get_person, list_persons
from power_graph.graph.sources import add_alias, add_external_ref
from power_graph.models import (
    AliasCreate,
    AliasResponse,
    ExternalRefCreate,
    ExternalRefResponse,
    PaginatedResponse,
    PersonCreate,
    PersonResponse,
)

router = APIRouter(prefix="/persons", tags=["persons"])


@router.post("", response_model=PersonResponse, status_code=status.HTTP_201_CREATED)
async def create(request: PersonCreate) -> PersonResponse:
    return await create_person(request)


@router.get("", response_model=PaginatedResponse[PersonResponse])
async def list_all(
    q: str | None = Query(default=None, description="Name search"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> PaginatedResponse[PersonResponse]:
    persons, total = await list_persons(q=q, skip=skip, limit=limit)
    return PaginatedResponse(items=persons, total=total, skip=skip, limit=limit)


@router.get("/{canonical_id}", response_model=PersonResponse)
async def get(canonical_id: str) -> PersonResponse:
    try:
        return await get_person(canonical_id)
    except PersonNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Person not found")


@router.post(
    "/{canonical_id}/refs",
    response_model=ExternalRefResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_ref(canonical_id: str, request: ExternalRefCreate) -> ExternalRefResponse:
    try:
        return await add_external_ref(canonical_id, "Person", request)
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post(
    "/{canonical_id}/aliases",
    response_model=AliasResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_person_alias(canonical_id: str, request: AliasCreate) -> AliasResponse:
    try:
        return await add_alias(canonical_id, "Person", request)
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
