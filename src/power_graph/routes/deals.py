"""Deal endpoints."""

from fastapi import APIRouter, HTTPException, Query, status

from power_graph.graph.deals import (
    DealNotFoundError,
    EntityNotFoundError,
    SourceNotFoundError,
    add_deal_party,
    add_deal_source,
    create_deal,
    get_deal,
    list_deals,
)
from power_graph.models import (
    DealCreate,
    DealPartyAdd,
    DealResponse,
    PaginatedResponse,
)

router = APIRouter(prefix="/deals", tags=["deals"])


@router.post("", response_model=DealResponse, status_code=status.HTTP_201_CREATED)
async def create(request: DealCreate) -> DealResponse:
    try:
        return await create_deal(request)
    except SourceNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("", response_model=PaginatedResponse[DealResponse])
async def list_all(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
) -> PaginatedResponse[DealResponse]:
    deals, total = await list_deals(skip=skip, limit=limit)
    return PaginatedResponse(items=deals, total=total, skip=skip, limit=limit)


@router.get("/{deal_id}", response_model=DealResponse)
async def get(deal_id: str) -> DealResponse:
    try:
        return await get_deal(deal_id)
    except DealNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")


@router.post("/{deal_id}/parties", response_model=DealResponse)
async def add_party(deal_id: str, request: DealPartyAdd) -> DealResponse:
    try:
        return await add_deal_party(deal_id, request)
    except DealNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/{deal_id}/sources", response_model=DealResponse)
async def add_source(deal_id: str, source_id: str = Query(...)) -> DealResponse:
    try:
        return await add_deal_source(deal_id, source_id)
    except DealNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")
    except SourceNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
