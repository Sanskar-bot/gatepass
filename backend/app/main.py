from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.errors import install_error_handlers
from app.api.routes import auth, bookings, events
from app.clock import SystemClock
from app.config import Settings
from app.db.session import make_engine, make_session_factory
from app.domain.ports import Clock


def create_app(settings: Settings | None = None, clock: Clock | None = None) -> FastAPI:
    settings = settings or Settings()
    app = FastAPI(title="Gatepass")
    app.state.settings = settings
    app.state.clock = clock or SystemClock()
    # create_engine does not connect until first use, so this is cheap.
    app.state.session_factory = make_session_factory(make_engine(settings.database_url))
    install_error_handlers(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
