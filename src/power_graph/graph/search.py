"""Full-text search queries."""

from .driver import get_driver


async def search_entities(q: str, limit: int = 20) -> list[dict]:
    """Full-text search across Person, Organization, and Asset names."""
    driver = get_driver()

    async with driver.session() as session:
        # Try fulltext index first, fall back to CONTAINS if index not ready
        try:
            result = await session.run(
                """
                CALL db.index.fulltext.queryNodes('entity_names', $q)
                YIELD node, score
                RETURN labels(node)[0] AS type,
                       coalesce(node.canonical_id, node.id) AS id,
                       node.name AS name,
                       score
                ORDER BY score DESC
                LIMIT $limit
                """,
                q=q,
                limit=limit,
            )
        except Exception:
            # Fallback to simple CONTAINS search
            result = await session.run(
                """
                MATCH (n)
                WHERE (n:Person OR n:Organization OR n:Asset)
                  AND toLower(n.name) CONTAINS toLower($q)
                RETURN labels(n)[0] AS type,
                       coalesce(n.canonical_id, n.id) AS id,
                       n.name AS name,
                       1.0 AS score
                ORDER BY n.name
                LIMIT $limit
                """,
                q=q,
                limit=limit,
            )

        records = [record async for record in result]
        return [
            {
                "type": r["type"],
                "id": r["id"],
                "name": r["name"],
                "score": r["score"],
            }
            for r in records
        ]
