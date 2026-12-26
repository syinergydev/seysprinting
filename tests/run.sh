#!/usr/bin/env bash
# Jalankan server lokal, uji browser, lalu matikan server.
cd "$(dirname "$0")/.."
python3 -m http.server 8765 >/tmp/http.log 2>&1 &
PID=$!
sleep 1
python3 tests/e2e.py
RC=$?
kill $PID 2>/dev/null
exit $RC
