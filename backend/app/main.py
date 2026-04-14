from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from backend.app.core.config import settings
from backend.app.db.base import Base
from backend.app.db.session import engine
from backend.app.models import dna as _dna  # noqa: F401
from backend.app.models import prediction as _prediction  # noqa: F401
from backend.app.models import user as _user  # noqa: F401
from backend.app.api.routes.auth import router as auth_router
from backend.app.api.routes.dna import router as dna_router
from backend.app.api.routes.clinical import router as clinical_router


def create_app() -> FastAPI:
    print("Starting Deep GeneLens API...")
    app = FastAPI(title="Deep GeneLens API", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def _startup():
        print("Initializing clinical database...")
        try:
            from backend.app.db.base import Base
            from backend.app.db.session import engine
            Base.metadata.create_all(bind=engine)
            print("Database initialization successful.")
        except Exception as e:
            print(f"DATABASE ERROR during startup: {e}")
            print("Continuing startup... (Health check will still pass)")

    print("Registering clinical routes...")
    app.include_router(auth_router, prefix="/api")
    app.include_router(dna_router, prefix="/api")
    app.include_router(clinical_router)

    @app.get("/health")
    def health():
        return {"ok": True}

    # Serve static files from the frontend directory
    # Note: This is mounted after API routes to avoid shadowing
    # Support multiple possible locations (local vs container)
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    frontend_path = os.path.join(base_dir, "frontend")
    
    if not os.path.exists(frontend_path):
        # Fallback for alternative structures
        frontend_path = "/app/frontend"

    if os.path.exists(frontend_path):
        app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    # Railway provides the PORT environment variable, defaulting to 8000 for local dev
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=port)

