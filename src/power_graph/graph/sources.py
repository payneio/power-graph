"""Source and provenance Cypher queries."""

from datetime import datetime, timezone

from power_graph.models.common import new_id
from power_graph.models.provenance import (
    AliasCreate,
    AliasResponse,
    ExternalRefCreate,
    ExternalRefResponse,
    SourceCreate,
    SourceResponse,
)

from .driver import get_driver


class SourceNotFoundError(Exception):
    pass


async def create_source(data: SourceCreate) -> SourceResponse:
    """Create a Source node."""
    driver = get_driver()
    source_id = new_id()
    now = datetime.now(timezone.utc)

    async with driver.session() as session:
        result = await session.run(
            """
            CREATE (s:Source {
                id: $id,
                name: $name,
                url: $url,
                type: $type,
                quality_rating: $quality_rating,
                publication_date: $publication_date,
                retrieved_at: datetime($now),
                created_at: datetime($now)
            })
            RETURN s
            """,
            id=source_id,
            name=data.name,
            url=data.url,
            type=data.type.value,
            quality_rating=data.quality_rating,
            publication_date=data.publication_date,
            now=now.isoformat(),
        )
        record = await result.single()
        if record is None:
            raise RuntimeError("Failed to create source")
        return _source_to_response(record["s"])


async def get_source(source_id: str) -> SourceResponse:
    """Get a Source by ID."""
    driver = get_driver()

    async with driver.session() as session:
        result = await session.run(
            "MATCH (s:Source {id: $id}) RETURN s", id=source_id
        )
        record = await result.single()
        if record is None:
            raise SourceNotFoundError(f"Source {source_id} not found")
        return _source_to_response(record["s"])


async def list_sources(
    skip: int = 0, limit: int = 50
) -> tuple[list[SourceResponse], int]:
    """List sources."""
    driver = get_driver()

    async with driver.session() as session:
        count_result = await session.run("MATCH (s:Source) RETURN count(s) AS total")
        count_record = await count_result.single()
        total = count_record["total"] if count_record else 0

        result = await session.run(
            """
            MATCH (s:Source)
            WITH s ORDER BY s.created_at DESC
            SKIP $skip LIMIT $limit
            RETURN s
            """,
            skip=skip,
            limit=limit,
        )
        records = [record async for record in result]
        return [_source_to_response(r["s"]) for r in records], total


async def add_external_ref(
    canonical_id: str, entity_type: str, data: ExternalRefCreate
) -> ExternalRefResponse:
    """Add an ExternalRef to an entity."""
    driver = get_driver()
    now = datetime.now(timezone.utc)

    async with driver.session() as session:
        result = await session.run(
            f"""
            MATCH (e:{entity_type} {{canonical_id: $canonical_id}})
            MERGE (ref:ExternalRef {{system: $system, external_id: $external_id}})
            ON CREATE SET ref.url = $url, ref.created_at = datetime($now)
            MERGE (e)-[:HAS_REF]->(ref)
            RETURN ref
            """,
            canonical_id=canonical_id,
            system=data.system,
            external_id=data.external_id,
            url=data.url,
            now=now.isoformat(),
        )
        record = await result.single()
        if record is None:
            raise RuntimeError("Entity not found or ref creation failed")
        node = record["ref"]
        return ExternalRefResponse(
            system=node["system"],
            external_id=node["external_id"],
            url=node.get("url"),
            created_at=node["created_at"].to_native(),
        )


async def add_alias(
    canonical_id: str, entity_type: str, data: AliasCreate
) -> AliasResponse:
    """Add an Alias to an entity."""
    driver = get_driver()
    now = datetime.now(timezone.utc)

    async with driver.session() as session:
        result = await session.run(
            f"""
            MATCH (e:{entity_type} {{canonical_id: $canonical_id}})
            CREATE (a:Alias {{
                name: $name,
                lang: $lang,
                script: $script,
                created_at: datetime($now)
            }})
            CREATE (e)-[:ALSO_KNOWN_AS]->(a)
            RETURN a
            """,
            canonical_id=canonical_id,
            name=data.name,
            lang=data.lang,
            script=data.script,
            now=now.isoformat(),
        )
        record = await result.single()
        if record is None:
            raise RuntimeError("Entity not found or alias creation failed")
        node = record["a"]
        return AliasResponse(
            name=node["name"],
            lang=node.get("lang"),
            script=node.get("script"),
            created_at=node["created_at"].to_native(),
        )


def _source_to_response(node: dict) -> SourceResponse:
    """Convert a Neo4j Source node to SourceResponse."""
    return SourceResponse(
        id=node["id"],
        name=node["name"],
        url=node.get("url"),
        type=node.get("type", "other"),
        quality_rating=node.get("quality_rating"),
        publication_date=node.get("publication_date"),
        retrieved_at=node["retrieved_at"].to_native(),
        created_at=node["created_at"].to_native(),
    )
