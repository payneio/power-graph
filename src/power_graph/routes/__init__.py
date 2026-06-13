"""FastAPI route collection."""

from fastapi import APIRouter

from .connections import router as connections_router
from .deals import router as deals_router
from .organizations import router as organizations_router
from .persons import router as persons_router
from .search import router as search_router
from .sources import router as sources_router

router = APIRouter()
router.include_router(persons_router)
router.include_router(organizations_router)
router.include_router(deals_router)
router.include_router(connections_router)
router.include_router(sources_router)
router.include_router(search_router)
