"""Connection and graph traversal endpoints."""

from fastapi import APIRouter, Query

from power_graph.graph.connections import find_paths, get_connections, get_ego_network

router = APIRouter(tags=["connections"])


@router.get("/persons/{canonical_id}/connections")
async def person_connections(canonical_id: str) -> list[dict]:
    return await get_connections(canonical_id)


@router.get("/persons/{canonical_id}/network")
async def person_network(
    canonical_id: str,
    depth: int = Query(default=2, ge=1, le=4),
) -> dict:
    return await get_ego_network(canonical_id, depth=depth)


@router.get("/organizations/{canonical_id}/connections")
async def org_connections(canonical_id: str) -> list[dict]:
    return await get_connections(canonical_id)


@router.get("/paths/{from_id}/{to_id}")
async def shortest_paths(
    from_id: str,
    to_id: str,
    max_depth: int = Query(default=6, ge=1, le=8),
) -> list:
    return await find_paths(from_id, to_id, max_depth=max_depth)
