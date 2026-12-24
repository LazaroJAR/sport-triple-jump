from fastapi import APIRouter

from app.api import catalog, competitions, jumpers

router = APIRouter()
router.include_router(catalog.router)
router.include_router(jumpers.router)
router.include_router(competitions.router)


@router.get("/")
def root():
    return {
        "module": "sport-triple-jump",
        "message": "API del módulo atletismo: salto triple (World Athletics)",
        "endpoints": [
            "/suite-events",
            "/categories",
            "/regulations",
            "/result-types",
            "/jumpers",
            "/competitions",
            "/competitions/{id}/entries",
            "/competitions/{id}/attempts",
            "/competitions/{id}/entries/{entry_id}/attempts/{attempt_no}",
            "/competitions/{id}/recalculate",
        ],
    }
