#!/usr/bin/env bash
set -e

sudo mkdir -p /workspace
sudo chown -R "$USER":"$USER" /workspace
sudo chmod -R 777 /workspace

echo "[INFO] user groups:"
groups "$USER"

echo "[INFO] checking docker access:"
if docker ps; then
    echo "[OK] docker access already works"
    exit 0
else
    sudo usermod -aG docker "$USER"
    echo "[WARN] Docker group updated. Reconnect or reboot the instance, then rerun: chemflow bootstrap apply generic --host <host>"
    exit 1
fi