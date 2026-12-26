# Project 2 – WebSocket and Secure WebSocket (WSS)

A WebSocket server and client in Python (`websockets` library) that run over plain `ws://` and over TLS-protected `wss://`.

## What it shows
- The WebSocket upgrade handshake (HTTP `101 Switching Protocols`)
- Full-duplex communication: the server echoes client messages **and** pushes heartbeats on its own
- Round-trip time (RTT) measurement for every message
- Adding TLS to a WebSocket (`wss://`) with the certificate from Project 1

## Run
```bash
pip install websockets

# Plain WebSocket
python ws_server.py
python ws_client.py          # in another terminal

# Secure WebSocket (copy cert.pem and key.pem from Project 1 into this folder)
python ws_server.py --tls
python ws_client.py --tls
```

## Observations
<!-- Fill this in after the Wireshark experiment -->
- Upgrade request headers (ws://):
- Server response status code:
- What is visible in the ws:// capture vs the wss:// capture:
- Typical RTT on localhost:
