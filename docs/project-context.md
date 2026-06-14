# TCC Context

## Objective

Develop a web-based supervisory platform for monitoring and controlling a **fleet of mobile robots** (approximately three units) in simulated environments.

The project is part of an Electrical Engineering undergraduate thesis (Robotics and Industrial Automation emphasis).

The goal is NOT to develop new robotics algorithms, but to build a complete supervisory system on top of ROS2-based robot simulations — with a clear separation between **robot-side agents** and a **central supervisory backend**.

---

## Architecture

Each robot runs its own ROS2 stack (separate process or container). A lightweight **robot agent** bridges ROS2 to the central backend over an **abstract transport layer** (WebSocket in the initial implementation). The **supervisory backend** aggregates fleet state and exposes a single WebSocket to the React frontend.

```text
Per robot (~×3):

  Gazebo
    ↓
  ROS2
    ↓
  rclpy
    ↓
  Robot Agent (thin client: Python + transport interface)
    ↓ outbound connection (WebSocket → supervisory)


Central supervisory layer:

  Supervisory Backend (FastAPI)
    ↑ agent ingress (WebSocket /ws/agents)
    ↓ fleet egress WebSocket (/ws/fleet)
  React + Vite

  PostgreSQL (events, mission history — on supervisory backend)
```

### Connection direction

The **agent always initiates an outbound connection** to the central infrastructure (supervisory backend). The server listens; robots connect. This applies to the initial WebSocket transport and to a future MQTT transport (agent as MQTT client to a central broker).

### Message flow

1. **ROS2 → Robot Agent:** subscribe to robot topics (pose, odometry, state, etc.).
2. **Robot Agent → Supervisory Backend:** push typed JSON messages over the transport when telemetry changes or on heartbeat (see Telemetry policy).
3. **Supervisory Backend:** ingest messages via a transport-agnostic entry point; maintain in-memory fleet state keyed by `robot_id`; detect stale agents via heartbeat timeout.
4. **Supervisory Backend → React:** fan-out fleet updates over a single WebSocket connection.
5. **React → Supervisory Backend → Robot Agent → ROS2:** commands and mission control addressed by `robot_id`.

---

## Design Decisions

- **ROS2** is the robotics middleware; each robot has its own ROS2 graph.
- **Gazebo** is used for simulation.
- **Robot Agent (thin client)** runs alongside each robot's ROS2 stack. It uses `rclpy` only — no HTTP server on the robot. It normalizes ROS data into the shared JSON contract and sends it through a **transport interface**. It does not serve the React frontend.
- **Supervisory Backend (FastAPI)** is ROS-agnostic. It receives agent messages through a transport-specific ingress (WebSocket initially), processes them through shared fleet logic, exposes WebSocket/REST to the frontend, and persists events and mission history.
- **Agent ↔ supervisory link:** **WebSocket** is the initial transport (`WebSocketTransport`). Messages follow a fixed JSON contract (see below).
- **Transport abstraction:** both the agent and the supervisory backend MUST separate **message contract** (what is sent) from **transport** (how it is sent). A future `MqttTransport` can be added without changing fleet logic, the React API, or PostgreSQL schemas.
- **MQTT** is NOT in scope for the initial implementation. It is documented as a future evolution when fleet scale or multiple subscribers justify a broker.
- **Supervisory ↔ frontend link:** WebSocket for real-time fleet updates; REST where useful (history, configuration).
- **Telemetry on change:** agents send full telemetry only when the payload differs from the last sent value. A periodic **heartbeat** is still required so the supervisory backend can raise communication-loss alarms.
- **React + Vite** is the supervisory interface (fleet view, per-robot detail, map, alarms).
- **PostgreSQL** on the supervisory backend for event and mission history.
- No Modbus integration is planned.
- No PLC integration is planned.
- No physical robot is required (architecture supports edge deployment on resource-constrained onboard computers).

---

## Agent ↔ Supervisory JSON Contract

All agent↔supervisory messages are JSON objects with a **`type`**, a **`robot_id`**, and optionally a **`payload`**. The contract is **transport-agnostic** — the same structure is used over WebSocket now and could be serialized as MQTT message bodies later.

### Agent → supervisory

| `type` | When | `payload` |
|--------|------|-----------|
| `register` | First message after connect | optional metadata (agent version, capabilities) |
| `telemetry` | When telemetry values change | position, orientation, velocities, robot state |
| `heartbeat` | Fixed interval (e.g. every 1–2 s) | optional timestamp |

**`register` example:**

```json
{ "type": "register", "robot_id": "robot_1", "payload": {} }
```

**`telemetry` example:**

```json
{
  "type": "telemetry",
  "robot_id": "robot_1",
  "payload": {
    "x": 1.2,
    "y": 3.4,
    "theta": 0.5,
    "linear_velocity": 0.1,
    "angular_velocity": 0.0,
    "state": "idle"
  }
}
```

**`heartbeat` example:**

```json
{ "type": "heartbeat", "robot_id": "robot_1", "payload": { "ts": "2026-06-14T12:00:00Z" } }
```

### Supervisory → agent

| `type` | Purpose | `payload` |
|--------|---------|-----------|
| `command` | Movement, mission control, or other operator actions | action-specific fields |

**`command` example:**

