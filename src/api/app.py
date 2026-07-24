from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes.account_types import router as account_types_router
from src.api.routes.accounts import router as accounts_router
from src.api.routes.asset_types import router as asset_types_router
from src.api.routes.commodity_types import router as commodity_types_router
from src.api.routes.dashboard import router as dashboard_router
from src.api.routes.fx_rates import router as fx_rates_router
from src.api.routes.health import router as health_router
from src.api.routes.import_cmd import router as import_router
from src.api.routes.liability_types import router as liability_types_router
from src.api.routes.positions import router as positions_router
from src.api.routes.reports import router as reports_router
from src.api.routes.rule_instances import router as rule_instances_router
from src.api.routes.rule_types import router as rule_types_router
from src.api.routes.rules import router as rules_router
from src.api.routes.settings import router as settings_router
from src.api.routes.synchronizers import router as synchronizers_router
from src.api.routes.upload import router as upload_router


def create_app() -> FastAPI:
    app = FastAPI(title="MiniFi API")

    @app.on_event("startup")
    def startup():
        from src.core.db import init_db

        init_db()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(account_types_router)
    app.include_router(accounts_router)
    app.include_router(asset_types_router)
    app.include_router(commodity_types_router)
    app.include_router(dashboard_router)
    app.include_router(fx_rates_router)
    app.include_router(health_router)
    app.include_router(import_router)
    app.include_router(liability_types_router)
    app.include_router(positions_router)
    app.include_router(reports_router)
    app.include_router(rule_instances_router)
    app.include_router(rule_types_router)
    app.include_router(rules_router)
    app.include_router(settings_router)
    app.include_router(synchronizers_router)
    app.include_router(upload_router)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()
