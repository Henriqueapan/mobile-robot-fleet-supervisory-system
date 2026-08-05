
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.fleet import Fleet
from app.core.client_manager import ClientManager
from pydantic import TypeAdapter, ValidationError
from app.models.messages import ClientInboundMessage

clients_ws_router = APIRouter(
    prefix="/ws/clients",
    tags=["clients_ws"],
)

client_inbound_message_adapter = TypeAdapter[ClientInboundMessage](ClientInboundMessage)

client_manager = ClientManager()

@clients_ws_router.websocket("")
async def clients_ws(websocket: WebSocket):
    connection_id: str = await client_manager.connect(websocket)
    try:
        while True:
            raw_message = await websocket.receive_json()
            try:
                message = client_inbound_message_adapter.validate_python(raw_message)
            except ValidationError as e:
                print(f"Error validating ClientInboundMessage message: {e}")
                await client_manager.disconnect(connection_id)
                return
                
            await client_manager.ingest_client_message(message)
    except WebSocketDisconnect:
        await client_manager.disconnect(connection_id)