```json
{
  "type": "command",
  "robot_id": "robot_1",
  "payload": { "action": "set_velocity", "linear": 0.5, "angular": 0.0 }
}
```

### Supervisory → frontend

Frontend messages may mirror fleet state snapshots or incremental updates. They MUST include `robot_id` when referring to a specific robot. Exact frontend contract is defined alongside the React implementation; agent contract above is the integration boundary.

---

## Transport Abstraction

### Robot agent

The agent depends on an abstact, agnostic **`AgentTransport`** interface, not on WebSocket directly:

- `connect()` — outbound connection to supervisory (or broker, in a future MQTT implementation)
- `send(message: dict)` — send a contract JSON message
- `on_command(callback)` — receive supervisory → agent messages
- `disconnect()` / automatic reconnect

**Initial implementation:** `WebSocketTransport` using an outbound WebSocket client (`websockets` or equivalent).

**Future implementation:** `MqttTransport` publishing/subscribing to `fleet/{robot_id}/…` topics with the same JSON bodies.

ROS bridge code (`rclpy` subscriptions, publishers) MUST NOT call transport APIs directly from callbacks without a thread-safe queue into the transport's event loop.

### Supervisory backend

Agent ingress MUST funnel all incoming messages through a single function, e.g. **`ingest_agent_message(msg)`**, which:

- validates `type` and `robot_id`
- updates `fleet_state` and `last_seen`
- triggers frontend broadcast
- raises alarms (e.g. `communication_loss` on stale heartbeat)

Command dispatch MUST go through **`dispatch_command(robot_id, payload)`**, which uses the active transport to reach the agent (WebSocket send today; MQTT publish later).

---

## Fleet Model

- Target fleet size: **~3 robots** (extensible in design, not necessarily in demo scope).
- Every message that refers to a specific robot MUST include a stable **`robot_id`** (e.g. `robot_1`, `turtle_alpha`).
- The supervisory backend is the single source of truth for **which robots are online**, their last telemetry, and their connection status.
- Agent configuration via environment variables: `ROBOT_ID`, `SUPERVISORY_WS_URL` (initial transport).

---

## Scope

### Monitoring (per robot)

- Robot position (x, y)
- Robot orientation (theta)
- Linear velocity
- Angular velocity
- Robot state

### Visualization

- Fleet overview (all robots) - to be detailed
- 2D map with current position per robot
- Historical trajectory per robot - not sure
- Robot selection / focus in the UI

### Control (per robot)

- Send movement commands
- Start missions
- Stop missions

### Events and Alarms

- Collision detected
- Restricted area violation
- Communication loss (agent heartbeat timeout)
- Low battery (simulated)
- Mission completed

---

## Robot Agent Responsibilities

- Subscribe to ROS2 topics for its robot
- Normalize telemetry into the shared JSON contract (`payload` fields)
- Send messages through `AgentTransport` (WebSocket initially)
- Send telemetry when values change; send heartbeat on a fixed interval
- Handle incoming `command` messages and publish/act on ROS2
- Reconnect automatically if the transport connection drops

---

## Supervisory Backend Responsibilities

- Accept agent connections on `/ws/agents` (WebSocket ingress, initial transport)
- Route all agent input through `ingest_agent_message`
- Aggregate and store latest telemetry per robot in memory
- Expose `/ws/fleet` (and REST where useful) to the React frontend
- Fan-out fleet updates to connected frontend clients
- Detect communication loss via agent heartbeat timeout
- Persist events and mission history to PostgreSQL
- Route frontend commands through `dispatch_command` to the correct robot agent

---

## Frontend Responsibilities

- Single WebSocket connection to the supervisory backend (`/ws/fleet`)
- Fleet dashboard (status of all robots)
- Per-robot detail view (telemetry, trajectory, mission controls)
- 2D map with multiple robots
- Alarm panel (with `robot_id`)
- Event history
- Mission control panel (scoped to selected robot)

---

## Telemetry Policy

| Mechanism | Purpose |
|-----------|---------|
| **Send on change** | Avoid flooding the network when pose/velocities are unchanged |
| **Heartbeat interval** | Prove the agent is alive even when the robot is stationary |
| **Stale timeout on supervisory** | Raise `communication_loss` alarm when heartbeat stops |

Initial defaults (tunable): heartbeat every 1–2 s; stale threshold ~3× heartbeat interval.

---

## Future Evolution (out of initial scope)

- **`MqttTransport`** on the agent and MQTT subscriber ingress on the supervisory backend, reusing the same JSON contract.
- Central MQTT broker (e.g. Mosquitto) co-located with the supervisory server — not on the robot.
- Retained messages and Last Will Testament for offline detection (optional enhancement over heartbeat timeout).

---

## Important Constraint

The project focus is supervision, monitoring and integration.

The project is NOT focused on:
- SLAM development
- Path planning research
- Control theory research
- New robotics algorithms

Existing ROS2 capabilities should be reused whenever possible.

---

## PoC Note

The current `turtlesim_api` package is a **single-process proof of concept** (ROS2 + FastAPI monolith). New work should move toward the **thin agent + supervisory backend** split described above. The PoC remains useful as a reference for `rclpy` subscription and WebSocket patterns until the agent and supervisory packages are extracted.
