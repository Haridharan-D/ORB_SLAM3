
#!/bin/bash

LOG="$HOME/robot_slam/live_camera/tracking_test.log"

echo "=========================================="
echo "       ORB-SLAM3 DIAGNOSTIC REPORT"
echo "=========================================="

if [ ! -f "$LOG" ]; then
    echo "ERROR: tracking_test.log not found!"
    exit 1
fi

echo ""
echo "1. MAP INITIALIZATION"
grep -c "New Map created" "$LOG"

echo ""
echo "2. LOCAL MAP TRACKING FAILURES"
grep -c "Fail to track local map" "$LOG"

echo ""
echo "3. SUCCESSFUL RELOCALIZATION"
grep -c "Relocalized!!" "$LOG"

echo ""
echo "4. INSUFFICIENT FEATURE MATCHES"
grep -c "Less than 15 matches" "$LOG"

echo ""
echo "5. MAP RESETS"
grep -c "Reseting active map" "$LOG"

echo ""
echo "6. TRACKING STATE COUNTS"

echo "Tracking OK (state 2):"
grep -c "Tracking state: 2" "$LOG"

echo "Recently lost (state 1):"
grep -c "Tracking state: 1" "$LOG"

echo "Lost (state 3):"
grep -c "Tracking state: 3" "$LOG"

echo ""
echo "7. PROCESSING FPS"
grep "Processing FPS:" "$LOG" | tail -n 15

echo ""
echo "8. RECENT FAILURE DETAILS"
grep -n -B 2 -A 2 -E \
"Fail to track local map|Less than 15 matches|Reseting active map" \
"$LOG" | tail -n 60

echo ""
echo "9. RASPBERRY PI TEMPERATURE"
vcgencmd measure_temp

echo ""
echo "10. POWER AND THROTTLING STATUS"
vcgencmd get_throttled

echo ""
echo "=========================================="
echo "       DIAGNOSTIC COMPLETE"
echo "=========================================="
