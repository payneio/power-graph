"""Neo4j async driver lifecycle management."""

from neo4j import AsyncDriver, AsyncGraphDatabase

_driver: AsyncDriver | None = None


async def init_driver(uri: str, user: str, password: str) -> AsyncDriver:
    """Initialize the Neo4j async driver."""
    global _driver
    _driver = AsyncGraphDatabase.driver(uri, auth=(user, password))
    return _driver


async def close_driver() -> None:
    """Close the Neo4j driver."""
    global _driver
    if _driver is not None:
        await _driver.close()
        _driver = None


def get_driver() -> AsyncDriver:
    """Get the current Neo4j driver. Raises if not initialized."""
    if _driver is None:
        raise RuntimeError("Neo4j driver not initialized")
    return _driver


async def check_connectivity() -> bool:
    """Check if Neo4j is reachable."""
    if _driver is None:
        return False
    try:
        await _driver.verify_connectivity()
        return True
    except Exception:
        return False
