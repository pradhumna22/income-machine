#!/bin/bash
HEARTBEAT=~/income-machine/.heartbeat
NTFY_TOPIC="${NTFY_TOPIC:-income-machine-alerts}"

if [ ! -f "$HEARTBEAT" ]; then
  curl -s -d "income-machine: no heartbeat file found" ntfy.sh/$NTFY_TOPIC
  exit 1
fi

LAST=$(cat "$HEARTBEAT")
TODAY=$(date +%Y-%m-%d)

if [ "$LAST" != "$TODAY" ]; then
  curl -s -d "income-machine: last run was $LAST, not today. Check logs." ntfy.sh/$NTFY_TOPIC
fi
