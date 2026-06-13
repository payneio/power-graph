"""Organization node Cypher queries."""

from datetime import datetime, timezone

from power_graph.models.common import new_id
from power_graph.models.entities import OrganizationCreate, OrganizationResponse

from .driver import get_driver


class OrganizationNotFoundError(Exception):
    pass


async def create_organization(data: OrganizationCreate) -> OrganizationResponse:
    """Create an Organization node."""
    driver = get_driver()
    canonical_id = new_id()
    now = datetime.now(timezone.utc)

    async with driver.session() as session:
        result = await session.run(
            """
            CREATE (o:Organization {
                canonical_id: $canonical_id,
                name: $name,
                type: $type,
                jurisdiction: $jurisdiction,
                description: $description,
                created_at: datetime($now),
                updated_at: datetime($now)
            })
            RETURN o
            """,
            canonical_id=canonical_id,
            name=data.name,
            type=data.type.value,
            jurisdiction=data.jurisdiction,
            description=data.description,
            now=now.isoformat(),
        )
        record = await result.single()
        if record is None:
            raise RuntimeError("Failed to create organization")
        return _node_to_response(record["o"])


async def get_organization(canonical_id: str) -> OrganizationResponse:
    """Get an Organization by canonical_id."""
    driver = get_driver()

    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (o:Organization {canonical_id: $id})
            OPTIONAL MATCH (o)-[r]-()
            RETURN o, count(r) AS connections
            """,
            id=canonical_id,
        )
        record = await result.single()
        if record is None:
            raise OrganizationNotFoundError(f"Organization {canonical_id} not found")
        return _node_to_response(record["o"], record["connections"])


async def list_organizations(
    q: str | None = None, skip: int = 0, limit: int = 50
) -> tuple[list[OrganizationResponse], int]:
    """List organizations, optionally filtering by name."""
    driver = get_driver()

    if q:
        count_query = """
            MATCH (o:Organization)
            WHERE toLower(o.name) CONTAINS toLower($q)
            RETURN count(o) AS total
        """
        query = """
            MATCH (o:Organization)
            WHERE toLower(o.name) CONTAINS toLower($q)
            WITH o ORDER BY o.name
            SKIP $skip LIMIT $limit
            OPTIONAL MATCH (o)-[r]-()
            RETURN o, count(r) AS connections
        """
    else:
        count_query = "MATCH (o:Organization) RETURN count(o) AS total"
        query = """
            MATCH (o:Organization)
            WITH o ORDER BY o.name
            SKIP $skip LIMIT $limit
            OPTIONAL MATCH (o)-[r]-()
            RETURN o, count(r) AS connections
        """

    async with driver.session() as session:
        count_result = await session.run(count_query, q=q)
        count_record = await count_result.single()
        total = count_record["total"] if count_record else 0

        result = await session.run(query, q=q, skip=skip, limit=limit)
        records = [record async for record in result]
        orgs = [_node_to_response(r["o"], r["connections"]) for r in records]
        return orgs, total


def _node_to_response(node: dict, connection_count: int = 0) -> OrganizationResponse:
    """Convert a Neo4j node to an OrganizationResponse."""
    return OrganizationResponse(
        canonical_id=node["canonical_id"],
        name=node["name"],
        type=node.get("type", "other"),
        jurisdiction=node.get("jurisdiction"),
        description=node.get("description"),
        created_at=node["created_at"].to_native(),
        updated_at=node["updated_at"].to_native(),
        connection_count=connection_count,
    )
