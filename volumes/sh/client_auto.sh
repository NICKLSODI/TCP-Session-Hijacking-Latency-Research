#!/bin/bash

SERVER_IP=10.9.0.6
PORT=2323

while true; do
    echo "[CLIENT] Connecting..."
    for i in $(seq 1 300); do
        echo "packet $i"
        sleep 0.05
    done | nc $SERVER_IP $PORT

    echo "[CLIENT] Connection done. Restarting..."
    sleep 1
done




