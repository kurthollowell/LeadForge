#!/bin/bash
# LeadForge — Weekly new business scanner
# Runs via cron every Monday at 9am MT
# Scans CO + TN SOS for newly registered businesses

API_KEY=***
BASE_URL="http://localhost:8001/api/v1"
LOG="/tmp/leadforge_monitor.log"

echo "[$(date)] Starting weekly scan..." >> "$LOG"

for STATE in CO TN; do
  echo "[$(date)] Scanning $STATE..." >> "$LOG"
  RESULT=$(curl -s -X POST \
    -H "X-API-KEY: ***" \
    "$BASE_URL/monitor/scan?since_days=7&state=$STATE" \
    --connect-timeout 10 --max-time 30)
  echo "[$(date)] $STATE result: $RESULT" >> "$LOG"
done

echo "[$(date)] Scan complete" >> "$LOG"
