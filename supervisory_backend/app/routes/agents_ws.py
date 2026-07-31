from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import TypeAdapter, ValidationError

from app.core.fleet import Fleet
from app.models.messages import AgentInboundMessage


agents_ws_router = APIRouter(
    prefix="/ws/agents",
    tags=["agents_ws"],
)

fleet = Fleet()

agent_inbound_message_adapter = TypeAdapter[AgentInboundMessage](AgentInboundMessage)

@agents_ws_router.websocket("")
async def agents_ws(websocket: WebSocket):
    await websocket.accept()
    robot_id: str | None = None
    try:
        raw_reg_message = await websocket.receive_json()
        try:
            reg_message = agent_inbound_message_adapter.validate_python(raw_reg_message)
        except ValidationError as e:
            print(f"Error validating message: {e}")
            await websocket.close(code=1008, reason="Invalid message")
            return

        if reg_message.type != "register":
            await websocket.close(code=1008, reason=f"Expected register message, got {reg_message.type}.")
            return

        robot_id = reg_message.robot_id

        await fleet.ingest_robot_agent_message(reg_message, websocket)

        while True:
            raw_message = await websocket.receive_json()

            try:
                message = agent_inbound_message_adapter.validate_python(raw_message)
            except ValidationError as e:
                print(f"Error validating AgentInboundMessage message: {e}")
                await websocket.close(code=1008, reason="Invalid message")
                return

            await fleet.ingest_robot_agent_message(message, websocket)

    except WebSocketDisconnect:
        print(f"WebSocket disconnected: {websocket.client.host}:{websocket.client.port}")
    finally:
        if robot_id:
            await fleet.unregister_robot_agent(robot_id)