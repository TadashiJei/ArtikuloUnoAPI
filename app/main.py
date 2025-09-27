from fastapi import FastAPI
from app.core.config import settings
from app.api.routes.health import router as health_router
from app.api.routes.search import router as search_router
from app.api.routes.answer import router as answer_router


def get_app() -> FastAPI:
    app = FastAPI(title=settings.APP_NAME)
    app.include_router(health_router, prefix=settings.API_PREFIX)
    app.include_router(search_router, prefix=settings.API_PREFIX)
    app.include_router(answer_router, prefix=settings.API_PREFIX)
    return app


app = get_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
