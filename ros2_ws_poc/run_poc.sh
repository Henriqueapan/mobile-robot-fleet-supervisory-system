#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ -z "${ROS_DISTRO:-}" ]]; then
  if [[ -f /opt/ros/humble/setup.bash ]]; then
    set +u
    # shellcheck source=/dev/null
    source /opt/ros/humble/setup.bash
    set -u
  else
    echo "ROS2 not found. Source your ROS distro first, e.g.:"
    echo "  source /opt/ros/humble/setup.bash"
    exit 1
  fi
fi

echo "Building workspace..."
colcon build --symlink-install --packages-select turtlesim_supervisory_agent

set +u
# shellcheck source=/dev/null
source install/setup.bash
set -u

if ! python3 -c "import websockets" 2>/dev/null; then
  echo "Installing Python dependency: websockets"
  pip install websockets
fi

echo ""
echo "Starting turtlesim POC (circle motion + supervisory agent)."
echo "Backend WebSocket expected at: ws://localhost:8000/ws/agents"
echo "Press Ctrl+C to stop."
echo ""

ros2 launch turtlesim_supervisory_agent turtlesim_circle_poc.launch.py
