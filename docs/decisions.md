# Architecture & Process Decisions

Record of decisions made during project planning. For scope and responsibilities, see [project-context.md](./project-context.md).

---

## Repository structure

**Decision:** Monorepo with top-level directories `ros2_ws/`, `backend/`, `frontend/`, and `contracts/`.

**Rationale:** Single context for development and Cursor agents; coordinated changes across layers (e.g. WebSocket contract); one clone and one README for the TCC.

**Status:** Accepted

---

## Shared contracts

**Decision:** Keep a `contracts/` directory from the start; populate it later (e.g. WebSocket message schemas).

**Rationale:** Reserved place for the FE ↔ BE contract without blocking early implementation.

**Status:** Accepted

---

## Containerization (Docker)

**Decision:** Use Docker for the web stack (`backend/`, `frontend/`, PostgreSQL) in development and deployment. Do **not** run ROS2 + Gazebo in Docker for daily development.

**Rationale:** Docker is standard for web apps and enriches the TCC (reproducibility, compose-based demo). ROS2 + Gazebo with GUI on Windows adds friction in containers (display, DDS, iteration speed) without benefit over WSL2.

**Status:** Accepted

---

## ROS2 & Gazebo on Windows

**Decision:** Run ROS2 and Gazebo inside **WSL2** (Ubuntu LTS), not as native Windows installs and not in Docker for day-to-day work.

**Rationale:** ROS2 has limited native Windows package coverage; the robotics community standard on Windows is WSL2. Gazebo GUI works via **WSLg** on Windows 11 for debugging (supervisor vs simulation, screenshots, thesis demos). Keeps the Windows host relatively clean—isolated inside a dedicated distro.

**Status:** Accepted

---

## Gazebo display mode

**Decision:** Use Gazebo **with GUI** (not headless-only).

**Rationale:** Need to compare supervisory UI against the simulation as ground truth; useful for debugging, documentation, and final presentation material.

**Status:** Accepted

---

## Development order

**Decision:** Vertical slice, starting with minimal simulation, then real integration—no long-lived mock-only phase.

1. Minimal ROS2 + Gazebo (robot moving, `/odom`, `/cmd_vel`)
2. FastAPI bridge + WebSocket with **real** ROS data
3. Minimal frontend (live pose)
4. Expand supervisory features (map, trajectory, commands, alarms, persistence)

**Rationale:** WebSocket contract should derive from real topics; core validation is supervisor vs Gazebo; avoids over-investing in simulation or UI in isolation.

**Status:** Accepted

---

## Task & progress tracking

**Decision:** Strategic docs in-repo (`docs/roadmap.md`, `docs/decisions.md`); executable tasks in **GitHub Issues** and board (**GitHub Projects**). Labels by layer: `ros2`, `backend`, `frontend`, `contracts`, `infra`, `docs`.

**Rationale:** Versioned context for agents and thesis; issues linked to commits; avoid duplicating a full backlog in markdown.

**Status:** Accepted

---

## ROS2 distro
**Decision:** ROS2 Humble.

**Rationale:** Less friction when learning and getting to the MVP.
---

## Open decisions

Items not yet fixed:

- ROS2 distribution: **Humble** (Ubuntu 22.04) vs **Jazzy** (Ubuntu 24.04)
- Exact Gazebo pairing with chosen ROS2 distro (Fortress vs Harmonic)
- PostgreSQL in MVP or post-MVP
- Backend bridge runs in WSL2 alongside ROS vs partially containerized during dev
