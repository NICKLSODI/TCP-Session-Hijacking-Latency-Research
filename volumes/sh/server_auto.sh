  GNU nano 4.8                                server_auto.sh                                          
#!/bin/bash

PORT=2323

while true; do
    echo "[SERVER] Starting listener..."
    nc -l -p $PORT
    echo "[SERVER] Connection closed. Restarting..."
    sleep 1
done












