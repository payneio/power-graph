"""Source endpoints."""

from fastapi import APIRouter, HTTPException, Query, status

from power_graph.graph.sources import (
    SourceNotFoundError,
    create_source,
    get_source,
    list_sources,
)
from power_graph.models import (
    PaginatedResponse,
    SourceCreate,
    SourceResponse,
)

router = APIRouter(prefix="/sources", tags=["sources"])


@router.post("", response_model=SourceResponse, status_code=status.HTTP_201_CREATED)
async def create(request: SourceCreate) -> SourceResponse:
    return await create_source(request)


@router.get("", response_model=PaginatedResponse[SourceResponse])
async def list_all(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> PaginatedResponse[SourceResponse]:
    sources, total = await list_sources(skip=skip, limit=limit)
    return PaginatedResponse(items=sources, total=total, skip=skip, limit=limit)


@router.get("/{source_id}", response_model=SourceResponse)
async def get(source_id: str) -> SourceResponse:
    try:
        return await get_source(source_id)
    except SourceNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")
