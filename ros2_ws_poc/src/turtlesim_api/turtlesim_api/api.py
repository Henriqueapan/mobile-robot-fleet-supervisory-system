"""
FastAPI application to serve the turtlesim telemetry data.

To support backwards compatibility with Ubuntu 22.04 and it`s python3.10-fastapi package,
we need to use the @app.on_event("startup") and @app.on_event("shutdown") decorators
to initialize and shutdown the ROS2 node and thread.

For ROS2 humble, running on Ubuntu 22.04, rosdep install command installs
python3.10-fastapi package, which is not compatible with the
lifespan context manager.
"""

import asyncio
import threading
import uvicorn

import rclpy
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from turtlesim_api.turtlesim_bridge import TurtlesimTelemetryBridgeNode

def spin_ros_node(node):
    # Spin blocks the running thread until the node is destroyed
    rclpy.spin(node)

app = FastAPI()

app.state.ros_node: TurtlesimTelemetryBridgeNode
app.state.ros_thread: threading.Thread
app.state.telemetry_state_lock: threading.Lock
app.state.telemetry_state: dict

# Ensures backwards compatibility with Ubuntu 22.04 and it`s python3.10-fastapi package.
@app.on_event("startup")
async def startup_event():
    app.state.telemetry_state_lock = threading.Lock()
    app.state.telemetry_state = {}

    rclpy.init()
    node = TurtlesimTelemetryBridgeNode(app.state.telemetry_state_lock, app.state.telemetry_state)
    thread = threading.Thread(target=spin_ros_node, args=(node,), daemon=True)
    thread.start()

    app.state.ros_node = node
    app.state.ros_thread = thread

# Ensures backwards compatibility with Ubuntu 22.04 and it`s python3.10-fastapi package.
@app.on_event("shutdown")
async def shutdown_event():
    if hasattr(app.state, "ros_node"):
        app.state.ros_node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown() # spin leaves thread alive
    if hasattr(app.state, "ros_thread") and app.state.ros_thread.is_alive():
        app.state.ros_thread.join()

@app.get("/api/telemetry")
async def get_telemetry():
    with app.state.telemetry_state_lock:
        if app.state.telemetry_state:
            return app.state.telemetry_state
        else:
            return {"status": "no data yet"}

@app.websocket("/ws/telemetry")
async def telemetry_ws(ws: WebSocket):
    if app.state.telemetry_state is None:
        await ws.close(code=1008, reason="No data yet")
        return
    await ws.accept()
    try:
        last_sent = None
        while True:
            data = None
            with app.state.telemetry_state_lock:
                data = dict(app.state.telemetry_state) if app.state.telemetry_state else None
            if not data:
                continue
            if data != last_sent: # only send new data
                await ws.send_json(data)
                last_sent = data
            await asyncio.sleep(1/60) # 60 Hz
    except (WebSocketDisconnect, asyncio.CancelledError):
        pass
    finally:
        await ws.close()

def start():
    uvicorn.run(app, host='0.0.0.0', port=8000, reload=False)