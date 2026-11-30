from fastapi import FastAPI

from portfolio_iq.api.health import router
from portfolio_iq.logging_config import configure_application_logger
from portfolio_iq.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings if settings is not None else Settings()
    logger = configure_application_logger(settings.log_level)

    app = FastAPI(title="PortfolioIQ")
    app.include_router(router, prefix="/api/v1")
    logger.info("PortfolioIQ application configured")
    return app
