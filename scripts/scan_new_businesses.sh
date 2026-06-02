#!/bin/bash
# LeadForge — Weekly new business scanner
# Runs via cron every Monday at 9am MT
# Scans CO SOS for newly registered businesses matching target industries

API_KEY="_GDLqo8IzJweZCW40BJoSs_-xSZps0RoyeJVtUe1wgU"
BASE_URL="http://localhost:8001/api/v1"
LOG="/tmp/leadforge_monitor.log"

echo "[$(date)] Starting new business scan..." >> "$LOG"

RESULT=$(curl -s -X POST \
  -H "X-API-KEY: $API_KEY" \
  "$BASE_URL/monitor/scan?since_days=7&state=CO")

echo "[$(date)] Result: $RESULT" >> "$LOG"

# Check if new leads were found
SAVED=$(echo "$RESULT" | python3 -c "import sys,json; print(json.load(sys.stdin).get('saved',0))" 2>/dev/null)
echo "[$(date)] Saved: $SAVED new leads" >> "$LOG"
