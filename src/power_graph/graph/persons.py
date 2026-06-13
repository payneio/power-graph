"""Person node Cypher queries."""

from datetime import datetime, timezone

from power_graph.models.common import new_id
from power_graph.models.entities import PersonCreate, PersonResponse

from .driver import get_driver


class PersonNotFoundError(Exception):
    pass


class PersonExistsError(Exception):
    pass


async def create_person(data: PersonCreate) -> PersonResponse:
    """Create a Person node."""
    driver = get_driver()
    canonical_id = new_id()
    now = datetime.now(timezone.utc)

    async with driver.session() as session:
        result = await session.run(
            """
            CREATE (p:Person {
                canonical_id: $canonical_id,
                name: $name,
                birth_year: $birth_year,
                nationality: $nationality,
                description: $description,
                created_at: datetime($now),
                updated_at: datetime($now)
            })
            RETURN p
            """,
            canonical_id=canonical_id,
            name=data.name,
            birth_year=data.birth_year,
            nationality=data.nationality,
            description=data.description,
            now=now.isoformat(),
        )
        record = await result.single()
        if record is None:
            raise RuntimeError("Failed to create person")
        node = record["p"]
        return _node_to_response(node)


async def get_person(canonical_id: str) -> PersonResponse:
    """Get a Person by canonical_id, with connection count."""
    driver = get_driver()

    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (p:Person {canonical_id: $id})
            OPTIONAL MATCH (p)-[r]-()
            RETURN p, count(r) AS connections
            """,
            id=canonical_id,
        )
        record = await result.single()
        if record is None:
            raise PersonNotFoundError(f"Person {canonical_id} not found")
        return _node_to_response(record["p"], record["connections"])


async def list_persons(
    q: str | None = None, skip: int = 0, limit: int = 50
) -> tuple[list[PersonResponse], int]:
    """List persons, optionally filtering by name."""
    driver = get_driver()

    if q:
        query = """
            MATCH (p:Person)
            WHERE toLower(p.name) CONTAINS toLower($q)
            WITH p ORDER BY p.name
            WITH collect(p) AS all, count(*) AS total
            UNWIND all[$skip..($skip + $limit)] AS p
            OPTIONAL MATCH (p)-[r]-()
            RETURN p, count(r) AS connections, total
        """
        count_query = """
            MATCH (p:Person)
            WHERE toLower(p.name) CONTAINS toLower($q)
            RETURN count(p) AS total
        """
    else:
        query = """
            MATCH (p:Person)
            WITH p ORDER BY p.name
            WITH collect(p) AS all
            UNWIND all[$skip..($skip + $limit)] AS p
            OPTIONAL MATCH (p)-[r]-()
            RETURN p, count(r) AS connections
        """
        count_query = "MATCH (p:Person) RETURN count(p) AS total"

    async with driver.session() as session:
        # Get total count
        count_result = await session.run(count_query, q=q)
        count_record = await count_result.single()
        total = count_record["total"] if count_record else 0

        # Get page
        result = await session.run(query, q=q, skip=skip, limit=limit)
        records = [record async for record in result]
        persons = [_node_to_response(r["p"], r["connections"]) for r in records]
        return persons, total


def _node_to_response(node: dict, connection_count: int = 0) -> PersonResponse:
    """Convert a Neo4j node to a PersonResponse."""
    return PersonResponse(
        canonical_id=node["canonical_id"],
        name=node["name"],
        birth_year=node.get("birth_year"),
        nationality=node.get("nationality"),
        description=node.get("description"),
        created_at=node["created_at"].to_native(),
        updated_at=node["updated_at"].to_native(),
        connection_count=connection_count,
    )
