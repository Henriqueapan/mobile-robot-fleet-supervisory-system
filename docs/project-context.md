# TCC Context

## Objective

Develop a web-based supervisory platform for monitoring and controlling a mobile robot in a simulated environment.

The project is part of an Electrical Engineering undergraduate thesis (Robotics and Industrial Automation emphasis).

The goal is NOT to develop new robotics algorithms, but to build a complete supervisory system on top of a ROS2-based robot simulation.

---

## Architecture

```text
Gazebo
  ↓
ROS2
  ↓
rclpy
  ↓
FastAPI
  ↓ WebSocket
React + Vite
```

---

## Design Decisions

- ROS2 is the robotics middleware.
- Gazebo is used for simulation.
- FastAPI is used because it integrates naturally with rclpy.
- WebSocket is used for real-time telemetry.
- React + Vite is used for the supervisory interface.
- PostgreSQL may be used for event and mission history.
- No Modbus integration is planned.
- No PLC integration is planned.
- No physical robot is required.

---

## Scope

### Monitoring

- Robot position (x, y)
- Robot orientation (theta)
- Linear velocity
- Angular velocity
- Robot state

### Visualization

- 2D map
- Current position
- Historical trajectory

### Control

- Send movement commands
- Start missions
- Stop missions

### Events and Alarms

- Collision detected
- Restricted area violation
- Communication loss
- Low battery (simulated)
- Mission completed

---

## Backend Responsibilities

- Subscribe to ROS2 topics
- Receive odometry data
- Receive robot state
- Expose WebSocket endpoints
- Persist events and mission history

---

## Frontend Responsibilities

- Real-time dashboard
- Robot status display
- Trajectory visualization
- Alarm panel
- Event history
- Mission control panel

---

## Important Constraint

The project focus is supervision, monitoring and integration.

The project is NOT focused on:
- SLAM development
- Path planning research
- Control theory research
- New robotics algorithms

Existing ROS2 capabilities should be reused whenever possible.