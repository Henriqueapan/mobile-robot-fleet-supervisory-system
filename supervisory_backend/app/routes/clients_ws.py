
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.fleet import Fleet
from app.core.client_manager import ClientManager

clients_ws_router = APIRouter(
    prefix="/ws/clients",
    tags=["clients_ws"],
)

client_manager = ClientManager()

@clients_ws_router.websocket("")
async def clients_ws(websocket: WebSocket):
    connection_id: str = await client_manager.connect(websocket)

    try:
        while True:
            # TODO: In the future, this will listen for input commands from the client.
            await websocket.receive_json()
            print("Received message from client")
    except WebSocketDisconnect:
        await client_manager.disconnect(connection_id)