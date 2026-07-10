from fastapi import FastAPI

from app.routes.agents_ws import agents_ws_router
from app.routes.health import health_router
from app.routes.clients_ws import clients_ws_router
from app.core.client_manager import ClientManager
from app.core.fleet import Fleet

app = FastAPI(title="Mobile Robot Fleet Supervisory Backend API", version="0.1.0")

fleet = Fleet()
client_manager = ClientManager()
fleet.set_client_broadcaster(client_manager)

app.include_router(health_router)
app.include_router(agents_ws_router)
app.include_router(clients_ws_router)