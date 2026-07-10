#!/usr/bin/env bash
# verify-netflow.sh — confirm a Meraki MX is exporting NetFlow v9 to the
# CSW Meraki connector's listening port.
#
# Run this ON the Secure Workload Ingest appliance (or a host on the same
# segment that receives the NetFlow) to prove packets are arriving BEFORE
# you go troubleshooting inside CSW.
#
# Usage:
#   ./verify-netflow.sh [PORT]
#   PORT defaults to 4729 (the Meraki connector default). Pass your custom
#   port if you changed the connector's listening port (e.g. 2055).
#
# No secrets are used or printed. This only observes UDP traffic.
set -euo pipefail

PORT="${1:-4729}"

echo "== CSW Meraki connector — NetFlow arrival check =="
echo "Listening/collector port: UDP/${PORT}"
echo

# 1) Is something already bound to / receiving on the port?
if command -v ss >/dev/null 2>&1; then
  echo "-- UDP sockets on :${PORT} (ss) --"
  ss -lunp "sport = :${PORT}" 2>/dev/null || ss -lun 2>/dev/null | grep -E "[:.]${PORT}\b" || echo "  (none shown — may still receive via container)"
  echo
fi

# 2) Live capture: are NetFlow packets actually arriving?
if command -v tcpdump >/dev/null 2>&1; then
  echo "-- Capturing up to 20 UDP/${PORT} packets (Ctrl-C to stop early) --"
  echo "   Expect source = your Meraki MX IP(s)."
  sudo tcpdump -n -c 20 "udp port ${PORT}" 2>/dev/null \
    && echo "  ✔ Packets seen on UDP/${PORT} — NetFlow is arriving." \
    || echo "  ✖ No packets captured. Check: NetFlow enabled on MX, collector IP:port correct, UDP/${PORT} open end-to-end."
else
  echo "tcpdump not found. Install it, or capture from the CSW appliance"
  echo "troubleshooting tools (packet capture on the connector port)."
fi

echo
echo "Next: Investigate -> Flow Search in CSW, filtered to the Meraki VRF/subnet,"
echo "should show forward + reverse flows from MX-covered hosts."
