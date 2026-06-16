from fastapi import FastAPI

from app.routes.agents_ws import agents_ws_router
from app.routes.health import health_router

app = FastAPI(title="Mobile Robot Fleet Supervisory Backend API", version="0.1.0")

app.include_router(health_router)
app.include_router(agents_ws_router)