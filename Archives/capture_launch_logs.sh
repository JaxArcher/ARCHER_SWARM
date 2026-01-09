#!/bin/bash

# Create comprehensive log capture script

# Create timestamp
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Create log directory
mkdir -p logs

# Start logging all components
echo "Starting comprehensive log capture at $(date)" > logs/system_monitor_${TIMESTAMP}.log

# Capture Docker logs
docker-compose logs -f > logs/docker_${TIMESTAMP}.log 2>&1 &
DOCKER_LOG_PID=$!

# Capture system metrics
while true; do
    echo "=== $(date) ===" >> logs/system_monitor_${TIMESTAMP}.log
    echo "GPU Status:" >> logs/system_monitor_${TIMESTAMP}.log
    nvidia-smi >> logs/system_monitor_${TIMESTAMP}.log
    echo "" >> logs/system_monitor_${TIMESTAMP}.log
    echo "Docker Status:" >> logs/system_monitor_${TIMESTAMP}.log
    docker-compose ps >> logs/system_monitor_${TIMESTAMP}.log
    echo "" >> logs/system_monitor_${TIMESTAMP}.log
    sleep 10
done &
MONITOR_PID=$!

echo "Log capture started:"
echo "  Docker logs: logs/docker_${TIMESTAMP}.log"
echo "  System monitor: logs/system_monitor_${TIMESTAMP}.log"
echo "  GUI logs: logs/gui_launch_${TIMESTAMP}.log"

# Store PIDs for cleanup
echo $DOCKER_LOG_PID > /tmp/docker_log_pid_${TIMESTAMP}.pid
echo $MONITOR_PID > /tmp/monitor_pid_${TIMESTAMP}.pid
