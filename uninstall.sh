#!/bin/bash
# TOEFL Training Platform - Uninstaller

set -e

echo "Stopping service..."
systemctl stop toefl-simulasi.service 2>/dev/null || true
systemctl disable toefl-simulasi.service 2>/dev/null || true

echo "Removing service file..."
rm -f /etc/systemd/system/toefl-simulasi.service
systemctl daemon-reload

echo "Done. TOEFL Platform uninstalled."
echo "Note: Redis and ffmpeg were not removed (may be used by other apps)."
echo "To remove manually: apt-get remove redis-server ffmpeg"
