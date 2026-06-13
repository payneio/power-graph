"""Graph schema: constraints, indexes (idempotent, runs on startup)."""

from neo4j import AsyncDriver

CONSTRAINTS = [
    # Entity uniqueness
    "CREATE CONSTRAINT person_id IF NOT EXISTS FOR (p:Person) REQUIRE p.canonical_id IS UNIQUE",
    "CREATE CONSTRAINT org_id IF NOT EXISTS FOR (o:Organization) REQUIRE o.canonical_id IS UNIQUE",
    "CREATE CONSTRAINT location_name IF NOT EXISTS FOR (l:Location) REQUIRE l.name IS UNIQUE",
    "CREATE CONSTRAINT asset_id IF NOT EXISTS FOR (a:Asset) REQUIRE a.id IS UNIQUE",
    "CREATE CONSTRAINT office_id IF NOT EXISTS FOR (o:Office) REQUIRE o.id IS UNIQUE",
    # Assertion uniqueness
    "CREATE CONSTRAINT deal_id IF NOT EXISTS FOR (d:Deal) REQUIRE d.id IS UNIQUE",
    "CREATE CONSTRAINT donation_id IF NOT EXISTS FOR (d:Donation) REQUIRE d.id IS UNIQUE",
    "CREATE CONSTRAINT role_id IF NOT EXISTS FOR (r:Role) REQUIRE r.id IS UNIQUE",
    "CREATE CONSTRAINT ownership_id IF NOT EXISTS FOR (o:OwnershipStake) REQUIRE o.id IS UNIQUE",
    "CREATE CONSTRAINT legal_action_id IF NOT EXISTS FOR (l:LegalAction) REQUIRE l.id IS UNIQUE",
    "CREATE CONSTRAINT sanction_id IF NOT EXISTS FOR (s:Sanction) REQUIRE s.id IS UNIQUE",
    # Provenance uniqueness
    "CREATE CONSTRAINT source_id IF NOT EXISTS FOR (s:Source) REQUIRE s.id IS UNIQUE",
    "CREATE CONSTRAINT extref_composite IF NOT EXISTS "
    "FOR (e:ExternalRef) REQUIRE (e.system, e.external_id) IS UNIQUE",
]

INDEXES = [
    # Name indexes for search
    "CREATE INDEX person_name IF NOT EXISTS FOR (p:Person) ON (p.name)",
    "CREATE INDEX org_name IF NOT EXISTS FOR (o:Organization) ON (o.name)",
    "CREATE INDEX alias_name IF NOT EXISTS FOR (a:Alias) ON (a.name)",
    # Date indexes
    "CREATE INDEX deal_date IF NOT EXISTS FOR (d:Deal) ON (d.date)",
    "CREATE INDEX donation_date IF NOT EXISTS FOR (d:Donation) ON (d.date)",
]

FULLTEXT_INDEXES = [
    (
        "entity_names",
        "CREATE FULLTEXT INDEX entity_names IF NOT EXISTS "
        "FOR (n:Person|Organization|Asset) ON EACH [n.name]",
    ),
]


async def ensure_schema(driver: AsyncDriver) -> None:
    """Create all constraints and indexes (idempotent)."""
    async with driver.session() as session:
        for constraint in CONSTRAINTS:
            await session.run(constraint)
        for index in INDEXES:
            await session.run(index)
        for _name, index_query in FULLTEXT_INDEXES:
            await session.run(index_query)
