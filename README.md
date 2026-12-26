# Project: WebSocket & Secure WebSocket (WSS) from Scratch

A minimal **WebSocket** (`ws://`) and **Secure WebSocket** (`wss://`) server and client built in **Python** using the `websockets` library. This project demonstrates full-duplex real-time messaging, server-initiated heartbeats, round-trip time (RTT) measurement, TLS encryption, and Wireshark packet comparison.

## What It Shows

- The WebSocket upgrade handshake (`HTTP/1.1 101 Switching Protocols`)
- Full-duplex communication: server echoes client messages **and** pushes periodic `heartbeat` messages every 5 seconds without being asked
- Client-side round-trip time (RTT) measurement in milliseconds for every echoed message
- Wrapping WebSocket traffic in TLS (`wss://`, **TLS 1.2 minimum**) using the self-signed certificate (`cert.pem` and `key.pem`) from https-communication-project
- Comparing plaintext `ws://` traffic against encrypted `wss://` traffic in **Wireshark**

## Project Structure

```text
websocket-communication-project/
├── ws_server.py    # Async WebSocket server (ws:// and wss:// with --tls, localhost:8765)
├── ws_client.py    # Interactive CLI WebSocket client with RTT tracking (supports --tls)
├── .gitignore      # Ignores private keys, venv, and cache files
└── README.md
```

## Message Protocol

Both `ws://` and `wss://` modes exchange JSON messages on `localhost:8765`:

| Direction | `type` | Payload Example | Description |
| :--- | :--- | :--- | :--- |
| Server -> Client | `echo` | `{"type": "echo", "data": "hello", "server_time": "..."}` | Echoes back the client's text message |
| Server -> Client | `heartbeat` | `{"type": "heartbeat", "n": 1, "server_time": "..."}` | Automatically pushed every 5 seconds |

## Prerequisites

- **Python 3**
- **`websockets`** library
- **`cert.pem` and `key.pem`** (generated in Project 1) for `--tls` mode
- **Wireshark** (optional, for packet capture analysis on loopback)

## Getting Started

### 1. Create a Virtual Environment & Install Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install websockets
```

*(On Ubuntu/Debian without `pip`, you can also install via `sudo apt update && sudo apt install -y python3-websockets`.)*

### 2. Prepare TLS Certificates (for `wss://` Only)

Copy `cert.pem` and `key.pem` from Project 1 into this project directory:

> **Security Note:** Never commit `key.pem` (your private key) to GitHub. Keep `key.pem` or `*.pem` in your `.gitignore` file.

### 3. Run & Test Plain WebSocket (`ws://`)

Start the server:

```bash
python3 ws_server.py
```

In a second terminal, start the client:

```bash
python3 ws_client.py
```

Type any message and press Enter to see the echo and RTT. Type `quit` to exit.

### 4. Run & Test Secure WebSocket (`wss://`)

Start the server with `--tls`:

```bash
python3 ws_server.py --tls
```

In a second terminal, start the client with `--tls`:

```bash
python3 ws_client.py --tls
```

## How WSS Works Here

In `ws_server.py`, passing `--tls` creates an `ssl.SSLContext` and secures the WebSocket server before accepting connections:

```python
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ssl_context.minimum_version = ssl.TLSVersion.TLSv1_2
ssl_context.load_cert_chain("cert.pem", "key.pem")
```

In `ws_client.py`, passing `--tls` trusts the local self-signed certificate explicitly:

```python
ssl_context = ssl.create_default_context(cafile="cert.pem")
```

## Screenshots & Observations

### `ws://` vs. `wss://` Traffic Comparison

**`ws://` Communication (Plaintext):**

<img width="1920" height="1080" alt="ws plaintext communication capture" src="https://github.com/user-attachments/assets/5e3ea3be-dbcc-4303-ab60-4ac41a0b51ff" />

**`wss://` Communication (Encrypted):**

<img width="1920" height="1080" alt="wss encrypted communication capture" src="https://github.com/user-attachments/assets/85e4db4d-dad8-4d95-ba2e-79bb65cbbd5d" />

### Wireshark Experiment Notes (`tcp.port == 8765`, Loopback)

- **Upgrade request headers (`ws://`):** `GET / HTTP/1.1` with `Upgrade: websocket`
- **Server response status code (`ws://`):** `HTTP/1.1 101 Switching Protocols`
- **What is visible in `ws://` vs. `wss://`:** Plain `ws://` exposes the HTTP upgrade handshake and WebSocket frames (`Text [FIN]`, `[MASKED]`, `Ping`, `Pong`), whereas `wss://` encapsulates the traffic inside `TLSv1.2` `Application Data`
- **Typical RTT on `localhost`:** Roughly `1.41–1.63 ms` for echoed messages alongside periodic server `heartbeat` pushes

## Security Notes & Limitations

- Self-signed certificates are intended for **local development and learning only**. In production, use a certificate issued by a trusted Certificate Authority (CA).
- Always keep private keys (`key.pem`) out of version control.
- `ws_client.py` tracks RTT by message text (`sent_at.pop(msg["data"], None)`), so sending identical messages back-to-back can affect RTT pairing.
