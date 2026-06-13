"""Deal node Cypher queries."""

from datetime import datetime, timezone

from power_graph.models.assertions import (
    DealCreate,
    DealPartyAdd,
    DealResponse,
)
from power_graph.models.common import new_id

from .driver import get_driver


class DealNotFoundError(Exception):
    pass


class SourceNotFoundError(Exception):
    pass


class EntityNotFoundError(Exception):
    pass


async def create_deal(data: DealCreate) -> DealResponse:
    """Create a Deal node linked to a Source."""
    driver = get_driver()
    deal_id = new_id()
    now = datetime.now(timezone.utc)

    async with driver.session() as session:
        # Verify source exists
        src_result = await session.run(
            "MATCH (s:Source {id: $id}) RETURN s", id=data.source_id
        )
        if await src_result.single() is None:
            raise SourceNotFoundError(f"Source {data.source_id} not found")

        result = await session.run(
            """
            MATCH (s:Source {id: $source_id})
            CREATE (d:Deal {
                id: $id,
                description: $description,
                date: $date,
                amount: $amount,
                currency: $currency,
                instrument: $instrument,
                status: $status,
                created_at: datetime($now)
            })
            CREATE (d)-[:DOCUMENTED_BY]->(s)
            RETURN d
            """,
            id=deal_id,
            description=data.description,
            date=data.date,
            amount=data.amount,
            currency=data.currency,
            instrument=data.instrument,
            status=data.status,
            source_id=data.source_id,
            now=now.isoformat(),
        )
        record = await result.single()
        if record is None:
            raise RuntimeError("Failed to create deal")
        return await get_deal(deal_id)


async def get_deal(deal_id: str) -> DealResponse:
    """Get a Deal with its parties and sources."""
    driver = get_driver()

    async with driver.session() as session:
        result = await session.run(
            """
            MATCH (d:Deal {id: $id})
            OPTIONAL MATCH (entity)-[party:PARTY]->(d)
            OPTIONAL MATCH (d)-[:DOCUMENTED_BY]->(s:Source)
            WITH d,
                 collect(DISTINCT {
                     canonical_id: entity.canonical_id,
                     name: entity.name,
                     role: party.role,
                     type: labels(entity)[0]
                 }) AS parties,
                 collect(DISTINCT {id: s.id, name: s.name, url: s.url}) AS sources
            RETURN d, parties, sources
            """,
            id=deal_id,
        )
        record = await result.single()
        if record is None:
            raise DealNotFoundError(f"Deal {deal_id} not found")

        node = record["d"]
        parties = [p for p in record["parties"] if p.get("canonical_id")]
        sources = [s for s in record["sources"] if s.get("id")]

        return DealResponse(
            id=node["id"],
            description=node["description"],
            date=node.get("date"),
            amount=node.get("amount"),
            currency=node.get("currency", "USD"),
            instrument=node.get("instrument"),
            status=node.get("status"),
            created_at=node["created_at"].to_native(),
            parties=parties,
            sources=sources,
        )


async def add_deal_party(deal_id: str, data: DealPartyAdd) -> DealResponse:
    """Add a party (Person or Organization) to a Deal."""
    driver = get_driver()

    async with driver.session() as session:
        # Verify deal exists
        deal_result = await session.run(
            "MATCH (d:Deal {id: $id}) RETURN d", id=deal_id
        )
        if await deal_result.single() is None:
            raise DealNotFoundError(f"Deal {deal_id} not found")

        # Verify entity exists
        entity_result = await session.run(
            f"MATCH (e:{data.entity_type} {{canonical_id: $id}}) RETURN e",
            id=data.entity_id,
        )
        if await entity_result.single() is None:
            raise EntityNotFoundError(f"{data.entity_type} {data.entity_id} not found")

        await session.run(
            f"""
            MATCH (e:{data.entity_type} {{canonical_id: $entity_id}})
            MATCH (d:Deal {{id: $deal_id}})
            MERGE (e)-[:PARTY {{role: $role}}]->(d)
            """,
            entity_id=data.entity_id,
            deal_id=deal_id,
            role=data.role.value,
        )

    return await get_deal(deal_id)


async def add_deal_source(deal_id: str, source_id: str) -> DealResponse:
    """Attach an additional source to a Deal."""
    driver = get_driver()

    async with driver.session() as session:
        deal_result = await session.run(
            "MATCH (d:Deal {id: $id}) RETURN d", id=deal_id
        )
        if await deal_result.single() is None:
            raise DealNotFoundError(f"Deal {deal_id} not found")

        src_result = await session.run(
            "MATCH (s:Source {id: $id}) RETURN s", id=source_id
        )
        if await src_result.single() is None:
            raise SourceNotFoundError(f"Source {source_id} not found")

        await session.run(
            """
            MATCH (d:Deal {id: $deal_id})
            MATCH (s:Source {id: $source_id})
            MERGE (d)-[:DOCUMENTED_BY]->(s)
            """,
            deal_id=deal_id,
            source_id=source_id,
        )

    return await get_deal(deal_id)


async def list_deals(
    skip: int = 0, limit: int = 50
) -> tuple[list[DealResponse], int]:
    """List deals."""
    driver = get_driver()

    async with driver.session() as session:
        count_result = await session.run("MATCH (d:Deal) RETURN count(d) AS total")
        count_record = await count_result.single()
        total = count_record["total"] if count_record else 0

        result = await session.run(
            """
            MATCH (d:Deal)
            WITH d ORDER BY d.created_at DESC
            SKIP $skip LIMIT $limit
            RETURN d.id AS id
            """,
            skip=skip,
            limit=limit,
        )
        records = [record async for record in result]
        deals = [await get_deal(r["id"]) for r in records]
        return deals, total
