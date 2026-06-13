"""Search endpoints."""

from fastapi import APIRouter, Query

from power_graph.graph.search import search_entities

router = APIRouter(tags=["search"])


@router.get("/search")
async def search(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[dict]:
    return await search_entities(q, limit=limit)
